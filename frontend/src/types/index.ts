// Shared API types mirroring the backend Pydantic schemas.

export type CreativeStatus =
  | "draft"
  | "uploaded"
  | "analysis_running"
  | "analyzed"
  | "legal_review_required"
  | "approved"
  | "rejected"
  | "needs_changes"
  | "failed";

export type RiskLevel = "low" | "medium" | "high" | "critical";

export interface Project {
  id: string;
  title: string;
  client_name: string | null;
  description: string | null;
  created_at: string;
  updated_at: string;
}

export interface Creative {
  id: string;
  project_id: string | null;
  title: string;
  creative_type: string;
  channel: string;
  product_category: string;
  audience: string;
  status: CreativeStatus | string;
  context_json: Record<string, unknown>;
  created_at: string;
  updated_at: string;
}

export interface CreativeCreate {
  project_id?: string | null;
  title: string;
  creative_type: string;
  channel: string;
  product_category: string;
  audience: string;
  context_json?: Record<string, unknown>;
}

export interface CreativeFile {
  id: string;
  creative_id: string;
  filename: string;
  mime_type: string;
  storage_path: string;
  size_bytes: number;
  width: number | null;
  height: number | null;
  duration_seconds: number | null;
  created_at: string;
}

export interface FileUploadResponse {
  file_id: string;
  creative_id: string;
  filename: string;
  mime_type: string;
  size_bytes: number;
}

export interface AnalysisJob {
  id: string;
  creative_id: string;
  status: "pending" | "running" | "completed" | "failed";
  started_at: string | null;
  completed_at: string | null;
  error_message: string | null;
  pipeline_version: string;
  created_at: string;
}

export interface AnalysisStartResponse {
  analysis_job_id: string;
  status: string;
}

export interface ExtractedContent {
  id: string;
  creative_id: string;
  analysis_job_id: string;
  ocr_text: string;
  headlines: string[];
  cta: string[];
  legal_text: string | null;
  visual_description: string;
  detected_objects: string[];
  brand_mentions: string[];
  readability_json: Record<string, unknown>;
  confidence: number;
  created_at: string;
}

export interface DetectedClaim {
  id: string;
  creative_id: string;
  analysis_job_id: string;
  text: string;
  claim_type: string;
  requires_evidence: boolean;
  evidence_found: boolean;
  risk_level: RiskLevel | string;
  confidence: number;
  created_at: string;
}

export interface LegalCheckResult {
  id: string;
  creative_id: string;
  analysis_job_id: string;
  rule_id: string;
  status: string;
  severity: string;
  confidence: number;
  message: string;
  recommendation: string;
  evidence_json: Record<string, unknown>;
  created_at: string;
}

export interface RiskAssessment {
  id: string;
  creative_id: string;
  analysis_job_id: string;
  risk_score: number;
  risk_level: RiskLevel | string;
  confidence_score: number;
  human_review_required: boolean;
  summary: string;
  factors_json: unknown[];
  created_at: string;
}

export interface ReportDetail {
  creative_id: string;
  analysis_job_id: string;
  risk: RiskAssessment;
  extracted_content: ExtractedContent | null;
  claims: DetectedClaim[];
  legal_checks: LegalCheckResult[];
  recommendations: string[];
  markdown: string;
  json_payload: Record<string, unknown>;
}

export type ReviewDecisionType =
  | "approved"
  | "rejected"
  | "needs_changes"
  | "legal_review_required";

export interface ReviewDecisionCreate {
  decision: ReviewDecisionType;
  comment: string;
  reviewer_name?: string | null;
}

export interface ReviewDecision {
  id: string;
  creative_id: string;
  decision: string;
  comment: string;
  reviewer_name: string | null;
  created_at: string;
}
