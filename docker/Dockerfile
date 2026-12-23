## ------------------------------- Builder stage ------------------------------ ##
FROM python:3.15-bookworm AS builder

# Install uv from the official installer, then remove the installer script.
ADD https://astral.sh/uv/install.sh /install.sh
RUN chmod -R 655 /install.sh && /install.sh && rm /install.sh
ENV PATH="/root/.local/bin:${PATH}"

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

## ------------------------------- Production stage ------------------------------ ##
FROM python:3.15-slim-bookworm AS production

RUN useradd --create-home appuser
USER appuser

WORKDIR /app

COPY --from=builder /app/.venv .venv
COPY src ./src
COPY alembic.ini ./

# core, domain and web are the importable packages, so /app/src is on the path.
ENV PATH="/app/.venv/bin:${PATH}"
ENV PYTHONPATH=/app/src
# Off by default so the image runs without a collector; compose sets it to "false".
ENV OTEL_SDK_DISABLED=true

EXPOSE 8000

CMD ["opentelemetry-instrument", "uvicorn", "web.main:app", "--host", "0.0.0.0", "--port", "8000"]
