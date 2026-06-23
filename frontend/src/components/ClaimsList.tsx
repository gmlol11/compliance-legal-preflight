import type { DetectedClaim } from "../types";
import { RiskBadge } from "./RiskBadge";

export function ClaimsList({ claims }: { claims: DetectedClaim[] }) {
  if (claims.length === 0) {
    return <p className="muted">Claims не обнаружены.</p>;
  }

  return (
    <ul className="clean">
      {claims.map((claim) => (
        <li key={claim.id}>
          <div className="spread">
            <strong>{claim.text}</strong>
            <RiskBadge level={claim.risk_level} />
          </div>
          <div className="small muted">
            Тип: {claim.claim_type} · требует подтверждения:{" "}
            {claim.requires_evidence ? "да" : "нет"} · подтверждение найдено:{" "}
            {claim.evidence_found ? "да" : "нет"} · confidence:{" "}
            {Math.round(claim.confidence * 100)}%
          </div>
        </li>
      ))}
    </ul>
  );
}
