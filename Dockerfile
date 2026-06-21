FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV HOST=0.0.0.0
ENV PORT=8010

COPY pyproject.toml README.md ./
COPY src ./src
COPY frontend ./frontend
COPY scripts ./scripts
COPY datasets ./datasets

RUN python -m pip install --upgrade pip \
    && pip install -e ".[api]"

EXPOSE 8010

CMD ["python", "scripts/serve_api.py"]

