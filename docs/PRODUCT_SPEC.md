# Product Specification

## Problem

Speech translation demos often stop at a notebook or a text response. A useful
edge product must handle audio files, expose a stable API, generate playable
audio output, and report latency so the user can understand whether the system
is close to real time.

## Users

- Students practicing short bilingual conversations.
- Travelers translating practical phrases offline.
- AI engineering recruiters reviewing speech AI and systems work.
- Developers studying modular ASR, translation, and TTS architecture.

## Core User Stories

- As a user, I can upload or record speech and get a translated audio response.
- As a user, I can inspect the transcript and translation before playback.
- As a reviewer, I can see the latency of ASR, translation, and TTS stages.
- As a developer, I can replace the ASR, translation, or TTS backend without
  rewriting the UI/API.
- As a user, I can inspect previous translation runs and reload a result.
- As a user, I can record from the browser when the server has media decoding
  support.

## Implemented Product Scope

- WAV upload and ffmpeg-backed MP3/WebM/M4A/OGG/FLAC ingestion.
- Browser microphone recording when the browser provides supported media.
- Audio diagnostics, normalization, silence trimming, and chunk artifacts.
- Transcript hint or sidecar transcript baseline.
- Deterministic translation baseline.
- Generated WAV output.
- FastAPI endpoint and workbench UI.
- Job history and result lookup.
- Tests for pipeline, translation, audio metadata, and API upload flow.

## Three-Month Product Scope

- Real ASR adapter with faster-whisper.
- Offline neural translation adapter.
- Local neural TTS adapter.
- Near-real-time chunking and streaming.
- Latency optimization and streaming mode.
- Evaluation set with audio samples and expected translations.
- Docker, CI, deployment notes, and demo walkthrough.
