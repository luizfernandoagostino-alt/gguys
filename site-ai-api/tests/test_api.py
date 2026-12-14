import io
import os
import tempfile
import zipfile

import pytest
from fastapi.testclient import TestClient

os.environ["PROVIDER"] = "mock"
os.environ["DATABASE_PATH"] = os.path.join(tempfile.mkdtemp(), "modulo.db")
os.environ["SITEAI_HOME"] = tempfile.mkdtemp()

from app.main import create_app  # noqa: E402
from app.providers import MockProvider  # noqa: E402
from app.storage import Storage  # noqa: E402


@pytest.fixture
def client(tmp_path):
    app = create_app(Storage(str(tmp_path / "teste.db")), MockProvider())
    return TestClient(app)


def criar_projeto(client, prompt="Site de uma padaria em Belo Horizonte"):
    resposta = client.post("/projects", json={"prompt": prompt, "nome": "Padaria"})
    assert resposta.status_code == 201
    return resposta.json()


def test_health(client):
    assert client.get("/health").json()["provider"] == "mock"


def test_criar_e_obter(client):
    projeto = criar_projeto(client)
    assert "<html" in projeto["html"]
    assert client.get(f"/projects/{projeto['id']}").json()["name"] == "Padaria"


def test_alterar_site(client):
    projeto = criar_projeto(client)
    resposta = client.post(f"/projects/{projeto['id']}/changes", json={"instrucao": "troque o azul por verde"})
    assert resposta.status_code == 200
    dados = resposta.json()
    assert "troque o azul por verde" in dados["html"]
    assert len(dados["changes"]) == 1


def test_preview(client):
    projeto = criar_projeto(client)
    resposta = client.get(f"/projects/{projeto['id']}/preview")
    assert resposta.status_code == 200
    assert resposta.headers["content-type"].startswith("text/html")


def test_download_zip(client):
    projeto = criar_projeto(client)
    resposta = client.get(f"/projects/{projeto['id']}/download")
    assert resposta.headers["content-type"] == "application/zip"
    with zipfile.ZipFile(io.BytesIO(resposta.content)) as arquivo:
        assert arquivo.read("index.html").decode("utf-8") == projeto["html"]


def test_listar_e_apagar(client):
    projeto = criar_projeto(client)
    assert any(p["id"] == projeto["id"] for p in client.get("/projects").json())
    assert client.delete(f"/projects/{projeto['id']}").status_code == 204
    assert client.get(f"/projects/{projeto['id']}").status_code == 404


def test_validacao_e_nao_encontrado(client):
    assert client.post("/projects", json={"prompt": "oi"}).status_code == 422
    assert client.get("/projects/nao-existe").status_code == 404
