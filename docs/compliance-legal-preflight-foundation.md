# Compliance Legal Preflight — база проекта

**Версия:** 0.1  
**Дата:** 2026-06-23  
**Рабочее название сервиса:** Compliance Legal Preflight / Legal Creative Checker  
**Назначение документа:** базовая продуктовая, архитектурная и техническая рамка для создания сервиса юридической preflight-проверки рекламных креативов через связку ChatGPT → Claude Code → Codex.

---

## 0. Короткое резюме

Compliance Legal Preflight — сервис предварительной юридической проверки рекламных креативов перед размещением.

Пользователь загружает рекламный материал: баннер, изображение, видео, пост, скрин лендинга или набор креативов. Сервис анализирует содержание, извлекает текст и визуальные элементы, определяет категорию рекламы, сопоставляет материал с применимыми требованиями закона о рекламе, внутренними чек-листами и правилами площадок, после чего формирует риск-отчет.

Сервис не заменяет юриста и не выдает финальное юридическое заключение. Его задача — автоматизировать первичный pre-check, находить очевидные нарушения, подсвечивать спорные зоны и маршрутизировать рискованные материалы на ручную юридическую проверку.

---

## 1. Проблема

Рекламные агентства регулярно готовят большое количество креативов: баннеры, видео, лендинги, посты, сторис, спецпроекты, performance-материалы.

Перед размещением эти материалы нужно проверять на соответствие:

- закону о рекламе;
- отраслевым требованиям;
- требованиям к интернет-рекламе и маркировке;
- требованиям площадок;
- внутренним правилам агентства и клиента;
- правилам использования legal/disclaimer;
- требованиям к подтверждению claims;
- ограничениям для отдельных категорий товаров и услуг.

Сейчас такая проверка часто выполняется вручную:

- аккаунтами;
- продюсерами;
- юристами;
- compliance-специалистами;
- медиапланерами;
- клиентскими командами.

Это создает несколько проблем:

1. **Долго.** Юристы становятся узким местом.
2. **Дорого.** Много времени уходит на повторяющиеся формальные проверки.
3. **Нестабильно.** Разные специалисты могут по-разному оценивать один и тот же риск.
4. **Поздно.** Ошибки часто находятся уже перед размещением.
5. **Непрозрачно.** Нет единой истории проверок и решений.
6. **Рискованно.** Часть нарушений может проходить незамеченной.

---

## 2. Цель продукта

Создать сервис, который позволяет быстро провести предварительную legal/compliance-проверку рекламного креатива и получить структурированный отчет:

- что обнаружено на креативе;
- какая категория рекламы определена;
- какие нормы и чек-листы применимы;
- какие элементы отсутствуют или вызывают риск;
- какие утверждения требуют подтверждения;
- насколько читаем legal/disclaimer;
- какой общий риск;
- насколько система уверена в оценке;
- нужно ли отправлять материал юристу.

---

## 3. Неправильная и правильная постановка задачи

### Неправильно

> Сделать AI-сервис, который проверяет креатив на законность.

Такой подход опасен, потому что юридическая оценка зависит от контекста, категории продукта, канала размещения, фактических условий кампании, подтверждающих документов и актуальной практики регулятора.

### Правильно

> Сделать сервис автоматизированной предварительной проверки рекламных материалов, который выявляет юридические и compliance-риски, оценивает уверенность анализа и направляет спорные случаи на ручную проверку.

---

## 4. Продуктовая формулировка

**Compliance Legal Preflight** — сервис автоматизированной предварительной проверки рекламных креативов.

Он анализирует изображение, видео и текстовые элементы креатива, определяет категорию объекта рекламирования, сопоставляет материал с применимыми требованиями рекламного законодательства, внутренними правилами и чек-листами, после чего формирует риск-отчет: найденные проблемы, спорные зоны, уровень риска, уверенность оценки и рекомендации по доработке или передаче на ручную юридическую проверку.

---

## 5. Юридическая рамка

На первом этапе сервис ориентируется на рекламные материалы для размещения в РФ.

Основной нормативный слой:

- Федеральный закон № 38-ФЗ «О рекламе»;
- общие требования к рекламе;
- требования к рекламе в интернете;
- требования к отдельным категориям товаров и услуг;
- требования к обязательным предупреждениям, legal/disclaimer;
- требования к раскрытию существенных условий;
- требования к маркировке интернет-рекламы;
- внутренние чек-листы агентства/клиента.

Важно: юридическая база должна быть версионируемой. Каждый отчет должен хранить дату проверки и версию набора правил, по которому проводился анализ.

---

## 6. Ключевое ограничение

Сервис не должен формулировать выводы в стиле:

- «законно»;
- «незаконно»;
- «нарушает закон»;
- «гарантированно можно размещать».

Предпочтительные формулировки:

- «низкий риск»;
- «средний риск»;
- «высокий риск»;
- «потенциальное несоответствие»;
- «требуется подтверждение»;
- «требуется ручная юридическая проверка»;
- «недостаточно информации»;
- «обнаружен фактор риска».

---

