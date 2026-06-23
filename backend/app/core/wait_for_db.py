"""Block until the database accepts connections.

Used by the container entrypoint so migrations/server start only after Postgres
is ready. Keeps the backend resilient to docker-compose start ordering.
"""
import sys
import time

from sqlalchemy import text

from app.core.database import engine


def wait_for_db(max_attempts: int = 30, delay_seconds: float = 2.0) -> bool:
    for attempt in range(1, max_attempts + 1):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print(f"[wait_for_db] database is ready (attempt {attempt})")
            return True
        except Exception as exc:  # noqa: BLE001 - we want to retry on any failure
            print(f"[wait_for_db] attempt {attempt}/{max_attempts} failed: {exc}")
            time.sleep(delay_seconds)
    return False


if __name__ == "__main__":
    if not wait_for_db():
        print("[wait_for_db] database never became available")
        sys.exit(1)
