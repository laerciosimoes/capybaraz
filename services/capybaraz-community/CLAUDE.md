# capybaraz-community

## Commands

```bash
cd services/capybaraz-community
uv sync                        # install deps from pyproject.toml + uv.lock (use uv, not pip)
uvicorn main:app --reload      # dev server

ruff check .                   # lint
ruff format --check .          # format check
mypy . --ignore-missing-imports
pytest tests/ -v --tb=short
alembic upgrade head           # run migrations
```

> **Important:** Uses `pyproject.toml` + `uv.lock`. Never use `pip install` or `requirements.txt`.
> Run `uv lock` after adding a dependency — the Dockerfile runs `uv sync --frozen`, which requires an up-to-date lockfile.
