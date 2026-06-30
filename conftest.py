import os
from datetime import datetime
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Força o uso do banco de teste na porta 5433
TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL", "postgresql://postgres:password@localhost:5433/clinic_test_db")
os.environ["DATABASE_URL"] = TEST_DATABASE_URL
os.environ["ENV"] = "testing"

from main import app, Base, get_db, Agendamento

# Configura a engine de teste
test_engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

@pytest.fixture
def client():
    # Setup: (a) Cria as tabelas com Base.metadata.create_all
    Base.metadata.create_all(bind=test_engine)

    # (b) Define o override para get_db
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    # (c) Faz yield do TestClient
    with TestClient(app) as test_client:
        yield test_client

    # (d) Limpa o override e destrói as tabelas no teardown
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)

@pytest.fixture
def agendamento_existente(client):
    # Cria e persiste um agendamento inicial no banco de testes
    db = TestingSessionLocal()
    db_agendamento = Agendamento(
        paciente="Carlos Alberto",
        medico="Dra. Roberta",
        data_hora=datetime.fromisoformat("2026-07-05T14:30:00"),
        especialidade="Cardiologia",
        status="agendado"
    )
    db.add(db_agendamento)
    db.commit()
    db.refresh(db_agendamento)
    db.close()
    return db_agendamento
