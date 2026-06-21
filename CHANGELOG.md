# Changelog

## 0.1.0 - Portfolio Foundation

- Added FastAPI speech-to-speech API and custom browser workbench.
- Added audio diagnostics, WAV normalization, silence trimming, and chunk
  artifact export.
- Added MP3, WebM, M4A, OGG, and FLAC ingestion through ffmpeg/imageio-ffmpeg.
- Added browser recording upload flow.
- Added pluggable ASR, translation, and TTS engines with deterministic
  baselines and optional local model adapters.
- Added persisted job history, evaluation script, release-check script, Docker,
  Compose, CI, and portfolio documentation.
