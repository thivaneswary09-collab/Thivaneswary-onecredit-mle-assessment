set shell := ["bash", "-euo", "pipefail", "-c"]

default: setup

# Install the producer's dependencies.
setup:
    PATH="$HOME/.local/bin:$PATH" uv sync --locked

# Start Postgres (with pgvector) and RabbitMQ, and wait until both are healthy.
up:
    if command -v docker.exe >/dev/null 2>&1; then docker.exe compose up -d --wait; else docker compose up -d --wait; fi

# Stop everything and delete the volumes.
down:
    if command -v docker.exe >/dev/null 2>&1; then docker.exe compose down -v; else docker compose down -v; fi

# Replay the registry feed onto the company-events queue.
publish:
    PATH="$HOME/.local/bin:$PATH" uv run python -m producer.publish
