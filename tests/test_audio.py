from pathlib import Path
import subprocess

import pytest

from onevoice_edge_translator.audio import (
    ensure_wav_input,
    ffmpeg_executable,
    inspect_wav,
    prepare_audio_for_asr,
    write_composite_wav,
    write_silence_wav,
    write_tone_wav,
)


def test_write_and_inspect_tone_wav(tmp_path) -> None:
    audio_path = tmp_path / "demo.wav"

    write_tone_wav(audio_path, duration_seconds=1.25, sample_rate=16000)
    metadata = inspect_wav(audio_path)

    assert metadata.path.endswith("demo.wav")
    assert metadata.duration_seconds == 1.25
    assert metadata.sample_rate == 16000
    assert metadata.channels == 1
    assert metadata.sample_width == 2
    assert metadata.diagnostics
    assert metadata.diagnostics.rms_amplitude > 0
    assert metadata.diagnostics.peak_amplitude > 0
    assert metadata.diagnostics.silence_ratio == 0
    assert metadata.diagnostics.chunks


def test_inspect_reports_silence_warning(tmp_path) -> None:
    audio_path = tmp_path / "silent.wav"

    write_silence_wav(audio_path, duration_seconds=1.0)
    metadata = inspect_wav(audio_path)

    assert metadata.diagnostics
    assert metadata.diagnostics.rms_amplitude == 0
    assert metadata.diagnostics.silence_ratio == 1.0
    assert any("mostly silent" in warning for warning in metadata.diagnostics.warnings)


def test_inspect_rejects_non_wav(tmp_path) -> None:
    audio_path = tmp_path / "demo.mp3"
    audio_path.write_bytes(b"not an mp3")

    try:
        inspect_wav(audio_path)
    except ValueError as exc:
        assert "WAV" in str(exc)
    else:
        raise AssertionError("Expected non-WAV input to be rejected.")


def test_prepare_audio_normalizes_to_asr_format(tmp_path) -> None:
    audio_path = tmp_path / "low_rate.wav"
    write_tone_wav(audio_path, duration_seconds=1.0, sample_rate=8000)

    preparation = prepare_audio_for_asr(audio_path, tmp_path / "prepared", artifact_prefix="case")

    assert preparation.original_audio.sample_rate == 8000
    assert preparation.normalized_audio.sample_rate == 16000
    assert preparation.normalized_audio.channels == 1
    assert preparation.trimmed_audio.sample_rate == 16000
    assert preparation.chunk_paths
    assert all(Path(path).exists() for path in preparation.chunk_paths)
    assert any("Sample rate is 8000 Hz" in warning for warning in preparation.warnings)


def test_prepare_audio_trims_leading_and_trailing_silence(tmp_path) -> None:
    audio_path = tmp_path / "with_silence.wav"
    write_composite_wav(
        audio_path,
        sections=[("silence", 0.4), ("tone", 0.8), ("silence", 0.4)],
    )

    preparation = prepare_audio_for_asr(audio_path, tmp_path / "prepared", artifact_prefix="trim")

    assert preparation.normalized_audio.duration_seconds > preparation.trimmed_audio.duration_seconds
    assert preparation.trim_start_seconds > 0
    assert preparation.trim_end_seconds < preparation.normalized_audio.duration_seconds
    assert any("Trimmed leading/trailing silence" in warning for warning in preparation.warnings)


def test_ensure_wav_input_decodes_mp3_when_ffmpeg_is_available(tmp_path) -> None:
    ffmpeg = ffmpeg_executable()
    if not ffmpeg:
        pytest.skip("ffmpeg is not available")
    wav_path = tmp_path / "source.wav"
    mp3_path = tmp_path / "source.mp3"
    write_tone_wav(wav_path, duration_seconds=0.6)
    subprocess.run(
        [ffmpeg, "-y", "-i", str(wav_path), str(mp3_path)],
        check=True,
        capture_output=True,
        text=True,
    )

    decoded = ensure_wav_input(mp3_path, tmp_path / "decoded", artifact_prefix="mp3")
    metadata = inspect_wav(decoded)

    assert decoded.suffix == ".wav"
    assert metadata.sample_rate == 16000
    assert metadata.channels == 1
