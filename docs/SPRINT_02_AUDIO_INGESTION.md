# Sprint 02 Audio Ingestion

## Goal

Make audio handling practical enough for real ASR integration. Before adding
faster-whisper, the system should understand whether an uploaded file is short,
quiet, clipped, mostly silent, stereo, or recorded at a sample rate that will
need normalization.

## Implemented

- WAV diagnostics for duration, sample rate, channel count, sample width, frame
  count, RMS amplitude, peak amplitude, dBFS, silence ratio, and speech ratio.
- Fixed-duration chunk metadata with start/end timestamps, RMS, and silence
  flags.
- ASR-ready normalization to mono 16 kHz WAV.
- Silence trimming artifacts for leading and trailing silence.
- Exported chunk WAV files for future streaming ASR experiments.
- Audio-quality warnings for very short, long, quiet, clipped, multi-channel,
  mostly silent, or non-target-sample-rate audio.
- Pipeline propagation of audio warnings into the final result payload.
- `/audio/inspect` API endpoint for upload-only diagnostics.
- `/audio/prepare` API endpoint for normalization, trimming, and chunk export.
- MP3, WebM, M4A, OGG, and FLAC decoding to WAV through ffmpeg/imageio-ffmpeg.
- Browser recording uploads through WebM decoding when the browser records in
  that format.
- Workbench audio diagnostics panel with file metadata and chunk preview.
- Workbench links to normalized and trimmed WAV artifacts.
- `scripts/prepare_audio.py` CLI for preparing audio outside the API.
- Tests for tone audio, silence detection, pipeline diagnostics, and API audio
  inspection.

## Still To Do

- Add configurable chunk length from API/UI.
- Add WebSocket chunk streaming once real ASR is available.

## Why This Matters

Real speech systems fail often because the input audio is bad. This sprint makes
the product explain audio quality before ASR is added, which is exactly the kind
of operational detail that separates a useful speech project from a notebook
demo.
