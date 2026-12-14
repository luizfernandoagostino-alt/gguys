"""Adaptadores para os modelos de IA. Trocar de provedor é só mudar a variável PROVIDER."""
import os
import re
from html import escape

import httpx


class ProviderError(Exception):
    """Erro ao falar com o modelo ou ao ler a resposta dele."""


def extract_html(texto: str) -> str:
    """Tira o HTML da resposta do modelo, com ou sem cercas de código."""
    cerca = re.search(r"```(?:html)?\s*(.*?)```", texto, re.S | re.I)
    corpo = cerca.group(1) if cerca else texto
    inicio = re.search(r"<!doctype html|<html", corpo, re.I)
    if not inicio:
        raise ProviderError("A resposta do modelo não trouxe HTML.")
    corpo = corpo[inicio.start():]
    fins = list(re.finditer(r"</html\s*>", corpo, re.I))
    if not fins:
        raise ProviderError("O HTML veio incompleto; tente novamente.")
    return corpo[: fins[-1].end()]


class Provider:
    name = "base"

    def complete(self, system: str, user: str) -> str:
        raise NotImplementedError


class MockProvider(Provider):
    """Modo de teste: não chama nenhuma IA e não custa nada."""

    name = "mock"

    def complete(self, system: str, user: str) -> str:
        linhas = [linha for linha in user.strip().splitlines() if linha.strip()]
        ultima = linhas[-1] if linhas else ""
        return (
            '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
            "<title>Site de teste</title></head><body>"
            f"<h1>{escape(ultima)}</h1><p>Gerado no modo mock, sem IA real.</p>"
            "</body></html>"
        )


class AnthropicProvider(Provider):
    name = "anthropic"

    def __init__(self, api_key: str, model: str, client: httpx.Client | None = None):
        self.api_key = api_key
        self.model = model
        self.client = client or httpx.Client(timeout=180)

    def complete(self, system: str, user: str) -> str:
        resp = self.client.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": self.model,
                "max_tokens": 8192,
                "system": system,
                "messages": [{"role": "user", "content": user}],
            },
        )
        if resp.status_code != 200:
            raise ProviderError(f"Anthropic respondeu {resp.status_code}: {resp.text[:300]}")
        blocos = resp.json().get("content", [])
        return "".join(bloco.get("text", "") for bloco in blocos if bloco.get("type") == "text")


class OpenAIProvider(Provider):
    """Serve para a OpenAI e para qualquer API compatível (ex.: Gemini, trocando a URL base)."""

    name = "openai"

    def __init__(self, api_key: str, model: str, base_url: str, client: httpx.Client | None = None):
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.client = client or httpx.Client(timeout=180)

    def complete(self, system: str, user: str) -> str:
        resp = self.client.post(
            f"{self.base_url}/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}", "content-type": "application/json"},
            json={
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
            },
        )
        if resp.status_code != 200:
            raise ProviderError(f"Provedor respondeu {resp.status_code}: {resp.text[:300]}")
        return resp.json()["choices"][0]["message"]["content"]


def build_provider(env=None, client: httpx.Client | None = None) -> Provider:
    env = os.environ if env is None else env
    nome = (env.get("PROVIDER") or "mock").lower()
    if nome == "anthropic":
        if not env.get("ANTHROPIC_API_KEY"):
            raise ProviderError("Defina ANTHROPIC_API_KEY para usar a Anthropic.")
        modelo = env.get("ANTHROPIC_MODEL") or "claude-sonnet-5-5"
        return AnthropicProvider(env["ANTHROPIC_API_KEY"], modelo, client)
    if nome == "openai":
        if not env.get("OPENAI_API_KEY") or not env.get("OPENAI_MODEL"):
            raise ProviderError("Defina OPENAI_API_KEY e OPENAI_MODEL.")
        base = env.get("OPENAI_BASE_URL") or "https://api.openai.com/v1"
        return OpenAIProvider(env["OPENAI_API_KEY"], env["OPENAI_MODEL"], base, client)
    if nome == "mock":
        return MockProvider()
    raise ProviderError(f"PROVIDER desconhecido: {nome}")
