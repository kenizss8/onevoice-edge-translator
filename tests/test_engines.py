import pytest

from onevoice_edge_translator.engines import EngineOptions, build_pipeline, engine_registry


def test_engine_registry_reports_available_baselines(tmp_path) -> None:
    registry = engine_registry()

    assert registry["asr"]["available"]["sidecar"] is True
    assert registry["translation"]["available"]["rule_based"] is True
    assert registry["tts"]["available"]["tone"] is True


def test_build_pipeline_accepts_explicit_baseline_engines(tmp_path) -> None:
    pipeline = build_pipeline(
        output_dir=tmp_path,
        options=EngineOptions(
            asr_engine="sidecar",
            translation_engine="rule_based",
            tts_engine="tone",
        ),
    )

    assert pipeline.asr.name == "sidecar_asr_baseline"
    assert pipeline.translator.name == "rule_based_translation_baseline"
    assert pipeline.tts.name == "tone_tts_baseline"


def test_build_pipeline_rejects_unknown_engine(tmp_path) -> None:
    with pytest.raises(ValueError, match="Unknown ASR engine"):
        build_pipeline(output_dir=tmp_path, options=EngineOptions(asr_engine="mystery"))
