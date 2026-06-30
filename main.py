import os
from datetime import datetime
from enum import Enum
from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

# Configuração da URL de conexão com o banco de dados Postgres
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/clinic_db")

# Criação da engine do SQLAlchemy
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Modelo de Dados - SQLAlchemy ORM
class Agendamento(Base):
    __tablename__ = "agendamentos"

    id = Column(Integer, primary_key=True, index=True)
    paciente = Column(String, nullable=False)
    medico = Column(String, nullable=False)
    data_hora = Column(DateTime, nullable=False)
    especialidade = Column(String, nullable=False)
    status = Column(String, nullable=False, default="agendado")

# Enums e Schemas do Pydantic para validação
class StatusEnum(str, Enum):
    agendado = "agendado"
    realizado = "realizado"
    cancelado = "cancelado"

class AgendamentoCreate(BaseModel):
    paciente: str = Field(..., min_length=1)
    medico: str = Field(..., min_length=1)
    data_hora: datetime
    especialidade: str = Field(..., min_length=1)
    status: StatusEnum = StatusEnum.agendado

class AgendamentoStatusUpdate(BaseModel):
    status: StatusEnum

class AgendamentoOut(BaseModel):
    id: int
    paciente: str
    medico: str
    data_hora: datetime
    especialidade: str
    status: str

    class Config:
        orm_mode = True
        from_attributes = True

# Inicialização da aplicação FastAPI
app = FastAPI(title="API de Agendamentos Médicos")

# Criação das tabelas se não existirem (usado principalmente no desenvolvimento)
# Nos testes, o conftest.py gerencia isso.
if os.getenv("ENV") != "testing":
    Base.metadata.create_all(bind=engine)

# Dependency Injection para obter a sessão do banco
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Rota GET /agendamentos - Retorna a lista de todos os agendamentos
@app.get("/agendamentos", response_model=list[AgendamentoOut], status_code=200)
def listar_agendamentos(db: Session = Depends(get_db)):
    return db.query(Agendamento).all()

# Rota POST /agendamentos - Cria um novo agendamento
@app.post("/agendamentos", response_model=AgendamentoOut, status_code=201)
def criar_agendamento(agendamento: AgendamentoCreate, db: Session = Depends(get_db)):
    if not agendamento.paciente.strip():
        raise HTTPException(status_code=422, detail="O nome do paciente não pode ser vazio")
    if not agendamento.medico.strip():
        raise HTTPException(status_code=422, detail="O nome do médico não pode ser vazio")
    if not agendamento.especialidade.strip():
        raise HTTPException(status_code=422, detail="A especialidade não pode ser vazia")

    db_agendamento = Agendamento(
        paciente=agendamento.paciente,
        medico=agendamento.medico,
        data_hora=agendamento.data_hora,
        especialidade=agendamento.especialidade,
        status=agendamento.status.value
    )
    db.add(db_agendamento)
    db.commit()
    db.refresh(db_agendamento)
    return db_agendamento

# Rota GET /agendamentos/{id} - Busca um agendamento pelo ID
@app.get("/agendamentos/{id}", response_model=AgendamentoOut, status_code=200)
def obter_agendamento(id: int, db: Session = Depends(get_db)):
    db_agendamento = db.query(Agendamento).filter(Agendamento.id == id).first()
    if not db_agendamento:
        raise HTTPException(status_code=404, detail="Agendamento não encontrado")
    return db_agendamento

# Rota PATCH /agendamentos/{id}/status - Atualiza o status
@app.patch("/agendamentos/{id}/status", response_model=AgendamentoOut, status_code=200)
def atualizar_status(id: int, status_update: AgendamentoStatusUpdate, db: Session = Depends(get_db)):
    db_agendamento = db.query(Agendamento).filter(Agendamento.id == id).first()
    if not db_agendamento:
        raise HTTPException(status_code=404, detail="Agendamento não encontrado")
    
    db_agendamento.status = status_update.status.value
    db.commit()
    db.refresh(db_agendamento)
    return db_agendamento

# Rota DELETE /agendamentos/{id} - Remove o agendamento
@app.delete("/agendamentos/{id}", status_code=204)
def deletar_agendamento(id: int, db: Session = Depends(get_db)):
    db_agendamento = db.query(Agendamento).filter(Agendamento.id == id).first()
    if not db_agendamento:
        raise HTTPException(status_code=404, detail="Agendamento não encontrado")
    
    db.delete(db_agendamento)
    db.commit()
    return
