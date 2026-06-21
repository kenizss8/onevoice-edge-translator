from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from onevoice_edge_translator.engines import engine_registry, options_from_env


def main() -> None:
    payload = {
        "env_options": options_from_env(),
        "engines": engine_registry(),
    }
    print(json.dumps(payload, indent=2, default=lambda value: getattr(value, "__dict__", str(value))))


if __name__ == "__main__":
    main()
