# Project Status

Last updated: 2026-06-21

## Readiness Level

OneVoice Edge Translator is GitHub-ready as a strong portfolio foundation. It
is not claiming production-grade speech model quality yet; it demonstrates the
product architecture, operational audio handling, API/UI flow, fallback
strategy, and validation workflow that a real edge speech product needs.

## Implemented

- FastAPI speech-to-speech service with upload, registry, health, job history,
  result lookup, and static output artifact serving.
- Custom workbench for file upload, browser recording, engine selection,
  generated speech playback, diagnostics, warnings, latency, and run history.
- Media ingestion for WAV plus MP3, WebM, M4A, OGG, and FLAC when ffmpeg or the
  bundled imageio-ffmpeg binary is available.
- Audio preprocessing for mono 16 kHz normalization, silence trimming, and
  chunk artifact export.
- Pluggable ASR, translation, and TTS adapters with deterministic baselines and
  optional local model adapters.
- CLI tools, Docker packaging, CI workflow, evaluation script, and release
  validation script.

## Current Validation Commands

```powershell
python scripts\release_check.py
python -m pytest
python scripts\evaluate.py --report reports\onevoice_evaluation.md
```

## Honest State

- The baseline ASR is deterministic and uses transcript hints or sidecar `.txt`
  files. This keeps demos and tests stable before local ASR models are installed.
- Real ASR is represented by the `faster-whisper` adapter, but model weights are
  machine-specific and not committed to the repository.
- Translation is deterministic by default. Argos Translate support is present,
  but language packages must be installed separately.
- TTS can produce real local Windows SAPI speech when available; otherwise it
  emits a deterministic WAV artifact so the whole pipeline remains testable.

## Next Best Upgrades

- Add a small real-speech benchmark once `faster-whisper` is installed.
- Add Piper as a cross-platform natural TTS adapter.
- Add WebSocket chunk streaming for near-real-time updates.
- Add upload-size limits and richer security controls for public deployment.
