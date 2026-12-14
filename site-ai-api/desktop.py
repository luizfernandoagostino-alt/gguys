"""Ponto de entrada do programa: sobe o servidor local e abre o Site AI no navegador."""
import socket
import threading
import webbrowser

import uvicorn

from app.main import app


def porta_livre() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


if __name__ == "__main__":
    porta = porta_livre()
    endereco = f"http://127.0.0.1:{porta}"
    print(f"Site AI rodando em {endereco}", flush=True)
    print("Feche esta janela para encerrar o programa.", flush=True)
    threading.Timer(1.5, webbrowser.open, args=[endereco]).start()
    uvicorn.run(app, host="127.0.0.1", port=porta, log_level="warning")
