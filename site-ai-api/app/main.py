"""API e interface local do Site AI."""
import os
import sys
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from .config import carregar_config, pasta_usuario, salvar_config
from .export import build_zip
from .prompts import SISTEMA_ALTERAR, SISTEMA_GERAR
from .providers import Provider, ProviderError, build_provider, extract_html
from .storage import Storage

CAMPOS_CONFIG = {
    "provider": "PROVIDER",
    "anthropic_api_key": "ANTHROPIC_API_KEY",
    "anthropic_model": "ANTHROPIC_MODEL",
    "openai_api_key": "OPENAI_API_KEY",
    "openai_model": "OPENAI_MODEL",
    "openai_base_url": "OPENAI_BASE_URL",
}


class NovoProjeto(BaseModel):
    prompt: str = Field(min_length=5, max_length=4000, description="O que o site deve ter")
    nome: str = Field(default="Sem nome", max_length=120)


class Alteracao(BaseModel):
    instrucao: str = Field(min_length=3, max_length=2000, description="Ex.: troque o azul por verde")


class Ajustes(BaseModel):
    provider: str | None = None
    anthropic_api_key: str | None = None
    anthropic_model: str | None = None
    openai_api_key: str | None = None
    openai_model: str | None = None
    openai_base_url: str | None = None


def recurso(caminho: str) -> Path:
    """Acha um arquivo do projeto, inclusive dentro do .exe gerado pelo PyInstaller."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return base / caminho


def provedor_de(env: dict) -> Provider | None:
    return build_provider(env) if env.get("PROVIDER") else None


def create_app(storage: Storage | None = None, provider: Provider | None = None,
               config_path: Path | None = None) -> FastAPI:
    config_path = config_path or pasta_usuario() / "config.json"
    storage = storage or Storage(os.environ.get("DATABASE_PATH") or str(pasta_usuario() / "data.db"))
    estado = {"provider": provider}
    if provider is None:
        try:
            estado["provider"] = provedor_de({**os.environ, **carregar_config(config_path)})
        except ProviderError:
            estado["provider"] = None

    app = FastAPI(title="Site AI", version="0.2.0", description="Gera e ajusta sites a partir de texto.")

    def gerar(system: str, user: str) -> str:
        if estado["provider"] is None:
            raise HTTPException(status_code=503, detail="Configure o provedor e a chave de API em Configurações da IA.")
        try:
            return extract_html(estado["provider"].complete(system, user))
        except (ProviderError, httpx.HTTPError) as erro:
            raise HTTPException(status_code=502, detail=str(erro))

    def achar(pid: str) -> dict:
        projeto = storage.get(pid)
        if projeto is None:
            raise HTTPException(status_code=404, detail="Projeto não encontrado.")
        return projeto

    @app.get("/", response_class=HTMLResponse)
    def inicio():
        return recurso("app/static/index.html").read_text(encoding="utf-8")

    @app.get("/health")
    def saude():
        atual = estado["provider"]
        return {"status": "ok", "provider": atual.name if atual else None}

    @app.get("/settings")
    def ver_config():
        cfg = carregar_config(config_path)
        return {
            "provider": cfg.get("PROVIDER", ""),
            "configurado": estado["provider"] is not None,
            "anthropic_model": cfg.get("ANTHROPIC_MODEL", ""),
            "anthropic_key_salva": bool(cfg.get("ANTHROPIC_API_KEY")),
            "openai_model": cfg.get("OPENAI_MODEL", ""),
            "openai_base_url": cfg.get("OPENAI_BASE_URL", ""),
            "openai_key_salva": bool(cfg.get("OPENAI_API_KEY")),
        }

    @app.put("/settings")
    def salvar_ajustes(corpo: Ajustes):
        cfg = carregar_config(config_path)
        for campo, chave in CAMPOS_CONFIG.items():
            valor = getattr(corpo, campo)
            if valor is not None:
                cfg[chave] = valor.strip()
        try:
            novo = provedor_de({**os.environ, **cfg})
        except ProviderError as erro:
            raise HTTPException(status_code=400, detail=str(erro))
        salvar_config(config_path, cfg)
        estado["provider"] = novo
        return ver_config()

    @app.post("/projects", status_code=201)
    def criar(corpo: NovoProjeto):
        html = gerar(SISTEMA_GERAR, corpo.prompt)
        return storage.create(corpo.nome, corpo.prompt, html)

    @app.get("/projects")
    def listar():
        return storage.list_projects()

    @app.get("/projects/{pid}")
    def obter(pid: str):
        return achar(pid)

    @app.get("/projects/{pid}/preview", response_class=HTMLResponse)
    def previa(pid: str):
        return achar(pid)["html"]

    @app.post("/projects/{pid}/changes")
    def alterar(pid: str, corpo: Alteracao):
        projeto = achar(pid)
        usuario = f"HTML atual:\n{projeto['html']}\n\nAlteração pedida:\n{corpo.instrucao}"
        html = gerar(SISTEMA_ALTERAR, usuario)
        return storage.add_change(pid, corpo.instrucao, html)

    @app.get("/projects/{pid}/download")
    def baixar(pid: str):
        projeto = achar(pid)
        return Response(
            content=build_zip(projeto),
            media_type="application/zip",
            headers={"Content-Disposition": f'attachment; filename="site-{pid[:8]}.zip"'},
        )

    @app.delete("/projects/{pid}", status_code=204)
    def apagar(pid: str):
        if not storage.delete(pid):
            raise HTTPException(status_code=404, detail="Projeto não encontrado.")
        return Response(status_code=204)

    return app


app = create_app()
