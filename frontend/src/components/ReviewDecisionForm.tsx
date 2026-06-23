import { useState } from "react";

import type { ReviewDecisionType } from "../types";

const DECISIONS: { value: ReviewDecisionType; label: string }[] = [
  { value: "approved", label: "Approved" },
  { value: "rejected", label: "Rejected" },
  { value: "needs_changes", label: "Needs changes" },
  { value: "legal_review_required", label: "Legal review required" },
];

export function ReviewDecisionForm({
  onSubmit,
  isSubmitting,
  isSuccess,
  error,
}: {
  onSubmit: (payload: {
    decision: ReviewDecisionType;
    comment: string;
    reviewer_name: string | null;
  }) => void;
  isSubmitting: boolean;
  isSuccess: boolean;
  error?: string | null;
}) {
  const [decision, setDecision] = useState<ReviewDecisionType>("approved");
  const [comment, setComment] = useState("");
  const [reviewerName, setReviewerName] = useState("");

  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        onSubmit({
          decision,
          comment,
          reviewer_name: reviewerName || null,
        });
      }}
    >
      <div className="field">
        <label htmlFor="decision">Decision</label>
        <select
          id="decision"
          value={decision}
          onChange={(e) => setDecision(e.target.value as ReviewDecisionType)}
        >
          {DECISIONS.map((d) => (
            <option key={d.value} value={d.value}>
              {d.label}
            </option>
          ))}
        </select>
      </div>

      <div className="field">
        <label htmlFor="reviewer">Reviewer name (optional)</label>
        <input
          id="reviewer"
          value={reviewerName}
          onChange={(e) => setReviewerName(e.target.value)}
          placeholder="Имя проверяющего"
        />
      </div>

      <div className="field">
        <label htmlFor="comment">Comment</label>
        <textarea
          id="comment"
          value={comment}
          onChange={(e) => setComment(e.target.value)}
          placeholder="Комментарий к решению"
        />
      </div>

      {error && <div className="alert alert-error">{error}</div>}
      {isSuccess && (
        <div className="alert alert-success">Решение сохранено.</div>
      )}

      <button className="btn" type="submit" disabled={isSubmitting}>
        {isSubmitting ? "Saving…" : "Save decision"}
      </button>
    </form>
  );
}
