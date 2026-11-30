
import os
import httpx

from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse, Response

from app.seguranca_http import CabecalhosDeSeguranca
from app.config import TAMANHO_MAXIMO_REQUISICAO

app = FastAPI(
    title="HelpDesk TI - Gateway",
    version="1.0.0",
    docs_url=None,
    redoc_url=None,
    openapi_url=None
)

app.add_middleware(CabecalhosDeSeguranca)

pasta_web = Path(__file__).parent / "web"

url_usuarios = os.getenv(
    "URL_USUARIOS", "http://127.0.0.1:8001"
)

url_inventario = os.getenv(
    "URL_INVENTARIO", "http://127.0.0.1:8002"
)

url_chamados = os.getenv(
    "URL_CHAMADOS", "http://127.0.0.1:8003"
)


# Enderecos dos servicos
servicos = {
    "auth": url_usuarios,
    "usuarios": url_usuarios,
    "ativos": url_inventario,
    "chamados": url_chamados,
    "notificacoes": url_chamados
}


# Carrega a interface do sistema
@app.get("/")
def inicio():
    return FileResponse(pasta_web / "index.html")


@app.get("/app.js")
def javascript():
    return FileResponse(
        pasta_web / "app.js",
        media_type="text/javascript"
    )


@app.get("/estilo.css")
def estilo():
    return FileResponse(
        pasta_web / "estilo.css",
        media_type="text/css"
    )


@app.get("/saude")
def saude():
    return {
        "status": "ok",
        "servico": "gateway"
    }


# Encaminha as requisicoes para o servico correto
@app.api_route(
    "/{caminho:path}",
    methods=["GET", "POST", "PUT", "PATCH", "DELETE"]
)
async def encaminhar(caminho: str, request: Request):

    rota = caminho.split("/")[0]
    destino = servicos.get(rota)

    if not destino:
        return JSONResponse(
            status_code=404,
            content={"detail": "Rota não encontrada."}
        )

    cabecalhos = {}

    for nome in ("authorization", "content-type", "accept"):
        if nome in request.headers:
            cabecalhos[nome] = request.headers[nome]

    corpo = bytearray()

    async for parte in request.stream():
        corpo.extend(parte)

        if len(corpo) > TAMANHO_MAXIMO_REQUISICAO:
            return JSONResponse(
                status_code=413,
                content={"detail": "Requisição grande demais."}
            )

    try:
        async with httpx.AsyncClient(timeout=10) as cliente:

            resposta = await cliente.request(
                method=request.method,
                url=f"{destino}/{caminho}",
                headers=cabecalhos,
                params=request.query_params.multi_items(),
                content=bytes(corpo)
            )

    except httpx.RequestError:
        return JSONResponse(
            status_code=503,
            content={"detail": "Serviço indisponível no momento."}
        )

    cabecalhos_resposta = {
        nome: resposta.headers[nome]
        for nome in ("content-type", "www-authenticate", "retry-after")
        if nome in resposta.headers
    }

    cabecalhos_resposta["Cache-Control"] = "no-store"

    return Response(
        content=resposta.content,
        status_code=resposta.status_code,
        headers=cabecalhos_resposta
    )
