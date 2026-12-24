FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    RIPE_HOST=0.0.0.0 \
    RIPE_PORT=8000 \
    RIPE_DATA_FILE=/app/data/projects.json \
    RIPE_ALLOW_REMOTE=1

WORKDIR /app
COPY ripe ./ripe
COPY web ./web
COPY server.py ./server.py
RUN addgroup --system ripe && adduser --system --ingroup ripe --home /app ripe \
    && mkdir -p /app/data \
    && chown -R ripe:ripe /app
USER ripe

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=2).read()" || exit 1

CMD ["python", "server.py"]
