import { Link, useParams } from "react-router-dom";

import {
  useCreateReviewDecision,
  useReport,
} from "../api/hooks";
import { ClaimsList } from "../components/ClaimsList";
import { ConfidenceBadge } from "../components/ConfidenceBadge";
import { LegalChecksTable } from "../components/LegalChecksTable";
import { ReviewDecisionForm } from "../components/ReviewDecisionForm";
import { RiskBadge } from "../components/RiskBadge";

export function ReportPage() {
  const { id = "" } = useParams();
  const { data: report, isLoading, isError, error } = useReport(id);
  const review = useCreateReviewDecision(id);

  if (isLoading) return <p className="muted">Загрузка отчета…</p>;

  if (isError || !report) {
    return (
      <div>
        <div className="alert alert-error">
          Отчет недоступен: {(error as Error)?.message ?? "запустите анализ"}.
        </div>
        <Link className="btn btn-secondary" to={`/creatives/${id}`}>
          ← Back to creative
        </Link>
      </div>
    );
  }

  const { risk, extracted_content, claims, legal_checks, recommendations } =
    report;

  return (
    <div>
      <div className="spread" style={{ marginBottom: 16 }}>
        <h2 style={{ margin: 0 }}>Legal Preflight Report</h2>
        <Link to={`/creatives/${id}`}>← Back to creative</Link>
      </div>

      <div className="card">
        <div className="row" style={{ marginBottom: 14 }}>
          <RiskBadge level={risk.risk_level} score={risk.risk_score} />
          <ConfidenceBadge score={risk.confidence_score} />
          <span
            className="badge"
            style={{
              background: risk.human_review_required
                ? "var(--danger)"
                : "var(--ok)",
            }}
          >
            {risk.human_review_required
              ? "Human review required"
              : "No mandatory review"}
          </span>
        </div>

        <div className="row" style={{ gap: 32 }}>
          <div className="metric">
            <span className="small muted">Risk score</span>
            <span className="value">{risk.risk_score}/100</span>
          </div>
          <div className="metric">
            <span className="small muted">Confidence</span>
            <span className="value">{risk.confidence_score}/100</span>
          </div>
        </div>

        <h3 style={{ marginTop: 18 }}>Summary</h3>
        <p>{risk.summary}</p>
      </div>

      <div className="card">
        <h2>Extracted content</h2>
        {extracted_content ? (
          <table>
            <tbody>
              <tr>
                <th>OCR text</th>
                <td>{extracted_content.ocr_text}</td>
              </tr>
              <tr>
                <th>Headlines</th>
                <td>{extracted_content.headlines.join(", ") || "—"}</td>
              </tr>
              <tr>
                <th>CTA</th>
                <td>{extracted_content.cta.join(", ") || "—"}</td>
              </tr>
              <tr>
                <th>Legal / disclaimer</th>
                <td>{extracted_content.legal_text ?? "—"}</td>
              </tr>
              <tr>
                <th>Visual</th>
                <td>{extracted_content.visual_description}</td>
              </tr>
              <tr>
                <th>Detected objects</th>
                <td>{extracted_content.detected_objects.join(", ") || "—"}</td>
              </tr>
              <tr>
                <th>Extraction confidence</th>
                <td>{Math.round(extracted_content.confidence * 100)}%</td>
              </tr>
            </tbody>
          </table>
        ) : (
          <p className="muted">Нет извлеченного содержимого.</p>
        )}
      </div>

      <div className="card">
        <h2>Claims</h2>
        <ClaimsList claims={claims} />
      </div>

      <div className="card">
        <h2>Legal / compliance checks</h2>
        <LegalChecksTable checks={legal_checks} />
      </div>

      <div className="card">
        <h2>Recommendations</h2>
        {recommendations.length > 0 ? (
          <ul className="clean">
            {recommendations.map((rec, i) => (
              <li key={i}>{rec}</li>
            ))}
          </ul>
        ) : (
          <p className="muted">Нет дополнительных рекомендаций.</p>
        )}
      </div>

      <div className="card">
        <h2>Markdown report</h2>
        <div className="markdown-block">{report.markdown}</div>
      </div>

      <div className="card">
        <h2>Review decision</h2>
        <ReviewDecisionForm
          onSubmit={(payload) => review.mutate(payload)}
          isSubmitting={review.isPending}
          isSuccess={review.isSuccess}
          error={review.isError ? (review.error as Error)?.message : null}
        />
      </div>
    </div>
  );
}
