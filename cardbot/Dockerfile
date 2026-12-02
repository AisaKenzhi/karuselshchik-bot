FROM python:3.15-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    DATA_DIR=/app/data \
    WHISPER_PRELOAD=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg fonts-noto-color-emoji \
       tesseract-ocr tesseract-ocr-rus \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src ./src
COPY assets ./assets

# editable-установка: шрифты ищутся рядом с пакетом, assets остаётся на месте
RUN pip install -e ".[whisper]"

RUN useradd --create-home --uid 10001 bot \
    && mkdir -p /app/data /app/.cache \
    && chown -R bot:bot /app

USER bot

EXPOSE 8000

HEALTHCHECK --interval=60s --timeout=10s --start-period=30s --retries=3 \
    CMD ["python", "-m", "cardbot.healthcheck"]

CMD ["python", "-m", "cardbot"]
