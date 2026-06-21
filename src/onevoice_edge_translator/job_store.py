from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


class JsonJobStore:
    def __init__(self, path: str | Path, *, max_jobs: int = 100) -> None:
        self.path = Path(path)
        self.max_jobs = max_jobs
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def save(self, payload: dict[str, Any]) -> dict[str, Any]:
        jobs = self._load()
        job = {
            "created_at": datetime.now(UTC).isoformat(),
            **payload,
        }
        jobs = [job, *[item for item in jobs if item.get("job_id") != payload.get("job_id")]][: self.max_jobs]
        self._write(jobs)
        return job

    def list(self, *, limit: int = 20) -> list[dict[str, Any]]:
        return [_summary(job) for job in self._load()[:limit]]

    def get(self, job_id: str) -> dict[str, Any] | None:
        for job in self._load():
            if job.get("job_id") == job_id:
                return job
        return None

    def clear(self) -> None:
        self._write([])

    def _load(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return []
        return raw if isinstance(raw, list) else []

    def _write(self, jobs: list[dict[str, Any]]) -> None:
        self.path.write_text(json.dumps(jobs, indent=2, ensure_ascii=False), encoding="utf-8")


def _summary(job: dict[str, Any]) -> dict[str, Any]:
    asr = job.get("asr") or {}
    translation = job.get("translation") or {}
    tts = job.get("tts") or {}
    metrics = job.get("metrics") or []
    latency_ms = round(sum(float(item.get("latency_ms", 0)) for item in metrics), 2)
    return {
        "job_id": job.get("job_id"),
        "created_at": job.get("created_at"),
        "status": job.get("status"),
        "source": (job.get("language_pair") or {}).get("source"),
        "target": (job.get("language_pair") or {}).get("target"),
        "transcript": asr.get("text"),
        "translation": translation.get("text"),
        "asr_engine": asr.get("engine"),
        "translation_engine": translation.get("engine"),
        "tts_engine": tts.get("engine"),
        "latency_ms": latency_ms,
        "warnings": len(job.get("warnings") or []),
    }
