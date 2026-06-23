export function ConfidenceBadge({ score }: { score: number }) {
  let color = "var(--ok)";
  if (score < 50) color = "var(--danger)";
  else if (score < 70) color = "var(--warn)";

  return (
    <span className="badge" style={{ background: color }}>
      Confidence: {score}
    </span>
  );
}
