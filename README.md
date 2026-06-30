# API de Agendamentos Médicos (FastAPI + Pytest + Docker PostgreSQL)

Este repositório contém a implementação de uma API REST para gerenciamento de agendamentos médicos desenvolvida com **FastAPI**, **SQLAlchemy** e **Pydantic**, além de uma suíte completa de testes automatizados com **Pytest** rodando contra um banco de dados real **PostgreSQL** orquestrado via **Docker Compose**.

---

## 🚀 Como Executar o Projeto e os Testes

### 1. Requisitos Prévios
Certifique-se de ter instalado em sua máquina:
* Docker e Docker Compose
* Python 3.10+ (ou ambiente virtual correspondente)

### 2. Subir o Banco de Dados com Docker
Para iniciar os bancos de dados PostgreSQL (um para desenvolvimento e outro isolado para testes):
```bash
docker-compose up -d
```
> **Nota:** Se quiser subir apenas o banco de testes: `docker-compose up -d db_test`.
> Ambos possuem healthcheck configurado. O banco de teste roda na porta **5433** e o de desenvolvimento na porta **5432**.

### 3. Instalar as Dependências do Python
Crie e ative um ambiente virtual (`venv`), e depois instale os pacotes:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 4. Executar os Testes Automatizados
O comando exato para rodar todos os testes com relatório de cobertura de código é:
```bash
pytest --cov=main -v
```

---

## 📊 Saída Esperada do Pytest
Abaixo está o log de saída de execução real obtido ao rodar a suíte com os 20 casos de testes:

```text
============================= test session starts ==============================
platform linux -- Python 3.14.6, pytest-9.1.1, pluggy-1.6.0 -- /home/eduardo/Temp/prova_ultima/teste_automatizado/venv/bin/python3
cachedir: .pytest_cache
rootdir: /home/eduardo/Temp/prova_ultima/teste_automatizado
configfile: pytest.ini
testpaths: tests
plugins: anyio-4.14.1, cov-7.1.0
collecting ... collected 20 items

tests/test_agendamentos.py::test_listar_agendamentos_vazio PASSED        [  5%]
tests/test_agendamentos.py::test_criar_agendamento_persistência PASSED   [ 10%]
tests/test_agendamentos.py::test_criar_agendamento_e_listar PASSED       [ 15%]
tests/test_agendamentos.py::test_obter_agendamento_sucesso PASSED        [ 20%]
tests/test_agendamentos.py::test_obter_agendamento_inexistente PASSED    [ 25%]
tests/test_agendamentos.py::test_atualizar_status_realizado PASSED       [ 30%]
tests/test_agendamentos.py::test_atualizar_status_invalido PASSED        [ 35%]
tests/test_agendamentos.py::test_atualizar_status_inexistente PASSED     [ 40%]
tests/test_agendamentos.py::test_deletar_agendamento_sucesso PASSED      [ 45%]
tests/test_agendamentos.py::test_deletar_e_confirmar_remocao PASSED      [ 50%]
tests/test_agendamentos.py::test_deletar_inexistente PASSED              [ 55%]
tests/test_agendamentos.py::test_criar_agendamento_payloads_invalidos[payload0] PASSED [ 60%]
tests/test_agendamentos.py::test_criar_agendamento_payloads_invalidos[payload1] PASSED [ 65%]
tests/test_agendamentos.py::test_criar_agendamento_payloads_invalidos[payload2] PASSED [ 70%]
tests/test_agendamentos.py::test_criar_agendamento_payloads_invalidos[payload3] PASSED [ 75%]
tests/test_agendamentos.py::test_criar_agendamento_payloads_invalidos[payload4] PASSED [ 80%]
tests/test_agendamentos.py::test_criar_agendamento_payloads_invalidos[payload5] PASSED [ 85%]
tests/test_agendamentos.py::test_criar_agendamento_payloads_invalidos[payload6] PASSED [ 90%]
tests/test_agendamentos.py::test_isolamento_passo_1_criar PASSED         [ 95%]
tests/test_agendamentos.py::test_isolamento_passo_2_verificar_vazio PASSED [100%]

================================ tests coverage ================================
_______________ coverage: platform linux, python 3.14.6-final-0 ________________

Name      Stmts   Miss  Cover   Missing
---------------------------------------
main.py      81      5    94%   63, 67-71
---------------------------------------
TOTAL        81      5    94%
======================== 20 passed, 2 warnings in 1.50s ========================
```

---

## 🔒 Como o Isolamento entre Testes Funciona

O isolamento é alcançado no ciclo de vida da fixture `client` implementada no arquivo `conftest.py`:

1. **Setup por Teste**: Antes de cada função de teste individual rodar, o pytest executa a primeira parte do `client`. Ela realiza um `Base.metadata.create_all(bind=test_engine)` para criar a estrutura limpa de tabelas no banco PostgreSQL de testes (`clinic_test_db`).
2. **Substituição de Dependência**: A dependência de banco de dados da API (`get_db`) é substituída via `app.dependency_overrides` para direcionar todas as queries da API para o banco de testes (porta **5433**).
3. **Execução**: O teste roda simulando requisições com o `TestClient`.
4. **Teardown por Teste**: Após a conclusão de cada teste, a fixture limpa as substituições e executa um `Base.metadata.drop_all(bind=test_engine)`, excluindo completamente todas as tabelas e registros criados durante a execução do teste.

Esse processo garante que cada teste execute de maneira totalmente independente, impedindo vazamento de dados (*data leaks*) e permitindo que a suíte passe perfeitamente em qualquer ordem de execução.
