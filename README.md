# Compliance Legal Preflight

Full-stack web-сервис для предварительной (preflight) legal/compliance-проверки
рекламных креативов перед размещением.

> ⚠️ Сервис **не заменяет юриста** и не выдает финального юридического заключения.
> Это **preflight / pre-check** инструмент: он помогает быстро выявлять очевидные
> риски, недостающие обязательные элементы и кейсы, которые нужно отправить на
> ручную юридическую проверку.

На текущем этапе анализ — **mock**: реальные OCR / Vision / LLM / S3 / auth не
подключены. Кодовая структура разделена на слои так, чтобы mock-компоненты можно
было заменить на реальные сервисы без переписывания API и UI.

---

## Что это / основной flow

```text
создать creative → загрузить изображение → запустить mock analysis → открыть report
```

Пользователь создает проверку (creative), загружает файл, запускает анализ.
Mock-пайплайн извлекает «содержимое», ищет claims, прогоняет legal checks,
считает risk/confidence, собирает отчет и решает, нужна ли ручная проверка.

---

## Технологический стек

| Слой       | Технологии                                                       |
| ---------- | --------------------------------------------------------------- |
| Backend    | Python, FastAPI, SQLAlchemy 2.0, Alembic, Pydantic, Uvicorn     |
| Frontend   | React, Vite, TypeScript, React Router, TanStack Query           |
| Хранилища  | PostgreSQL, Redis (зарезервирован), local file storage (MVP)    |
| Infra      | Docker Compose                                                  |

---

## Быстрый старт

Требуется установленный Docker (+ Docker Compose).

```bash
# 1. Подготовить переменные окружения
cp .env.example .env

# 2. Собрать и запустить весь стек
docker compose up --build
```

Compose поднимает 4 сервиса: `db`, `redis`, `backend`, `frontend`.
Backend дожидается готовности БД, прогоняет Alembic-миграции и стартует API.

### URL после запуска

| Что          | URL                              |
| ------------ | -------------------------------- |
| Frontend     | http://localhost:5173            |
| Backend API  | http://localhost:8000            |
| Swagger UI   | http://localhost:8000/docs       |
| Health       | http://localhost:8000/health     |
| PostgreSQL   | localhost:5432                   |
| Redis        | localhost:6379                   |

Проверка здоровья:

```bash
curl http://localhost:8000/health
# {"status":"ok","database":"ok"}
```

---

## User flow (как проверить)

1. Открыть http://localhost:5173.
2. **New check** → заполнить форму → **Create creative**.
3. На странице creative загрузить изображение (**Upload file**).
4. Нажать **Run analysis** (доступно после загрузки файла).
5. **Open report** → посмотреть risk score, confidence, human review,
   summary, extracted content, claims, legal checks, recommendations и markdown.
6. Внизу отчета сохранить **Review decision** — статус creative обновится.

То же самое можно сделать через API (см. `http://localhost:8000/docs`).

---

## Доступные API endpoints

```text
GET    /health

POST   /projects
GET    /projects
GET    /projects/{project_id}

POST   /creatives
GET    /creatives
GET    /creatives/{creative_id}
PATCH  /creatives/{creative_id}

POST   /creatives/{creative_id}/files          # multipart/form-data

POST   /creatives/{creative_id}/analyze
GET    /analysis-jobs/{analysis_job_id}

GET    /creatives/{creative_id}/extracted-content
GET    /creatives/{creative_id}/report

POST   /creatives/{creative_id}/review-decisions
```

---

## Структура репозитория

```text
.
├── backend
│   ├── app
│   │   ├── api          # HTTP endpoints (тонкие, без бизнес-логики)
│   │   ├── core         # config, database, exceptions, wait_for_db
│   │   ├── models       # SQLAlchemy ORM-модели
│   │   ├── schemas      # Pydantic request/response схемы
│   │   ├── services     # бизнес-логика (Project/Creative/File/Analysis/Review)
│   │   ├── storage      # абстракция файлового хранилища (LocalFileStorage)
│   │   ├── processing   # MockContentExtractor (заглушка OCR/Vision/LLM)
│   │   ├── rules        # MockRulesEngine (legal-проверки)
│   │   ├── scoring      # RiskScoringService (risk + confidence)
│   │   ├── reports      # ReportService (markdown + json payload)
│   │   └── main.py      # сборка FastAPI app, CORS, error handlers
│   ├── alembic          # миграции
│   ├── Dockerfile
│   └── requirements.txt / pyproject.toml
├── frontend
│   ├── src
│   │   ├── api          # fetch-клиент + TanStack Query hooks
│   │   ├── components   # Layout, RiskBadge, ConfidenceBadge, StatusBadge,
│   │   │                #   FileUploader, ClaimsList, LegalChecksTable,
│   │   │                #   ReviewDecisionForm
│   │   ├── pages        # Dashboard, CreateCreative, CreativeDetail, Report
│   │   ├── routes       # AppRoutes
│   │   ├── types        # типы API
│   │   └── styles       # глобальные стили
│   ├── Dockerfile
│   └── package.json
├── docs                 # продуктовая и техническая документация
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## Mock analysis pipeline

`POST /creatives/{id}/analyze` запускает `MockAnalysisService`, который
синхронно проходит шаги и сохраняет результат в БД:

```text
AnalysisJob (running)
  → ExtractedContent + DetectedClaim       (processing/mock_extractor.py)
  → LegalCheckResult                       (rules/mock_rules.py)
  → RiskAssessment (risk + confidence)     (scoring/risk_scoring.py)
  → Report (markdown + json)               (reports/report_builder.py)
  → AnalysisJob (completed)
  → Creative.status = analyzed | legal_review_required
```

Risk и confidence считаются раздельно. Risk-бэнды: `0–20 low`, `21–50 medium`,
`51–75 high`, `76–100 critical`. Human review требуется при high/critical риске,
при medium риске с низкой уверенностью или если правило явно его требует.

Каждый шаг изолирован в отдельном сервисе с фиксированными интерфейсами —
заменить mock на реальный OCR / Vision / LLM / rules engine можно точечно.

---

## Модели данных

`Project`, `Creative`, `CreativeFile`, `AnalysisJob`, `ExtractedContent`,
`DetectedClaim`, `LegalCheckResult`, `RiskAssessment`, `Report`, `ReviewDecision`.

Подробности — в [docs/04-data-model.md](docs/04-data-model.md), схема создается
миграцией [`backend/alembic/versions/0001_initial.py`](backend/alembic/versions/0001_initial.py).

---

## Локальная разработка без Docker

Backend:

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/compliance_preflight
alembic upgrade head
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm install
echo "VITE_API_BASE_URL=http://localhost:8000" > .env
npm run dev
```

---

## Чего пока нет (следующие этапы)

Не реализовано намеренно: реальные OCR / Vision / LLM, видео и лендинги,
S3-хранилище, auth и роли, внешние legal-БД, фоновые очереди (Celery/RQ через
Redis), автоматическое юридическое одобрение, production-деплой.

Документация по продукту и архитектуре — в каталоге [`docs/`](docs).
