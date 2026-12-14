import json
import os
import tempfile

import pytest
from fastapi.testclient import TestClient

os.environ.pop("PROVIDER", None)
os.environ["SITEAI_HOME"] = tempfile.mkdtemp()
os.environ["DATABASE_PATH"] = os.path.join(tempfile.mkdtemp(), "modulo.db")

from app.main import create_app  # noqa: E402
from app.storage import Storage  # noqa: E402


@pytest.fixture
def client(tmp_path):
    app = create_app(Storage(str(tmp_path / "teste.db")), None, tmp_path / "config.json")
    return TestClient(app)


def test_pagina_inicial(client):
    resposta = client.get("/")
    assert resposta.status_code == 200
    assert "Site AI" in resposta.text


def test_salvar_config_sem_expor_a_chave(client, tmp_path):
    assert client.get("/settings").json()["configurado"] is False
    resposta = client.put("/settings", json={
        "provider": "openai",
        "openai_api_key": "sk-segredo",
        "openai_model": "modelo-x",
        "openai_base_url": "https://exemplo.test/v1",
    })
    assert resposta.status_code == 200
    dados = resposta.json()
    assert dados["configurado"] is True
    assert dados["openai_key_salva"] is True
    assert "sk-segredo" not in resposta.text
    salvo = json.loads((tmp_path / "config.json").read_text(encoding="utf-8"))
    assert salvo["OPENAI_API_KEY"] == "sk-segredo"


def test_provedor_sem_chave_e_recusado(client):
    resposta = client.put("/settings", json={"provider": "anthropic"})
    assert resposta.status_code == 400
