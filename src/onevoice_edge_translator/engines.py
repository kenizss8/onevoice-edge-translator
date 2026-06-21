from __future__ import annotations

import os
from dataclasses import dataclass, field

from onevoice_edge_translator.adapters.asr import ASRAdapter, FasterWhisperASRAdapter, SidecarASRAdapter
from onevoice_edge_translator.adapters.translation import ArgosTranslateAdapter, RuleBasedTranslator, TranslationAdapter
from onevoice_edge_translator.adapters.tts import TTSAdapter, ToneTTSAdapter, WindowsSapiTTSAdapter
from onevoice_edge_translator.pipeline import SpeechTranslationPipeline


@dataclass(frozen=True)
class EngineOptions:
    asr_engine: str = "auto"
    translation_engine: str = "auto"
    tts_engine: str = "auto"
    whisper_model_size: str = "base"
    whisper_device: str = "cpu"
    whisper_compute_type: str = "int8"
    warnings: list[str] = field(default_factory=list)


def options_from_env() -> EngineOptions:
    return EngineOptions(
        asr_engine=os.getenv("ONEVOICE_ASR_ENGINE", "auto"),
        translation_engine=os.getenv("ONEVOICE_TRANSLATION_ENGINE", "auto"),
        tts_engine=os.getenv("ONEVOICE_TTS_ENGINE", "auto"),
        whisper_model_size=os.getenv("ONEVOICE_WHISPER_MODEL", "base"),
        whisper_device=os.getenv("ONEVOICE_WHISPER_DEVICE", "cpu"),
        whisper_compute_type=os.getenv("ONEVOICE_WHISPER_COMPUTE_TYPE", "int8"),
    )


def build_pipeline(
    *,
    output_dir,
    options: EngineOptions | None = None,
) -> SpeechTranslationPipeline:
    selected = options or options_from_env()
    warnings: list[str] = []
    asr = _build_asr(selected, warnings)
    translator = _build_translator(selected, warnings)
    tts = _build_tts(selected, warnings)
    return SpeechTranslationPipeline(
        asr=asr,
        translator=translator,
        tts=tts,
        output_dir=output_dir,
        startup_warnings=warnings,
    )


def engine_registry() -> dict[str, object]:
    return {
        "asr": {
            "selected_by_default": _default_asr_name(),
            "available": {
                "sidecar": True,
                "faster_whisper": FasterWhisperASRAdapter.is_available(),
            },
        },
        "translation": {
            "selected_by_default": _default_translation_name(),
            "available": {
                "rule_based": True,
                "argos": ArgosTranslateAdapter.is_available(),
            },
        },
        "tts": {
            "selected_by_default": _default_tts_name(),
            "available": {
                "tone": True,
                "windows_sapi": WindowsSapiTTSAdapter.is_available(),
            },
        },
    }


def _build_asr(options: EngineOptions, warnings: list[str]) -> ASRAdapter:
    requested = options.asr_engine.replace("-", "_").lower()
    if requested in {"sidecar", "sidecar_asr", "sidecar_asr_baseline"}:
        return SidecarASRAdapter()
    if requested in {"faster_whisper", "whisper"}:
        return _build_faster_whisper(options, warnings, requested=True)
    if requested == "auto":
        return _build_faster_whisper(options, warnings, requested=False)
    raise ValueError(f"Unknown ASR engine: {options.asr_engine}")


def _build_faster_whisper(options: EngineOptions, warnings: list[str], *, requested: bool) -> ASRAdapter:
    if FasterWhisperASRAdapter.is_available():
        return FasterWhisperASRAdapter(
            model_size=options.whisper_model_size,
            device=options.whisper_device,
            compute_type=options.whisper_compute_type,
        )
    message = "faster-whisper is not installed; using sidecar ASR baseline."
    warnings.append(message if requested else "Auto ASR selected sidecar baseline because faster-whisper is unavailable.")
    return SidecarASRAdapter()


def _build_translator(options: EngineOptions, warnings: list[str]) -> TranslationAdapter:
    requested = options.translation_engine.replace("-", "_").lower()
    if requested in {"rule_based", "rule", "baseline", "rule_based_translation_baseline"}:
        return RuleBasedTranslator()
    if requested == "argos":
        return _build_argos(warnings, requested=True)
    if requested == "auto":
        return _build_argos(warnings, requested=False)
    raise ValueError(f"Unknown translation engine: {options.translation_engine}")


def _build_argos(warnings: list[str], *, requested: bool) -> TranslationAdapter:
    if ArgosTranslateAdapter.is_available():
        return ArgosTranslateAdapter()
    message = "Argos Translate is not installed; using rule-based translation baseline."
    warnings.append(message if requested else "Auto translation selected rule-based baseline because Argos is unavailable.")
    return RuleBasedTranslator()


def _build_tts(options: EngineOptions, warnings: list[str]) -> TTSAdapter:
    requested = options.tts_engine.replace("-", "_").lower()
    if requested in {"tone", "baseline", "tone_tts_baseline"}:
        return ToneTTSAdapter()
    if requested in {"windows_sapi", "sapi"}:
        return _build_windows_sapi(warnings, requested=True)
    if requested == "auto":
        return _build_windows_sapi(warnings, requested=False)
    raise ValueError(f"Unknown TTS engine: {options.tts_engine}")


def _build_windows_sapi(warnings: list[str], *, requested: bool) -> TTSAdapter:
    if WindowsSapiTTSAdapter.is_available():
        return WindowsSapiTTSAdapter()
    message = "Windows SAPI TTS is unavailable; using tone TTS baseline."
    warnings.append(message if requested else "Auto TTS selected tone baseline because Windows SAPI is unavailable.")
    return ToneTTSAdapter()


def _default_asr_name() -> str:
    return "faster_whisper" if FasterWhisperASRAdapter.is_available() else "sidecar"


def _default_translation_name() -> str:
    return "argos" if ArgosTranslateAdapter.is_available() else "rule_based"


def _default_tts_name() -> str:
    return "windows_sapi" if WindowsSapiTTSAdapter.is_available() else "tone"
