from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum


class PipelineStatus(StrEnum):
    COMPLETED = "completed"
    NEEDS_TRANSCRIPT = "needs_transcript"
    FAILED = "failed"


@dataclass(frozen=True)
class LanguagePair:
    source: str = "vi"
    target: str = "en"


@dataclass(frozen=True)
class AudioChunk:
    index: int
    start_seconds: float
    end_seconds: float
    duration_seconds: float
    rms_amplitude: float
    is_silent: bool


@dataclass(frozen=True)
class AudioDiagnostics:
    rms_amplitude: float
    peak_amplitude: float
    dbfs: float
    silence_ratio: float
    speech_ratio: float
    recommended_chunk_seconds: float
    chunks: list[AudioChunk] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class AudioMetadata:
    path: str
    duration_seconds: float
    sample_rate: int
    channels: int
    sample_width: int
    frames: int
    diagnostics: AudioDiagnostics | None = None


@dataclass(frozen=True)
class AudioPreparationResult:
    original_audio: AudioMetadata
    normalized_audio: AudioMetadata
    trimmed_audio: AudioMetadata
    chunk_paths: list[str]
    trim_start_seconds: float
    trim_end_seconds: float
    warnings: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class TranscriptSegment:
    text: str
    start_seconds: float
    end_seconds: float
    confidence: float


@dataclass(frozen=True)
class ASRResult:
    text: str
    language: str
    engine: str
    confidence: float
    segments: list[TranscriptSegment] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class TranslationResult:
    text: str
    source_language: str
    target_language: str
    engine: str
    confidence: float
    warnings: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class TTSResult:
    audio_path: str
    voice: str
    engine: str
    sample_rate: int
    duration_seconds: float
    warnings: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class StageMetric:
    name: str
    latency_ms: float


@dataclass(frozen=True)
class SpeechTranslationResult:
    job_id: str
    status: PipelineStatus
    input_audio: AudioMetadata
    audio_preparation: AudioPreparationResult | None
    language_pair: LanguagePair
    asr: ASRResult | None
    translation: TranslationResult | None
    tts: TTSResult | None
    metrics: list[StageMetric]
    warnings: list[str] = field(default_factory=list)
    error: str | None = None
