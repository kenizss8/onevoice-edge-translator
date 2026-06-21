from pathlib import Path

from onevoice_edge_translator import SpeechTranslationPipeline
from onevoice_edge_translator.audio import write_tone_wav
from onevoice_edge_translator.schemas import PipelineStatus


def test_pipeline_runs_end_to_end_with_sidecar_transcript(tmp_path) -> None:
    audio_path = tmp_path / "coffee.wav"
    write_tone_wav(audio_path, duration_seconds=1.0)
    audio_path.with_suffix(".txt").write_text("Xin chào, tôi muốn đặt một ly cà phê.", encoding="utf-8")
    pipeline = SpeechTranslationPipeline(output_dir=tmp_path / "outputs")

    result = pipeline.run(audio_path, source_language="vi", target_language="en")

    assert result.status == PipelineStatus.COMPLETED
    assert result.asr
    assert result.asr.text == "Xin chào, tôi muốn đặt một ly cà phê."
    assert result.translation
    assert result.translation.text == "Hello, I would like to order a coffee."
    assert result.tts
    assert Path(result.tts.audio_path).exists()
    assert result.audio_preparation
    assert result.audio_preparation.trimmed_audio.sample_rate == 16000
    assert result.audio_preparation.chunk_paths
    assert result.input_audio.diagnostics
    assert result.input_audio.diagnostics.chunks
    assert [metric.name for metric in result.metrics] == ["audio_preparation", "asr", "translation", "tts"]


def test_pipeline_runs_with_transcript_hint(tmp_path) -> None:
    audio_path = tmp_path / "airport.wav"
    write_tone_wav(audio_path, duration_seconds=0.8)
    pipeline = SpeechTranslationPipeline(output_dir=tmp_path / "outputs")

    result = pipeline.run(
        audio_path,
        source_language="vi",
        target_language="en",
        transcript_hint="Tôi cần đi đến sân bay.",
    )

    assert result.status == PipelineStatus.COMPLETED
    assert result.translation
    assert result.translation.text == "I need to go to the airport."


def test_pipeline_needs_transcript_when_baseline_has_no_text(tmp_path) -> None:
    audio_path = tmp_path / "missing.wav"
    write_tone_wav(audio_path, duration_seconds=0.8)
    pipeline = SpeechTranslationPipeline(output_dir=tmp_path / "outputs")

    result = pipeline.run(audio_path, source_language="vi", target_language="en")

    assert result.status == PipelineStatus.NEEDS_TRANSCRIPT
    assert result.audio_preparation
    assert result.asr is None
    assert result.translation is None
    assert result.tts is None
    assert "No transcript" in (result.error or "")
