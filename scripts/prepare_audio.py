from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from onevoice_edge_translator.audio import prepare_audio_for_asr
from onevoice_edge_translator.serialization import _to_jsonable


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Normalize, trim, and chunk a WAV file for ASR.")
    parser.add_argument("--audio", required=True, help="Path to a WAV file.")
    parser.add_argument("--output-dir", default=str(ROOT / ".outputs" / "audio"))
    parser.add_argument("--prefix", default="manual")
    args = parser.parse_args()

    preparation = prepare_audio_for_asr(
        args.audio,
        args.output_dir,
        artifact_prefix=args.prefix,
    )
    print(json.dumps(_to_jsonable(preparation), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
