"""Gera o arquivo .zip do site para baixar."""
import io
import zipfile


def build_zip(projeto: dict) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as arquivo:
        arquivo.writestr("index.html", projeto["html"])
        arquivo.writestr("LEIA-ME.txt", f"Site gerado pela IA.\nPedido original: {projeto['prompt']}\n")
    return buffer.getvalue()
