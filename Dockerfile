# syntax=docker/dockerfile:1.7
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml README.md /app/

RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --upgrade pip setuptools wheel && \
    pip install \
    "pandas>=2.2.0" \
    "tqdm>=4.66.0" \
    "numpy>=1.26.0" \
    "scikit-learn>=1.4.0" \
    "sentence-transformers>=3.0.0" \
    --extra-index-url https://download.pytorch.org/whl/cpu \
    "torch>=2.2.0"

RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

COPY src /app/src
RUN pip install --no-deps .

CMD ["generate-messages", "--n-per-intent", "1000", "--out", "data/raw/messages.csv"]