## 7. Целевые пользователи

### 7.1. Аккаунт-менеджер

Проверяет материалы перед отправкой клиенту или в размещение.

Потребности:

- быстро понять, есть ли очевидные проблемы;
- получить список правок;
- не ждать юриста по простым случаям;
- иметь понятный отчет для клиента/команды.

### 7.2. Креативная команда

Проверяет идеи и макеты до финального продакшена.

Потребности:

- понять, какие формулировки рискованные;
- увидеть, где не хватает legal;
- проверить визуальные риски;
- быстро исправить макет.

### 7.3. Юрист / compliance-специалист

Получает на ручную проверку только спорные или высокорисковые материалы.

Потребности:

- видеть уже извлеченные claims;
- видеть применимые нормы;
- видеть аргументацию AI;
- быстро принять решение;
- оставить комментарий;
- сформировать базу кейсов.

### 7.4. Project / Production manager

Контролирует статусы проверки по кампании.

Потребности:

- видеть список креативов;
- видеть статус каждого;
- понимать, что блокирует запуск;
- отслеживать историю решений.

---

## 8. Основной user flow

```text
1. Пользователь создает проверку или проект.
2. Загружает креатив: изображение, видео, PDF, архив или скриншот.
3. Указывает контекст:
   - канал размещения;
   - площадка;
   - категория продукта;
   - клиент/бренд;
   - целевая аудитория;
   - география;
   - наличие акции/скидки/розыгрыша;
   - наличие документов/условий.
4. Сервис запускает анализ.
5. OCR извлекает видимый текст.
6. Vision-модель описывает визуальные элементы.
7. Для видео извлекаются кадры и аудиотранскрипт.
8. AI-модуль извлекает claims, CTA, legal, risky elements.
9. Сервис классифицирует объект рекламирования.
10. Rules Engine подбирает применимые проверки.
11. Проверяются обязательные элементы.
12. Risk Engine считает риск и уверенность.
13. Пользователь получает отчет.
14. При необходимости материал отправляется на ручную проверку юристу.
15. Решение юриста сохраняется в истории и может использоваться для улучшения правил.
```

---

## 9. Контекст, который должен указывать пользователь

Юридическая проверка без контекста будет слишком неточной. Поэтому при загрузке креатива нужно собирать минимальные входные данные.

### Обязательные поля MVP

```json
{
  "creative_type": "image",
  "placement_channel": "internet",
  "product_category_hint": "financial_services",
  "target_audience": "general",
  "country": "RU",
  "has_promo_or_discount": true
}
```

### Желательные поля

```json
{
  "brand": "string",
  "client": "string",
  "platform": "vk / yandex / outdoor / tv / other",
  "campaign_name": "string",
  "landing_url": "string",
  "placement_start_date": "date",
  "requires_erid": true,
  "supporting_documents_uploaded": false
}
```

### Почему это важно

Один и тот же креатив может иметь разный риск в зависимости от:

- категории товара;
- канала размещения;
- аудитории;
- наличия акции;
- наличия подтверждающих документов;
- того, является ли материал интернет-рекламой;
- того, содержит ли он утверждения о цене, доходности, лечении, преимуществе, гарантии.

---

## 10. MVP scope

### 10.1. Что входит в MVP

MVP должен быть сфокусирован на статичных креативах.

Входит:

- создание проекта/проверки;
- загрузка изображения;
- хранение файла;
- OCR текста;
- vision-анализ изображения;
- извлечение заголовков, CTA, legal, claims;
- определение категории рекламы;
- проверка по базовым rules;
- риск-скоринг;
- confidence score;
- отчет;
- история проверок;
- ручной статус проверки;
- mock/реальный LLM pipeline через OpenAI-compatible API;
- базовый UI для загрузки и просмотра отчета.

### 10.2. Что не входит в MVP

Не входит:

- полноценная юридическая гарантия;
- видео;
- лендинги с краулингом;
- интеграции с ОРД;
- интеграции с рекламными кабинетами;
- автоматическая отправка в размещение;
- полноценный кабинет юриста;
- обучение модели на решениях юристов;
- проверка всех отраслей;
- проверка авторских прав;
- проверка товарных знаков;
- проверка персональных данных;
- проверка договоров и оферт.

---

## 11. Категории MVP

Начальные категории:

```text
general
promo_discount
financial_services
medicine
bad
cosmetics
education
real_estate
food
children_or_family
```

Категории повышенного риска:

```text
financial_services
medicine
bad
alcohol
tobacco_or_nicotine
gambling_or_betting
weapons
children_targeting
political_or_social
crypto_or_investments
```

В MVP можно поддерживать не все категории полностью, но важно уметь распознавать высокорисковые признаки и отправлять такие материалы на ручную проверку.

---

## 12. Типы проверок

### 12.1. Детерминированные проверки

Проверяются алгоритмически:

- есть ли пометка «реклама»;
- есть ли erid;
- есть ли сведения о рекламодателе;
- есть ли legal/disclaimer;
- найден ли текст обязательного предупреждения;
- есть ли сроки акции;
- есть ли условия акции;
- есть ли ссылка на полные правила;
- виден ли legal;
- достаточно ли крупный legal;
- достаточно ли контрастный legal.

