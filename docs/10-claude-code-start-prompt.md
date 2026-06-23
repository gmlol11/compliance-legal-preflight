# Claude Code Start Prompt

Ты работаешь в новом репозитории проекта Compliance Legal Preflight.

Задача: создать базовый монорепозиторий web-сервиса для предварительной legal/compliance-проверки рекламных креативов.

## Важный контекст

Продукт не заменяет юриста и не выдает финальное юридическое заключение. Это pre-check сервис, который:
- принимает рекламный креатив;
- извлекает содержимое;
- определяет категорию;
- применяет структурированные правила;
- считает risk/confidence;
- формирует отчет;
- отправляет спорные кейсы на human review.

Документация лежит в `/docs`.

## Технологический стек

Backend:
- Python
- FastAPI
- SQLAlchemy 2.0
- Alembic
- PostgreSQL
- Pydantic

Frontend:
- React
- Vite
- TypeScript
- React Router
- TanStack Query

Infra:
- Docker Compose
- PostgreSQL
- Redis

## Первый этап реализации

На первом этапе НЕ нужно реализовывать реальный AI/OCR/LLM.

Нужно реализовать каркас, upload flow и mock analysis.

## Требования к структуре

Создай:

```text
/backend
/frontend
/docs
/docker-compose.yml
/README.md
/.env.example
```

Backend:

```text
/backend/app
  /api
  /core
  /models
  /schemas
  /services
  /storage
  /processing
  /rules
  /scoring
  /reports
  main.py
/backend/alembic
/backend/pyproject.toml или requirements.txt
```

Frontend:

```text
/frontend/src
  /api
  /components
  /pages
  /routes
  /types
  /styles
```

## Backend MVP

Реализуй:

- GET /health
- Project model
- Creative model
- CreativeFile model
- AnalysisJob model
- ExtractedContent model
- LegalCheckResult model
- RiskAssessment model
- Report model
- ReviewDecision model
- Alembic migrations
- CRUD endpoints:
  - POST /projects
  - GET /projects
  - POST /creatives
  - GET /creatives
  - GET /creatives/{id}
  - POST /creatives/{id}/files
  - POST /creatives/{id}/analyze
  - GET /analysis-jobs/{id}
  - GET /creatives/{id}/report
  - POST /creatives/{id}/review-decisions

## Mock analysis

При POST /creatives/{id}/analyze:

1. Создай AnalysisJob.
2. Сразу или через простой service выполни mock-анализ.
3. Создай ExtractedContent.
4. Создай несколько LegalCheckResult.
5. Создай RiskAssessment.
6. Создай Report.
7. Обнови статус Creative.

Mock result должен выглядеть реалистично:

- найден заголовок;
- найден CTA;
- найден legal;
- есть один warning по читаемости legal;
- есть один potential issue по claim;
- risk_score примерно 45;
- confidence_score примерно 75.

## Frontend MVP

Реализуй страницы:

- `/` — dashboard/list checks
- `/creatives/new` — создание проверки
- `/creatives/:id` — карточка креатива + загрузка файла + запуск анализа
- `/creatives/:id/report` — отчет

UI должен быть простой, но аккуратный.

На report page показать:

- risk score;
- confidence score;
- human review required;
- summary;
- extracted content;
- legal checks;
- recommendations;
- review decision form.

## Важные технические требования

- Не смешивай LLM logic с API handlers.
- Все mock AI pieces должны быть за интерфейсами/services.
- Добавь README с инструкцией локального запуска.
- Добавь .env.example.
- Docker Compose должен поднимать backend, frontend, db, redis.
- Product logic должна быть расширяемой: позже добавим реальный OCR, vision, LLM и rules engine.

## Что не делать на первом этапе

- Не подключать реальные AI API.
- Не делать auth.
- Не делать видео.
- Не делать S3.
- Не делать production deploy.
- Не усложнять дизайн.
- Не писать юридические гарантии.
- Не делать финальное legal approval без human review.

## Definition of Done

Этап считается завершенным, если:

1. `docker compose up --build` поднимает приложение.
2. Backend `/health` возвращает ok.
3. Frontend открывается.
4. Можно создать creative.
5. Можно загрузить файл.
6. Можно запустить mock analysis.
7. Можно открыть report page.
8. В базе сохраняются creative, job, extracted content, checks, risk assessment, report.
9. README описывает запуск.
