# Site AI

Programa que gera e ajusta sites com IA. Ele roda no seu computador, com interface no navegador, e usa a sua própria chave de API. Não há créditos internos: o custo de cada geração é o da sua chave.

## Como usar (Windows)

1. Instale o programa com o arquivo `SiteAI-Setup.exe`.
2. Abra o Site AI. Ele abre no navegador, em um endereço local.
3. Em "Configurações da IA", escolha o provedor, cole a sua chave e salve.
4. Descreva o site e clique em "Gerar site". Depois peça alterações ou baixe o .zip.

## Como gerar o instalador

**Pelo GitHub (sem precisar de Windows):**

1. Crie um repositório privado no GitHub e envie esta pasta.
2. Abra a aba "Actions" e execute "Build Windows setup". Ele também roda a cada envio.
3. Quando terminar, baixe o artefato `SiteAI-Setup` e instale.

**No seu PC Windows:** instale o Python 3.10 ou mais novo e o Inno Setup 6, depois rode no terminal, dentro da pasta do projeto:

```
pip install -r requirements.txt pyinstaller
pyinstaller --noconfirm SiteAI.spec
"C:\Program Files (x86)\Inno Setup 6\ISCC.exe" SiteAI.iss
```

O instalador sai em `Output\SiteAI-Setup.exe`.

## Sua chave de API

A chave fica salva só no seu computador, em `%APPDATA%\SiteAI\config.json`, em texto simples. Não compartilhe essa pasta e não coloque a chave no código nem no repositório. Cada pessoa que instalar o programa deve usar a própria chave, porque o custo das gerações fica com quem tem a chave.

## Rodar sem empacotar (para desenvolver)

```
python -m venv .venv
source .venv/bin/activate        # no Windows: .venv\Scripts\activate
pip install -r requirements.txt
python desktop.py
```

Os testes rodam com `python -m pytest`. A documentação da API fica em `/docs`, no endereço que o programa mostra no terminal.

## Limitações

- Não há login. A API só aceita conexões do próprio computador (127.0.0.1).
- Os sites são gerados por IA. Revise antes de publicar.
- O instalador não é assinado digitalmente, então o Windows pode mostrar um aviso de editor desconhecido.
- Alguns antivírus alertam sobre programas feitos com PyInstaller. É um falso positivo comum, mas não dá para garantir.
