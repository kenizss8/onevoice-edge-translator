from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from onevoice_edge_translator.engines import EngineOptions, build_pipeline
from onevoice_edge_translator.serialization import result_to_dict


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Run the OneVoice speech-to-speech pipeline.")
    parser.add_argument("--audio", required=True, help="Path to a WAV file.")
    parser.add_argument("--source", default="vi", help="Source language code.")
    parser.add_argument("--target", default="en", help="Target language code.")
    parser.add_argument("--transcript", help="Optional transcript hint for the Week 1 baseline ASR adapter.")
    parser.add_argument("--asr-engine", default="auto", choices=["auto", "sidecar", "faster_whisper"])
    parser.add_argument("--translation-engine", default="auto", choices=["auto", "rule_based", "argos"])
    parser.add_argument("--tts-engine", default="auto", choices=["auto", "tone", "windows_sapi"])
    parser.add_argument("--whisper-model", default="base")
    parser.add_argument("--whisper-device", default="cpu")
    parser.add_argument("--whisper-compute-type", default="int8")
    parser.add_argument("--output-dir", default=str(ROOT / ".outputs"))
    args = parser.parse_args()

    pipeline = build_pipeline(
        output_dir=args.output_dir,
        options=EngineOptions(
            asr_engine=args.asr_engine,
            translation_engine=args.translation_engine,
            tts_engine=args.tts_engine,
            whisper_model_size=args.whisper_model,
            whisper_device=args.whisper_device,
            whisper_compute_type=args.whisper_compute_type,
        ),
    )
    result = pipeline.run(
        args.audio,
        source_language=args.source,
        target_language=args.target,
        transcript_hint=args.transcript,
    )
    print(json.dumps(result_to_dict(result), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
