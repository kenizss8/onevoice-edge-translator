from __future__ import annotations

import math
import shutil
import subprocess
import wave
from array import array
from pathlib import Path

from onevoice_edge_translator.schemas import AudioChunk, AudioDiagnostics, AudioMetadata, AudioPreparationResult


SUPPORTED_AUDIO_EXTENSIONS = {".wav"}
SUPPORTED_MEDIA_EXTENSIONS = {".wav", ".mp3", ".webm", ".m4a", ".ogg", ".flac"}
TARGET_SAMPLE_RATE = 16000
DEFAULT_CHUNK_SECONDS = 5.0
SILENCE_THRESHOLD = 0.015
TRIM_WINDOW_SECONDS = 0.05


def inspect_wav(path: str | Path) -> AudioMetadata:
    audio_path = Path(path)
    if audio_path.suffix.lower() not in SUPPORTED_AUDIO_EXTENSIONS:
        raise ValueError("inspect_wav expects a WAV file. Decode non-WAV media with ensure_wav_input first.")
    if not audio_path.exists():
        raise FileNotFoundError(str(audio_path))

    raw_frames, sample_rate, channels, sample_width, frames = _read_wav(audio_path)

    duration = frames / sample_rate if sample_rate else 0.0
    diagnostics = analyze_wav_frames(
        raw_frames,
        sample_rate=sample_rate,
        channels=channels,
        sample_width=sample_width,
        duration_seconds=duration,
    )
    return AudioMetadata(
        path=str(audio_path),
        duration_seconds=round(duration, 3),
        sample_rate=sample_rate,
        channels=channels,
        sample_width=sample_width,
        frames=frames,
        diagnostics=diagnostics,
    )


def ffmpeg_available() -> bool:
    return ffmpeg_executable() is not None


def ffmpeg_executable() -> str | None:
    system_ffmpeg = shutil.which("ffmpeg")
    if system_ffmpeg:
        return system_ffmpeg
    try:
        import imageio_ffmpeg
    except ImportError:
        return None
    return imageio_ffmpeg.get_ffmpeg_exe()


def ensure_wav_input(path: str | Path, output_dir: str | Path, *, artifact_prefix: str) -> Path:
    media_path = Path(path)
    suffix = media_path.suffix.lower()
    if suffix == ".wav":
        return media_path
    if suffix not in SUPPORTED_MEDIA_EXTENSIONS:
        raise ValueError(f"Unsupported audio format: {suffix or 'unknown'}")
    ffmpeg = ffmpeg_executable()
    if not ffmpeg:
        raise ValueError("Non-WAV uploads require ffmpeg. Install ffmpeg or upload a WAV file.")

    output_path = Path(output_dir) / f"{artifact_prefix}_decoded.wav"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    command = [
        ffmpeg,
        "-y",
        "-i",
        str(media_path),
        "-ac",
        "1",
        "-ar",
        str(TARGET_SAMPLE_RATE),
        str(output_path),
    ]
    completed = subprocess.run(command, capture_output=True, text=True)
    if completed.returncode != 0:
        raise ValueError(f"ffmpeg could not decode audio: {completed.stderr.strip()}")
    return output_path


