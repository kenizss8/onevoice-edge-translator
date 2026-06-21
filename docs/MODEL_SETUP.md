# Model Setup

The repository runs without heavyweight models. The optional engines below are
for upgrading demo quality on machines that have enough CPU/GPU resources.

## Faster-Whisper ASR

Install optional dependencies:

```powershell
pip install -e ".[models]"
```

Recommended CPU baseline:

```powershell
$env:ONEVOICE_ASR_ENGINE="faster_whisper"
$env:ONEVOICE_WHISPER_MODEL="base"
$env:ONEVOICE_WHISPER_DEVICE="cpu"
$env:ONEVOICE_WHISPER_COMPUTE_TYPE="int8"
python scripts\check_runtime.py
```

Notes:

- `tiny` or `base` is easier to run on CPU.
- `small` and above need more memory and time.
- GPU use depends on CUDA, drivers, and `ctranslate2` compatibility.

## Argos Translate

Install dependencies:

```powershell
pip install -e ".[translation]"
```

Argos language packages are installed outside the repository because they are
model artifacts. After installing the needed language pair, select:

```powershell
$env:ONEVOICE_TRANSLATION_ENGINE="argos"
python scripts\check_runtime.py
```

## Windows SAPI TTS

On Windows, the app can use SAPI voices when pywin32 and local voices are
available:

```powershell
$env:ONEVOICE_TTS_ENGINE="windows_sapi"
python scripts\check_runtime.py
```

If SAPI is unavailable, the product falls back to the deterministic tone WAV
baseline so tests and demos still run.

## Future Model Upgrade

The best next TTS upgrade is Piper or another local neural TTS engine because it
would provide cross-platform natural speech instead of relying on Windows SAPI.
