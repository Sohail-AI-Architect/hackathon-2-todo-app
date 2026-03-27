# Phase IV: Backend Dockerfile (FastAPI)
# Multi-stage build with uv package manager for optimized production image
# NO changes to Phase III source code - containerization only

# Stage 1: Dependencies
FROM python:3.13-slim AS builder

WORKDIR /app

# Install uv package manager
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Copy dependency files
COPY pyproject.toml uv.lock* ./

# Create virtual environment and install dependencies
RUN uv sync --frozen --no-cache

# Stage 2: Production
FROM python:3.13-slim AS runner

WORKDIR /app

# Install uv in production image
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Copy application code
COPY . .

# Copy virtual environment from builder
COPY --from=builder /app/.venv /app/.venv

# Create non-root user
RUN useradd --create-home --uid 1000 appuser
RUN chown -R appuser:appuser /app
USER appuser

# Set environment variables
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/')" || exit 1

# Run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
