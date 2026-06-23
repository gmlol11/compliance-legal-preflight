const COLORS: Record<string, string> = {
  draft: "#8a93a0",
  uploaded: "#2f5bd0",
  analysis_running: "#c9920a",
  analyzed: "#1f9d57",
  legal_review_required: "#d9622b",
  approved: "#1f9d57",
  rejected: "#c63434",
  needs_changes: "#c9920a",
  failed: "#c63434",
};

export function StatusBadge({ status }: { status: string }) {
  const color = COLORS[status] ?? "#8a93a0";
  return (
    <span className="badge" style={{ background: color }}>
      {status.replace(/_/g, " ")}
    </span>
  );
}
