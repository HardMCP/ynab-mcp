FROM python:3.13-slim AS base

RUN pip install uv

WORKDIR /app

FROM base AS deps
COPY pyproject.toml uv.lock* ./
RUN uv sync --no-dev --no-install-project

FROM base AS runtime
COPY --from=deps /app/.venv /app/.venv
COPY src/ src/
COPY pyproject.toml .

RUN useradd -r -s /bin/false mcpuser
USER mcpuser

ENV PATH="/app/.venv/bin:$PATH"

ENTRYPOINT ["python", "-m", "mcp_ynab.server"]
