"""Integration tests use a separate, randomly named real MySQL database."""
import os
import re
import uuid

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy import URL, create_engine, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.config import ROOT, get_settings
from app.database import Base, get_session
from app.main import app


@pytest.fixture(scope='session')
def mysql_engine():
    load_dotenv(ROOT / '.env')
    settings = get_settings()
    password = os.getenv('MYSQL_ROOT_PASSWORD')
    if not password:
        pytest.skip('MYSQL_ROOT_PASSWORD is required for isolated MySQL integration tests.')
    admin = create_engine(URL.create('mysql+pymysql', username='root', password=password,
                                    host=settings.db_host, port=settings.db_port),
                          connect_args={'connect_timeout': 3})
    name = 'healthnote_test_' + uuid.uuid4().hex[:12]
    try:
        with admin.begin() as connection:
            connection.execute(text(f'CREATE DATABASE `{name}` CHARACTER SET utf8mb4'))
    except OperationalError:
        admin.dispose()
        pytest.skip('MySQL is unavailable. Start the database to run integration tests.')
    engine = create_engine(URL.create('mysql+pymysql', username='root', password=password,
                                     host=settings.db_host, port=settings.db_port, database=name))
    yield engine
    engine.dispose()
    # Only the temporary database created above is removed; never the application database.
    assert re.fullmatch(r'healthnote_test_[a-f0-9]{12}', name)
    with admin.begin() as connection:
        connection.execute(text(f'DROP DATABASE `{name}`'))
    admin.dispose()


@pytest.fixture
def client(mysql_engine, monkeypatch):
    Base.metadata.create_all(mysql_engine)
    monkeypatch.setattr(get_settings(), 'ai_provider', 'demo')

    def override_session():
        with Session(mysql_engine, expire_on_commit=False) as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    # No lifespan here: schema creation above deliberately targets the isolated DB.
    client = TestClient(app, headers={'X-Requested-With': 'HealthNote'})
    yield client
    client.close()
    app.dependency_overrides.clear()
    Base.metadata.drop_all(mysql_engine)
