# Claude Code Bootstrap Prompt — Compliance Legal Preflight

Ты работаешь в новом пустом репозитории проекта `compliance-legal-preflight`.

Нужно создать первый рабочий каркас full-stack web-сервиса для предварительной legal/compliance-проверки рекламных креативов.

Сервис не заменяет юриста и не выдает финальное юридическое заключение. Это preflight/pre-check инструмент, который помогает быстро выявлять очевидные риски, недостающие обязательные элементы и кейсы, требующие ручной юридической проверки.

---

## 1. Главная задача

Создай монорепозиторий с backend, frontend, Docker Compose, базовыми моделями, upload flow и mock analysis pipeline.

На этом этапе НЕ подключай реальные OCR, Vision, LLM, S3, auth или внешние legal APIs.

Нужно получить рабочий каркас:

```text
создать creative → загрузить изображение → запустить mock analysis → открыть report page
```

---

## 2. Используй стек

### Backend

- Python
- FastAPI
- SQLAlchemy 2.0
- Alembic
- PostgreSQL
- Pydantic
- Uvicorn
- python-multipart для upload

### Frontend

- React
- Vite
- TypeScript
- React Router
- TanStack Query

### Infra

- Docker Compose
- PostgreSQL
- Redis
- local file storage for MVP

---

## 3. Создай структуру репозитория

```text
.
├── backend
│   ├── app
│   │   ├── api
│   │   ├── core
│   │   ├── models
│   │   ├── schemas
│   │   ├── services
│   │   ├── storage
│   │   ├── processing
│   │   ├── rules
│   │   ├── scoring
│   │   ├── reports
│   │   └── main.py
│   ├── alembic
│   ├── Dockerfile
│   └── pyproject.toml или requirements.txt
├── frontend
│   ├── src
│   │   ├── api
│   │   ├── components
│   │   ├── pages
│   │   ├── routes
│   │   ├── types
│   │   └── styles
│   ├── Dockerfile
│   └── package.json
├── docs
├── docker-compose.yml
├── .env.example
└── README.md
```

Если в репозитории уже есть `/docs`, не перетирай документацию.

---

## 4. Backend requirements

### 4.1. FastAPI

Создай FastAPI app.

Обязательные endpoints:

```text
GET /health
```

Response:

```json
{
  "status": "ok",
  "database": "ok"
}
```

---

### 4.2. Database models

Создай SQLAlchemy модели и Alembic migration.

#### Project

Поля:

- id UUID;
- title string;
- client_name nullable string;
- description nullable text;
- created_at datetime;
- updated_at datetime.

#### Creative

Поля:

- id UUID;
- project_id nullable FK;
- title string;
- creative_type string default `image`;
- channel string default `internet`;
- product_category string default `general`;
- audience string default `general`;
- status string default `draft`;
- context_json JSON default `{}`;
- created_at datetime;
- updated_at datetime.

#### CreativeFile

Поля:

- id UUID;
- creative_id FK;
- filename string;
- mime_type string;
- storage_path string;
- size_bytes integer;
- width nullable integer;
- height nullable integer;
- duration_seconds nullable float;
- created_at datetime.

#### AnalysisJob

Поля:

- id UUID;
- creative_id FK;
- status string;
- started_at nullable datetime;
- completed_at nullable datetime;
- error_message nullable text;
- pipeline_version string default `mock-v1`;
- created_at datetime.

#### ExtractedContent

Поля:

- id UUID;
- creative_id FK;
- analysis_job_id FK;
- ocr_text text;
- headlines JSON;
- cta JSON;
- legal_text nullable text;
- visual_description text;
- detected_objects JSON;
- brand_mentions JSON;
- readability_json JSON;
- confidence float;
- created_at datetime.

#### DetectedClaim

Поля:

- id UUID;
- creative_id FK;
- analysis_job_id FK;
- text text;
- claim_type string;
- requires_evidence boolean;
- evidence_found boolean;
- risk_level string;
- confidence float;
- created_at datetime.

#### LegalCheckResult

Поля:

- id UUID;
- creative_id FK;
- analysis_job_id FK;
- rule_id string;
- status string;
- severity string;
- confidence float;
- message text;
- recommendation text;
- evidence_json JSON;
- created_at datetime.

#### RiskAssessment

Поля:

- id UUID;
- creative_id FK;
- analysis_job_id FK;
- risk_score integer;
- risk_level string;
- confidence_score integer;
- human_review_required boolean;
- summary text;
- factors_json JSON;
- created_at datetime.

