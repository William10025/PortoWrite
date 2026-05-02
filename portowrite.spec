# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file for PortoWrite WYSIWYG Ebook Editor

Build command:
  pyinstaller portowrite.spec

This creates a single-file Windows executable that includes all dependencies.
"""

import sys
from PyInstaller.utils.hooks import get_module_collection_mode

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[
        'PySide6.QtCore',
        'PySide6.QtGui',
        'PySide6.QtWidgets',
        'PySide6.QtPrintSupport',
        'ebooklib.epub',
        'ebooklib.ebooklib',
        'lxml.etree',
        'lxml.html',
        'mistune',
        'docx',
        'spylls',
        'spylls.hunspell',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludedimports=[
        'matplotlib',
        'pandas',
        'numpy',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='PortoWrite',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # No console window (GUI application)
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='portowrite.ico',  # Optional: specify icon file if you have one
)

# Optional: create a directory-based distribution instead of one file
# Comment out the EXE section above and uncomment this for faster builds:
#
# coll = COLLECT(
#     exe,
#     a.binaries,
#     a.zipfiles,
#     a.datas,
#     strip=False,
#     upx=True,
#     upx_exclude=[],
#     name='PortoWrite'
# )
