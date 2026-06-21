# 12-Week Roadmap

## Month 1: Pipeline Foundation

### Week 1: Product Skeleton

- Define product spec, architecture, roadmap, and evaluation plan.
- Scaffold package, CLI, FastAPI, and frontend workbench.
- Implement baseline ASR, translation, TTS adapters.
- Add tests and CI.
- Status: completed in `docs/SPRINT_01_FOUNDATION.md`.

### Week 2: Audio Ingestion

- Add audio diagnostics for duration, sample rate, channels, RMS, dBFS, and
  silence ratio.
- Add chunk metadata for future streaming ASR.
- Add audio quality warnings for quiet, clipped, short, long, or mostly silent
  inputs.
- Add MP3/WebM/M4A/OGG/FLAC media decoding through ffmpeg/imageio-ffmpeg.
- Add browser recording upload support through the same media decoder.
- Add normalization, silence trimming, and chunk artifact export.
- Add `/audio/inspect` upload endpoint.
- Add `/audio/prepare` upload endpoint.
- Show audio diagnostics in the workbench.
- Status: completed in `docs/SPRINT_02_AUDIO_INGESTION.md`.

### Week 3: Real ASR

- Add faster-whisper adapter.
- Support CPU INT8 and optional GPU execution.
- Return timestamps, language detection, and confidence.
- Add ASR fixtures and regression tests.
- Status: adapter implemented; model installation and ASR fixtures still need
  machine-specific setup.

### Week 4: Offline Translation

- Add Argos/Marian/NLLB adapter.
- Add language pair installation checks.
- Add glossary overrides for domain phrases.
- Add translation quality fixtures.
- Status: Argos adapter implemented; package/model installation workflow still
  needs expansion.

## Month 2: Speech Product Experience

### Week 5: Neural TTS

- Add Piper adapter.
- Add voice selection by target language.
- Generate natural target-language speech.
- Add audio duration and file-size telemetry.
- Status: Windows SAPI local TTS adapter implemented for Windows demos; Piper
  remains future work.

### Week 6: End-to-End Batch Mode

- Support audio file -> transcript -> translation -> speech output.
- Add CLI report mode.
- Add demo samples.
- Add pipeline failure categories.
- Status: implemented for batch uploads, CLI runs, persisted jobs, and
  generated audio artifacts.

### Week 7: API Hardening

- Add job IDs and result lookup.
- Add upload size limits.
- Add structured errors.
- Add API tests for edge cases.
- Status: job IDs, result lookup, structured errors, and API regression tests
  are implemented; upload-size limits remain future hardening.

### Week 8: Workbench UI

- Add waveform display.
- Add microphone recording.
- Add source/target language presets.
- Add copy/download actions.
- Status: custom workbench, engine selectors, recording controls, playback,
  diagnostics, warnings, latency, and history are implemented; waveform and
  richer export actions remain future polish.

## Month 3: Near Real-Time and Portfolio Polish

### Week 9: Near Real-Time Mode

- Add chunked ASR queue.
- Add translation and TTS queues.
- Add partial transcript updates.
- Track end-to-end latency per chunk.

### Week 10: Evaluation

- Build sample audio benchmark.
- Track transcript match, translation contains checks, and latency.
- Add robustness cases for noisy/short/empty audio.
- Generate markdown evaluation reports.
- Status: demo manifest and markdown evaluation report are implemented; larger
  benchmark set remains future work.

### Week 11: Packaging

- Add Docker and model cache docs.
- Add CI quality gates.
- Add environment config.
- Add deployment notes.
- Status: Docker, Compose, CI, environment example, deployment notes, and
  release-check script are implemented.

### Week 12: Portfolio Release

- Polish README and demo walkthrough.
- Add architecture diagram and CV bullets.
- Record demo flow.
- Prepare GitHub release.
