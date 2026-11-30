# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for TerminalDeck.

Run it with:

    .venv/bin/pyinstaller TerminalDeck.spec

The data files are located relative to this spec, not to whoever's home
directory, so the same spec builds on any machine.
"""
import os

from PyInstaller.utils.hooks import collect_submodules

# SPECPATH is the directory holding this spec file. PyInstaller injects it.
HERE = os.path.abspath(SPECPATH)

VERSION = '1.0.0'

hiddenimports = ['pyte', 'wcwidth', 'PySide6.QtCore', 'PySide6.QtWidgets', 'PySide6.QtGui', 'ptyprocess']
hiddenimports += collect_submodules('terminaldeck')
hiddenimports += collect_submodules('pyte')

# The terminaldeck modules are collected as data as well as imported, so that
# the package can read its own tool catalogue from inside the bundle.
DATAS = [
    (os.path.join(HERE, 'terminaldeck', name), 'terminaldeck')
    for name in (
        '__init__.py',
        'colors.py',
        'launcher.py',
        'main.py',
        'tabbed.py',
        'terminal.py',
        'tools.py',
    )
]

a = Analysis(
    [os.path.join(HERE, 'run.py')],
    pathex=[HERE],
    binaries=[],
    datas=DATAS,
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
    name='TerminalDeck',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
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
    name='TerminalDeck',
)
app = BUNDLE(
    coll,
    name='TerminalDeck.app',
    icon=None,
    bundle_identifier='com.thesolai.TerminalDeck',
    info_plist={
        'CFBundleName': 'TerminalDeck',
        'CFBundleDisplayName': 'TerminalDeck',
        'CFBundleIdentifier': 'com.thesolai.TerminalDeck',
        'CFBundleVersion': VERSION,
        'CFBundleShortVersionString': VERSION,
        'LSMinimumSystemVersion': '13.0',
        'NSHighResolutionCapable': True,
        'NSPrincipalClass': 'NSApplication',
        'NSHumanReadableCopyright': '© 2026 Annemarie Lee',
        'LSApplicationCategoryType': 'public.app-category.developer-tools',
    },
)
