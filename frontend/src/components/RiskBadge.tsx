import type { RiskLevel } from "../types";

const COLORS: Record<string, string> = {
  low: "var(--risk-low)",
  medium: "var(--risk-medium)",
  high: "var(--risk-high)",
  critical: "var(--risk-critical)",
};

export function RiskBadge({
  level,
  score,
}: {
  level: RiskLevel | string;
  score?: number;
}) {
  const color = COLORS[level] ?? "var(--muted)";
  return (
    <span className="badge" style={{ background: color }}>
      Risk: {level}
      {score !== undefined ? ` · ${score}` : ""}
    </span>
  );
}
