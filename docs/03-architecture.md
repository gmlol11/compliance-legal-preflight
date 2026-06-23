# Architecture

## 1. Общая архитектура

Сервис строится как web-приложение с backend API, frontend UI, базой данных, файловым хранилищем и асинхронным processing pipeline.

## 2. Рекомендуемый стек

### Backend

- Python
- FastAPI
- SQLAlchemy 2.0
- Alembic
- PostgreSQL
- Pydantic
- Redis
- Celery / Dramatiq / RQ

### Frontend

- React
- Vite
- TypeScript
- React Router
- TanStack Query
- CSS Modules или Tailwind

### Storage

- PostgreSQL для данных;
- local storage для MVP;
- S3-compatible storage позже;
- Redis для очередей и статусов задач.

### AI / Processing

- OCR;
- vision model;
- LLM structured extraction;
- rules engine;
- risk scoring;
- report generation.

## 3. Основной pipeline

```text
Upload Creative
  ↓
File Storage
  ↓
Analysis Job
  ↓
Content Extraction
  ├─ OCR
  ├─ Vision
  └─ Metadata
  ↓
Creative Understanding
  ├─ category classification
  ├─ claim extraction
  ├─ risky element detection
  └─ legal/disclaimer detection
  ↓
Legal Rule Matching
  ↓
Legal Check Results
  ↓
Risk Scoring
  ↓
Report
  ↓
Human Review if needed
```

## 4. Модули backend

### app/api

HTTP endpoints.

### app/models

SQLAlchemy models.

### app/schemas

Pydantic request/response schemas.

### app/services

Business logic.

### app/processing

OCR, vision, LLM and analysis pipeline.

### app/rules

Legal rule engine.

### app/scoring

Risk and confidence scoring.

### app/prompts

Prompt templates.

### app/storage

File storage abstraction.

### app/reports

Report assembly and export.

## 5. Frontend modules

### pages

- ChecksListPage
- CreateCheckPage
- CreativeUploadPage
- AnalysisPage
- ReportPage

### components

- FileUploader
- ContextForm
- RiskBadge
- ConfidenceBadge
- ExtractedContentPanel
- ClaimsList
- LegalChecksTable
- RecommendationsPanel
- HumanReviewPanel

## 6. Принцип: LLM не судья

LLM не должен напрямую решать "законно/незаконно".

Правильное разделение:

- OCR/Vision извлекает факты;
- LLM помогает структурировать факты и объяснять спорные зоны;
- rules engine применяет формальные правила;
- scoring engine считает риск;
- human review принимает финальное решение в спорных случаях.

## 7. Версионирование

Нужно версионировать:

- legal rules;
- prompts;
- model name/provider;
- analysis result;
- report;
- user decisions.

Это важно, потому что юридическая база и модели меняются.