### 12.2. Семантические проверки

Проверяются через LLM/Vision:

- есть ли обещание гарантированного результата;
- есть ли утверждение о превосходстве;
- есть ли сравнение с конкурентами;
- есть ли медицинский claim;
- есть ли финансовый claim;
- есть ли claim о доходности;
- есть ли «до/после»;
- создает ли визуал впечатление результата;
- используется ли образ врача;
- используется ли ребенок;
- создается ли ощущение срочности/давления;
- есть ли потенциальное введение в заблуждение.

### 12.3. Проверки с внешним подтверждением

Сервис не может подтвердить факт без документов. Он должен требовать доказательства:

- claim «№1»;
- claim «лучший»;
- claim «самый выгодный»;
- claim «0%»;
- claim «бесплатно»;
- claim «гарантированный доход»;
- claim «лечит»;
- claim «клинически доказано»;
- claim «одобрено экспертами»;
- claim «официальный партнер»;
- claim «скидка до X%».

### 12.4. Проверки, требующие юриста

По умолчанию должны уходить на ручную проверку:

- медицина;
- БАД;
- финансы;
- инвестиции;
- недвижимость;
- алкоголь;
- ставки/азартные игры;
- несовершеннолетние;
- спорное сравнение с конкурентами;
- использование образов известных людей;
- социально чувствительные темы;
- политический или околополитический контент;
- материалы с низкой уверенностью распознавания.

---

## 13. Архитектурный принцип

LLM не является финальным судьей.

Правильная схема:

```text
OCR / Vision / STT
        ↓
Structured extraction
        ↓
Category classification
        ↓
Rules Engine
        ↓
LLM explanation
        ↓
Risk Scoring
        ↓
Human Review
```

LLM помогает:

- распознавать смысл;
- извлекать claims;
- классифицировать категорию;
- объяснять риски;
- формировать отчет.

Rules Engine отвечает за:

- применимость проверок;
- обязательные элементы;
- статусы rule checks;
- скоринг;
- воспроизводимость результата.

---

## 14. Технический стек

Рекомендуемый стек основан на уже знакомом подходе FastAPI + React.

### Backend

```text
Python 3.12+
FastAPI
SQLAlchemy 2.0
Alembic
Pydantic v2
PostgreSQL
Redis
Celery / RQ / Dramatiq
OpenAI-compatible LLM API
```

### Frontend

```text
React
Vite
TypeScript
React Router
TanStack Query
CSS modules / Tailwind
```

### Storage

```text
PostgreSQL — сущности, результаты, правила, отчеты
S3-compatible storage / local storage — файлы креативов
Redis — очередь задач и статусы обработки
```

### Processing

```text
OCR
Vision model
Speech-to-text for future video
Frame extraction for future video
Rule matching
Risk scoring
Report generation
```

### DevOps

```text
Docker Compose
.env.example
health checks
backend tests
frontend tests
seed data
```

---

## 15. Предлагаемая структура репозитория

```text
compliance-legal-preflight/
  backend/
    app/
      api/
      core/
      db/
      models/
      schemas/
      services/
      workers/
      prompts/
      legal_rules/
      tests/
    alembic/
    pyproject.toml
    Dockerfile
  frontend/
    src/
      api/
      components/
      pages/
      routes/
      types/
      styles/
    package.json
    Dockerfile
  docs/
    00-project-foundation.md
    01-product-brief.md
    02-mvp-scope.md
    03-architecture.md
    04-data-model.md
    05-ai-pipeline.md
    06-legal-rules-model.md
    07-risk-scoring.md
    08-api-contract.md
    09-implementation-plan.md
    adr/
      0001-stack.md
      0002-rules-engine-vs-rag.md
      0003-human-review.md
  docker-compose.yml
  .env.example
  README.md
```

---

## 16. Основные backend-модули

```text
app/api
REST endpoints.

app/models
SQLAlchemy models.

app/schemas
Pydantic schemas.

app/services/file_storage_service.py
Сохранение и получение файлов.

app/services/ocr_service.py
OCR изображения.

app/services/vision_service.py
Vision-анализ.

app/services/claim_extraction_service.py
Извлечение рекламных утверждений.

app/services/category_service.py
Классификация объекта рекламирования.

app/services/legal_rule_service.py
Подбор применимых правил.

app/services/legal_check_service.py
Выполнение проверок.

app/services/risk_scoring_service.py
Расчет риска и уверенности.

app/services/report_service.py
Сборка итогового отчета.

app/workers/analysis_worker.py
Асинхронный pipeline анализа.
```

---

## 17. Основные frontend-экраны

### 17.1. Dashboard

Список проектов/проверок.

Поля:

- название;
- дата;
- клиент;
- количество креативов;
- максимальный риск;
- статус.

### 17.2. New Check

Форма загрузки креатива.

Поля:

