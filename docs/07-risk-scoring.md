# Risk Scoring

## 1. Основной принцип

Risk score и confidence score считаются отдельно.

- Risk score показывает вероятность и серьезность потенциальной проблемы.
- Confidence score показывает, насколько система уверена в анализе.

Высокий риск при низкой уверенности — это не "можно игнорировать", а наоборот повод отправить материал юристу.

## 2. Risk levels

```text
0–20    low
21–50   medium
51–75   high
76–100  critical
```

## 3. Базовые веса

```text
Нет пометки "Реклама" при internet/social: +20
Нет erid/token при internet/social: +20
Нет сведений о рекламодателе: +15
Нет legal/disclaimer там, где он ожидается: +25
Legal плохо читается: +10
Акция/скидка без условий: +20
Claim "лучший/№1" без подтверждения: +20
Гарантийный claim: +20
Финансовый claim: +25
Медицинский claim: +30
Категория high-risk: +20
Обнаружены дети в спорном контексте: +15
Низкая уверенность OCR: +10
Низкая уверенность category classification: +10
```

## 4. Категориальный базовый риск

```text
general: 0
promo_discount: 10
education: 10
real_estate: 15
cosmetics: 15
financial_services: 25
medicine: 30
bad: 30
unknown_regulated_category: 25
```

## 5. Confidence score

Confidence score можно считать как взвешенную комбинацию:

```text
OCR confidence: 30%
Vision confidence: 20%
Category classification confidence: 25%
Completeness of user context: 15%
Rule applicability confidence: 10%
```

## 6. Human review logic

```text
if risk_score >= 76:
    human_review_required = true

if risk_score >= 51 and confidence_score < 70:
    human_review_required = true

if category in ["financial_services", "medicine", "bad"]:
    human_review_required = true

if any check.status == "human_review_required":
    human_review_required = true

if legal text is unreadable and risk_score >= 40:
    human_review_required = true
```

## 7. Итоговые статусы

### likely_ok

Низкий риск, высокая уверенность.

### needs_minor_fixes

Средний риск, есть понятные формальные правки.

### needs_changes

Высокий риск, нужны изменения перед размещением.

### legal_review_required

Высокий риск, низкая уверенность или регулируемая категория.

### blocked

Критический риск или явный запрещенный/недопустимый сценарий для автоматического одобрения.

## 8. Пример результата

```json
{
  "risk_score": 72,
  "risk_level": "high",
  "confidence_score": 68,
  "status": "legal_review_required",
  "human_review_required": true,
  "risk_factors": [
    {
      "code": "financial_claim",
      "weight": 25,
      "message": "Обнаружено финансовое предложение"
    },
    {
      "code": "missing_conditions",
      "weight": 20,
      "message": "Указана ставка 0%, но не обнаружены существенные условия"
    },
    {
      "code": "low_legal_readability",
      "weight": 10,
      "message": "Legal обнаружен, но плохо читается"
    }
  ]
}
```
