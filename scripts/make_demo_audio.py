from __future__ import annotations

import argparse
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from onevoice_edge_translator.audio import estimate_speech_duration, write_tone_wav


DEMO_TRANSCRIPT = "Xin chào, tôi muốn đặt một ly cà phê."


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a deterministic WAV + transcript sidecar for demos.")
    parser.add_argument("--output", default=str(ROOT / "datasets" / "demo_vi_coffee.wav"))
    parser.add_argument("--transcript", default=DEMO_TRANSCRIPT)
    args = parser.parse_args()

    output_path = Path(args.output)
    duration = estimate_speech_duration(args.transcript)
    write_tone_wav(output_path, duration_seconds=duration, frequency=493.88)
    output_path.with_suffix(".txt").write_text(args.transcript, encoding="utf-8")
    print(f"Created {output_path}")
    print(f"Created {output_path.with_suffix('.txt')}")


if __name__ == "__main__":
    main()

