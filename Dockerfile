# Production image for the portfolio (FastAPI + Jinja2, file-based content).
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PORT=8000

WORKDIR /srv

# Dependencies first so this layer is cached between content changes.
COPY requirments.txt .
RUN pip install -r requirments.txt

COPY app ./app
COPY content ./content
COPY data ./data

RUN useradd --system --no-create-home web && chown -R web /srv
USER web

EXPOSE 8000

# --proxy-headers + forwarded-allow-ips: trust Render's proxy so generated URLs use https.
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT} --proxy-headers --forwarded-allow-ips='*' --no-server-header"]
