# Sprint 03-05 Model Adapters

## Goal

Move beyond deterministic baselines while keeping the project runnable on clean
machines. Optional model adapters should be selectable through the API, CLI, and
workbench without breaking the baseline demo.

## Implemented

- Engine factory with `auto`, explicit baseline, and optional real-engine modes.
- Runtime capability registry for ASR, translation, and TTS engines.
- `faster-whisper` ASR adapter with model size, device, and compute type
  configuration.
- Argos Translate adapter for offline neural translation when language packages
  are installed.
- Windows SAPI TTS adapter for real local WAV speech output on Windows.
- CLI flags for selecting ASR, translation, and TTS engines.
- Workbench dropdowns for selecting ASR, translation, and TTS engines.
- API form fields for engine selection.
- Runtime checker script: `scripts/check_runtime.py`.
- Tests for engine registry, explicit baseline selection, and unknown-engine
  rejection.

## Why This Matters

The project now has a realistic deployment story:

- It can run everywhere with deterministic baselines.
- It can use real local models on machines where the dependencies are installed.
- It exposes clear warnings when an optional model is unavailable.
- The UI/API do not need to change when the model backend changes.

## Remaining Work

- Add an installer script for model dependencies and language packages.
- Add real ASR audio fixtures after `faster-whisper` is installed.
- Add Argos package management for specific language pairs.
- Add Piper as a cross-platform neural TTS option.
- Add model latency benchmarks and quality reports.
