import os
from contextlib import asynccontextmanager

os.environ.setdefault("DATABASE_URL", "sqlite:///./usuarios.db")

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from app.database import Base, engine, SessionLocal
from app.auth.rotas import router as auth_router
from app.usuarios.rotas import router as usuarios_router
from app.usuarios import servico
from app.usuarios.esquemas import UsuarioCriar
from app.seguranca_http import CabecalhosDeSeguranca
from app.erros import NaoEncontrado, RegraDeNegocio, SemPermissao
from app.config import DOCS_ATIVA


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    Base.metadata.create_all(engine)

    if os.getenv("DADOS_EXEMPLO", "1") == "1":
        with SessionLocal() as db:
            if not servico.listar(db):
                senha = os.getenv("SENHA_EXEMPLO", "Helpdesk2026")

                contas = [
                    ("Admin TI", "admin@empresa.com", "admin"),
                    ("Ana Souza", "ana@empresa.com", "solicitante"),
                    ("Bruno Lima", "bruno@empresa.com", "solicitante"),
                    ("Carla Dias", "carla@empresa.com", "tecnico"),
                    ("Diego Rocha", "diego@empresa.com", "tecnico"),
                ]

                for nome, email, perfil in contas:
                    servico.criar(
                        db,
                        UsuarioCriar(
                            nome=nome,
                            email=email,
                            perfil=perfil,
                            senha=senha
                        )
                    )

    yield


app = FastAPI(
    title="HelpDesk TI - Serviço de Usuários",
    version="1.0.0",
    lifespan=ciclo_de_vida,
    docs_url="/docs" if DOCS_ATIVA else None,
    redoc_url=None,
    openapi_url="/openapi.json" if DOCS_ATIVA else None
)

app.add_middleware(CabecalhosDeSeguranca)

app.include_router(auth_router)
app.include_router(usuarios_router)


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
        content={"detail": "Registro já existente."}
    )


@app.get("/saude")
def saude():
    return {
        "status": "ok",
        "servico": "usuarios"
    }