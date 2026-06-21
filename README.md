# OneVoice Edge Translator

[![CI](https://github.com/kenizss8/onevoice-edge-translator/actions/workflows/ci.yml/badge.svg)](https://github.com/kenizss8/onevoice-edge-translator/actions/workflows/ci.yml)

Edge speech-to-speech translation workbench for offline-first demos. The app
accepts uploaded or recorded audio, prepares it for ASR, extracts a transcript,
translates it, generates target-language speech, stores the run, and reports
latency and audio diagnostics.

This project is intentionally built as a practical speech AI product, not a
generic chatbot. ASR, translation, and TTS are isolated behind adapters, so the
baseline can run on a clean machine while optional local models can be installed
later without changing the API or UI.

```mermaid
flowchart LR
    A["WAV / MP3 / WebM / M4A / OGG / FLAC"] --> B["Decode to WAV when needed"]
    B --> C["Inspect audio quality"]
    C --> D["Normalize, trim, chunk"]
    D --> E["ASR adapter"]
    E --> F["Translation adapter"]
    F --> G["TTS adapter"]
    G --> H["Playable WAV output"]
    E --> I["Latency tracker"]
    F --> I
    G --> I
    I --> J["Workbench, API, job history"]
```

## What Works Now

- Custom FastAPI workbench for upload, browser recording, engine selection,
  transcript, translation, generated speech playback, warnings, latency, and
  run history.
- Audio ingestion for WAV plus MP3, WebM, M4A, OGG, and FLAC through ffmpeg.
  The API install includes `imageio-ffmpeg`, so a bundled ffmpeg binary is
  available even when system `ffmpeg` is not on `PATH`.
- ASR-ready preprocessing: mono 16 kHz normalization, silence trimming, chunk
  WAV export, RMS/dBFS analysis, speech/silence ratio, and recording-quality
  warnings.
- Pluggable engines:
  - ASR: sidecar transcript baseline, optional `faster-whisper`.
  - Translation: deterministic phrasebook baseline, optional Argos Translate.
  - TTS: tone WAV baseline, optional Windows SAPI on Windows.
- Server-side job store with result lookup and clear-history API.
- CLI scripts for demo audio generation, runtime checks, audio preparation,
  pipeline execution, evaluation, and release validation.
- Docker, Docker Compose, CI workflow, deployment docs, roadmap, evaluation
  plan, portfolio notes, and regression tests.

## Quickstart

```powershell
cd D:\AI_Projects\onevoice-edge-translator
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[api,dev]"
python scripts\release_check.py
```

The release check generates demo audio, checks runtime engines, runs the
evaluation script, and executes the test suite.

## Run The Workbench

```powershell
python scripts\serve_api.py
```

Open:

- `http://127.0.0.1:8010`
- `http://127.0.0.1:8010/docs`

Try the generated sample:

```text
datasets\demo_vi_coffee.wav
```

Transcript hint:

```text
Xin chào, tôi muốn đặt một ly cà phê.
```

## API Example

```powershell
curl -X POST "http://127.0.0.1:8010/speech-to-speech" `
  -F "audio=@datasets/demo_vi_coffee.wav" `
  -F "source_language=vi" `
  -F "target_language=en" `
  -F "transcript_hint=Xin chào, tôi muốn đặt một ly cà phê."
```

Inspect or prepare audio without running translation:

```powershell
curl -X POST "http://127.0.0.1:8010/audio/inspect" `
  -F "audio=@datasets/demo_vi_coffee.wav"

curl -X POST "http://127.0.0.1:8010/audio/prepare" `
  -F "audio=@datasets/demo_vi_coffee.wav"
```

View previous runs:

```powershell
curl "http://127.0.0.1:8010/jobs"
```

## API Surface

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/workbench` | Browser workbench |
| `GET` | `/health` | Service health, output directory, media support |
| `GET` | `/registry` | Available engines and runtime capabilities |
| `POST` | `/audio/inspect` | Audio metadata and diagnostics |
| `POST` | `/audio/prepare` | Decode, normalize, trim, and chunk audio |
| `POST` | `/speech-to-speech` | Full ASR -> translation -> TTS pipeline |
| `GET` | `/jobs` | Persisted local run history |
| `GET` | `/jobs/{job_id}` | Fetch a previous run |
| `DELETE` | `/jobs` | Clear local run history |

## Engine Selection

The workbench, API, and CLI support explicit engine selection:

```text
ASR: auto | sidecar | faster_whisper
Translation: auto | rule_based | argos
TTS: auto | tone | windows_sapi
```

Useful environment variables:

```powershell
$env:ONEVOICE_ASR_ENGINE="faster_whisper"
$env:ONEVOICE_WHISPER_MODEL="base"
$env:ONEVOICE_WHISPER_DEVICE="cpu"
$env:ONEVOICE_WHISPER_COMPUTE_TYPE="int8"
$env:ONEVOICE_TRANSLATION_ENGINE="argos"
$env:ONEVOICE_TTS_ENGINE="windows_sapi"
```

If an optional engine is not installed, `auto` falls back to the baseline engine
and reports a warning instead of breaking the demo.

## Audio Formats

WAV works without external decoding. MP3, WebM, M4A, OGG, and FLAC are decoded
to WAV through `ffmpeg`; `imageio-ffmpeg` provides a bundled binary for the API
install. Browser microphone recording usually produces WebM and goes through
the same decoding path.

## Current Validation Baseline

The latest local validation target is:

- Unit/API tests: `python -m pytest`
- Runtime registry: `python scripts\check_runtime.py`
- Evaluation report: `python scripts\evaluate.py --report reports\onevoice_evaluation.md`
- Release check: `python scripts\release_check.py`

The demo evaluation checks transcript consumption, expected translation content,
TTS artifact generation, audio preparation artifacts, and latency reporting.

## Project Structure

```text
frontend/                         custom workbench UI
scripts/                          CLI, server, evaluation, release checks
src/onevoice_edge_translator/      core package
  adapters/                        ASR, translation, and TTS interfaces
  api/                             FastAPI application
  audio.py                         inspection, decoding, normalization, chunks
  engines.py                       runtime engine factory and registry
  job_store.py                     persisted local job history
  pipeline.py                      speech-to-speech orchestration
docs/                              product, architecture, roadmap, evaluation
tests/                             regression tests
```

## Docker

```powershell
docker compose up --build
```

Open:

- `http://127.0.0.1:8010`

## Optional Real Models

Install optional model dependencies when you are ready to run real local ASR and
translation engines:

```powershell
pip install -e ".[models]"
```

See `docs/MODEL_SETUP.md` for model setup notes and expected tradeoffs.

## Honest Limitations

- The default ASR path is a deterministic baseline using transcript hints or
  sidecar `.txt` files. Real ASR requires installing `faster-whisper` and model
  weights.
- The default translation path is a deterministic phrasebook baseline for
  repeatable tests. Real offline translation requires Argos packages or another
  local translation model.
- Cross-platform natural TTS still needs a neural TTS adapter such as Piper.
  Windows SAPI is available for practical Windows demos when installed.
- Near-real-time streaming is not implemented yet; the current product is a
  batch speech-to-speech workbench with chunk artifacts ready for streaming
  experiments.

These are visible engineering tradeoffs, not hidden gaps.
