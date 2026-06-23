import { Link } from "react-router-dom";

import { useCreatives } from "../api/hooks";
import { StatusBadge } from "../components/StatusBadge";

function formatDate(value: string): string {
  return new Date(value).toLocaleString();
}

export function DashboardPage() {
  const { data: creatives, isLoading, isError, error } = useCreatives();

  return (
    <div>
      <div className="spread" style={{ marginBottom: 16 }}>
        <h2 style={{ margin: 0 }}>Checks</h2>
        <Link className="btn" to="/creatives/new">
          + New check
        </Link>
      </div>

      {isLoading && <p className="muted">Загрузка…</p>}
      {isError && (
        <div className="alert alert-error">
          Не удалось загрузить список: {(error as Error)?.message}
        </div>
      )}

      {creatives && creatives.length === 0 && (
        <div className="card">
          <p className="muted" style={{ margin: 0 }}>
            Пока нет ни одной проверки. Создайте первую через «New check».
          </p>
        </div>
      )}

      {creatives && creatives.length > 0 && (
        <div className="card">
          <table>
            <thead>
              <tr>
                <th>Title</th>
                <th>Status</th>
                <th>Category</th>
                <th>Channel</th>
                <th>Created</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {creatives.map((creative) => (
                <tr key={creative.id}>
                  <td>
                    <Link to={`/creatives/${creative.id}`}>
                      {creative.title}
                    </Link>
                  </td>
                  <td>
                    <StatusBadge status={creative.status} />
                  </td>
                  <td>{creative.product_category}</td>
                  <td>{creative.channel}</td>
                  <td className="small muted">
                    {formatDate(creative.created_at)}
                  </td>
                  <td>
                    <Link to={`/creatives/${creative.id}/report`}>Report</Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