#### Report

Поля:

- id UUID;
- creative_id FK;
- analysis_job_id FK;
- markdown text;
- json_payload JSON;
- created_at datetime.

#### ReviewDecision

Поля:

- id UUID;
- creative_id FK;
- decision string;
- comment text;
- reviewer_name nullable string;
- created_at datetime.

---

### 4.3. Backend endpoints

Реализуй минимальные CRUD/API endpoints.

#### Projects

```text
POST /projects
GET /projects
GET /projects/{project_id}
```

#### Creatives

```text
POST /creatives
GET /creatives
GET /creatives/{creative_id}
PATCH /creatives/{creative_id}
```

#### Files

```text
POST /creatives/{creative_id}/files
```

Формат: `multipart/form-data`.

Сохраняй файл локально, например:

```text
/backend/storage/uploads/{creative_id}/{filename}
```

Сохраняй запись CreativeFile в БД.

После загрузки меняй статус Creative на `uploaded`.

#### Analysis

```text
POST /creatives/{creative_id}/analyze
GET /analysis-jobs/{analysis_job_id}
```

#### Results

```text
GET /creatives/{creative_id}/extracted-content
GET /creatives/{creative_id}/report
```

#### Review

```text
POST /creatives/{creative_id}/review-decisions
```

После review decision обновляй Creative.status:

- `approved`;
- `rejected`;
- `needs_changes`;
- `legal_review_required`.

---

## 5. Mock analysis requirements

При вызове:

```text
POST /creatives/{creative_id}/analyze
```

Сделай mock pipeline.

### Что должен сделать pipeline

1. Создать AnalysisJob со статусом `running`.
2. Создать ExtractedContent.
3. Создать несколько DetectedClaim.
4. Создать несколько LegalCheckResult.
5. Создать RiskAssessment.
6. Создать Report.
7. Обновить AnalysisJob на `completed`.
8. Обновить Creative.status:
   - `analyzed`, если human_review_required = false;
   - `legal_review_required`, если human_review_required = true.

### Mock ExtractedContent

Используй реалистичный пример:

```json
{
  "ocr_text": "Карта с кэшбэком до 30%. Оформите сегодня. Реклама. Подробные условия на сайте.",
  "headlines": ["Карта с кэшбэком до 30%"],
  "cta": ["Оформите сегодня"],
  "legal_text": "Подробные условия на сайте.",
  "visual_description": "Рекламный баннер финансового продукта с изображением банковской карты и CTA.",
  "detected_objects": ["bank_card", "money", "cta_button"],
  "brand_mentions": [],
  "readability_json": {
    "legal_present": true,
    "legal_readability": "medium",
    "issues": ["small_text"]
  },
  "confidence": 0.82
}
```

### Mock claims

Создай claims:

1. `Кэшбэк до 30%`
   - claim_type: `financial`
   - requires_evidence: true
   - evidence_found: false
   - risk_level: `medium`

2. `Оформите сегодня`
   - claim_type: `call_to_action`
   - requires_evidence: false
   - evidence_found: false
   - risk_level: `low`

### Mock LegalCheckResult

Создай проверки:

1. `ad_label_presence`
   - status: `passed`
   - severity: `medium`
   - message: `Обнаружена пометка "Реклама".`

2. `legal_text_readability`
   - status: `potential_issue`
   - severity: `medium`
   - message: `Legal/disclaimer обнаружен, но может быть недостаточно читаемым.`
   - recommendation: `Проверить размер, контрастность и длительность показа legal/disclaimer.`

3. `financial_claim_requires_review`
   - status: `human_review_required`
   - severity: `high`
   - message: `Обнаружено финансовое утверждение, требующее проверки условий и подтверждений.`
   - recommendation: `Перед размещением направить материал на ручную юридическую проверку.`

### Mock RiskAssessment

```json
{
  "risk_score": 62,
  "risk_level": "high",
  "confidence_score": 78,
  "human_review_required": true,
  "summary": "Креатив содержит финансовое предложение и claim о кэшбэке до 30%. Пометка рекламы обнаружена, legal присутствует, но есть риск недостаточной читаемости и требуется проверка условий предложения."
}
```

### Mock Report markdown

Собери человекочитаемый markdown-отчет с разделами:

