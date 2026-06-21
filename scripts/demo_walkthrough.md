# Demo Walkthrough

## Generate Demo Audio

```powershell
python scripts\make_demo_audio.py
```

## Inspect Runtime Engines

```powershell
python scripts\check_runtime.py
```

## Prepare Audio For ASR

```powershell
python scripts\prepare_audio.py --audio datasets\demo_vi_coffee.wav --prefix demo
```

Show:

- original audio metadata
- normalized mono 16 kHz WAV
- trimmed WAV
- exported chunk WAV files

## Run CLI Pipeline

```powershell
python scripts\run_pipeline.py --audio datasets\demo_vi_coffee.wav --source vi --target en
```

Expected translation:

```text
Hello, I would like to order a coffee.
```

## Run Workbench

```powershell
python scripts\serve_api.py
```

Open:

- `http://127.0.0.1:8010`

Show:

- engine selectors
- browser recording controls
- WAV upload
- transcript
- translated text
- generated speech playback
- audio diagnostics
- normalized/trimmed WAV artifact links
- latency timeline
- warnings
- run history

## API Docs

Open:

- `http://127.0.0.1:8010/docs`

Endpoints to show:

- `/registry`
- `/audio/inspect`
- `/audio/prepare`
- `/speech-to-speech`
- `/jobs`

## Evaluation Report

```powershell
python scripts\evaluate.py --report reports\onevoice_evaluation.md
```