def prepare_audio_for_asr(
    path: str | Path,
    output_dir: str | Path,
    *,
    artifact_prefix: str,
    target_sample_rate: int = TARGET_SAMPLE_RATE,
    chunk_seconds: float = DEFAULT_CHUNK_SECONDS,
    silence_threshold: float = SILENCE_THRESHOLD,
) -> AudioPreparationResult:
    input_path = Path(path)
    artifact_dir = Path(output_dir)
    normalized_dir = artifact_dir / "normalized"
    trimmed_dir = artifact_dir / "trimmed"
    chunks_dir = artifact_dir / "chunks" / artifact_prefix
    normalized_dir.mkdir(parents=True, exist_ok=True)
    trimmed_dir.mkdir(parents=True, exist_ok=True)
    chunks_dir.mkdir(parents=True, exist_ok=True)

    raw_frames, sample_rate, channels, sample_width, _frames = _read_wav(input_path)
    original_audio = inspect_wav(input_path)
    samples = _decode_mono_samples(raw_frames, channels=channels, sample_width=sample_width)
    resampled = _resample_linear(samples, source_rate=sample_rate, target_rate=target_sample_rate)

    normalized_path = normalized_dir / f"{artifact_prefix}_16k_mono.wav"
    _write_samples_wav(normalized_path, resampled, sample_rate=target_sample_rate)
    normalized_audio = inspect_wav(normalized_path)

    trim_start, trim_end = _speech_bounds(
        resampled,
        sample_rate=target_sample_rate,
        silence_threshold=silence_threshold,
    )
    trimmed_samples = resampled[trim_start:trim_end] if trim_end > trim_start else resampled
    trimmed_path = trimmed_dir / f"{artifact_prefix}_trimmed.wav"
    _write_samples_wav(trimmed_path, trimmed_samples, sample_rate=target_sample_rate)
    trimmed_audio = inspect_wav(trimmed_path)

    chunk_paths = _write_chunk_files(
        trimmed_samples,
        chunks_dir,
        artifact_prefix=artifact_prefix,
        sample_rate=target_sample_rate,
        chunk_seconds=chunk_seconds,
    )
    warnings = []
    if original_audio.diagnostics:
        warnings.extend(original_audio.diagnostics.warnings)
    if normalized_audio.duration_seconds != trimmed_audio.duration_seconds:
        warnings.append(
            f"Trimmed leading/trailing silence from {normalized_audio.duration_seconds}s to {trimmed_audio.duration_seconds}s."
        )
    if not chunk_paths:
        warnings.append("No chunk files were exported because the audio had no samples.")

    return AudioPreparationResult(
        original_audio=original_audio,
        normalized_audio=normalized_audio,
        trimmed_audio=trimmed_audio,
        chunk_paths=[str(path) for path in chunk_paths],
        trim_start_seconds=round(trim_start / target_sample_rate, 3) if target_sample_rate else 0.0,
        trim_end_seconds=round(trim_end / target_sample_rate, 3) if target_sample_rate else 0.0,
        warnings=warnings,
    )


def analyze_wav_frames(
    raw_frames: bytes,
    *,
    sample_rate: int,
    channels: int,
    sample_width: int,
    duration_seconds: float,
    chunk_seconds: float = DEFAULT_CHUNK_SECONDS,
    silence_threshold: float = SILENCE_THRESHOLD,
) -> AudioDiagnostics:
    samples = _decode_mono_samples(raw_frames, channels=channels, sample_width=sample_width)
    rms = _rms(samples)
    peak = max((abs(sample) for sample in samples), default=0.0)
    dbfs = round(20 * math.log10(rms), 2) if rms > 0 else -120.0
    chunks = _build_chunks(
        samples,
        sample_rate=sample_rate,
        chunk_seconds=chunk_seconds,
        silence_threshold=silence_threshold,
    )
    silent_duration = sum(chunk.duration_seconds for chunk in chunks if chunk.is_silent)
    silence_ratio = round(silent_duration / duration_seconds, 3) if duration_seconds else 1.0
    warnings = _diagnostic_warnings(
        duration_seconds=duration_seconds,
        sample_rate=sample_rate,
        channels=channels,
        rms=rms,
        peak=peak,
        silence_ratio=silence_ratio,
    )
    return AudioDiagnostics(
        rms_amplitude=round(rms, 5),
        peak_amplitude=round(peak, 5),
        dbfs=dbfs,
        silence_ratio=silence_ratio,
        speech_ratio=round(max(0.0, 1.0 - silence_ratio), 3),
        recommended_chunk_seconds=chunk_seconds,
        chunks=chunks,
        warnings=warnings,
    )