```text
# Legal Preflight Report

## Итог
## Риск и уверенность
## Найденное содержимое
## Claims
## Legal/compliance checks
## Рекомендации
## Нужна ли ручная проверка
```

---

## 6. Frontend requirements

Сделай простой, аккуратный UI.

### Routes

```text
/                         Dashboard / checks list
/creatives/new            Create creative
/creatives/:id            Creative detail + upload + analyze
/creatives/:id/report     Report page
```

### Pages

#### Dashboard

Показывает список creatives:

- title;
- status;
- product_category;
- channel;
- created_at;
- link to detail/report.

#### CreateCreativePage

Форма:

- title;
- client/project optional;
- creative_type;
- channel;
- product_category;
- audience;
- context comment.

После создания перейти на `/creatives/:id`.

#### CreativeDetailPage

Показывает:

- metadata;
- upload form;
- uploaded file info;
- button `Run analysis`;
- job status;
- link to report if exists.

#### ReportPage

Показывает:

- risk badge;
- confidence badge;
- human_review_required;
- summary;
- extracted content;
- claims;
- legal checks;
- recommendations;
- markdown report;
- review decision form.

### Components

Создай минимум:

- Layout;
- RiskBadge;
- ConfidenceBadge;
- StatusBadge;
- FileUploader;
- LegalChecksTable;
- ClaimsList;
- ReviewDecisionForm.

---

## 7. API client

На frontend создай простой API client.

Base URL должен браться из env:

```text
VITE_API_BASE_URL=http://localhost:8000
```

---

## 8. Docker Compose

Создай `docker-compose.yml`, который поднимает:

- db;
- redis;
- backend;
- frontend.

Ожидаемые порты:

```text
frontend: 5173
backend: 8000
postgres: 5432
redis: 6379
```

Backend должен ждать БД или корректно ретраить подключение.

---

## 9. Environment

Создай `.env.example`.

Минимально:

```text
DATABASE_URL=postgresql+psycopg://postgres:postgres@db:5432/compliance_preflight
POSTGRES_DB=compliance_preflight
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
REDIS_URL=redis://redis:6379/0
UPLOAD_DIR=/app/storage/uploads
VITE_API_BASE_URL=http://localhost:8000
```

---

## 10. README

Создай или обнови корневой `README.md`.

README должен объяснять:

- что это за проект;
- как запустить;
- какие URL открыть;
- какие endpoints доступны;
- что mock analysis пока не реальный AI;
- что сервис не заменяет юриста.

---

## 11. Технические ограничения

Важно:

- Не смешивай API handlers и бизнес-логику.
- Mock analysis должен быть в отдельном service, например `MockAnalysisService`.
- Risk scoring должен быть отдельным service.
- Report generation должен быть отдельным service.
- File storage должен быть через отдельную abstraction/service.
- Все Pydantic schemas должны быть отдельно от SQLAlchemy models.
- Добавь CORS для frontend.
- Добавь базовую обработку ошибок: 404 creative not found, no file uploaded, analysis not found.

---

## 12. Что не делать сейчас

Не делай:

- auth;
- users/roles;
- real OCR;
- real LLM;
- real vision;
- video processing;
- S3;
- production deployment;
- external legal DB integrations;
- сложный дизайн;
- auto legal approval;
- claims that the system provides legal advice.

---

## 13. Acceptance criteria

Работа считается завершенной, если:

1. `docker compose up --build` запускает backend, frontend, db, redis.
2. `GET /health` возвращает:
   ```json
   {
     "status": "ok",
     "database": "ok"
   }
   ```
3. Frontend открывается на `http://localhost:5173`.
4. Можно создать creative.
5. Можно загрузить файл изображения.
6. Можно нажать `Run analysis`.
7. Mock analysis создает:
   - AnalysisJob;
   - ExtractedContent;
   - DetectedClaim;
   - LegalCheckResult;
   - RiskAssessment;
   - Report.
8. Можно открыть report page.
9. Report page показывает:
   - risk score;
   - confidence score;
   - human_review_required;
   - summary;
   - claims;
   - legal checks;
   - recommendations.
10. Можно сохранить review decision.
11. README содержит инструкции запуска.
12. Реальные AI/OCR интеграции не реализованы, но кодовая структура готова к их добавлению.

---

## 14. После реализации

В конце работы выведи отчет:

```text
Что создано
Как запустить
Какие endpoints доступны
Какие модели/миграции добавлены
Как проверить user flow
Что осталось на следующий этап
```
