FROM python:3.14-slim

WORKDIR /app

COPY pyproject.toml ./

# Install dependencies before copying source so docstring/UI edits reuse them.
RUN --mount=type=cache,target=/root/.cache/pip \
    python -c "import subprocess, tomllib; subprocess.check_call(['pip', 'install', *tomllib.load(open('pyproject.toml', 'rb'))['project']['dependencies']])"

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "main.py", "--server.port=8501", "--server.address=0.0.0.0"]
