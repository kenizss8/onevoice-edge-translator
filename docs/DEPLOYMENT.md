# Deployment

## Local API

```powershell
python scripts\serve_api.py
```

Open:

- `http://127.0.0.1:8010`
- `http://127.0.0.1:8010/docs`

## Docker

```powershell
docker compose up --build
```

Open:

- `http://127.0.0.1:8010`

The default container installs the lightweight API baseline. Real model
adapters require additional dependencies and model files.

## Runtime Configuration

```powershell
$env:ONEVOICE_ASR_ENGINE="auto"
$env:ONEVOICE_TRANSLATION_ENGINE="auto"
$env:ONEVOICE_TTS_ENGINE="auto"
$env:ONEVOICE_WHISPER_MODEL="base"
$env:ONEVOICE_WHISPER_DEVICE="cpu"
$env:ONEVOICE_WHISPER_COMPUTE_TYPE="int8"
```

## Runtime Directories

- `.runtime/uploads/`: uploaded audio.
- `.runtime/decoded/`: decoded WAV files for non-WAV uploads.
- `.runtime/jobs.json`: local job history.
- `.outputs/audio/`: normalized, trimmed, and chunked audio.
- `.outputs/tts/`: generated speech WAV files.

These directories are ignored by Git and should be treated as runtime artifacts.

## Media Decoding

WAV upload works without external tools. MP3, WebM, M4A, OGG, and FLAC uploads
use `ffmpeg`. The API extras install `imageio-ffmpeg`, which provides a bundled
ffmpeg binary when system `ffmpeg` is not on `PATH`.
