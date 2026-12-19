# Build from the repo root:  docker build -t tv-relay -f relay/Dockerfile relay
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080

WORKDIR /srv

COPY requirements.txt /srv/relay/requirements.txt
RUN pip install --no-cache-dir -r /srv/relay/requirements.txt

COPY __init__.py config.toml /srv/relay/
COPY app /srv/relay/app

RUN useradd --system --uid 10001 --no-create-home relay
USER relay

EXPOSE 8080

# Secrets are supplied at runtime (-e / --env-file / platform secrets), never baked in.
CMD ["sh", "-c", "exec uvicorn relay.app.main:build_app --factory --host 0.0.0.0 --port ${PORT:-8080} --no-access-log"]
