FROM node:20-alpine AS frontend_builder
WORKDIR /app/frontend
COPY frontend/package.json /app/frontend/package.json
RUN npm install
COPY frontend /app/frontend
RUN npm run build

FROM python:3.12-slim AS runtime
WORKDIR /app
COPY backend /app/backend
COPY --from=frontend_builder /app/frontend/dist /app/frontend/dist
COPY .env.example /app/.env.example
RUN pip install --upgrade pip && pip install ./backend
ENV PYTHONPATH=/app/backend
EXPOSE 8080
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
