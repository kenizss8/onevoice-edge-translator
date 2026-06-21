# GitHub Checklist

Use this before creating the repository or pushing a release branch.

## Commit These

- `README.md`
- `pyproject.toml`
- `Dockerfile`
- `docker-compose.yml`
- `.github/workflows/ci.yml`
- `.env.example`
- `src/`
- `frontend/`
- `scripts/`
- `tests/`
- `docs/`
- `datasets/demo_manifest.jsonl`
- `LICENSE`
- `CHANGELOG.md`

## Do Not Commit These

- `.venv/`
- `.runtime/`
- `.outputs/`
- `reports/`
- `.pytest_cache/`
- `src/*.egg-info/`
- generated demo audio such as `datasets/demo_*.wav`
- generated sidecar transcripts such as `datasets/demo_*.txt`
- model weights, local caches, secrets, or `.env`

These are covered by `.gitignore`.

## Pre-Push Commands

```powershell
cd D:\AI_Projects\onevoice-edge-translator
.\.venv\Scripts\Activate.ps1
python scripts\release_check.py
git status --ignored
```

Only push source, docs, tests, config, and the manifest. Runtime artifacts can
be regenerated locally with the scripts.
