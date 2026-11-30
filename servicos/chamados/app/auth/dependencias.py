from types import SimpleNamespace as Usuario

import os
import httpx

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.auth import tokens

esquema = HTTPBearer(auto_error=False)

url_usuarios = os.getenv("URL_USUARIOS", "http://127.0.0.1:8001")



def usuario_atual(
    credenciais: HTTPAuthorizationCredentials = Depends(esquema)
):
    if not credenciais:
        raise HTTPException(
            status_code=401,
            detail="Você precisa fazer login.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    token = credenciais.credentials

    try:
        id_usuario = tokens.ler(token)
    except tokens.TokenInvalido:
        raise HTTPException(
            status_code=401,
            detail="Token inválido ou expirado."
        )

    # Consulta o servico de usuarios
    try:
        resposta = httpx.get(
            f"{url_usuarios}/auth/eu",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Serviço de usuários indisponível."
        )

    if resposta.status_code == 401:
        raise HTTPException(
            status_code=401,
            detail="Usuário não autenticado."
        )

    if resposta.status_code != 200:
        raise HTTPException(
            status_code=503,
            detail="Erro ao consultar o usuário."
        )

    usuario = resposta.json()

    if usuario.get("id") != id_usuario:
        raise HTTPException(
            status_code=401,
            detail="Usuário inválido."
        )

    return Usuario(id=usuario["id"], perfil=usuario["perfil"], token=token)


# Verifica a permissao do usuario
def exigir_perfil(*perfis):

    def verificar(usuario=Depends(usuario_atual)):

        if usuario.perfil not in perfis:
            raise HTTPException(
                status_code=403,
                detail="Você não tem permissão."
            )

        return usuario

    return verificar
