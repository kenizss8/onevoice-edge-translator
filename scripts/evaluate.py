from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from onevoice_edge_translator import SpeechTranslationPipeline


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Evaluate the OneVoice Week 1 pipeline contracts.")
    parser.add_argument("--manifest", default=str(ROOT / "datasets" / "demo_manifest.jsonl"))
    parser.add_argument("--output-dir", default=str(ROOT / ".outputs"))
    parser.add_argument("--report", help="Optional markdown report output path.")
    args = parser.parse_args()

    manifest_path = _resolve(args.manifest)
    rows = _read_jsonl(manifest_path)
    pipeline = SpeechTranslationPipeline(output_dir=args.output_dir)
    results = [_evaluate_row(row, pipeline) for row in rows]
    summary = _summary(results)
    payload = {"summary": summary, "results": results}
    if args.report:
        report_path = _resolve(args.report)
        _write_report(report_path, payload)
        payload["report"] = str(report_path)
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    if not summary["passed"]:
        raise SystemExit(1)


def _resolve(raw_path: str) -> Path:
    path = Path(raw_path)
    if not path.is_absolute():
        path = ROOT / path
    return path


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def _evaluate_row(row: dict[str, Any], pipeline: SpeechTranslationPipeline) -> dict[str, Any]:
    audio_path = _resolve(str(row["audio"]))
    if not audio_path.exists():
        return {
            "id": row["id"],
            "passed": False,
            "error": f"Missing audio fixture: {audio_path}. Run scripts/make_demo_audio.py first.",
        }

    result = pipeline.run(
        audio_path,
        source_language=str(row["source"]),
        target_language=str(row["target"]),
        transcript_hint=str(row.get("transcript", "")),
    )
    translation = result.translation.text if result.translation else ""
    expected_terms = [str(item).casefold() for item in row.get("expected_translation_contains", [])]
    translation_hit = all(term in translation.casefold() for term in expected_terms)
    tts_exists = bool(result.tts and Path(result.tts.audio_path).exists())
    preparation = result.audio_preparation
    prep_artifacts_exist = bool(
        preparation
        and Path(preparation.normalized_audio.path).exists()
        and Path(preparation.trimmed_audio.path).exists()
        and preparation.chunk_paths
        and all(Path(path).exists() for path in preparation.chunk_paths)
    )
    passed = result.status == "completed" and translation_hit and tts_exists and prep_artifacts_exist
    return {
        "id": row["id"],
        "passed": passed,
        "status": result.status.value,
        "translation": translation,
        "translation_hit": translation_hit,
        "tts_exists": tts_exists,
        "prep_artifacts_exist": prep_artifacts_exist,
        "latency_ms": round(sum(metric.latency_ms for metric in result.metrics), 2),
    }


def _summary(results: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(results)
    passed = sum(1 for row in results if row["passed"])
    translation_hits = sum(1 for row in results if row.get("translation_hit"))
    tts_hits = sum(1 for row in results if row.get("tts_exists"))
    prep_hits = sum(1 for row in results if row.get("prep_artifacts_exist"))
    return {
        "cases": total,
        "passed_cases": passed,
        "pass_rate": round(passed / total, 3) if total else 0.0,
        "translation_hit_rate": round(translation_hits / total, 3) if total else 0.0,
        "tts_artifact_rate": round(tts_hits / total, 3) if total else 0.0,
        "audio_preparation_artifact_rate": round(prep_hits / total, 3) if total else 0.0,
        "avg_latency_ms": round(sum(float(row.get("latency_ms", 0)) for row in results) / total, 2)
        if total
        else 0.0,
        "passed": passed == total and total > 0,
    }


def _write_report(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    summary = payload["summary"]
    lines = [
        "# OneVoice Evaluation Report",
        "",
        "## Summary",
        "",
        f"- Cases: {summary['cases']}",
        f"- Passed cases: {summary['passed_cases']}",
        f"- Pass rate: {summary['pass_rate']}",
        f"- Translation hit rate: {summary['translation_hit_rate']}",
        f"- TTS artifact rate: {summary['tts_artifact_rate']}",
        f"- Audio preparation artifact rate: {summary['audio_preparation_artifact_rate']}",
        f"- Average latency: {summary['avg_latency_ms']} ms",
        f"- Passed: {summary['passed']}",
        "",
        "## Cases",
        "",
    ]
    for row in payload["results"]:
        lines.extend(
            [
                f"### {row['id']}",
                "",
                f"- Status: {row.get('status')}",
                f"- Translation: {row.get('translation')}",
                f"- Translation hit: {row.get('translation_hit')}",
                f"- TTS exists: {row.get('tts_exists')}",
                f"- Prep artifacts exist: {row.get('prep_artifacts_exist')}",
                f"- Latency: {row.get('latency_ms')} ms",
                "",
            ]
        )
    path.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
