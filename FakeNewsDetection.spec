# -*- mode: python ; coding: utf-8 -*-

from PyInstaller.utils.hooks import collect_all, collect_submodules

datas = [
    ("src/fake_news_detector", "fake_news_detector"),
    ("models/fake_news_model.joblib", "models"),
]

binaries = []

hiddenimports = collect_submodules("fake_news_detector")

packages_to_collect = [
    "streamlit",
    "sklearn",
    "scipy",
    "pandas",
    "joblib",
    "httpx",
    "bs4",
    "google.genai",
    "dotenv",
    "playwright",
    "fastapi",
    "uvicorn",
]

for package in packages_to_collect:
    package_data = collect_all(package)
    datas += package_data[0]
    binaries += package_data[1]
    hiddenimports += package_data[2]


a = Analysis(
    ["run_app.py"],
    pathex=["src"],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="FakeNewsDetection",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="FakeNewsDetection",
)