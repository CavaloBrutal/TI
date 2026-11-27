"""Configuração do servidor WSGI gunicorn para o IA Academy.

Uso: gunicorn -c gunicorn.conf.py main:app
Todas as opções podem ser ajustadas por variáveis de ambiente.
"""
import os

# Endereço/porta de escuta (0.0.0.0 é necessário dentro do contêiner)
bind = f"0.0.0.0:{os.environ.get('PORT', '8000')}"

# Processos e threads
workers = int(os.environ.get("WEB_CONCURRENCY", "2"))
threads = int(os.environ.get("GUNICORN_THREADS", "2"))
timeout = int(os.environ.get("GUNICORN_TIMEOUT", "30"))

# Carrega a aplicação uma única vez no processo mestre: evita que vários workers
# executem db.create_all() ao mesmo tempo no SQLite.
preload_app = True

# Logs no stdout/stderr (capturados pelo Docker)
accesslog = "-"
errorlog = "-"
loglevel = os.environ.get("LOG_LEVEL", "info")
