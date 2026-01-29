# Stage 1: Build base
FROM python:3.13-slim AS python-base
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=off \
    PIP_DISABLE_PIP_VERSION_CHECK=on \
    APP_HOME=/app


# --- Stage 2: Dependencies Builder ---
FROM python-base AS builder
RUN apt-get update && apt-get install -y build-essential libpq-dev && \
    rm -rf /var/lib/apt/lists/*

WORKDIR $APP_HOME
COPY requirements.txt .
RUN pip install --prefix=/install --no-cache-dir -r requirements.txt

# --- Stage 3: Production Runtime ---
FROM python-base AS production
WORKDIR $APP_HOME

# Create non-root user
RUN addgroup --system app && adduser --system --group app

# Copy only the installed packages and the app code
COPY --from=builder /install /usr/local
COPY app ./app
COPY migrations ./migrations
COPY alembic.ini .
COPY scripts ./scripts

ENV PYTHONPATH=/app

USER app

# # Ensure scripts are executable
RUN chmod +x scripts/setup_env.sh
RUN chmod +x scripts/entrypoint.sh

EXPOSE 8000

# # Run the application
# CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
ENTRYPOINT ["scripts/entrypoint.sh"]