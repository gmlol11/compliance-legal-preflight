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
│   │   ├── rules        # LegalRulesEngine + seed_rules (legal-проверки)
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
  → ExtractedContent      (mock_extractor.py / real OCR за USE_REAL_OCR)
  → DetectedClaim         (claim_extractor.py — rule-based, mock fallback)
  → LegalCheckResult      (rules/legal_rules_engine.py — seed-правила + claims)
  → RiskAssessment        (scoring/risk_scoring.py — risk + confidence)
  → Report                (reports/report_builder.py — markdown + json)
  → AnalysisJob (completed)
  → Creative.status = analyzed | legal_review_required
```

Risk и confidence считаются раздельно. Risk-бэнды: `0–20 low`, `21–50 medium`,
`51–75 high`, `76–100 critical`. Human review требуется при high/critical риске,
при medium риске с низкой уверенностью или если правило явно его требует.

Каждый шаг изолирован в отдельном сервисе с фиксированными интерфейсами —
заменить mock на реальный OCR / Vision / LLM / rules engine можно точечно.

---

## Реальный OCR (экспериментально)

Первый «реальный» шаг пайплайна — извлечение текста из загруженного изображения
через Tesseract (`RealImageContentExtractor`, Pillow + pytesseract).

Включается переменной окружения:

```bash
USE_REAL_OCR=true        # по умолчанию false
OCR_LANGUAGES=rus+eng    # используются языки, доступные в Tesseract
```

Поведение:

- `USE_REAL_OCR=false` (по умолчанию) — работает прежний mock-экстрактор,
  старый flow не меняется;
- `USE_REAL_OCR=true` + у creative есть загруженный файл — сервис открывает
  изображение (grayscale + upscale ×2 для мелкого текста) и прогоняет OCR;
- из OCR берутся `ocr_text`, `headlines`, `cta`, `legal_text` (простые
  эвристики по ключевым словам); claims / rules / risk / report пока остаются
  mock;
- при любой ошибке OCR (нет файла, битое изображение, нет бинаря tesseract,
  пустой результат) ошибка логируется и пайплайн **автоматически откатывается
  на mock** — анализ не падает.

OCR text отображается на report page в блоке **Extracted content**.

> ⚠️ Качество OCR, особенно на мелком legal/disclaimer-тексте, пока
> **экспериментальное**: распознавание и эвристики выделения CTA/legal могут
> ошибаться. Это вспомогательный сигнал, а не источник истины.

Docker-образ backend ставит `tesseract-ocr` с языковыми пакетами `eng` и `rus`.
Для локального запуска без Docker установите Tesseract отдельно
(`brew install tesseract tesseract-lang` / `apt-get install tesseract-ocr
tesseract-ocr-rus tesseract-ocr-eng`).

---

## Claim extraction

После извлечения текста (mock или OCR) пайплайн прогоняет
`RuleBasedClaimExtractor` ([processing/claim_extractor.py](backend/app/processing/claim_extractor.py))
по `ocr_text` и заменяет mock-claims на реальные, если что-то нашлось. Если
совпадений нет — остаются прежние mock-claims, старый flow не ломается.

> ℹ️ Это **rule-based MVP на ключевых словах и regex, а не LLM**. Разбор
> устойчив, детерминирован и объясним, но не понимает контекст и может
> ошибаться на формулировках вне словарей.

Поддерживаемые типы claims: `price`, `discount`, `promo`, `financial`,
`medical`, `guarantee`, `superiority`, `call_to_action`, `factual`, `other`.

Логика:

- текст разбивается на строки и предложения; каждый фрагмент классифицируется
  по словарям (один фрагмент может дать несколько claims), дубли убираются;
- `requires_evidence = true` для superiority / guarantee / financial / medical
  и для discount / price с числом; для CTA — `false`;
- `risk_level`: high для medical / financial / guarantee / superiority,
  medium для discount / price / promo, low для CTA / factual;
- `confidence`: 0.85 для совпадения по словарю, 0.65 для fallback `other`.

Найденные claims влияют на дальнейшие шаги (legal checks и risk score).

---

## Legal rules engine v1

Проверки выполняет structured `LegalRulesEngine`
([rules/legal_rules_engine.py](backend/app/rules/legal_rules_engine.py)),
который применяет декларативный seed-пак правил
([rules/seed_rules.py](backend/app/rules/seed_rules.py)). Это MVP-движок на
правилах (не LLM); прежний ad-hoc `mock_rules.py` оставлен как тонкий
compat-shim.

Каждое правило в seed-паке описано структурой `rule_id / title / category /
channels / trigger {claim_types, keywords, requires_channel} / severity /
human_review_default / message_template / recommendation_template`.

Движок принимает контекст creative, `ExtractedContent` и список claims и
возвращает `LegalCheckResult`-совместимые объекты. Стартовые правила:

| rule_id | как срабатывает |
| --- | --- |
| `ad_label_presence` | ищет «реклама» в тексте; `failed` для internet/social при отсутствии |
| `advertiser_info_presence` | ищет ООО/ИП/ИНН/ОГРН/рекламодатель |
| `erid_presence_for_internet` | только internet/social; `failed` при отсутствии `erid`/токена |
| `legal_text_presence` | наличие legal_text |
| `legal_text_readability` | по `readability_json` (high → passed, medium/low → potential_issue) |
| `superiority_claim_requires_evidence` | по claim_type `superiority` |
| `guarantee_claim_requires_evidence` | по claim_type `guarantee` |
| `promo_conditions_presence` | по claim_types `discount`/`promo`/`price` |
| `financial_claim_requires_review` | по `financial` → `human_review_required` |
| `medical_claim_requires_review` | по `medical` → `human_review_required` |

Проверки зависят от OCR-текста, канала и найденных claims, а не от жёсткого
набора. Если ничего специфичного не сработало, всегда остаются базовые
presence-проверки. В отчёте показываются `rule_id`, `title`, `message` и
`recommendation` каждой проверки.

**Risk score** ([scoring/risk_scoring.py](backend/app/scoring/risk_scoring.py))
использует `status` и `severity` проверок (human_review +20, failed +15,
potential_issue +10, плюс бонус за severity high/critical) и веса по типам
claims (financial +25, medical +30, guarantee/superiority +20,
discount/price/promo +10); итог ограничен 100.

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

Не реализовано намеренно: реальные Vision / LLM, видео и лендинги,
S3-хранилище, auth и роли, внешние legal-БД, фоновые очереди (Celery/RQ через
Redis), автоматическое юридическое одобрение, production-деплой. Реальный OCR
есть, но экспериментальный; claim extraction, legal checks и risk scoring —
rule-based (не LLM). LLM-слой для контекстного понимания claims и формулировок —
следующий шаг.

Документация по продукту и архитектуре — в каталоге [`docs/`](docs).

---

## Тесты backend

```bash
cd backend
pip install -r requirements-dev.txt
pytest
```

Покрывают эвристики OCR, устойчивость экстрактора к отсутствующему/битому файлу
и fallback на mock (включая поведение при `USE_REAL_OCR=false`). Бинарь
Tesseract для тестов не требуется.
