# <service-name>

FastAPI-сервис по reference-шаблону. Архитектура и конвенции — [AGENTS.md](AGENTS.md)
и `docs/confluence-architecture.md`; примеры модулей — ветка `example-complex`.

## Запуск

```bash
uv sync                                   # зависимости
cp .env.example .env                      # конфиг: укажи доступный Postgres в POSTGRES_*
uv run alembic upgrade head               # миграции
uv run uvicorn app.main:app --reload      # http://localhost:8000/docs
```

## Проверки и тесты

```bash
uv run ruff check app tests               # линт
uv run mypy app                           # типы (strict)
uv run lint-imports                       # контракты слоёв
uv run pytest                             # тесты
uv run pre-commit install                 # git-хук: ruff+mypy+import-linter на каждый commit
```
