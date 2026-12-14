# Gera o SiteAI.exe com: pyinstaller --noconfirm SiteAI.spec
a = Analysis(
    ["desktop.py"],
    pathex=["."],
    datas=[("app/static", "app/static")],
    hiddenimports=[
        "uvicorn.logging",
        "uvicorn.loops.auto",
        "uvicorn.protocols.http.auto",
        "uvicorn.protocols.websockets.auto",
        "uvicorn.lifespan.on",
    ],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    name="SiteAI",
    console=True,
    upx=False,
)