def write_tone_wav(
    path: str | Path,
    *,
    duration_seconds: float,
    sample_rate: int = 16000,
    frequency: float = 440.0,
    amplitude: float = 0.2,
) -> Path:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    frame_count = max(1, int(duration_seconds * sample_rate))
    max_amplitude = int(32767 * amplitude)

    with wave.open(str(output_path), "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(sample_rate)
        frames = bytearray()
        for index in range(frame_count):
            value = int(max_amplitude * math.sin(2 * math.pi * frequency * index / sample_rate))
            frames.extend(value.to_bytes(2, byteorder="little", signed=True))
        audio.writeframes(bytes(frames))

    return output_path


def write_composite_wav(
    path: str | Path,
    *,
    sections: list[tuple[str, float]],
    sample_rate: int = 16000,
    frequency: float = 440.0,
    amplitude: float = 0.2,
) -> Path:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    frames = bytearray()
    max_amplitude = int(32767 * amplitude)

    for kind, duration_seconds in sections:
        frame_count = max(1, int(duration_seconds * sample_rate))
        for index in range(frame_count):
            if kind == "tone":
                value = int(max_amplitude * math.sin(2 * math.pi * frequency * index / sample_rate))
            else:
                value = 0
            frames.extend(value.to_bytes(2, byteorder="little", signed=True))

    with wave.open(str(output_path), "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(sample_rate)
        audio.writeframes(bytes(frames))

    return output_path


def write_silence_wav(
    path: str | Path,
    *,
    duration_seconds: float,
    sample_rate: int = 16000,
) -> Path:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    frame_count = max(1, int(duration_seconds * sample_rate))

    with wave.open(str(output_path), "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(sample_rate)
        audio.writeframes(bytes(frame_count * 2))

    return output_path


def estimate_speech_duration(text: str, *, words_per_minute: int = 150) -> float:
    words = max(1, len([word for word in text.split() if word.strip()]))
    return round(max(0.6, words / words_per_minute * 60), 2)


def _read_wav(path: Path) -> tuple[bytes, int, int, int, int]:
    with wave.open(str(path), "rb") as audio:
        frames = audio.getnframes()
        sample_rate = audio.getframerate()
        channels = audio.getnchannels()
        sample_width = audio.getsampwidth()
        raw_frames = audio.readframes(frames)
    return raw_frames, sample_rate, channels, sample_width, frames


def _decode_mono_samples(raw_frames: bytes, *, channels: int, sample_width: int) -> list[float]:
    if not raw_frames:
        return []

    if sample_width == 1:
        samples = [(byte - 128) / 128 for byte in raw_frames]
    elif sample_width == 2:
        pcm = array("h")
        pcm.frombytes(raw_frames)
        samples = [sample / 32768 for sample in pcm]
    elif sample_width == 4:
        pcm = array("i")
        pcm.frombytes(raw_frames)
        samples = [sample / 2147483648 for sample in pcm]
    else:
        return []

    if channels <= 1:
        return samples

    mono: list[float] = []
    for index in range(0, len(samples), channels):
        frame = samples[index : index + channels]
        if frame:
            mono.append(sum(frame) / len(frame))
    return mono


def _resample_linear(samples: list[float], *, source_rate: int, target_rate: int) -> list[float]:
    if not samples or source_rate <= 0 or target_rate <= 0:
        return samples
    if source_rate == target_rate:
        return samples

    target_length = max(1, int(len(samples) * target_rate / source_rate))
    if target_length == 1:
        return [samples[0]]

    ratio = (len(samples) - 1) / (target_length - 1)
    resampled: list[float] = []
    for index in range(target_length):
        source_position = index * ratio
        left = int(math.floor(source_position))
        right = min(left + 1, len(samples) - 1)
        fraction = source_position - left
        resampled.append(samples[left] * (1 - fraction) + samples[right] * fraction)
    return resampled


def _write_samples_wav(path: Path, samples: list[float], *, sample_rate: int) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    frames = bytearray()
    for sample in samples:
        clipped = max(-1.0, min(1.0, sample))
        frames.extend(int(clipped * 32767).to_bytes(2, byteorder="little", signed=True))

    with wave.open(str(path), "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(sample_rate)
        audio.writeframes(bytes(frames))

    return path


def _rms(samples: list[float]) -> float:
    if not samples:
        return 0.0
    return math.sqrt(sum(sample * sample for sample in samples) / len(samples))


def _build_chunks(
    samples: list[float],
    *,
    sample_rate: int,
    chunk_seconds: float,
    silence_threshold: float,
) -> list[AudioChunk]:
    if not samples or sample_rate <= 0:
        return []

    chunk_size = max(1, int(sample_rate * chunk_seconds))
    chunks: list[AudioChunk] = []
    for index, start in enumerate(range(0, len(samples), chunk_size)):
        end = min(start + chunk_size, len(samples))
        chunk_samples = samples[start:end]
        chunk_rms = _rms(chunk_samples)
        start_seconds = start / sample_rate
        end_seconds = end / sample_rate
        chunks.append(
            AudioChunk(
                index=index,
                start_seconds=round(start_seconds, 3),
                end_seconds=round(end_seconds, 3),
                duration_seconds=round(end_seconds - start_seconds, 3),
                rms_amplitude=round(chunk_rms, 5),
                is_silent=chunk_rms < silence_threshold,
            )
        )
    return chunks


def _speech_bounds(samples: list[float], *, sample_rate: int, silence_threshold: float) -> tuple[int, int]:
    if not samples or sample_rate <= 0:
        return 0, 0

    window_size = max(1, int(sample_rate * TRIM_WINDOW_SECONDS))
    first_speech: int | None = None
    last_speech: int | None = None
    for start in range(0, len(samples), window_size):
        end = min(start + window_size, len(samples))
        if _rms(samples[start:end]) >= silence_threshold:
            if first_speech is None:
                first_speech = start
            last_speech = end

    if first_speech is None or last_speech is None:
        return 0, len(samples)
    return first_speech, last_speech


def _write_chunk_files(
    samples: list[float],
    output_dir: Path,
    *,
    artifact_prefix: str,
    sample_rate: int,
    chunk_seconds: float,
) -> list[Path]:
    if not samples or sample_rate <= 0:
        return []

    chunk_size = max(1, int(sample_rate * chunk_seconds))
    paths: list[Path] = []
    for index, start in enumerate(range(0, len(samples), chunk_size)):
        end = min(start + chunk_size, len(samples))
        chunk_path = output_dir / f"{artifact_prefix}_chunk_{index:03d}.wav"
        _write_samples_wav(chunk_path, samples[start:end], sample_rate=sample_rate)
        paths.append(chunk_path)
    return paths


def _diagnostic_warnings(
    *,
    duration_seconds: float,
    sample_rate: int,
    channels: int,
    rms: float,
    peak: float,
    silence_ratio: float,
) -> list[str]:
    warnings: list[str] = []
    if duration_seconds < 0.4:
        warnings.append("Audio is very short; ASR may not have enough speech context.")
    if duration_seconds > 120:
        warnings.append("Audio is longer than the recommended batch baseline; chunked mode should be used.")
    if sample_rate != TARGET_SAMPLE_RATE:
        warnings.append(f"Sample rate is {sample_rate} Hz; ASR adapters will normalize toward {TARGET_SAMPLE_RATE} Hz.")
    if channels > 1:
        warnings.append("Multi-channel audio was inspected as mono for diagnostics.")
    if rms < 0.01:
        warnings.append("Audio level is very low; recording may be too quiet for reliable ASR.")
    if peak > 0.98:
        warnings.append("Audio peak is near clipping; recording may be distorted.")
    if silence_ratio > 0.8:
        warnings.append("Audio appears mostly silent; voice activity detection should trim or reject it.")
    return warnings
