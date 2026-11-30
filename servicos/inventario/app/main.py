
import os
from contextlib import asynccontextmanager

os.environ.setdefault("DATABASE_URL", "sqlite:///./inventario.db")

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from app.database import Base, engine, SessionLocal
from app.config import DOCS_ATIVA
from app.inventario.rotas import router
from app.inventario import servico
from app.inventario.esquemas import AtivoCriar
from app.seguranca_http import CabecalhosDeSeguranca
from app.erros import NaoEncontrado, RegraDeNegocio, SemPermissao


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    Base.metadata.create_all(engine)

    if os.getenv("DADOS_EXEMPLO", "1") == "1":
        with SessionLocal() as db:
            if not servico.listar(db):
                equipamentos = [
                    ("PAT-0001", "computador", "Desktop Dell OptiPlex", "Financeiro"),
                    ("PAT-0002", "impressora", "Impressora HP LaserJet", "RH"),
                    ("PAT-0003", "notebook", "Notebook Lenovo ThinkPad", "TI"),
                ]

                for patrimonio, tipo, descricao, setor in equipamentos:
                    servico.criar(
                        db,
                        AtivoCriar(
                            patrimonio=patrimonio,
                            tipo=tipo,
                            descricao=descricao,
                            setor=setor
                        )
                    )

    yield


app = FastAPI(
    title="HelpDesk TI - Serviço de Inventário",
    version="1.0.0",
    lifespan=ciclo_de_vida,
    docs_url="/docs" if DOCS_ATIVA else None,
    redoc_url=None,
    openapi_url="/openapi.json" if DOCS_ATIVA else None
)

app.add_middleware(CabecalhosDeSeguranca)
app.include_router(router)


@app.exception_handler(NaoEncontrado)
def erro_nao_encontrado(request: Request, erro: NaoEncontrado):
    return JSONResponse(status_code=404, content={"detail": str(erro)})


@app.exception_handler(RegraDeNegocio)
def erro_regra(request: Request, erro: RegraDeNegocio):
    return JSONResponse(status_code=422, content={"detail": str(erro)})


@app.exception_handler(SemPermissao)
def erro_permissao(request: Request, erro: SemPermissao):
    return JSONResponse(status_code=403, content={"detail": str(erro)})


@app.exception_handler(IntegrityError)
def erro_conflito(request: Request, erro: IntegrityError):
    return JSONResponse(
        status_code=409,
        content={"detail": "Equipamento já cadastrado."}
    )


@app.get("/saude")
def saude():
    return {
        "status": "ok",
        "servico": "inventario"
    }
