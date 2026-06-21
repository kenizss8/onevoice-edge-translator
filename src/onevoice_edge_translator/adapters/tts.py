from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Protocol

from onevoice_edge_translator.audio import estimate_speech_duration, inspect_wav, write_tone_wav
from onevoice_edge_translator.schemas import TTSResult


class TTSAdapter(Protocol):
    name: str

    def synthesize(self, text: str, *, language: str, output_path: str | Path, voice: str) -> TTSResult:
        ...


class ToneTTSAdapter:
    """Week 1 TTS baseline that creates a deterministic WAV artifact.

    It is intentionally simple: the important contract is that downstream API,
    UI, tests, and file handling already work before Piper is added.
    """

    name = "tone_tts_baseline"

    def synthesize(self, text: str, *, language: str, output_path: str | Path, voice: str = "baseline") -> TTSResult:
        duration = estimate_speech_duration(text)
        language_frequency = {
            "en": 440.0,
            "vi": 493.88,
            "es": 523.25,
            "fr": 587.33,
            "ja": 659.25,
        }.get(language, 440.0)
        wav_path = write_tone_wav(output_path, duration_seconds=duration, frequency=language_frequency)
        return TTSResult(
            audio_path=str(wav_path),
            voice=voice,
            engine=self.name,
            sample_rate=16000,
            duration_seconds=duration,
            warnings=[
                "Using tone TTS baseline. Week 5 will add Piper or another local neural TTS adapter."
            ],
        )


class WindowsSapiTTSAdapter:
    """Optional local neural-ish system TTS through Windows SAPI.

    This is useful for a Windows demo machine because it produces real spoken
    WAV output without cloud APIs. Other platforms should use the baseline or a
    later Piper adapter.
    """

    name = "windows_sapi_tts"

    @staticmethod
    def is_available() -> bool:
        return sys.platform == "win32" and shutil.which("powershell") is not None

    def __init__(self) -> None:
        if not self.is_available():
            raise RuntimeError("Windows SAPI TTS is only available on Windows with PowerShell.")

    def synthesize(self, text: str, *, language: str, output_path: str | Path, voice: str = "default") -> TTSResult:
        del language
        wav_path = Path(output_path)
        wav_path.parent.mkdir(parents=True, exist_ok=True)

        with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".txt", delete=False) as text_file:
            text_file.write(text)
            text_path = Path(text_file.name)

        script = (
            "Add-Type -AssemblyName System.Speech; "
            "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
            f"$text = Get-Content -LiteralPath '{_ps_escape(text_path)}' -Raw; "
            f"$s.SetOutputToWaveFile('{_ps_escape(wav_path)}'); "
            "$s.Speak($text); "
            "$s.Dispose();"
        )
        try:
            subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
                check=True,
                capture_output=True,
                text=True,
            )
        finally:
            text_path.unlink(missing_ok=True)

        metadata = inspect_wav(wav_path)
        return TTSResult(
            audio_path=str(wav_path),
            voice=voice,
            engine=self.name,
            sample_rate=metadata.sample_rate,
            duration_seconds=metadata.duration_seconds,
            warnings=[],
        )


def _ps_escape(path: Path) -> str:
    return str(path).replace("'", "''")
