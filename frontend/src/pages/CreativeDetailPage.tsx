import { Link, useParams } from "react-router-dom";

import {
  useCreative,
  useCreativeFiles,
  useReport,
  useRunAnalysis,
  useUploadFile,
} from "../api/hooks";
import { FileUploader } from "../components/FileUploader";
import { StatusBadge } from "../components/StatusBadge";

export function CreativeDetailPage() {
  const { id = "" } = useParams();
  const { data: creative, isLoading } = useCreative(id);
  const { data: files } = useCreativeFiles(id);
  const upload = useUploadFile(id);
  const runAnalysis = useRunAnalysis(id);
  const report = useReport(id);

  if (isLoading) return <p className="muted">Загрузка…</p>;
  if (!creative)
    return <div className="alert alert-error">Creative не найден.</div>;

  const hasFile = (files?.length ?? 0) > 0;
  const hasReport = report.isSuccess && Boolean(report.data);

  return (
    <div>
      <div className="spread" style={{ marginBottom: 16 }}>
        <h2 style={{ margin: 0 }}>{creative.title}</h2>
        <StatusBadge status={creative.status} />
      </div>

      <div className="card">
        <h3>Metadata</h3>
        <table>
          <tbody>
            <tr>
              <th>Creative type</th>
              <td>{creative.creative_type}</td>
            </tr>
            <tr>
              <th>Channel</th>
              <td>{creative.channel}</td>
            </tr>
            <tr>
              <th>Product category</th>
              <td>{creative.product_category}</td>
            </tr>
            <tr>
              <th>Audience</th>
              <td>{creative.audience}</td>
            </tr>
            <tr>
              <th>Context</th>
              <td className="small muted">
                {JSON.stringify(creative.context_json)}
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div className="card">
        <h3>Upload file</h3>
        <FileUploader
          onUpload={(file) => upload.mutate(file)}
          isUploading={upload.isPending}
        />
        {upload.isError && (
          <div className="alert alert-error" style={{ marginTop: 12 }}>
            {(upload.error as Error)?.message}
          </div>
        )}

        {hasFile && (
          <div style={{ marginTop: 14 }}>
            <h3>Uploaded files</h3>
            <ul className="clean">
              {files!.map((f) => (
                <li key={f.id} className="spread">
                  <span>{f.filename}</span>
                  <span className="small muted">
                    {f.mime_type} · {Math.round(f.size_bytes / 1024)} KB
                  </span>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>

      <div className="card">
        <h3>Analysis</h3>
        <p className="small muted">
          Запускает mock-анализ (пока без реального AI/OCR) и формирует отчет.
        </p>
        <div className="row">
          <button
            className="btn"
            disabled={!hasFile || runAnalysis.isPending}
            onClick={() => runAnalysis.mutate()}
          >
            {runAnalysis.isPending ? "Running analysis…" : "Run analysis"}
          </button>
          {!hasFile && (
            <span className="small muted">
              Сначала загрузите файл, чтобы запустить анализ.
            </span>
          )}
        </div>

        {runAnalysis.isError && (
          <div className="alert alert-error" style={{ marginTop: 12 }}>
            {(runAnalysis.error as Error)?.message}
          </div>
        )}
        {runAnalysis.isSuccess && (
          <div className="alert alert-success" style={{ marginTop: 12 }}>
            Анализ завершен (job {runAnalysis.data.analysis_job_id.slice(0, 8)}…,
            статус: {runAnalysis.data.status}).
          </div>
        )}

        {(hasReport || runAnalysis.isSuccess) && (
          <div style={{ marginTop: 12 }}>
            <Link className="btn btn-secondary" to={`/creatives/${id}/report`}>
              Open report →
            </Link>
          </div>
        )}
      </div>
    </div>
  );
}
