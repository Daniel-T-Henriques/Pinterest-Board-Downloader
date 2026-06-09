# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['C:\\Users\\Daniel\\Documents\\Codex\\2026-05-18\\crie-um-aplicativo-simples-que-pegue\\app.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=['gallery_dl'],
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
    a.binaries,
    a.datas,
    [],
    name='PinterestDownloader',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
