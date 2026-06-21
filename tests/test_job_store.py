from onevoice_edge_translator.job_store import JsonJobStore


def test_json_job_store_saves_lists_and_gets_jobs(tmp_path) -> None:
    store = JsonJobStore(tmp_path / "jobs.json")

    saved = store.save(
        {
            "job_id": "abc123",
            "status": "completed",
            "language_pair": {"source": "vi", "target": "en"},
            "asr": {"text": "Xin chao", "engine": "sidecar"},
            "translation": {"text": "Hello", "engine": "rule"},
            "tts": {"engine": "tone"},
            "metrics": [{"name": "asr", "latency_ms": 12.5}],
            "warnings": [],
        }
    )

    assert saved["created_at"]
    assert store.get("abc123")["translation"]["text"] == "Hello"
    assert store.list()[0]["job_id"] == "abc123"
    assert store.list()[0]["latency_ms"] == 12.5


def test_json_job_store_clear(tmp_path) -> None:
    store = JsonJobStore(tmp_path / "jobs.json")

    store.save({"job_id": "abc123", "status": "completed"})
    store.clear()

    assert store.list() == []
