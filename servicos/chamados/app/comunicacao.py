import os
import httpx

from fastapi import HTTPException
from app.erros import NaoEncontrado, RegraDeNegocio

url_usuarios = os.getenv("URL_USUARIOS", "http://127.0.0.1:8001")
url_inventario = os.getenv("URL_INVENTARIO", "http://127.0.0.1:8002")


# Consulta os outros serviços
def consultar(url, token, nome_servico):
    try:
        resposta = httpx.get(
            url,
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail=f"Serviço de {nome_servico} indisponível."
        )

    if resposta.status_code == 404:
        raise NaoEncontrado("Registro não encontrado.")

    if resposta.status_code in (401, 403):
        raise HTTPException(
            status_code=resposta.status_code,
            detail="Acesso não autorizado."
        )

    if resposta.status_code != 200:
        raise HTTPException(
            status_code=503,
            detail=f"Erro ao consultar {nome_servico}."
        )

    return resposta.json()


# Verifica se o técnico existe
def obter_tecnico(tecnico_id, token):
    tecnico = consultar(
        f"{url_usuarios}/usuarios/{tecnico_id}",
        token,
        "usuários"
    )

    if tecnico["perfil"] != "tecnico":
        raise RegraDeNegocio("O usuário informado não é um técnico.")

    return tecnico


# Consulta o equipamento do chamado
def obter_equipamento(ativo_id, token):
    return consultar(
        f"{url_inventario}/ativos/{ativo_id}",
        token,
        "inventário"
    )