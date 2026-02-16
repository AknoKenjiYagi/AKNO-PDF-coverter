FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# poppler-utils is required by pdf2image
RUN apt-get update && apt-get install -y --no-install-recommends \
    poppler-utils \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Optional offline wheelhouse support:
# - Put pre-downloaded wheels into ./docker/wheels
# - Set PIP_NO_INDEX=1 in compose/env to install without external network
COPY requirements.txt ./requirements.txt
COPY docker/wheels/ /wheels/
RUN pip install --no-cache-dir --prefer-binary --find-links=/wheels -r requirements.txt

COPY src ./src
COPY README.md ./README.md
COPY docs ./docs
COPY tests ./tests

EXPOSE 8000

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
