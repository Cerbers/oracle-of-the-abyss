# Python/FastAPI backend serving the HTMX frontend (no JS build step needed)
FROM python:3.13-slim
WORKDIR /app

RUN pip install --no-cache-dir poetry
COPY pyproject.toml poetry.lock ./
RUN poetry config virtualenvs.create false \
    && poetry install --no-root --without dev --no-interaction

# Copy backend code (includes Jinja2 templates in oracle/templates/)
COPY oracle/ ./oracle

# Copy static assets (htmx.min.js)
COPY static/ ./static

# Expose port
EXPOSE 8000

# Run the API (oracle.api because api.py is in oracle/)
CMD exec uvicorn oracle.api:app --host 0.0.0.0 --port ${PORT:-8000}
