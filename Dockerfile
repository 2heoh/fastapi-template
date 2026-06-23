# Образ приложения. БД сюда НЕ входит: Postgres внешний, параметры подключения
# передаются через env (POSTGRES_* — см. .env.example) в рантайме.
FROM nexus.isb/repository/dockerhub-docker-proxy/python:3.12-slim-bookworm

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_NATIVE_TLS=true \
    UV_PROJECT_ENVIRONMENT=/app/.venv \
    UV_CACHE_DIR=/tmp/uv-cache \
    PATH=/app/.venv/bin:$PATH

# uv ставим из внутреннего Nexus PyPI-прокси (тот же индекс, что в pyproject.toml).
RUN pip install uv \
    --index-url https://nexus.isb/repository/pypiorg-pypi-proxy/simple \
    --trusted-host nexus.isb

# Сначала зависимости (отдельный слой кэша), потом код.
COPY pyproject.toml ./
RUN uv sync --no-dev --no-cache

COPY app ./app
COPY alembic ./alembic
COPY alembic.ini ./

RUN groupadd --gid 1001 app \
    && useradd --uid 1001 --gid 1001 --create-home app \
    && chown -R 1001:1001 /app
USER 1001

EXPOSE 8000

# Накатываем миграции и поднимаем сервис. Параметры БД — из env (POSTGRES_*).
# Если сервису БД не нужна — убери "alembic upgrade head &&" из CMD.
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port 8000"]
