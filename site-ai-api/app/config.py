"""Configurações salvas no computador do usuário. A chave de API fica só nessa pasta."""
import json
import os
from pathlib import Path

CHAVES = ("PROVIDER", "ANTHROPIC_API_KEY", "ANTHROPIC_MODEL", "OPENAI_API_KEY", "OPENAI_MODEL", "OPENAI_BASE_URL")


def pasta_usuario() -> Path:
    """Pasta de dados do programa: %APPDATA%\\SiteAI no Windows e ~/SiteAI nos demais sistemas."""
    if os.environ.get("SITEAI_HOME"):
        pasta = Path(os.environ["SITEAI_HOME"])
    else:
        pasta = Path(os.environ.get("APPDATA") or Path.home()) / "SiteAI"
    pasta.mkdir(parents=True, exist_ok=True)
    return pasta


def carregar_config(caminho: Path) -> dict:
    if not caminho.exists():
        return {}
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    return {chave: valor for chave, valor in dados.items() if chave in CHAVES}


def salvar_config(caminho: Path, dados: dict) -> None:
    limpos = {chave: valor for chave, valor in dados.items() if chave in CHAVES}
    caminho.write_text(json.dumps(limpos, ensure_ascii=False, indent=2), encoding="utf-8")
