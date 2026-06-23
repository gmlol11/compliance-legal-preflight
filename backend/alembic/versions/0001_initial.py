"""initial schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-06-23
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _ts(column: str) -> sa.Column:
    return sa.Column(
        column,
        sa.DateTime(timezone=True),
        server_default=sa.text("now()"),
        nullable=False,
    )


def upgrade() -> None:
    op.create_table(
        "projects",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("client_name", sa.String(length=255), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        _ts("created_at"),
        _ts("updated_at"),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "creatives",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("project_id", sa.Uuid(), nullable=True),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("creative_type", sa.String(length=50), nullable=False),
        sa.Column("channel", sa.String(length=50), nullable=False),
        sa.Column("product_category", sa.String(length=100), nullable=False),
        sa.Column("audience", sa.String(length=50), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("context_json", sa.JSON(), nullable=False),
        _ts("created_at"),
        _ts("updated_at"),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_creatives_project_id", "creatives", ["project_id"])

    op.create_table(
        "creative_files",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("creative_id", sa.Uuid(), nullable=False),
        sa.Column("filename", sa.String(length=512), nullable=False),
        sa.Column("mime_type", sa.String(length=128), nullable=False),
        sa.Column("storage_path", sa.String(length=1024), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("width", sa.Integer(), nullable=True),
        sa.Column("height", sa.Integer(), nullable=True),
        sa.Column("duration_seconds", sa.Float(), nullable=True),
        _ts("created_at"),
        sa.ForeignKeyConstraint(["creative_id"], ["creatives.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_creative_files_creative_id", "creative_files", ["creative_id"])

    op.create_table(
        "analysis_jobs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("creative_id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("pipeline_version", sa.String(length=50), nullable=False),
        _ts("created_at"),
        sa.ForeignKeyConstraint(["creative_id"], ["creatives.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_analysis_jobs_creative_id", "analysis_jobs", ["creative_id"])

    op.create_table(
        "extracted_contents",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("creative_id", sa.Uuid(), nullable=False),
        sa.Column("analysis_job_id", sa.Uuid(), nullable=False),
        sa.Column("ocr_text", sa.Text(), nullable=False),
        sa.Column("headlines", sa.JSON(), nullable=False),
        sa.Column("cta", sa.JSON(), nullable=False),
        sa.Column("legal_text", sa.Text(), nullable=True),
        sa.Column("visual_description", sa.Text(), nullable=False),
        sa.Column("detected_objects", sa.JSON(), nullable=False),
        sa.Column("brand_mentions", sa.JSON(), nullable=False),
        sa.Column("readability_json", sa.JSON(), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
        _ts("created_at"),
        sa.ForeignKeyConstraint(["creative_id"], ["creatives.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["analysis_job_id"], ["analysis_jobs.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_extracted_contents_creative_id", "extracted_contents", ["creative_id"]
    )
    op.create_index(
        "ix_extracted_contents_analysis_job_id", "extracted_contents", ["analysis_job_id"]
    )

    op.create_table(
        "detected_claims",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("creative_id", sa.Uuid(), nullable=False),
        sa.Column("analysis_job_id", sa.Uuid(), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("claim_type", sa.String(length=50), nullable=False),
        sa.Column("requires_evidence", sa.Boolean(), nullable=False),
        sa.Column("evidence_found", sa.Boolean(), nullable=False),
        sa.Column("risk_level", sa.String(length=50), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
        _ts("created_at"),
        sa.ForeignKeyConstraint(["creative_id"], ["creatives.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["analysis_job_id"], ["analysis_jobs.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_detected_claims_creative_id", "detected_claims", ["creative_id"])
    op.create_index(
        "ix_detected_claims_analysis_job_id", "detected_claims", ["analysis_job_id"]
    )

    op.create_table(
        "legal_check_results",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("creative_id", sa.Uuid(), nullable=False),
        sa.Column("analysis_job_id", sa.Uuid(), nullable=False),
        sa.Column("rule_id", sa.String(length=100), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("severity", sa.String(length=50), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("recommendation", sa.Text(), nullable=False),
        sa.Column("evidence_json", sa.JSON(), nullable=False),
        _ts("created_at"),
        sa.ForeignKeyConstraint(["creative_id"], ["creatives.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["analysis_job_id"], ["analysis_jobs.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_legal_check_results_creative_id", "legal_check_results", ["creative_id"]
    )
    op.create_index(
        "ix_legal_check_results_analysis_job_id",
        "legal_check_results",
        ["analysis_job_id"],
    )

    op.create_table(
        "risk_assessments",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("creative_id", sa.Uuid(), nullable=False),
        sa.Column("analysis_job_id", sa.Uuid(), nullable=False),
        sa.Column("risk_score", sa.Integer(), nullable=False),
        sa.Column("risk_level", sa.String(length=50), nullable=False),
        sa.Column("confidence_score", sa.Integer(), nullable=False),
        sa.Column("human_review_required", sa.Boolean(), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("factors_json", sa.JSON(), nullable=False),
        _ts("created_at"),
        sa.ForeignKeyConstraint(["creative_id"], ["creatives.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["analysis_job_id"], ["analysis_jobs.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_risk_assessments_creative_id", "risk_assessments", ["creative_id"]
    )
    op.create_index(
        "ix_risk_assessments_analysis_job_id", "risk_assessments", ["analysis_job_id"]
    )

    op.create_table(
        "reports",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("creative_id", sa.Uuid(), nullable=False),
        sa.Column("analysis_job_id", sa.Uuid(), nullable=False),
        sa.Column("markdown", sa.Text(), nullable=False),
        sa.Column("json_payload", sa.JSON(), nullable=False),
        _ts("created_at"),
        sa.ForeignKeyConstraint(["creative_id"], ["creatives.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["analysis_job_id"], ["analysis_jobs.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_reports_creative_id", "reports", ["creative_id"])
    op.create_index("ix_reports_analysis_job_id", "reports", ["analysis_job_id"])

    op.create_table(
        "review_decisions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("creative_id", sa.Uuid(), nullable=False),
        sa.Column("decision", sa.String(length=50), nullable=False),
        sa.Column("comment", sa.Text(), nullable=False),
        sa.Column("reviewer_name", sa.String(length=255), nullable=True),
        _ts("created_at"),
        sa.ForeignKeyConstraint(["creative_id"], ["creatives.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_review_decisions_creative_id", "review_decisions", ["creative_id"])


def downgrade() -> None:
    op.drop_table("review_decisions")
    op.drop_table("reports")
    op.drop_table("risk_assessments")
    op.drop_table("legal_check_results")
    op.drop_table("detected_claims")
    op.drop_table("extracted_contents")
    op.drop_table("analysis_jobs")
    op.drop_table("creative_files")
    op.drop_table("creatives")
    op.drop_table("projects")
