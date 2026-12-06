FROM python:3.12-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

# docker compose: dependências de teste e servidor de desenvolvimento, com recarregamento.
FROM base AS desenvolvimento
COPY requirements.txt requirements-dev.txt ./
RUN pip install --no-cache-dir -r requirements-dev.txt
COPY . .
ENTRYPOINT ["./entrypoint.sh"]
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]

# Job de deploy da CI: só as dependências da aplicação, gunicorn, DEBUG desligado e sem root.
# O alojamento tem de definir DJANGO_SECRET_KEY, DJANGO_ALLOWED_HOSTS, POSTGRES_* e REDIS_URL.
FROM base AS producao
ENV DJANGO_DEBUG=0
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN DJANGO_SECRET_KEY=apenas-para-o-collectstatic python manage.py collectstatic --noinput \
    && useradd --create-home featureflow \
    && chown -R featureflow /app
USER featureflow
EXPOSE 8000
ENTRYPOINT ["./entrypoint.sh"]
CMD ["sh", "-c", "gunicorn config.wsgi --bind 0.0.0.0:${PORT:-8000} --workers ${GUNICORN_WORKERS:-3}"]
