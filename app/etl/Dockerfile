FROM python:3.14-slim

WORKDIR /workspace
COPY __init__.py ./app/__init__.py
COPY backend/ ./app/backend/
COPY etl/ ./app/etl/
RUN --mount=type=cache,target=/root/.cache/pip pip install ./app/backend ./app/etl

CMD ["sh", "-c", "python -m app.etl.create_tables && python -m app.etl.etl"]