- файл;
- название;
- категория;
- канал;
- площадка;
- аудитория;
- есть ли акция;
- комментарий.

### 17.3. Analysis Status

Экран обработки.

Шаги:

- файл загружен;
- OCR;
- vision;
- claims;
- legal rules;
- scoring;
- report.

### 17.4. Report

Итоговый отчет:

- общий статус;
- risk score;
- confidence;
- detected content;
- claims;
- legal checks;
- issues;
- recommendations;
- human review required.

### 17.5. Review

Минимальный ручной статус:

- approved;
- needs changes;
- legal review;
- rejected;
- comment.

---

## 18. Модель данных

### 18.1. Project

```json
{
  "id": "uuid",
  "title": "string",
  "client_name": "string",
  "campaign_name": "string",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

### 18.2. Creative

```json
{
  "id": "uuid",
  "project_id": "uuid",
  "title": "string",
  "creative_type": "image",
  "placement_channel": "internet",
  "platform": "string",
  "product_category_hint": "financial_services",
  "detected_product_category": "financial_services",
  "target_audience": "general",
  "country": "RU",
  "status": "uploaded | processing | analyzed | failed | needs_review",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

### 18.3. CreativeFile

```json
{
  "id": "uuid",
  "creative_id": "uuid",
  "file_name": "string",
  "mime_type": "image/png",
  "storage_path": "string",
  "file_size": 123456,
  "width": 1200,
  "height": 628,
  "duration_seconds": null,
  "created_at": "datetime"
}
```

### 18.4. AnalysisJob

```json
{
  "id": "uuid",
  "creative_id": "uuid",
  "status": "queued | running | completed | failed",
  "current_step": "ocr",
  "error_message": null,
  "started_at": "datetime",
  "finished_at": "datetime"
}
```

### 18.5. ExtractedContent

```json
{
  "id": "uuid",
  "creative_id": "uuid",
  "ocr_text": "string",
  "headlines": ["string"],
  "cta": ["string"],
  "legal_text": "string",
  "visual_description": "string",
  "detected_objects": ["money", "bank_card"],
  "detected_people": {
    "has_people": true,
    "has_children": false,
    "has_medical_personnel": false
  },
  "unreadable_text_areas": ["bottom_right"],
  "ocr_confidence": 0.86,
  "vision_confidence": 0.82,
  "created_at": "datetime"
}
```

### 18.6. DetectedClaim

```json
{
  "id": "uuid",
  "creative_id": "uuid",
  "text": "Кредит под 0%",
  "claim_type": "price_claim",
  "requires_evidence": true,
  "evidence_found": false,
  "risk_level": "high",
  "confidence": 0.91
}
```

### 18.7. LegalRule

```json
{
  "id": "uuid",
  "rule_id": "financial_services_essential_terms",
  "title": "Раскрытие существенных условий финансовой услуги",
  "category": "financial_services",
  "channel": ["internet", "outdoor", "print"],
  "source_law": "38-ФЗ О рекламе",
  "source_article": "28",
  "trigger_json": {},
  "requirements_json": {},
  "severity": "high",
  "human_review_default": true,
  "is_active": true,
  "version": "2026-06-23"
}
```

### 18.8. LegalCheckResult

```json
{
  "id": "uuid",
  "creative_id": "uuid",
  "rule_id": "financial_services_essential_terms",
  "status": "passed | failed | potential_issue | not_applicable | not_enough_information | human_review_required",
  "severity": "high",
  "confidence": 0.76,
  "message": "Обнаружено условие '0%', но не обнаружены остальные существенные условия.",
  "recommendation": "Добавить условия предложения или ссылку на полные условия.",
  "evidence_json": {}
}
```

### 18.9. RiskAssessment

```json
{
  "id": "uuid",
  "creative_id": "uuid",
  "risk_score": 78,
  "risk_level": "high",
  "confidence": 0.68,
  "human_review_required": true,
  "summary": "Креатив содержит финансовое обещание и требует ручной проверки.",
  "created_at": "datetime"
}
```

### 18.10. Report

```json
{
  "id": "uuid",
  "creative_id": "uuid",
  "status": "needs_legal_review",
  "report_json": {},
  "report_markdown": "string",
  "created_at": "datetime"
}
```

### 18.11. ReviewDecision

```json
{
  "id": "uuid",
  "creative_id": "uuid",
  "decision": "approved | needs_changes | rejected | legal_review",
  "comment": "string",
  "reviewer_name": "string",
  "created_at": "datetime"
}
```

---

## 19. Legal Rules Model

Правила должны храниться структурированно.

Пример:

```json
{
  "rule_id": "internet_ad_labeling_required",
  "title": "Маркировка интернет-рекламы",
  "source": {
    "law": "38-ФЗ О рекламе",
    "article": "18.1"
  },
  "scope": {
    "channels": ["internet"],
    "categories": ["any"]
  },
  "trigger": {
    "placement_channel": "internet"
  },
  "requirements": [
    {
      "type": "required_text_or_metadata",
      "field": "ad_label",
      "description": "Наличие признака рекламной маркировки"
    },
    {
      "type": "required_text_or_metadata",
      "field": "advertiser_info",
      "description": "Сведения о рекламодателе"
    },
    {
      "type": "required_text_or_metadata",
      "field": "erid",
      "description": "Идентификатор интернет-рекламы, если применимо"
    }
  ],
  "severity": "high",
  "risk_points": 25,
  "human_review_default": false
}
```

---

## 20. Статусы проверки rules

```text
passed
failed
potential_issue
not_applicable
not_enough_information
human_review_required
```

### passed

Правило применимо, обязательный элемент найден.

### failed

Правило применимо, обязательный элемент не найден.

### potential_issue

Есть риск, но нельзя сделать уверенный вывод.

### not_applicable

Правило не применимо.

### not_enough_information

Недостаточно входных данных.

### human_review_required

Нужна ручная проверка.

---

## 21. Risk scoring

Risk и confidence считаются отдельно.

### 21.1. Risk score

Шкала:

```text
0–20    low
21–50   medium
51–75   high
76–100  critical
```

### 21.2. Базовая формула

```text
risk_score =
  category_base_risk
  + failed_rule_points
  + potential_issue_points
  + missing_required_elements_points
  + claim_risk_points
  + low_readability_points
  + low_confidence_penalty
```

### 21.3. Пример весов

```text
regulated_category_detected: +20
high_risk_category_detected: +35
missing_ad_label: +20
missing_erid_if_required: +25
missing_advertiser_info: +20
missing_legal: +25
low_legal_readability: +10
superiority_claim_without_evidence: +20
guarantee_claim: +25
medical_claim: +30
financial_claim: +25
promo_without_terms: +20
children_detected: +15
medical_person_detected: +20
low_category_confidence: +10
low_ocr_confidence: +10
```

### 21.4. Confidence score

```text
confidence =
  OCR confidence
  × vision confidence
  × category confidence
  × context completeness
  × rule applicability confidence
```

На практике можно считать как взвешенную сумму:

```text
confidence =
  0.25 * ocr_confidence
  + 0.25 * vision_confidence
  + 0.25 * category_confidence
  + 0.15 * context_completeness
  + 0.10 * rule_confidence
```

### 21.5. Маршрутизация

```text
low risk + high confidence → likely_ok
medium risk → needs_changes
high risk + high confidence → needs_changes_or_reject
high risk + low confidence → legal_review_required
critical risk → legal_review_required
low confidence alone → legal_review_required_or_more_info
```

---

## 22. AI pipeline

### 22.1. Step 1 — OCR

Вход:

- файл изображения.

Выход:

```json
{
  "visible_text": "string",
  "text_blocks": [
    {
      "text": "string",
      "bbox": [0, 0, 100, 100],
      "confidence": 0.9,
      "font_size_estimate": "small | medium | large",
      "contrast_estimate": "low | medium | high"
    }
  ],
  "overall_confidence": 0.87
}
```

### 22.2. Step 2 — Vision analysis

Задача: описать только то, что видно.

Выход:

```json
{
  "visual_description": "string",
  "objects": ["string"],
  "people": {
    "has_people": true,
    "has_children": false,
    "has_medical_personnel": false
  },
  "sensitive_visual_elements": [
    "money",
    "bank_card"
  ],
  "product_guess": "credit card",
  "brand_mentions": ["string"],
  "confidence": 0.82
}
```

### 22.3. Step 3 — Creative understanding

Объединяет OCR + Vision + context.

Выход:

```json
{
  "primary_category": "financial_services",
  "secondary_categories": ["promo_discount"],
  "category_confidence": 0.86,
  "detected_claims": [],
  "detected_legal": {},
  "risky_elements": [],
  "uncertainty_reasons": []
}
```

### 22.4. Step 4 — Claim extraction

Типы claims:

```text
factual_claim
superiority_claim
guarantee_claim
price_claim
discount_claim
medical_claim
financial_claim
comparative_claim
income_claim
safety_claim
social_proof_claim
cta
```

### 22.5. Step 5 — Rule matching

Подбирает правила по:

- channel;
- category;
- claim types;
- risky visual elements;
- target audience;
- promo flag;
- internet placement flag.

### 22.6. Step 6 — Legal checks

Выполняет правила:

- passed;
- failed;
- potential_issue;
- not_enough_information;
- human_review_required.

### 22.7. Step 7 — Risk scoring

Считает:

- risk_score;
- risk_level;
- confidence;
- human_review_required.

### 22.8. Step 8 — Report generation

Формирует отчет для пользователя.

---

## 23. Промпты

### 23.1. Vision extraction prompt

```text
Ты анализируешь рекламный креатив.

Задача:
Опиши только то, что видно на изображении.
Не делай юридических выводов.
Не оценивай законность.
Не додумывай то, чего нет на изображении.

Верни строго JSON:

{
  "visible_text": [],
  "headlines": [],
  "cta": [],
  "legal_text_candidates": [],
  "brand_mentions": [],
  "product_mentions": [],
  "people": {
    "has_people": false,
    "has_children": false,
    "has_medical_personnel": false,
    "description": ""
  },
  "objects": [],
  "sensitive_visual_elements": [],
  "unreadable_areas": [],
  "visual_description": "",
  "confidence": 0.0
}
```

### 23.2. Claim extraction prompt

```text
Ты анализируешь текст рекламного креатива.

Задача:
Извлеки рекламные утверждения.
Не делай юридических выводов.
Не придумывай claims.

Для каждого утверждения определи:
- исходный текст;
- тип claim;
- требует ли claim подтверждения;
- почему может требовать подтверждения;
- уверенность.

Типы claims:
- factual_claim
- superiority_claim
- guarantee_claim
- price_claim
- discount_claim
- medical_claim
- financial_claim
- comparative_claim
- income_claim
- safety_claim
- social_proof_claim
- cta

Верни строго JSON.
```

### 23.3. Category classification prompt

```text
Ты классифицируешь объект рекламирования.

Вход:
- текст креатива;
- описание визуала;
- контекст пользователя.

Задача:
Определи основную и дополнительные категории.
Укажи уверенность и причины.
Если данных недостаточно, явно укажи неопределенность.

Категории:
- general
- promo_discount
- financial_services
- medicine
- bad
- cosmetics
- education
- real_estate
- food
- children_or_family
- alcohol
- gambling_or_betting
- tobacco_or_nicotine
- crypto_or_investments
- unknown

Верни строго JSON.
```

### 23.4. Legal reasoning prompt

```text
Ты помогаешь объяснить результаты автоматической compliance-проверки рекламного креатива.

Важно:
- Не выдавай финальное юридическое заключение.
- Не утверждай категорично, что закон нарушен.
- Не придумывай нормы.
- Используй только переданные правила и результаты проверок.
- Если данных недостаточно, так и напиши.

Статусы:
- passed
- failed
- potential_issue
- not_enough_information
- human_review_required

Собери объяснение:
- что найдено;
- почему это риск;
- что нужно исправить;
- что нужно проверить вручную.
```

### 23.5. Report generation prompt

```text
Собери понятный отчет по preflight-проверке рекламного креатива.

Аудитория отчета:
- аккаунт-менеджер;
- креативная команда;
- юрист.

Структура:
1. Итоговая оценка
2. Risk score и confidence
3. Что обнаружено на креативе
4. Категория рекламы
5. Найденные claims
6. Применимые проверки
7. Проблемы
8. Рекомендации
9. Что нужно проверить вручную
10. Ограничение ответственности

Не используй формулировки:
- законно
- незаконно
- гарантированно можно размещать

Используй:
- низкий риск
- средний риск
- высокий риск
- потенциальное несоответствие
- требуется ручная проверка
```

---

## 24. API contract MVP

### 24.1. Health

```http
GET /health
```

Response:

```json
{
  "status": "ok",
  "database": "ok"
}
```

### 24.2. Create project

```http
POST /projects
```

Request:

```json
{
  "title": "Campaign name",
  "client_name": "Client",
  "campaign_name": "Summer promo"
}
```

### 24.3. List projects

```http
GET /projects
```

### 24.4. Create creative

```http
POST /creatives
```

Request:

```json
{
  "project_id": "uuid",
  "title": "Banner 1200x628",
  "creative_type": "image",
  "placement_channel": "internet",
  "platform": "vk",
  "product_category_hint": "financial_services",
  "target_audience": "general",
  "country": "RU",
  "has_promo_or_discount": true
}
```

### 24.5. Upload file

```http
POST /creatives/{creative_id}/file
```

Multipart form-data.

### 24.6. Start analysis

```http
POST /creatives/{creative_id}/analyze
```

Response:

```json
{
  "analysis_job_id": "uuid",
  "status": "queued"
}
```

### 24.7. Get analysis job

```http
GET /analysis-jobs/{job_id}
```

### 24.8. Get report

```http
GET /creatives/{creative_id}/report
```

### 24.9. Create review decision

```http
POST /creatives/{creative_id}/review
```

Request:

```json
{
  "decision": "needs_changes",
  "comment": "Добавить условия акции и увеличить legal.",
  "reviewer_name": "string"
}
```

---

## 25. Формат итогового отчета

```json
{
  "creative_id": "uuid",
  "overall_status": "needs_legal_review",
  "risk_score": 78,
  "risk_level": "high",
  "confidence": 0.68,
  "human_review_required": true,
  "summary": "Креатив содержит финансовое утверждение и условия акции, но не содержит достаточного раскрытия условий.",
  "detected_content": {
    "headlines": ["Кредит под 0% уже сегодня"],
    "cta": ["Оформить"],
    "legal_text_detected": true,
    "legal_readability": "low",
    "visual_elements": ["bank_card", "money"]
  },
  "category": {
    "primary": "financial_services",
    "secondary": ["promo_discount"],
    "confidence": 0.86
  },
  "claims": [
    {
      "text": "Кредит под 0%",
      "type": "price_claim",
      "requires_evidence": true,
      "risk_level": "high"
    }
  ],
  "checks": [
    {
      "rule_id": "financial_services_essential_terms",
      "status": "potential_issue",
      "severity": "high",
      "message": "Обнаружено условие, влияющее на стоимость финансовой услуги, но не обнаружены остальные условия."
    }
  ],
  "issues": [
    {
      "severity": "high",
      "type": "missing_conditions",
      "message": "Не обнаружены полные условия предложения."
    }
  ],
  "recommendations": [
    "Добавить полные условия предложения или ссылку на них.",
    "Увеличить legal и повысить контрастность.",
    "Перед размещением направить материал юристу."
  ],
  "disclaimer": "Отчет является автоматизированной предварительной оценкой риска и не является юридическим заключением."
}
```

---

## 26. Дизайн MVP-интерфейса

Стиль можно сделать близким к B2B SaaS:

- чистый светлый интерфейс;
- карточки;
- risk badges;
- progress pipeline;
- отчет в виде structured cards;
- цветовая шкала риска;
- отдельный блок «Нужна ручная проверка».

### Risk badges

```text
Low risk — зеленый
Medium risk — желтый
High risk — оранжевый/красный
Critical risk — красный
```

### Статусы

```text
Uploaded
Processing
Analyzed
Needs changes
Needs legal review
Approved
Rejected
Failed
```

---

## 27. Roadmap

### Этап 0 — Project foundation

Результат:

- документация;
- архитектурные решения;
- MVP scope;
- implementation plan;
- стартовый промпт для Claude Code.

### Этап 1 — App skeleton

Результат:

- backend FastAPI;
- frontend React/Vite/TS;
- PostgreSQL;
- Redis;
- Docker Compose;
- health endpoint;
- базовые модели;
- миграции;
- базовый UI.

### Этап 2 — Creative upload

Результат:

- создание проекта;
- создание creative;
- загрузка изображения;
- хранение файла;
- просмотр загруженного креатива.

### Этап 3 — Mock analysis

Результат:

- запуск analysis job;
- mock processing pipeline;
- mock report;
- UI статуса обработки;
- экран отчета.

### Этап 4 — OCR + Vision

Результат:

- OCR текста;
- vision-анализ;
- сохранение ExtractedContent;
- отображение найденного текста и визуальных элементов.

### Этап 5 — Claims + category

Результат:

- извлечение claims;
- классификация категории;
- сохранение DetectedClaim;
- UI блока claims.

### Этап 6 — Legal rules engine

Результат:

- модель LegalRule;
- seed базовых правил;
- rule matching;
- LegalCheckResult;
- статусы проверок.

### Этап 7 — Risk scoring

Результат:

- risk_score;
- risk_level;
- confidence;
- human_review_required;
- тесты скоринга.

### Этап 8 — Report UI

Результат:

- понятный отчет;
- карточки проблем;
- рекомендации;
- блок «проверить вручную»;
- экспорт markdown/json.

### Этап 9 — Human review MVP

Результат:

- ручной статус;
- комментарий;
- история решений.

### Этап 10 — Video support

Результат:

- загрузка видео;
- извлечение кадров;
- OCR по кадрам;
- speech-to-text;
- таймкоды рисков.

---

## 28. ADR 0001 — Stack

### Решение

Использовать:

- FastAPI;
- SQLAlchemy 2.0;
- Alembic;
- PostgreSQL;
- Redis;
- React + Vite + TypeScript;
- Docker Compose.

### Почему

- быстрый MVP;
- знакомый стек;
- удобная интеграция с AI pipeline;
- нормальная поддержка асинхронной обработки;
- прозрачная структура для Claude Code и Codex.

---

## 29. ADR 0002 — Rules Engine + LLM вместо чистого RAG

### Решение

Использовать гибрид:

```text
Structured Rules + LLM + RAG/explanations
```

### Почему не чистый RAG

Чистый RAG:

- нестабилен;
- плохо подходит для обязательных проверок;
- может давать разные выводы на одинаковых данных;
- сложнее тестируется;
- опасен для юридических сценариев.

### Почему гибрид

Structured Rules дают:

- воспроизводимость;
- тестируемость;
- версионирование;
- понятный audit trail.

LLM дает:

- смысловое извлечение;
- анализ визуальных и текстовых claims;
- объяснения;
- отчет.

---

## 30. ADR 0003 — Human Review обязательно

### Решение

Сервис всегда должен иметь режим ручной проверки.

### Почему

Юридическая оценка может зависеть от:

- полного контекста кампании;
- документов;
- договоров;
- практики регулятора;
- фактических условий размещения;
- спорных интерпретаций;
- визуального впечатления;
- свежих изменений законодательства.

Поэтому высокорисковые и низкоуверенные кейсы должны направляться юристу.

---

## 31. Задачи для Claude Code

### Первый крупный промпт

```text
Создай монорепозиторий проекта Compliance Legal Preflight на основе документации в /docs.

Цель первого этапа:
Собрать рабочий каркас приложения без реального AI pipeline.

Стек:
- backend: FastAPI, SQLAlchemy 2.0, Alembic, PostgreSQL, Redis
- frontend: React, Vite, TypeScript, React Router
- Docker Compose

Нужно реализовать:
1. backend /health
2. PostgreSQL connection
3. Alembic migrations
4. модели:
   - Project
   - Creative
   - CreativeFile
   - AnalysisJob
   - ExtractedContent
   - DetectedClaim
   - LegalRule
   - LegalCheckResult
   - RiskAssessment
   - Report
   - ReviewDecision
5. Pydantic schemas
6. CRUD endpoints для Project и Creative
7. upload endpoint для изображения
8. endpoint POST /creatives/{id}/analyze
9. mock analysis pipeline:
   - создает AnalysisJob
   - генерирует mock ExtractedContent
   - генерирует mock LegalCheckResult
   - генерирует mock RiskAssessment
   - генерирует mock Report
10. frontend:
   - список проектов
   - создание проверки
   - загрузка изображения
   - запуск анализа
   - экран отчета
11. docker-compose для backend/frontend/db/redis
12. README с инструкцией запуска

Важно:
- не реализовывать реальный OCR/Vision/LLM на первом этапе
- сделать архитектуру так, чтобы реальный pipeline можно было добавить следующим этапом
- использовать понятные сервисные классы
- добавить seed для нескольких LegalRule
- добавить минимальные тесты для backend health и risk scoring
```

---

## 32. Задачи для Codex после каркаса

Примеры задач:

```text
Добавь модель LegalRule и миграцию Alembic.
```

```text
Реализуй risk_scoring_service.py и unit-тесты для расчета risk_level.
```

```text
Добавь endpoint GET /creatives/{id}/report.
```

```text
Добавь React-компонент RiskBadge.
```

```text
Добавь компонент LegalCheckCard.
```

```text
Добавь seed-файл с базовыми legal rules.
```

```text
Добавь JSON Schema для результата vision extraction.
```

```text
Добавь обработку статуса failed для AnalysisJob.
```

```text
Добавь markdown export отчета.
```

---

## 33. Definition of Done для MVP

MVP можно считать готовым, когда:

- пользователь может создать проверку;
- пользователь может загрузить изображение;
- сервис запускает анализ;
- анализ проходит через mock/real pipeline;
- extracted content сохраняется;
- claims сохраняются;
- legal checks сохраняются;
- risk assessment сохраняется;
- report генерируется;
- UI показывает отчет;
- высокий риск отправляется на ручную проверку;
- есть базовые тесты;
- проект запускается через Docker Compose;
- документация описывает запуск и ограничения.

---

## 34. Ограничение ответственности в интерфейсе

Текст для интерфейса:

```text
Этот отчет является автоматизированной предварительной оценкой рекламного материала и не является юридическим заключением. Итоговое решение о соответствии материала требованиям законодательства, правилам площадок и внутренним политикам должно приниматься ответственным специалистом или юристом.
```

Короткая версия:

```text
AI pre-check не заменяет юридическую экспертизу. Высокорисковые и спорные материалы требуют ручной проверки.
```

---

## 35. Главная идея продукта

Compliance Legal Preflight должен проверять не просто картинку.

Он должен проверять связку:

```text
креатив
+ текст
+ визуальный смысл
+ legal/disclaimer
+ категория продукта
+ канал размещения
+ claims
+ подтверждающие документы
+ применимые правила
+ уровень уверенности
```

И только после этого выдавать риск-оценку.

---

## 36. Следующий шаг

После добавления этого файла в репозиторий рекомендуется создать отдельные документы:

```text
docs/01-product-brief.md
docs/02-mvp-scope.md
docs/03-architecture.md
docs/04-data-model.md
docs/05-ai-pipeline.md
docs/06-legal-rules-model.md
docs/07-risk-scoring.md
docs/08-api-contract.md
docs/09-implementation-plan.md
```

Этот файл можно использовать как исходную «сводную базу», а затем разнести его по отдельным документам.

---

## 37. Важные будущие вопросы

Перед полноценной разработкой нужно будет уточнить:

1. Для кого делаем первый MVP: внутреннее агентство, клиентский SaaS или демо?
2. Какие категории рекламы проверяем первыми?
3. Нужна ли авторизация в MVP?
4. Где храним файлы: локально или S3?
5. Какой LLM/Vision API используем?
6. Нужен ли реальный OCR на первом этапе или достаточно vision-модели?
7. Нужен ли импорт правовых норм из внешней базы или сначала seed rules руками?
8. Нужен ли экспорт PDF/DOCX или достаточно markdown/json?
9. Кто будет валидировать legal rules?
10. Нужна ли интеграция с задачами/Jira/Notion/Telegram?

---

## 38. Рекомендация по старту

Начинать лучше не с реального юридического AI, а с рабочей оболочки:

```text
upload → mock analysis → report → human review
```

Потом заменить mock analysis на реальные модули:

```text
OCR → Vision → Claims → Category → Rules → Risk → Report
```

Так проект быстрее станет демонстрируемым и не утонет в юридической сложности на первом этапе.
