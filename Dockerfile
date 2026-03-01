FROM python:3.12-slim AS builder
WORKDIR /app
COPY backend/pyproject.toml /app/backend/pyproject.toml
RUN pip install --upgrade pip && pip install build

FROM python:3.12-slim AS runtime
WORKDIR /app
COPY backend /app/backend
COPY frontend /app/frontend
COPY .env.example /app/.env.example
RUN pip install --upgrade pip && pip install ./backend
ENV PYTHONPATH=/app/backend
EXPOSE 8080
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
