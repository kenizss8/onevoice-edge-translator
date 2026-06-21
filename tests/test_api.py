from fastapi.testclient import TestClient

from onevoice_edge_translator.api.app import create_app
from onevoice_edge_translator.audio import write_tone_wav


def test_api_health() -> None:
    client = TestClient(create_app())

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_api_speech_to_speech_upload(tmp_path) -> None:
    client = TestClient(create_app())
    audio_path = tmp_path / "coffee.wav"
    write_tone_wav(audio_path, duration_seconds=0.8)

    with audio_path.open("rb") as audio:
        response = client.post(
            "/speech-to-speech",
            files={"audio": ("coffee.wav", audio, "audio/wav")},
            data={
                "source_language": "vi",
                "target_language": "en",
                "transcript_hint": "Xin chào, tôi muốn đặt một ly cà phê.",
            },
        )

    payload = response.json()
    assert response.status_code == 200
    assert payload["status"] == "completed"
    assert payload["translation"]["text"] == "Hello, I would like to order a coffee."
    assert payload["tts"]["audio_url"].startswith("/outputs/tts/")
    assert payload["audio_preparation"]["trimmed_audio"]["sample_rate"] == 16000
    assert payload["artifact_urls"]["normalized"].startswith("/outputs/audio/normalized/")
    assert payload["artifact_urls"]["chunks"]


def test_api_audio_inspect_upload(tmp_path) -> None:
    client = TestClient(create_app())
    audio_path = tmp_path / "inspect.wav"
    write_tone_wav(audio_path, duration_seconds=0.8)

    with audio_path.open("rb") as audio:
        response = client.post(
            "/audio/inspect",
            files={"audio": ("inspect.wav", audio, "audio/wav")},
        )

    payload = response.json()
    assert response.status_code == 200
    assert payload["audio"]["duration_seconds"] == 0.8
    assert payload["audio"]["diagnostics"]["chunks"]
    assert payload["audio"]["diagnostics"]["rms_amplitude"] > 0


def test_api_audio_prepare_upload(tmp_path) -> None:
    client = TestClient(create_app())
    audio_path = tmp_path / "prepare.wav"
    write_tone_wav(audio_path, duration_seconds=0.8, sample_rate=8000)

    with audio_path.open("rb") as audio:
        response = client.post(
            "/audio/prepare",
            files={"audio": ("prepare.wav", audio, "audio/wav")},
        )

    payload = response.json()
    assert response.status_code == 200
    assert payload["audio_preparation"]["normalized_audio"]["sample_rate"] == 16000
    assert payload["audio_preparation"]["trimmed_audio"]["sample_rate"] == 16000
    assert payload["artifact_urls"]["trimmed"].startswith("/outputs/audio/trimmed/")


def test_api_registry_includes_engine_options() -> None:
    client = TestClient(create_app())

    response = client.get("/registry")

    payload = response.json()
    assert response.status_code == 200
    assert payload["engines"]["request_values"]["asr"] == ["auto", "sidecar", "faster_whisper"]
    assert payload["engines"]["active"]["asr"]["available"]["sidecar"] is True


def test_api_job_history_roundtrip(tmp_path) -> None:
    client = TestClient(create_app())
    client.delete("/jobs")
    audio_path = tmp_path / "history.wav"
    write_tone_wav(audio_path, duration_seconds=0.8)

    with audio_path.open("rb") as audio:
        response = client.post(
            "/speech-to-speech",
            files={"audio": ("history.wav", audio, "audio/wav")},
            data={
                "source_language": "vi",
                "target_language": "en",
                "transcript_hint": "Xin chào, tôi muốn đặt một ly cà phê.",
                "asr_engine": "sidecar",
                "translation_engine": "rule_based",
                "tts_engine": "tone",
            },
        )

    job = response.json()
    assert response.status_code == 200
    assert job["created_at"]
    jobs = client.get("/jobs").json()["jobs"]
    assert jobs[0]["job_id"] == job["job_id"]
    fetched = client.get(f"/jobs/{job['job_id']}")
    assert fetched.status_code == 200
    assert fetched.json()["translation"]["text"] == "Hello, I would like to order a coffee."


def test_api_rejects_unsupported_upload_format(tmp_path) -> None:
    client = TestClient(create_app())
    bad_path = tmp_path / "bad.txt"
    bad_path.write_text("not audio", encoding="utf-8")

    with bad_path.open("rb") as audio:
        response = client.post(
            "/audio/inspect",
            files={"audio": ("bad.txt", audio, "text/plain")},
        )

    assert response.status_code == 400
    assert "Unsupported audio format" in response.json()["detail"]
