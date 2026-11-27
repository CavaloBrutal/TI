# syntax=docker/dockerfile:1

# ---------- Estágio 1: build (instala as dependências em um venv isolado) ----------
FROM python:3.12-slim AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

WORKDIR /build
COPY requirements.txt .
RUN pip install -r requirements.txt

# ---------- Estágio 2: runtime (imagem final enxuta, sem root) ----------
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH" \
    PORT=8000 \
    DATABASE_URL="sqlite:////data/iaacademy.db"

# Usuário e grupo sem privilégios de root + diretório persistente para o SQLite
RUN groupadd --system --gid 10001 app \
    && useradd --system --uid 10001 --gid app --home-dir /app --shell /usr/sbin/nologin app \
    && mkdir -p /app /data \
    && chown -R app:app /app /data

COPY --from=builder /opt/venv /opt/venv

WORKDIR /app
COPY --chown=app:app . .

# A partir daqui nada roda como root
USER app

VOLUME ["/data"]
EXPOSE 8000

CMD ["gunicorn", "-c", "gunicorn.conf.py", "main:app"]
