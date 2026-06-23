import type { ReactNode } from "react";
import { Link } from "react-router-dom";

export function Layout({ children }: { children: ReactNode }) {
  return (
    <div>
      <header className="app-header">
        <h1>
          <Link to="/" style={{ color: "inherit" }}>
            Compliance Legal Preflight
          </Link>
        </h1>
        <nav>
          <Link to="/">Dashboard</Link>
          <Link to="/creatives/new">New check</Link>
        </nav>
      </header>
      <main className="container">
        <div className="disclaimer">
          Сервис выполняет предварительный pre-check рекламных материалов и не
          является юридической консультацией. Он не заменяет проверку
          квалифицированным юристом.
        </div>
        {children}
      </main>
    </div>
  );
}
