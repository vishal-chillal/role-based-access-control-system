# tests/conftest.py
import os

import pytest
from sqlalchemy import create_engine, text


@pytest.fixture(scope="session", autouse=True)
def ensure_test_databases():
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        return

    if "rbac_unit_test" not in db_url and "rbac_integration_test" not in db_url:
        return

    admin_url = db_url.rsplit("/", 1)[0] + "/postgres"
    db_name = db_url.rsplit("/", 1)[-1]

    engine = create_engine(admin_url)

    with engine.connect() as conn:
        conn = conn.execution_options(isolation_level="AUTOCOMMIT")

        exists = conn.execute(
            text("SELECT 1 FROM pg_database WHERE datname = :db_name"),
            {"db_name": db_name},
        ).scalar()

        if not exists:
            conn.execute(text(f'CREATE DATABASE "{db_name}"'))
