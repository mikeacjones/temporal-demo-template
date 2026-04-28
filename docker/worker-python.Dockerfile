FROM python:3.13-slim

WORKDIR /app

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Copy workspace root + backend + workflow packages
COPY pyproject.toml uv.lock ./
COPY backend/ backend/
COPY workflows/python/ workflows/python/

# Install dependencies
RUN uv sync --frozen --no-dev

# {{APP_PREFIX}}_BACKEND_URL is set in docker-compose.yml
CMD ["uv", "run", "--package", "temporal-demo-template-workflows", "worker"]
