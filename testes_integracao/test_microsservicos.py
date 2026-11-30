
import os
import httpx
import pytest

from dotenv import dotenv_values

url = "http://localhost:8000"

config = dotenv_values(".env")
senha = os.getenv("SENHA_EXEMPLO") or config.get("SENHA_EXEMPLO")


def entrar(email):
    resposta = httpx.post(f"{url}/auth/login", json={
        "email": email,
        "senha": senha
    })

    assert resposta.status_code == 200

    token = resposta.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


# Verifica se o gateway esta funcionando
def test_gateway():
    resposta = httpx.get(f"{url}/saude")
    assert resposta.status_code == 200
    assert resposta.json()["status"] == "ok"


# Testa o login
def test_login():
    assert entrar("carla@empresa.com")


# Bloqueia quem nao esta logado
def test_sem_login():
    resposta = httpx.get(f"{url}/chamados")
    assert resposta.status_code == 401


# Bloqueia tokens invalidos
def test_token_invalido():
    resposta = httpx.get(f"{url}/chamados", headers={
        "Authorization": "Bearer token-invalido"
    })

    assert resposta.status_code == 401


# Consulta os equipamentos
def test_inventario():
    cabecalho = entrar("carla@empresa.com")

    resposta = httpx.get(
        f"{url}/ativos",
        headers=cabecalho
    )

    assert resposta.status_code == 200


# Verifica a permissao do solicitante
def test_permissao():
    cabecalho = entrar("ana@empresa.com")

    resposta = httpx.post(
        f"{url}/ativos",
        headers=cabecalho,
        json={
            "patrimonio": "TESTE-SEGURANCA",
            "tipo": "computador",
            "descricao": "Equipamento de teste",
            "setor": "TI"
        }
    )

    assert resposta.status_code == 403


# Testa o atendimento completo
def test_fluxo_chamado():
    cabecalho = entrar("carla@empresa.com")

    resposta = httpx.post(
        f"{url}/chamados",
        headers=cabecalho,
        json={
            "titulo": "Teste automatizado",
            "descricao": "Verificando a abertura de chamados.",
            "prioridade": "alta",
            "ativo_id": 1
        }
    )

    assert resposta.status_code == 201

    chamado_id = resposta.json()["id"]

    resposta = httpx.patch(
        f"{url}/chamados/{chamado_id}/atribuir",
        headers=cabecalho,
        json={"tecnico_id": 4}
    )

    assert resposta.status_code == 200

    resposta = httpx.patch(
        f"{url}/chamados/{chamado_id}/status",
        headers=cabecalho,
        json={"status": "resolvido"}
    )

    assert resposta.status_code == 200
    assert resposta.json()["status"] == "resolvido"


# Impede acesso ao chamado de outra pessoa
def test_chamado_privado():
    carla = entrar("carla@empresa.com")
    ana = entrar("ana@empresa.com")

    resposta = httpx.post(
        f"{url}/chamados",
        headers=carla,
        json={
            "titulo": "Teste de privacidade",
            "descricao": "Verificando o acesso aos chamados.",
            "prioridade": "media",
            "ativo_id": None
        }
    )

    assert resposta.status_code == 201

    chamado_id = resposta.json()["id"]

    resposta = httpx.get(
        f"{url}/chamados/{chamado_id}",
        headers=ana
    )

    assert resposta.status_code == 404
