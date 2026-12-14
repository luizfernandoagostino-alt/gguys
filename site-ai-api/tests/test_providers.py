import json

import httpx
import pytest

from app.providers import (
    AnthropicProvider,
    MockProvider,
    OpenAIProvider,
    ProviderError,
    build_provider,
    extract_html,
)


def test_extrai_html_de_cerca_de_codigo():
    texto = "Aqui está:\n```html\n<!doctype html><html><body>oi</body></html>\n```\nPronto."
    assert extract_html(texto) == "<!doctype html><html><body>oi</body></html>"


def test_resposta_sem_html_gera_erro():
    with pytest.raises(ProviderError):
        extract_html("não consegui gerar o site")


def test_html_incompleto_gera_erro():
    with pytest.raises(ProviderError):
        extract_html("<html><body>oi")


def test_anthropic_monta_a_requisicao():
    capturada = {}

    def resposta(request: httpx.Request) -> httpx.Response:
        capturada["headers"] = request.headers
        capturada["corpo"] = json.loads(request.content)
        return httpx.Response(200, json={"content": [{"type": "text", "text": "<html></html>"}]})

    cliente = httpx.Client(transport=httpx.MockTransport(resposta))
    provedor = AnthropicProvider("chave-falsa", "modelo-x", cliente)
    assert provedor.complete("sistema", "pedido") == "<html></html>"
    assert capturada["headers"]["x-api-key"] == "chave-falsa"
    assert capturada["corpo"]["model"] == "modelo-x"
    assert capturada["corpo"]["messages"][0]["content"] == "pedido"


def test_openai_monta_a_requisicao():
    def resposta(request: httpx.Request) -> httpx.Response:
        assert request.headers["authorization"] == "Bearer chave-falsa"
        assert str(request.url) == "https://exemplo.test/v1/chat/completions"
        return httpx.Response(200, json={"choices": [{"message": {"content": "<html></html>"}}]})

    cliente = httpx.Client(transport=httpx.MockTransport(resposta))
    provedor = OpenAIProvider("chave-falsa", "modelo-x", "https://exemplo.test/v1/", cliente)
    assert provedor.complete("sistema", "pedido") == "<html></html>"


def test_erro_http_vira_provider_error():
    cliente = httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(500, text="falhou")))
    with pytest.raises(ProviderError):
        AnthropicProvider("chave", "modelo", cliente).complete("sistema", "pedido")


def test_build_provider():
    assert isinstance(build_provider({"PROVIDER": "mock"}), MockProvider)
    with pytest.raises(ProviderError):
        build_provider({"PROVIDER": "anthropic"})
    with pytest.raises(ProviderError):
        build_provider({"PROVIDER": "desconhecido"})
