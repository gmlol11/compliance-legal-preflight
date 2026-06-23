# AI Pipeline

## 1. Цель pipeline

Pipeline должен преобразовать креатив в структурированные факты, применимые проверки и итоговую оценку риска.

## 2. Этапы

### 1. File preprocessing

- определить MIME type;
- проверить размер;
- получить разрешение;
- создать preview;
- для PDF — получить изображение страницы;
- для видео в будущих версиях — извлечь кадры.

### 2. OCR

Извлечь весь видимый текст.

Отдельно выделить:

- заголовки;
- CTA;
- legal/disclaimer;
- мелкий текст;
- маркировку рекламы;
- erid;
- сведения о рекламодателе.

### 3. Vision analysis

Описать визуальное содержание:

- люди;
- дети;
- врачи;
- деньги;
- лекарства;
- алкоголь;
- автомобили;
- государственная символика;
- опасные действия;
- до/после;
- объекты, указывающие на регулируемую категорию.

### 4. Claim extraction

Извлечь рекламные утверждения:

- фактические;
- сравнительные;
- превосходные;
- гарантийные;
- ценовые;
- скидочные;
- медицинские;
- финансовые;
- результативные.

### 5. Category classification

Определить категорию объекта рекламирования:

- primary_category;
- secondary_categories;
- confidence;
- evidence;
- uncertainty_reason.

### 6. Rule matching

Подобрать legal rules по:

- категории;
- каналу;
- типу креатива;
- audience;
- найденным claims;
- risky visual elements.

### 7. Legal check execution

Для каждого правила определить:

- passed;
- failed;
- potential_issue;
- not_applicable;
- not_enough_information;
- human_review_required.

### 8. Risk scoring

Рассчитать:

- risk_score;
- risk_level;
- confidence_score;
- human_review_required.

### 9. Report generation

Сформировать отчет для пользователя.

## 3. Принципы prompt engineering

- Все AI-ответы должны быть структурированными JSON.
- Модель не должна придумывать нормы.
- Модель не должна выдавать финальное юридическое заключение.
- Модель должна указывать uncertainty.
- Модель должна отделять факты от предположений.
- Модель должна возвращать evidence — почему сделан вывод.

## 4. Базовые схемы AI-ответов

### Vision extraction

```json
{
  "visible_text": [],
  "headlines": [],
  "cta": [],
  "legal_text_candidates": [],
  "people": [],
  "objects": [],
  "product_candidates": [],
  "brand_mentions": [],
  "risky_visual_elements": [],
  "unreadable_areas": [],
  "confidence": 0.0
}
```

### Claim extraction

```json
{
  "claims": [
    {
      "text": "string",
      "claim_type": "superiority | guarantee | price | discount | medical | financial | factual | comparative | other",
      "requires_evidence": true,
      "reason": "string",
      "confidence": 0.0
    }
  ]
}
```

### Category classification

```json
{
  "primary_category": "string",
  "secondary_categories": [],
  "confidence": 0.0,
  "evidence": [],
  "uncertainty_reason": "string | null"
}
```

### Legal reasoning

```json
{
  "checks": [
    {
      "rule_id": "string",
      "status": "passed | failed | potential_issue | not_enough_information | human_review_required",
      "message": "string",
      "recommendation": "string",
      "confidence": 0.0
    }
  ]
}
```
