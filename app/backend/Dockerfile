FROM python:3.14-slim

WORKDIR /workspace
COPY __init__.py ./app/__init__.py
COPY backend/ ./app/backend/
RUN --mount=type=cache,target=/root/.cache/pip pip install ./app/backend

EXPOSE 8000
CMD ["uvicorn", "app.backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
