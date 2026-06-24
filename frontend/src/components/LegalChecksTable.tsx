import type { LegalCheckResult } from "../types";

const STATUS_COLORS: Record<string, string> = {
  passed: "var(--ok)",
  potential_issue: "var(--warn)",
  failed: "var(--danger)",
  human_review_required: "var(--risk-high)",
  not_applicable: "var(--muted)",
  not_enough_information: "var(--muted)",
};

function ruleTitle(check: LegalCheckResult): string {
  const title = (check.evidence_json as { title?: unknown })?.title;
  return typeof title === "string" ? title : "";
}

export function LegalChecksTable({ checks }: { checks: LegalCheckResult[] }) {
  if (checks.length === 0) {
    return <p className="muted">Проверки не выполнялись.</p>;
  }

  return (
    <table>
      <thead>
        <tr>
          <th>Rule</th>
          <th>Status</th>
          <th>Severity</th>
          <th>Message / Recommendation</th>
        </tr>
      </thead>
      <tbody>
        {checks.map((check) => (
          <tr key={check.id}>
            <td>
              {ruleTitle(check) && <div>{ruleTitle(check)}</div>}
              <code className="small muted">{check.rule_id}</code>
            </td>
            <td>
              <span
                className="badge"
                style={{
                  background: STATUS_COLORS[check.status] ?? "var(--muted)",
                }}
              >
                {check.status.replace(/_/g, " ")}
              </span>
            </td>
            <td>{check.severity}</td>
            <td>
              <div>{check.message}</div>
              {check.recommendation && (
                <div className="small muted" style={{ marginTop: 4 }}>
                  💡 {check.recommendation}
                </div>
              )}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
