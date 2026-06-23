# Data Model

## 1. Основные сущности

- Project
- Creative
- CreativeFile
- AnalysisJob
- ExtractedContent
- DetectedClaim
- DetectedElement
- LegalRule
- LegalCheckResult
- RiskAssessment
- Report
- ReviewDecision

## 2. Project

Проект или кампания, внутри которой проверяются креативы.

Поля:

```json
{
  "id": "uuid",
  "title": "string",
  "client_name": "string | null",
  "description": "string | null",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

## 3. Creative

Конкретный креатив или рекламный материал.

```json
{
  "id": "uuid",
  "project_id": "uuid | null",
  "title": "string",
  "creative_type": "image | video | landing | text | unknown",
  "channel": "internet | social | outdoor | print | tv | radio | unknown",
  "product_category": "string",
  "audience": "general | children | adults_only | unknown",
  "status": "draft | uploaded | analysis_running | analyzed | legal_review_required | approved | rejected | failed",
  "context_json": {},
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

## 4. CreativeFile

Файл креатива.

```json
{
  "id": "uuid",
  "creative_id": "uuid",
  "filename": "string",
  "mime_type": "string",
  "storage_path": "string",
  "size_bytes": "integer",
  "width": "integer | null",
  "height": "integer | null",
  "duration_seconds": "number | null",
  "created_at": "datetime"
}
```

## 5. AnalysisJob

Асинхронная задача анализа.

```json
{
  "id": "uuid",
  "creative_id": "uuid",
  "status": "pending | running | completed | failed",
  "started_at": "datetime | null",
  "completed_at": "datetime | null",
  "error_message": "string | null",
  "pipeline_version": "string",
  "created_at": "datetime"
}
```

## 6. ExtractedContent

Результат извлечения содержимого.

```json
{
  "id": "uuid",
  "creative_id": "uuid",
  "analysis_job_id": "uuid",
  "ocr_text": "string",
  "headlines": ["string"],
  "cta": ["string"],
  "legal_text": "string | null",
  "visual_description": "string",
  "detected_objects": ["string"],
  "brand_mentions": ["string"],
  "readability": {
    "legal_present": true,
    "legal_readability": "high | medium | low | unreadable | unknown",
    "issues": ["too_small", "low_contrast"]
  },
  "confidence": 0.0
}
```

## 7. DetectedClaim

Рекламное утверждение.

```json
{
  "id": "uuid",
  "creative_id": "uuid",
  "text": "string",
  "claim_type": "factual | superiority | guarantee | price | discount | medical | financial | comparative | other",
  "requires_evidence": true,
  "evidence_found": false,
  "risk_level": "low | medium | high | critical",
  "confidence": 0.0
}
```

## 8. LegalRule

Структурированное правило.

```json
{
  "id": "uuid",
  "rule_id": "string",
  "title": "string",
  "description": "string",
  "category": "string",
  "channels": ["internet"],
  "source_law": "string",
  "source_article": "string",
  "trigger_json": {},
  "requirements_json": {},
  "severity": "low | medium | high | critical",
  "human_review_default": false,
  "version": "string",
  "is_active": true
}
```

## 9. LegalCheckResult

Результат применения правила.

```json
{
  "id": "uuid",
  "creative_id": "uuid",
  "analysis_job_id": "uuid",
  "rule_id": "string",
  "status": "passed | failed | potential_issue | not_applicable | not_enough_information | human_review_required",
  "severity": "low | medium | high | critical",
  "confidence": 0.0,
  "message": "string",
  "recommendation": "string",
  "evidence_json": {}
}
```

## 10. RiskAssessment

Итоговая оценка риска.

```json
{
  "id": "uuid",
  "creative_id": "uuid",
  "analysis_job_id": "uuid",
  "risk_score": 0,
  "risk_level": "low | medium | high | critical",
  "confidence_score": 0,
  "human_review_required": true,
  "summary": "string",
  "factors_json": []
}
```

## 11. Report

Собранный отчет.

```json
{
  "id": "uuid",
  "creative_id": "uuid",
  "analysis_job_id": "uuid",
  "markdown": "string",
  "json_payload": {},
  "created_at": "datetime"
}
```

## 12. ReviewDecision

Решение человека.

```json
{
  "id": "uuid",
  "creative_id": "uuid",
  "decision": "approved | rejected | needs_changes | legal_review_required",
  "comment": "string",
  "reviewer_name": "string | null",
  "created_at": "datetime"
}
```
