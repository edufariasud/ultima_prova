import pytest
from datetime import datetime

# 1. Listar agendamentos quando o banco está vazio
def test_listar_agendamentos_vazio(client):
    response = client.get("/agendamentos")
    assert response.status_code == 200
    assert response.json() == []

# 2. Criar agendamento e verificar persistência no banco
def test_criar_agendamento_persistência(client):
    payload = {
        "paciente": "Maria Silva",
        "medico": "Dr. João",
        "data_hora": "2026-07-01T10:00:00",
        "especialidade": "Cardiologia",
        "status": "agendado"
    }
    response = client.post("/agendamentos", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["paciente"] == "Maria Silva"
    assert data["medico"] == "Dr. João"
    assert data["status"] == "agendado"
    assert "id" in data

    # Confirma a persistência buscando diretamente no banco de dados via GET
    get_resp = client.get(f"/agendamentos/{data['id']}")
    assert get_resp.status_code == 200
    assert get_resp.json()["paciente"] == "Maria Silva"

# 3. Criar agendamento e verificar que aparece na listagem
def test_criar_agendamento_e_listar(client):
    payload = {
        "paciente": "José Souza",
        "medico": "Dra. Ana",
        "data_hora": "2026-07-02T15:00:00",
        "especialidade": "Pediatria",
        "status": "agendado"
    }
    create_resp = client.post("/agendamentos", json=payload)
    assert create_resp.status_code == 201
    
    list_resp = client.get("/agendamentos")
    assert list_resp.status_code == 200
    items = list_resp.json()
    assert len(items) == 1
    assert items[0]["paciente"] == "José Souza"

# 4. Buscar agendamento por id — caso de sucesso
def test_obter_agendamento_sucesso(client, agendamento_existente):
    response = client.get(f"/agendamentos/{agendamento_existente.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["paciente"] == "Carlos Alberto"
    assert data["medico"] == "Dra. Roberta"
    assert data["especialidade"] == "Cardiologia"

# 5. Buscar agendamento com id inexistente — deve retornar 404
def test_obter_agendamento_inexistente(client):
    response = client.get("/agendamentos/9999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Agendamento não encontrado"

# 6. Atualizar status para "realizado" — deve refletir na busca subsequente
def test_atualizar_status_realizado(client, agendamento_existente):
    response = client.patch(
        f"/agendamentos/{agendamento_existente.id}/status",
        json={"status": "realizado"}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "realizado"

    # Confirma com GET subsequente
    get_resp = client.get(f"/agendamentos/{agendamento_existente.id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["status"] == "realizado"

# 7. Atualizar status com valor inválido — deve retornar 422
def test_atualizar_status_invalido(client, agendamento_existente):
    response = client.patch(
        f"/agendamentos/{agendamento_existente.id}/status",
        json={"status": "invalid_status_value"}
    )
    assert response.status_code == 422

# 7b. Atualizar status de agendamento inexistente — deve retornar 404
def test_atualizar_status_inexistente(client):
    response = client.patch(
        "/agendamentos/9999/status",
        json={"status": "realizado"}
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Agendamento não encontrado"

# 8. Deletar agendamento — deve retornar 204
def test_deletar_agendamento_sucesso(client, agendamento_existente):
    response = client.delete(f"/agendamentos/{agendamento_existente.id}")
    assert response.status_code == 204

# 9. Deletar agendamento e confirmar remoção com GET subsequente
def test_deletar_e_confirmar_remocao(client, agendamento_existente):
    del_resp = client.delete(f"/agendamentos/{agendamento_existente.id}")
    assert del_resp.status_code == 204

    get_resp = client.get(f"/agendamentos/{agendamento_existente.id}")
    assert get_resp.status_code == 404

# 10. Deletar agendamento inexistente — deve retornar 404
def test_deletar_inexistente(client):
    response = client.delete("/agendamentos/9999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Agendamento não encontrado"

# 11. Pelo menos 1 teste parametrizado com @pytest.mark.parametrize cobrindo payloads inválidos (status 422)
@pytest.mark.parametrize(
    "payload",
    [
        # Paciente com nome vazio (string vazia)
        {"paciente": "", "medico": "Dr. João", "data_hora": "2026-07-01T10:00:00", "especialidade": "Cardiologia", "status": "agendado"},
        # Paciente com nome vazio (apenas espaços)
        {"paciente": "   ", "medico": "Dr. João", "data_hora": "2026-07-01T10:00:00", "especialidade": "Cardiologia", "status": "agendado"},
        # Médico com nome vazio (apenas espaços)
        {"paciente": "Maria Silva", "medico": "   ", "data_hora": "2026-07-01T10:00:00", "especialidade": "Cardiologia", "status": "agendado"},
        # Especialidade vazia
        {"paciente": "Maria Silva", "medico": "Dr. João", "data_hora": "2026-07-01T10:00:00", "especialidade": "   ", "status": "agendado"},
        # Status inválido
        {"paciente": "Maria Silva", "medico": "Dr. João", "data_hora": "2026-07-01T10:00:00", "especialidade": "Cardiologia", "status": "canceladissimo"},
        # Data no formato incorreto (inválido para ISO 8601)
        {"paciente": "Maria Silva", "medico": "Dr. João", "data_hora": "quinta-feira", "especialidade": "Cardiologia", "status": "agendado"},
        # Faltando campo obrigatório (medico)
        {"paciente": "Maria Silva", "data_hora": "2026-07-01T10:00:00", "especialidade": "Cardiologia", "status": "agendado"},
    ]
)
def test_criar_agendamento_payloads_invalidos(client, payload):
    response = client.post("/agendamentos", json=payload)
    assert response.status_code == 422

# 12. Pelo menos 1 teste que valide que o banco está isolado entre execuções
def test_isolamento_passo_1_criar(client):
    payload = {
        "paciente": "Paciente Isolamento",
        "medico": "Dr. Isolado",
        "data_hora": "2026-07-01T10:00:00",
        "especialidade": "Clínica Geral",
        "status": "agendado"
    }
    response = client.post("/agendamentos", json=payload)
    assert response.status_code == 201

def test_isolamento_passo_2_verificar_vazio(client):
    # Como os testes são isolados através do setup/teardown da fixture client
    # (que faz o drop_all e create_all), o registro inserido no teste passo_1
    # não deve existir neste teste.
    response = client.get("/agendamentos")
    assert response.status_code == 200
    assert response.json() == []
