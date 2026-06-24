FROM python:3.14-slim AS base

# Install uv cleanly using the official binary copy method
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# Enable bytecode compilation for faster application startup
ENV UV_COMPILE_BYTECODE=1

# ── Build/Dependency Stage ────────────────────────────────────────────────────
FROM base AS builder
COPY pyproject.toml uv.lock ./
# Install only production dependencies into /app/.venv
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-install-project --no-dev

# ── Local Development Stage ───────────────────────────────────────────────────
FROM base AS development
# Sync EVERYTHING (including dev dependencies like pytest, black, ruff, etc.)
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-install-project

# Put dev virtual env on PATH
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONUNBUFFERED=1

# Leave code copying out or let it happen natively; docker-compose will override with a volume bind
COPY . .
CMD ["sh", "-c", "exec uvicorn main:app --host 0.0.0.0 --port ${PORT} --reload"]

# ── Test Stage ────────────────────────────────────────────────────────────────
FROM development AS test
RUN uv run pytest tests/ -q

# ── Production Runtime Stage (Cloud Run) ──────────────────────────────────────
FROM base AS runtime
# Only pull production-ready .venv
COPY --from=builder /app/.venv /app/.venv
COPY . .

ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONUNBUFFERED=1

# Security: Run as a non-root user
USER nobody

# Cloud Run execution format
CMD ["sh", "-c", "exec uvicorn main:app --host 0.0.0.0 --port ${PORT}"]