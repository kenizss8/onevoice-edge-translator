from __future__ import annotations

import shutil
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from onevoice_edge_translator import SpeechTranslationPipeline
from onevoice_edge_translator.audio import (
    SUPPORTED_MEDIA_EXTENSIONS,
    ensure_wav_input,
    ffmpeg_available,
    inspect_wav,
    prepare_audio_for_asr,
)
from onevoice_edge_translator.engines import EngineOptions, build_pipeline, engine_registry
from onevoice_edge_translator.job_store import JsonJobStore
from onevoice_edge_translator.languages import DEFAULT_LANGUAGE_PAIRS, SUPPORTED_LANGUAGES
from onevoice_edge_translator.serialization import result_to_dict


ROOT = Path(__file__).resolve().parents[3]
FRONTEND_DIR = ROOT / "frontend"
RUNTIME_DIR = ROOT / ".runtime"
UPLOAD_DIR = RUNTIME_DIR / "uploads"
OUTPUT_DIR = ROOT / ".outputs"
TTS_OUTPUT_DIR = OUTPUT_DIR / "tts"
DECODED_UPLOAD_DIR = RUNTIME_DIR / "decoded"
JOB_STORE = JsonJobStore(RUNTIME_DIR / "jobs.json")


def create_app() -> FastAPI:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    TTS_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    app = FastAPI(
        title="OneVoice Edge Translator",
        version="0.1.0",
        description="Edge speech-to-speech translation workbench with ASR, translation, TTS, and latency telemetry.",
    )
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")
    app.mount("/outputs", StaticFiles(directory=OUTPUT_DIR), name="outputs")

    @app.get("/health")
    def health() -> dict[str, str]:
        return {
            "status": "ok",
            "service": "onevoice-edge-translator",
            "ffmpeg": "available" if ffmpeg_available() else "missing",
        }

    @app.get("/registry")
    def registry() -> dict[str, object]:
        return {
            "languages": SUPPORTED_LANGUAGES,
            "default_pairs": [{"source": source, "target": target} for source, target in DEFAULT_LANGUAGE_PAIRS],
            "engines": {
                "active": engine_registry(),
                "request_values": {
                    "asr": ["auto", "sidecar", "faster_whisper"],
                    "translation": ["auto", "rule_based", "argos"],
                    "tts": ["auto", "tone", "windows_sapi"],
                },
            },
            "audio_ingestion": {
                "accepted_uploads": sorted(extension.lstrip(".") for extension in SUPPORTED_MEDIA_EXTENSIONS),
                "ffmpeg_available": ffmpeg_available(),
                "diagnostics": ["duration", "sample_rate", "channels", "rms", "dbfs", "silence_ratio", "chunks"],
                "preparation": ["normalize_to_16k_mono", "trim_silence", "export_chunks"],
                "target_sample_rate": 16000,
            },
            "milestone": "Week 2 audio ingestion with diagnostics, normalization, trimming, and chunk export.",
        }

    @app.post("/audio/inspect")
    async def inspect_audio(audio: UploadFile = File(...)) -> dict[str, object]:
        upload_path = _save_media_upload(audio)
        return {"audio": result_to_dict(inspect_wav(upload_path))}

    @app.post("/audio/prepare")
    async def prepare_audio(audio: UploadFile = File(...)) -> dict[str, object]:
        upload_path = _save_media_upload(audio)
        preparation = prepare_audio_for_asr(
            upload_path,
            OUTPUT_DIR / "audio",
            artifact_prefix=uuid4().hex[:12],
        )
        payload = {"audio_preparation": result_to_dict(preparation)}
        payload["artifact_urls"] = _preparation_artifact_urls(preparation)
        return payload

    @app.post("/speech-to-speech")
    async def speech_to_speech(
        audio: UploadFile = File(...),
        source_language: str = Form("vi"),
        target_language: str = Form("en"),
        transcript_hint: str | None = Form(None),
        voice: str = Form("baseline"),
        asr_engine: str = Form("auto"),
        translation_engine: str = Form("auto"),
        tts_engine: str = Form("auto"),
    ) -> dict[str, object]:
        upload_path = _save_media_upload(audio)
        try:
            pipeline = build_pipeline(
                output_dir=OUTPUT_DIR,
                options=EngineOptions(
                    asr_engine=asr_engine,
                    translation_engine=translation_engine,
                    tts_engine=tts_engine,
                ),
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        try:
            result = pipeline.run(
                upload_path,
                source_language=source_language,
                target_language=target_language,
                transcript_hint=transcript_hint,
                voice=voice,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        payload = result_to_dict(result)
        if result.tts:
            payload["tts"]["audio_url"] = _output_url(Path(result.tts.audio_path))
        if result.audio_preparation:
            payload["artifact_urls"] = _preparation_artifact_urls(result.audio_preparation)
        return JOB_STORE.save(payload)

    @app.get("/jobs")
    def list_jobs(limit: int = 20) -> dict[str, object]:
        return {"jobs": JOB_STORE.list(limit=max(1, min(limit, 100)))}

    @app.get("/jobs/{job_id}")
    def get_job(job_id: str) -> dict[str, object]:
        job = JOB_STORE.get(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found.")
        return job

    @app.delete("/jobs")
    def clear_jobs() -> dict[str, object]:
        JOB_STORE.clear()
        return {"cleared": True}

    @app.get("/", response_class=HTMLResponse)
    @app.get("/workbench", response_class=HTMLResponse)
    def workbench() -> str:
        return (FRONTEND_DIR / "index.html").read_text(encoding="utf-8")

    return app


def _save_media_upload(audio: UploadFile) -> Path:
    suffix = Path(audio.filename or "audio.wav").suffix.lower()
    if suffix not in SUPPORTED_MEDIA_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Unsupported audio format: {suffix or 'unknown'}")
    upload_id = uuid4().hex
    upload_path = UPLOAD_DIR / f"{upload_id}{suffix}"
    with upload_path.open("wb") as output:
        shutil.copyfileobj(audio.file, output)
    try:
        return ensure_wav_input(upload_path, DECODED_UPLOAD_DIR, artifact_prefix=upload_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


def _output_url(path: Path) -> str:
    relative = path.resolve().relative_to(OUTPUT_DIR.resolve())
    return f"/outputs/{relative.as_posix()}"


def _preparation_artifact_urls(preparation: object) -> dict[str, object]:
    normalized = Path(preparation.normalized_audio.path)
    trimmed = Path(preparation.trimmed_audio.path)
    return {
        "normalized": _output_url(normalized),
        "trimmed": _output_url(trimmed),
        "chunks": [_output_url(Path(path)) for path in preparation.chunk_paths],
    }


app = create_app()
