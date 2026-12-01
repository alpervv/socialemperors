FROM python:3.12-slim

ENV TZ=UTC \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PROMETHEUS_MULTIPROC_DIR=/tmp/metrics

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# .dockerignore lists what goes in. The game files are not part of the image, Cloud Storage serves them.
COPY . .

USER 10001
EXPOSE 8080 9090
CMD ["gunicorn", "server:app"]
