"""Report generation service.

Assembles a human-readable markdown report and a structured JSON payload from
the analysis artifacts. Kept separate from API handlers and the analysis
orchestrator so report formatting can evolve independently.
"""
from dataclasses import dataclass

from app.processing.mock_extractor import ExtractionResult
from app.rules.legal_rules_engine import LegalCheckData
from app.scoring.risk_scoring import RiskResult

_STATUS_LABELS = {
    "passed": "✅ passed",
    "potential_issue": "⚠️ potential issue",
    "failed": "❌ failed",
    "human_review_required": "🔍 human review required",
    "not_applicable": "— not applicable",
    "not_enough_information": "❓ not enough information",
}


@dataclass
class ReportData:
    markdown: str
    json_payload: dict
    recommendations: list[str]


class ReportService:
    def build(
        self,
        creative,  # noqa: ANN001 - ORM object
        extraction: ExtractionResult,
        checks: list[LegalCheckData],
        risk: RiskResult,
    ) -> ReportData:
        recommendations = self._collect_recommendations(checks, extraction)
        markdown = self._render_markdown(creative, extraction, checks, risk, recommendations)
        json_payload = self._render_payload(creative, extraction, checks, risk, recommendations)
        return ReportData(
            markdown=markdown, json_payload=json_payload, recommendations=recommendations
        )

    @staticmethod
    def _collect_recommendations(
        checks: list[LegalCheckData], extraction: ExtractionResult
    ) -> list[str]:
        recs: list[str] = []
        for check in checks:
            if check.recommendation:
                recs.append(check.recommendation)
        for claim in extraction.claims:
            if claim.requires_evidence and not claim.evidence_found:
                recs.append(
                    f'Подготовить подтверждение для утверждения "{claim.text}".'
                )
        # de-duplicate while preserving order
        seen: set[str] = set()
        unique: list[str] = []
        for rec in recs:
            if rec not in seen:
                seen.add(rec)
                unique.append(rec)
        return unique

    def _render_markdown(
        self,
        creative,  # noqa: ANN001
        extraction: ExtractionResult,
        checks: list[LegalCheckData],
        risk: RiskResult,
        recommendations: list[str],
    ) -> str:
        content = extraction.content
        lines: list[str] = []
        lines.append("# Legal Preflight Report")
        lines.append("")
        lines.append(
            "> Автоматический предварительный pre-check. Не является юридической "
            "консультацией и не заменяет проверку квалифицированным юристом."
        )
        lines.append("")

        lines.append("## Итог")
        lines.append("")
        lines.append(f"- Креатив: **{creative.title}**")
        lines.append(f"- Категория продукта: {creative.product_category}")
        lines.append(f"- Канал: {creative.channel}")
        lines.append(f"- Аудитория: {creative.audience}")
        lines.append("")
        lines.append(risk.summary)
        lines.append("")

        lines.append("## Риск и уверенность")
        lines.append("")
        lines.append(f"- Risk score: **{risk.risk_score}/100** ({risk.risk_level})")
        lines.append(f"- Confidence score: **{risk.confidence_score}/100**")
        lines.append(
            f"- Human review required: **{'да' if risk.human_review_required else 'нет'}**"
        )
        lines.append("")

        lines.append("## Найденное содержимое")
        lines.append("")
        lines.append(f"- OCR text: {content.ocr_text}")
        lines.append(f"- Headlines: {', '.join(content.headlines) or '—'}")
        lines.append(f"- CTA: {', '.join(content.cta) or '—'}")
        lines.append(f"- Legal/disclaimer: {content.legal_text or '—'}")
        lines.append(f"- Visual: {content.visual_description}")
        lines.append(f"- Detected objects: {', '.join(content.detected_objects) or '—'}")
        lines.append(f"- Extraction confidence: {content.confidence}")
        lines.append("")

        lines.append("## Claims")
        lines.append("")
        if extraction.claims:
            for claim in extraction.claims:
                evidence = "есть" if claim.evidence_found else "нет"
                lines.append(
                    f"- **{claim.text}** — тип: {claim.claim_type}, риск: {claim.risk_level}, "
                    f"требует подтверждения: {'да' if claim.requires_evidence else 'нет'}, "
                    f"подтверждение: {evidence}"
                )
        else:
            lines.append("- Claims не обнаружены.")
        lines.append("")

        lines.append("## Legal/compliance checks")
        lines.append("")
        for check in checks:
            label = _STATUS_LABELS.get(check.status, check.status)
            title = getattr(check, "title", "") or check.rule_id
            lines.append(
                f"- **{title}** `{check.rule_id}` — {label} (severity: {check.severity})"
            )
            lines.append(f"  - {check.message}")
            if check.recommendation:
                lines.append(f"  - Рекомендация: {check.recommendation}")
        lines.append("")

        lines.append("## Рекомендации")
        lines.append("")
        if recommendations:
            for rec in recommendations:
                lines.append(f"- {rec}")
        else:
            lines.append("- Нет дополнительных рекомендаций.")
        lines.append("")

        lines.append("## Нужна ли ручная проверка")
        lines.append("")
        if risk.human_review_required:
            lines.append(
                "Да. Креатив содержит факторы, требующие ручной юридической проверки "
                "перед размещением."
            )
        else:
            lines.append(
                "Не обязательно по результатам автоматического pre-check, но финальное "
                "решение остается за ответственным специалистом."
            )
        lines.append("")

        return "\n".join(lines)

    @staticmethod
    def _render_payload(
        creative,  # noqa: ANN001
        extraction: ExtractionResult,
        checks: list[LegalCheckData],
        risk: RiskResult,
        recommendations: list[str],
    ) -> dict:
        content = extraction.content
        return {
            "creative": {
                "id": str(creative.id),
                "title": creative.title,
                "product_category": creative.product_category,
                "channel": creative.channel,
                "audience": creative.audience,
            },
            "risk": {
                "risk_score": risk.risk_score,
                "risk_level": risk.risk_level,
                "confidence_score": risk.confidence_score,
                "human_review_required": risk.human_review_required,
                "summary": risk.summary,
                "factors": risk.factors_json,
            },
            "extracted_content": {
                "ocr_text": content.ocr_text,
                "headlines": content.headlines,
                "cta": content.cta,
                "legal_text": content.legal_text,
                "visual_description": content.visual_description,
                "detected_objects": content.detected_objects,
                "brand_mentions": content.brand_mentions,
                "readability": content.readability_json,
                "confidence": content.confidence,
            },
            "claims": [
                {
                    "text": c.text,
                    "claim_type": c.claim_type,
                    "requires_evidence": c.requires_evidence,
                    "evidence_found": c.evidence_found,
                    "risk_level": c.risk_level,
                    "confidence": c.confidence,
                }
                for c in extraction.claims
            ],
            "legal_checks": [
                {
                    "rule_id": c.rule_id,
                    "title": getattr(c, "title", ""),
                    "status": c.status,
                    "severity": c.severity,
                    "confidence": c.confidence,
                    "message": c.message,
                    "recommendation": c.recommendation,
                    "evidence": c.evidence_json,
                }
                for c in checks
            ],
            "recommendations": recommendations,
        }
