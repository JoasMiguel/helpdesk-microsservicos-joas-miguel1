import os
from contextlib import asynccontextmanager

os.environ.setdefault("DATABASE_URL", "sqlite:///./chamados.db")

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from app.database import Base, engine
from app.config import DOCS_ATIVA
from app.chamados.rotas import router as chamados_router
from app.notificacoes.rotas import router as notificacoes_router
from app.seguranca_http import CabecalhosDeSeguranca
from app.erros import NaoEncontrado, RegraDeNegocio, SemPermissao


# Cria as tabelas do banco de chamados
@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(
    title="HelpDesk TI - Serviço de Chamados",
    version="1.0.0",
    lifespan=ciclo_de_vida,
    docs_url="/docs" if DOCS_ATIVA else None,
    redoc_url=None,
    openapi_url="/openapi.json" if DOCS_ATIVA else None
)

app.add_middleware(CabecalhosDeSeguranca)

app.include_router(chamados_router)
app.include_router(notificacoes_router)


# Tratamento dos erros
@app.exception_handler(NaoEncontrado)
def erro_nao_encontrado(request: Request, erro: NaoEncontrado):
    return JSONResponse(
        status_code=404,
        content={"detail": str(erro)}
    )


@app.exception_handler(RegraDeNegocio)
def erro_regra(request: Request, erro: RegraDeNegocio):
    return JSONResponse(
        status_code=422,
        content={"detail": str(erro)}
    )


@app.exception_handler(SemPermissao)
def erro_permissao(request: Request, erro: SemPermissao):
    return JSONResponse(
        status_code=403,
        content={"detail": str(erro)}
    )


@app.exception_handler(IntegrityError)
def erro_conflito(request: Request, erro: IntegrityError):
    return JSONResponse(
        status_code=409,
        content={"detail": "Erro ao salvar o registro."}
    )


# Verifica se o servico esta funcionando
@app.get("/saude")
def saude():
    return {
        "status": "ok",
        "servico": "chamados"
    }