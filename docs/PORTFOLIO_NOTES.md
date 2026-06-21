# Portfolio Notes

## One-Line Summary

Built an edge speech-to-speech translation workbench with audio ingestion,
ASR-ready preprocessing, pluggable ASR/translation/TTS engines, FastAPI, a
custom UI, generated speech output, latency telemetry, and tests.

## CV Bullets

- Built a modular speech-to-speech translation pipeline with audio diagnostics,
  ASR preprocessing, translation, TTS synthesis, and stage latency telemetry.
- Implemented audio ingestion features including mono 16 kHz normalization,
  silence trimming, chunk WAV export, RMS/dBFS analysis, and quality warnings.
- Designed pluggable engine adapters for sidecar baseline ASR, optional
  faster-whisper ASR, rule-based/Argos translation, tone TTS, and Windows SAPI
  TTS.
- Productized the system with FastAPI endpoints, a custom browser workbench,
  CLI tools, Docker packaging, CI, and regression tests.
- Added runtime engine selection and graceful fallback warnings so demos remain
  stable even when optional local models are not installed.
- Added server-side job history, browser recording controls, media decoding
  support, and markdown evaluation reports.

## Interview Talking Points

- Why edge speech: privacy, offline use, latency control, and no cloud API
  dependency.
- Why adapters: ASR, translation, and TTS backends evolve independently.
- Why audio diagnostics: many speech failures are caused by bad input audio,
  not model reasoning.
- Why fallback baselines: the app remains testable and demoable on clean
  machines while still supporting real model adapters.

## Honest Limitations

- Real ASR requires installing faster-whisper and model weights.
- Real offline translation requires Argos packages or another local model.
- Cross-platform natural TTS still needs Piper or an equivalent engine.
- Near-real-time streaming is still future work; the current implementation is
  a batch speech-to-speech workbench with chunk artifacts ready for streaming
  experiments.
- MP3/WebM/M4A/OGG/FLAC decoding requires `ffmpeg`; the API install includes
  `imageio-ffmpeg` so clean machines can use a bundled ffmpeg binary.
