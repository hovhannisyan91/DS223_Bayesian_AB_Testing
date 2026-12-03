"""An unqualified PostgreSQL URL must select the installed driver offline."""

import os
import subprocess
import sys


def test_postgresql_url_uses_bundled_driver_without_connecting():
    result = subprocess.run(
        [sys.executable, "-c", "from app.backend.db.database import engine; print(engine.dialect.driver)"],
        env=os.environ | {"DATABASE_URL": "postgresql://example:example@localhost/unused"},
        capture_output=True, text=True, check=True,
    )
    assert result.stdout.strip() == "psycopg2"
