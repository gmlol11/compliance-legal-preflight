# API Contract

## 1. Health

### GET /health

Response:

```json
{
  "status": "ok",
  "database": "ok"
}
```

## 2. Projects

### POST /projects

Create project.

Request:

```json
{
  "title": "string",
  "client_name": "string",
  "description": "string"
}
```

### GET /projects

List projects.

### GET /projects/{project_id}

Read project.

## 3. Creatives

### POST /creatives

Create creative metadata.

Request:

```json
{
  "project_id": "uuid | null",
  "title": "string",
  "creative_type": "image",
  "channel": "internet",
  "product_category": "general",
  "audience": "general",
  "context_json": {}
}
```

### GET /creatives

List creatives.

### GET /creatives/{creative_id}

Read creative.

### PATCH /creatives/{creative_id}

Update creative context/status.

## 4. Upload

### POST /creatives/{creative_id}/files

Upload creative file.

Request:

multipart/form-data

Response:

```json
{
  "file_id": "uuid",
  "creative_id": "uuid",
  "filename": "banner.png",
  "mime_type": "image/png",
  "size_bytes": 123456
}
```

## 5. Analysis

### POST /creatives/{creative_id}/analyze

Start analysis.

Response:

```json
{
  "analysis_job_id": "uuid",
  "status": "pending"
}
```

### GET /analysis-jobs/{analysis_job_id}

Read job status.

Response:

```json
{
  "id": "uuid",
  "creative_id": "uuid",
  "status": "pending | running | completed | failed",
  "error_message": null
}
```

## 6. Extracted content

### GET /creatives/{creative_id}/extracted-content

Response:

```json
{
  "ocr_text": "string",
  "headlines": [],
  "cta": [],
  "legal_text": "string | null",
  "visual_description": "string",
  "detected_objects": [],
  "confidence": 0.0
}
```

## 7. Report

### GET /creatives/{creative_id}/report

Response:

```json
{
  "creative_id": "uuid",
  "risk_score": 0,
  "risk_level": "low | medium | high | critical",
  "confidence_score": 0,
  "human_review_required": true,
  "summary": "string",
  "issues": [],
  "recommendations": [],
  "markdown": "string"
}
```

## 8. Legal rules

### GET /legal-rules

List active rules.

### POST /legal-rules

Create rule. Admin/internal only.

## 9. Review

### POST /creatives/{creative_id}/review-decisions

Request:

```json
{
  "decision": "approved | rejected | needs_changes | legal_review_required",
  "comment": "string",
  "reviewer_name": "string | null"
}
```

Response:

```json
{
  "id": "uuid",
  "creative_id": "uuid",
  "decision": "approved",
  "created_at": "datetime"
}
```
