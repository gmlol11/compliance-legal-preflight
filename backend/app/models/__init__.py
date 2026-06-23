"""ORM models.

Importing every model here ensures they are registered on ``Base.metadata``
(useful for Alembic ``target_metadata`` and for relationship resolution).
"""
from app.models.analysis import AnalysisJob
from app.models.creative import Creative, CreativeFile
from app.models.extraction import DetectedClaim, ExtractedContent
from app.models.legal import LegalCheckResult, RiskAssessment
from app.models.project import Project
from app.models.report import Report
from app.models.review import ReviewDecision

__all__ = [
    "Project",
    "Creative",
    "CreativeFile",
    "AnalysisJob",
    "ExtractedContent",
    "DetectedClaim",
    "LegalCheckResult",
    "RiskAssessment",
    "Report",
    "ReviewDecision",
]
