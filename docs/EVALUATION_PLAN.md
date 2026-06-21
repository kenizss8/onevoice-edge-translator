# Evaluation Plan

## Metrics

- `transcript_match`: normalized ASR transcript contains expected text.
- `translation_hit_rate`: translated text contains required phrases.
- `tts_artifact_rate`: generated audio file exists and is playable WAV.
- `avg_latency_ms`: average end-to-end latency.
- `stage_latency_ms`: per-stage ASR, translation, and TTS latency.
- `audio_diagnostics_present`: uploaded audio returns duration, levels,
  silence ratio, and chunk metadata.
- `audio_preparation_artifact_rate`: normalized, trimmed, and chunk WAV files
  are created.
- `audio_warning_hit_rate`: bad audio fixtures produce expected quality warnings.
- `failure_rate`: percentage of runs that fail or require missing input.

## Week 1 Baseline

The baseline evaluation focuses on pipeline contracts, not model quality:

- WAV metadata can be read.
- MP3/WebM/M4A/OGG/FLAC can be decoded when ffmpeg/imageio-ffmpeg is available.
- Transcript hints or sidecar transcripts are consumed.
- Known phrase translations are deterministic.
- TTS produces an output WAV.
- API returns structured JSON and generated audio URLs.
- API audio inspection returns diagnostics and chunk metadata.
- API audio preparation returns normalized, trimmed, and chunk artifact URLs.

Run:

```powershell
python scripts\make_demo_audio.py
python scripts\evaluate.py --report reports\onevoice_evaluation.md
python scripts\release_check.py
```

## Current Portfolio Baseline

The current validation target is intentionally small but complete:

- Runtime engine registry can report available baseline and optional engines.
- Demo Vietnamese coffee phrase translates to the expected English phrase.
- TTS produces a playable WAV artifact.
- Audio preparation produces normalized, trimmed, and chunk WAV artifacts.
- FastAPI endpoints are covered by regression tests.

The next evaluation upgrade should add noisy audio, short/empty audio, longer
sentences, and real ASR fixtures once `faster-whisper` is installed.

## Later Benchmarks

- Clean speech samples.
- Noisy speech samples.
- Short phrase translation.
- Longer sentence translation.
- Empty, corrupt, and unsupported audio inputs.
- Latency thresholds for batch and near-real-time modes.
