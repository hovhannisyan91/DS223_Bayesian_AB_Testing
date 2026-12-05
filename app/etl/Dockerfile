FROM python:3.14-slim

WORKDIR /app
RUN pip install --no-cache-dir uv
COPY pyproject.toml uv.lock ./
RUN uv sync --locked
COPY . .

CMD ["uv", "run", "python", "etl.py"]
