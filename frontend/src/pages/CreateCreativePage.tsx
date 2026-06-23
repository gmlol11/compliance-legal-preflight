import { useState } from "react";
import { useNavigate } from "react-router-dom";

import { useCreateCreative, useProjects } from "../api/hooks";
import type { CreativeCreate } from "../types";

const CREATIVE_TYPES = ["image", "video", "landing", "text", "unknown"];
const CHANNELS = ["internet", "social", "outdoor", "print", "tv", "radio", "unknown"];
const AUDIENCES = ["general", "children", "adults_only", "unknown"];

export function CreateCreativePage() {
  const navigate = useNavigate();
  const { data: projects } = useProjects();
  const createCreative = useCreateCreative();

  const [form, setForm] = useState<CreativeCreate>({
    title: "",
    project_id: null,
    creative_type: "image",
    channel: "internet",
    product_category: "general",
    audience: "general",
    context_json: {},
  });
  const [contextComment, setContextComment] = useState("");

  const update = (patch: Partial<CreativeCreate>) =>
    setForm((prev) => ({ ...prev, ...patch }));

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const payload: CreativeCreate = {
      ...form,
      project_id: form.project_id || null,
      context_json: contextComment ? { comment: contextComment } : {},
    };
    createCreative.mutate(payload, {
      onSuccess: (creative) => navigate(`/creatives/${creative.id}`),
    });
  };

  return (
    <div>
      <h2>Create creative</h2>
      <form className="card" onSubmit={handleSubmit}>
        <div className="field">
          <label htmlFor="title">Title *</label>
          <input
            id="title"
            required
            value={form.title}
            onChange={(e) => update({ title: e.target.value })}
            placeholder="Например: Баннер карты с кэшбэком"
          />
        </div>

        <div className="field">
          <label htmlFor="project">Project / client (optional)</label>
          <select
            id="project"
            value={form.project_id ?? ""}
            onChange={(e) => update({ project_id: e.target.value || null })}
          >
            <option value="">— без проекта —</option>
            {projects?.map((p) => (
              <option key={p.id} value={p.id}>
                {p.title}
                {p.client_name ? ` (${p.client_name})` : ""}
              </option>
            ))}
          </select>
        </div>

        <div className="row">
          <div className="field" style={{ flex: 1 }}>
            <label htmlFor="creative_type">Creative type</label>
            <select
              id="creative_type"
              value={form.creative_type}
              onChange={(e) => update({ creative_type: e.target.value })}
            >
              {CREATIVE_TYPES.map((t) => (
                <option key={t} value={t}>
                  {t}
                </option>
              ))}
            </select>
          </div>

          <div className="field" style={{ flex: 1 }}>
            <label htmlFor="channel">Channel</label>
            <select
              id="channel"
              value={form.channel}
              onChange={(e) => update({ channel: e.target.value })}
            >
              {CHANNELS.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="row">
          <div className="field" style={{ flex: 1 }}>
            <label htmlFor="product_category">Product category</label>
            <input
              id="product_category"
              value={form.product_category}
              onChange={(e) => update({ product_category: e.target.value })}
              placeholder="general, financial, medical, …"
            />
          </div>

          <div className="field" style={{ flex: 1 }}>
            <label htmlFor="audience">Audience</label>
            <select
              id="audience"
              value={form.audience}
              onChange={(e) => update({ audience: e.target.value })}
            >
              {AUDIENCES.map((a) => (
                <option key={a} value={a}>
                  {a}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="field">
          <label htmlFor="context">Context comment (optional)</label>
          <textarea
            id="context"
            value={contextComment}
            onChange={(e) => setContextComment(e.target.value)}
            placeholder="Дополнительный контекст: акция, скидка, особенности предложения…"
          />
        </div>

        {createCreative.isError && (
          <div className="alert alert-error">
            {(createCreative.error as Error)?.message}
          </div>
        )}

        <button className="btn" type="submit" disabled={createCreative.isPending}>
          {createCreative.isPending ? "Creating…" : "Create creative"}
        </button>
      </form>
    </div>
  );
}
