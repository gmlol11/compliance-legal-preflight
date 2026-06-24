"""Mock analysis orchestration.

``MockAnalysisService`` runs the synchronous mock pipeline:

    extract content -> detect claims -> apply legal rules -> score risk -> build report

Each step delegates to an isolated, replaceable collaborator (processing /
rules / scoring / reports). Swapping a mock for a real OCR/LLM/vision service
does not require changes here beyond the collaborator wiring.
"""
import logging
import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import NotFoundError, ValidationError
from app.models.analysis import AnalysisJob
from app.models.creative import Creative
from app.models.extraction import DetectedClaim, ExtractedContent
from app.models.legal import LegalCheckResult, RiskAssessment
from app.models.report import Report
from app.processing.claim_extractor import RuleBasedClaimExtractor
from app.processing.mock_extractor import ExtractionResult, MockContentExtractor
from app.processing.real_image_extractor import (
    RealImageContentExtractor,
    merge_ocr_into_content,
)
from app.reports.report_builder import ReportService
from app.rules.legal_rules_engine import LegalRulesEngine
from app.scoring.risk_scoring import RiskScoringService
from app.services.creative_service import CreativeService
from app.services.file_service import FileService

logger = logging.getLogger(__name__)


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class MockAnalysisService:
    def __init__(
        self,
        extractor: MockContentExtractor | None = None,
        rules_engine: LegalRulesEngine | None = None,
        scoring: RiskScoringService | None = None,
        reports: ReportService | None = None,
        creative_service: CreativeService | None = None,
        file_service: FileService | None = None,
        real_extractor: RealImageContentExtractor | None = None,
        claim_extractor: RuleBasedClaimExtractor | None = None,
        use_real_ocr: bool | None = None,
    ) -> None:
        self.extractor = extractor or MockContentExtractor()
        self.rules_engine = rules_engine or LegalRulesEngine()
        self.scoring = scoring or RiskScoringService()
        self.reports = reports or ReportService()
        self.creative_service = creative_service or CreativeService()
        self.file_service = file_service or FileService()
        self.real_extractor = real_extractor or RealImageContentExtractor()
        self.claim_extractor = claim_extractor or RuleBasedClaimExtractor()
        # When None, the flag is read from settings at run time.
        self._use_real_ocr_override = use_real_ocr

    def _use_real_ocr(self) -> bool:
        if self._use_real_ocr_override is not None:
            return self._use_real_ocr_override
        return get_settings().use_real_ocr

    # ------------------------------------------------------------------ run
    def run(self, db: Session, creative_id: uuid.UUID) -> AnalysisJob:
        creative = self.creative_service.get(db, creative_id)

        if not self.file_service.has_file(db, creative_id):
            raise ValidationError("No file uploaded for this creative")

        job = AnalysisJob(
            creative_id=creative_id,
            status="running",
            started_at=_utcnow(),
            pipeline_version=get_settings().pipeline_version,
        )
        db.add(job)
        creative.status = "analysis_running"
        db.commit()
        db.refresh(job)

        try:
            self._execute_pipeline(db, creative, job)
        except Exception as exc:  # noqa: BLE001 - record failure, then re-raise
            db.rollback()
            job = db.get(AnalysisJob, job.id)
            if job is not None:
                job.status = "failed"
                job.completed_at = _utcnow()
                job.error_message = str(exc)
            reloaded = db.get(Creative, creative_id)
            if reloaded is not None:
                reloaded.status = "failed"
            db.commit()
            raise

        return job

    def _resolve_extraction(self, db: Session, creative: Creative) -> ExtractionResult:
        """Mock extraction, optionally overlaid with real OCR text.

        Real OCR only overrides ``ocr_text`` / ``headlines`` / ``cta`` /
        ``legal_text`` when enabled, a file exists, and OCR returns non-empty
        text. Any failure logs and keeps the mock result.
        """
        extraction = self.extractor.extract(creative)
        if not self._use_real_ocr():
            return extraction

        files = self.file_service.list_for_creative(db, creative.id)
        if not files:
            logger.info("Real OCR enabled but creative %s has no file; using mock.", creative.id)
            return extraction

        try:
            ocr = self.real_extractor.extract(files[0].storage_path)
        except Exception as exc:  # noqa: BLE001 - never let OCR break analysis
            logger.exception("Real OCR raised; falling back to mock: %s", exc)
            ocr = None

        merge_ocr_into_content(extraction.content, ocr)
        return extraction

    def _resolve_claims(self, extraction: ExtractionResult) -> None:
        """Replace mock claims with rule-based claims when OCR text yields any.

        Operates on the (possibly OCR-overridden) ``ocr_text``. If the rule-based
        extractor finds nothing, the existing mock claims are kept so the legacy
        flow never ends up with zero claims.
        """
        rule_claims = self.claim_extractor.extract(extraction.content.ocr_text)
        if rule_claims:
            extraction.claims = rule_claims

    def _execute_pipeline(self, db: Session, creative: Creative, job: AnalysisJob) -> None:
        # 1. Content extraction (+ claims), optionally using real OCR.
        extraction = self._resolve_extraction(db, creative)
        # 1b. Rule-based claim extraction from the OCR text (mock fallback).
        self._resolve_claims(extraction)
        content = extraction.content

        db.add(
            ExtractedContent(
                creative_id=creative.id,
                analysis_job_id=job.id,
                ocr_text=content.ocr_text,
                headlines=content.headlines,
                cta=content.cta,
                legal_text=content.legal_text,
                visual_description=content.visual_description,
                detected_objects=content.detected_objects,
                brand_mentions=content.brand_mentions,
                readability_json=content.readability_json,
                confidence=content.confidence,
            )
        )

        for claim in extraction.claims:
            db.add(
                DetectedClaim(
                    creative_id=creative.id,
                    analysis_job_id=job.id,
                    text=claim.text,
                    claim_type=claim.claim_type,
                    requires_evidence=claim.requires_evidence,
                    evidence_found=claim.evidence_found,
                    risk_level=claim.risk_level,
                    confidence=claim.confidence,
                )
            )

        # 2. Legal rule matching (structured rules engine)
        checks = self.rules_engine.evaluate(creative, content, extraction.claims)
        for check in checks:
            # LegalCheckResult has no dedicated title column; keep the rule title
            # in evidence_json so the API/report can surface it.
            evidence = {**check.evidence_json, "title": check.title}
            db.add(
                LegalCheckResult(
                    creative_id=creative.id,
                    analysis_job_id=job.id,
                    rule_id=check.rule_id,
                    status=check.status,
                    severity=check.severity,
                    confidence=check.confidence,
                    message=check.message,
                    recommendation=check.recommendation,
                    evidence_json=evidence,
                )
            )

        # 3. Risk + confidence scoring
        risk = self.scoring.score(creative, extraction, checks)
        db.add(
            RiskAssessment(
                creative_id=creative.id,
                analysis_job_id=job.id,
                risk_score=risk.risk_score,
                risk_level=risk.risk_level,
                confidence_score=risk.confidence_score,
                human_review_required=risk.human_review_required,
                summary=risk.summary,
                factors_json=risk.factors_json,
            )
        )

        # 4. Report assembly
        report_data = self.reports.build(creative, extraction, checks, risk)
        db.add(
            Report(
                creative_id=creative.id,
                analysis_job_id=job.id,
                markdown=report_data.markdown,
                json_payload=report_data.json_payload,
            )
        )

        # 5. Finalize job + creative status
        job.status = "completed"
        job.completed_at = _utcnow()
        creative.status = (
            "legal_review_required" if risk.human_review_required else "analyzed"
        )
        db.commit()

    # --------------------------------------------------------------- reads
    def get_job(self, db: Session, job_id: uuid.UUID) -> AnalysisJob:
        job = db.get(AnalysisJob, job_id)
        if job is None:
            raise NotFoundError(f"Analysis job {job_id} not found")
        return job

    def latest_completed_job(self, db: Session, creative_id: uuid.UUID) -> AnalysisJob | None:
        return db.scalar(
            select(AnalysisJob)
            .where(
                AnalysisJob.creative_id == creative_id,
                AnalysisJob.status == "completed",
            )
            .order_by(AnalysisJob.completed_at.desc())
        )

    def get_extracted_content(
        self, db: Session, creative_id: uuid.UUID
    ) -> ExtractedContent:
        self.creative_service.get(db, creative_id)  # 404 if creative missing
        content = db.scalar(
            select(ExtractedContent)
            .where(ExtractedContent.creative_id == creative_id)
            .order_by(ExtractedContent.created_at.desc())
        )
        if content is None:
            raise NotFoundError("No extracted content found. Run analysis first.")
        return content

    def get_report(self, db: Session, creative_id: uuid.UUID) -> Report:
        self.creative_service.get(db, creative_id)  # 404 if creative missing
        report = db.scalar(
            select(Report)
            .where(Report.creative_id == creative_id)
            .order_by(Report.created_at.desc())
        )
        if report is None:
            raise NotFoundError("No report found. Run analysis first.")
        return report

    def get_claims(self, db: Session, job_id: uuid.UUID) -> list[DetectedClaim]:
        return list(
            db.scalars(
                select(DetectedClaim)
                .where(DetectedClaim.analysis_job_id == job_id)
                .order_by(DetectedClaim.created_at.asc())
            )
        )

    def get_legal_checks(self, db: Session, job_id: uuid.UUID) -> list[LegalCheckResult]:
        return list(
            db.scalars(
                select(LegalCheckResult)
                .where(LegalCheckResult.analysis_job_id == job_id)
                .order_by(LegalCheckResult.created_at.asc())
            )
        )

    def get_risk(self, db: Session, job_id: uuid.UUID) -> RiskAssessment | None:
        return db.scalar(
            select(RiskAssessment).where(RiskAssessment.analysis_job_id == job_id)
        )

    def get_extracted_for_job(
        self, db: Session, job_id: uuid.UUID
    ) -> ExtractedContent | None:
        return db.scalar(
            select(ExtractedContent).where(ExtractedContent.analysis_job_id == job_id)
        )
