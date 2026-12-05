"""An unqualified PostgreSQL URL must select the installed driver offline."""

import os
import subprocess
import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize("service, module", [("backend", "db.database"), ("etl", "Database.database")])
def test_postgresql_url_uses_bundled_driver_without_connecting(service, module):
    result = subprocess.run(
        [sys.executable, "-c", f"from {module} import engine; print(engine.dialect.driver)"],
        cwd=Path(__file__).resolve().parents[1] / "app" / service,
        env=os.environ | {"DATABASE_URL": "postgresql://example:example@localhost/unused"},
        capture_output=True, text=True, check=True,
    )
    assert result.stdout.strip() == "psycopg2"
