from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from onevoice_edge_translator.adapters import RuleBasedTranslator, SidecarASRAdapter, ToneTTSAdapter
from onevoice_edge_translator.adapters.asr import ASRAdapter
from onevoice_edge_translator.adapters.translation import TranslationAdapter
from onevoice_edge_translator.adapters.tts import TTSAdapter
from onevoice_edge_translator.audio import prepare_audio_for_asr
from onevoice_edge_translator.languages import validate_language_pair
from onevoice_edge_translator.schemas import LanguagePair, PipelineStatus, SpeechTranslationResult
from onevoice_edge_translator.telemetry import LatencyTracker


class SpeechTranslationPipeline:
    def __init__(
        self,
        *,
        asr: ASRAdapter | None = None,
        translator: TranslationAdapter | None = None,
        tts: TTSAdapter | None = None,
        output_dir: str | Path = ".outputs",
        startup_warnings: list[str] | None = None,
    ) -> None:
        self.asr = asr or SidecarASRAdapter()
        self.translator = translator or RuleBasedTranslator()
        self.tts = tts or ToneTTSAdapter()
        self.output_dir = Path(output_dir)
        self.startup_warnings = startup_warnings or []

    def run(
        self,
        audio_path: str | Path,
        *,
        source_language: str = "vi",
        target_language: str = "en",
        transcript_hint: str | None = None,
        voice: str = "baseline",
    ) -> SpeechTranslationResult:
        validate_language_pair(source_language, target_language)
        tracker = LatencyTracker()
        warnings: list[str] = list(self.startup_warnings)
        job_id = uuid4().hex[:12]

        with tracker.measure("audio_preparation"):
            audio_preparation = prepare_audio_for_asr(
                audio_path,
                self.output_dir / "audio",
                artifact_prefix=job_id,
            )
        audio = audio_preparation.original_audio
        asr_audio = audio_preparation.trimmed_audio
        warnings.extend(audio_preparation.warnings)
        effective_transcript_hint = transcript_hint or _load_sidecar_transcript(audio.path)

        try:
            with tracker.measure("asr"):
                asr_result = self.asr.transcribe(
                    asr_audio,
                    language=source_language,
                    transcript_hint=effective_transcript_hint,
                )
            warnings.extend(asr_result.warnings)
        except ValueError as exc:
            return SpeechTranslationResult(
                job_id=job_id,
                status=PipelineStatus.NEEDS_TRANSCRIPT,
                input_audio=audio,
                audio_preparation=audio_preparation,
                language_pair=LanguagePair(source=source_language, target=target_language),
                asr=None,
                translation=None,
                tts=None,
                metrics=tracker.metrics,
                warnings=warnings,
                error=str(exc),
            )

        with tracker.measure("translation"):
            translation = self.translator.translate(
                asr_result.text,
                source_language=source_language,
                target_language=target_language,
            )
        warnings.extend(translation.warnings)

        output_path = self.output_dir / "tts" / f"{job_id}_{target_language}.wav"
        with tracker.measure("tts"):
            tts_result = self.tts.synthesize(
                translation.text,
                language=target_language,
                output_path=output_path,
                voice=voice,
            )
        warnings.extend(tts_result.warnings)

        return SpeechTranslationResult(
            job_id=job_id,
            status=PipelineStatus.COMPLETED,
            input_audio=audio,
            audio_preparation=audio_preparation,
            language_pair=LanguagePair(source=source_language, target=target_language),
            asr=asr_result,
            translation=translation,
            tts=tts_result,
            metrics=tracker.metrics,
            warnings=warnings,
        )


def _load_sidecar_transcript(audio_path: str | Path) -> str | None:
    sidecar_path = Path(audio_path).with_suffix(".txt")
    if not sidecar_path.exists():
        return None
    text = sidecar_path.read_text(encoding="utf-8").strip()
    return text or None
