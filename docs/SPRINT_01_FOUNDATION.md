# Sprint 01 Foundation

## Goal

Create a working edge speech-to-speech product foundation before adding heavy
ASR/translation/TTS models.

## Implemented

- Project package scaffold.
- Structured dataclass schemas.
- WAV metadata inspection.
- Deterministic demo WAV generation.
- ASR adapter protocol and sidecar transcript baseline.
- Translation adapter protocol and phrasebook baseline.
- TTS adapter protocol and tone WAV baseline.
- End-to-end pipeline with latency metrics.
- CLI for demo audio generation and pipeline runs.
- FastAPI app with health, registry, and speech-to-speech upload endpoint.
- Custom workbench UI.
- Tests and CI.

## Why This Foundation Matters

The baseline is not pretending to be production ASR/TTS. It creates the stable
contracts a real speech system needs, so later model integration is a controlled
adapter replacement rather than a rewrite.

