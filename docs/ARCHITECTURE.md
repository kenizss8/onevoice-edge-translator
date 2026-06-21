# Architecture

```mermaid
flowchart LR
    A["WAV / MP3 / WebM / M4A / OGG / FLAC"] --> B["Decode to WAV when needed"]
    B --> C["Audio diagnostics"]
    C --> D["Normalize / trim / chunk"]
    D --> E["ASR adapter"]
    E --> F["Translation adapter"]
    F --> G["TTS adapter"]
    G --> H["Playable WAV output"]
    E --> I["Latency tracker"]
    F --> I
    G --> I
    I --> J["Workbench/API result"]
```

## Core Modules

- `audio.py`: media decoding, WAV inspection, diagnostics, ASR normalization,
  silence trimming, chunk export, and deterministic demo WAV generation.
- `schemas.py`: structured dataclasses for pipeline inputs and outputs.
- `adapters/asr.py`: ASR protocol and Week 1 sidecar baseline.
- `adapters/translation.py`: translation protocol and deterministic baseline.
- `adapters/tts.py`: TTS protocol and tone WAV baseline.
- `pipeline.py`: orchestration from audio input to generated speech output.
- `api/app.py`: FastAPI health, registry, workbench, and speech-to-speech endpoints.
- `serialization.py`: dataclass-to-JSON conversion.

## Adapter Strategy

The product uses stable interfaces:

```text
ASRAdapter.transcribe(audio, language, transcript_hint)
TranslationAdapter.translate(text, source_language, target_language)
TTSAdapter.synthesize(text, language, output_path, voice)
```

This makes Week 1 useful while preserving a clean path to production-grade
models in later milestones.

## Runtime Directories

- `.runtime/uploads/`: temporary uploaded audio.
- `.runtime/decoded/`: media uploads decoded to WAV when `ffmpeg` is available.
- `.runtime/jobs.json`: persisted local job history for demos.
- `.outputs/audio/normalized/`: ASR-ready mono 16 kHz WAV files.
- `.outputs/audio/trimmed/`: silence-trimmed WAV files.
- `.outputs/audio/chunks/`: chunk files for future streaming ASR.
- `.outputs/tts/`: generated speech WAV files.

Both directories are ignored by Git.
