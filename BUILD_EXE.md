# Building PortoWrite as a Windows Executable

This guide explains how to build a standalone Windows executable of PortoWrite that can be distributed and run without requiring Python to be installed.

## Prerequisites

1. **Python 3.10+** (Windows)
2. **Git** (for version control)
3. **Virtual Environment** (recommended)

## Setup

### 1. Clone or download the repository

```bash
git clone https://github.com/yourusername/portowrite.git
cd portowrite
```

### 2. Create a virtual environment

```bash
python -m venv venv
.\venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
pip install pyinstaller
```

## Building the Executable

### Method 1: Single-File Executable (Recommended)

Creates a single `PortoWrite.exe` file (~150-200MB) with all dependencies bundled.

```bash
pyinstaller portowrite.spec
```

The executable will be in the `dist/` directory:
```
PortoWrite.exe
```

**Pros:**
- Single file easy to distribute
- Simple user installation (just run the .exe)

**Cons:**
- Slightly slower startup (unpacks files on launch)
- Larger file size

### Method 2: Directory Distribution

For faster startup, create a directory-based distribution:

1. Edit `portowrite.spec`:
   - Comment out the `EXE()` section (around line 56)
   - Uncomment the `COLLECT()` section (around line 77-86)

2. Build:
```bash
pyinstaller portowrite.spec
```

Result in `dist/PortoWrite/`:
```
dist/
  PortoWrite/
    PortoWrite.exe
    (other files)
```

**Pros:**
- Faster startup (no unpacking)
- Smaller individual files

**Cons:**
- Multiple files to distribute
- More complex installation

## Distribution

### Option A: Direct Download

1. Build the executable (Method 1)
2. Create a `.zip` file:
   ```bash
   powershell -Command "Compress-Archive -Path dist/PortoWrite.exe -DestinationPath PortoWrite-v1.0.zip"
   ```
3. Upload to GitHub Releases or your website

### Option B: Create an Installer (NSIS)

For a professional installer:

1. Install NSIS (Nullsoft Scriptable Install System)
2. Create `installer.nsi`:
   ```nsis
   !include "MUI2.nsh"
   
   Name "PortoWrite"
   OutFile "PortoWrite-Setup-v1.0.exe"
   InstallDir "$PROGRAMFILES\PortoWrite"
   
   !insertmacro MUI_PAGE_DIRECTORY
   !insertmacro MUI_PAGE_INSTFILES
   !insertmacro MUI_LANGUAGE "English"
   
   Section "Install"
     SetOutPath "$INSTDIR"
     File "dist\PortoWrite.exe"
     
     ; Create Start Menu shortcuts
     CreateDirectory "$SMPROGRAMS\PortoWrite"
     CreateShortcut "$SMPROGRAMS\PortoWrite\PortoWrite.lnk" "$INSTDIR\PortoWrite.exe"
     CreateShortcut "$SMPROGRAMS\PortoWrite\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
   SectionEnd
   ```

3. Build the installer:
   ```bash
   makensis installer.nsi
   ```

## Testing the Executable

### 1. Basic functionality test

```bash
dist/PortoWrite.exe
```

Should open the PortoWrite window without errors.

### 2. Feature testing checklist

- [ ] Create a new project
- [ ] Add chapters and content
- [ ] Apply styles to text
- [ ] Export to EPUB
- [ ] Check EPUB validation results
- [ ] Test Markdown export
- [ ] Test DOCX export
- [ ] Open the Reader Preview (Ctrl+P)
- [ ] Edit Table of Contents
- [ ] Spell check functionality

### 3. File size and startup time

- Record exe size: `dir dist\PortoWrite.exe`
- Measure startup time: Note first appearance of main window

## Troubleshooting

### Issue: ModuleNotFoundError on startup

**Cause:** Missing hidden import in spec file

**Solution:**
1. Check the error message for missing module name
2. Add it to `hiddenimports=[]` list in `portowrite.spec`
3. Rebuild: `pyinstaller portowrite.spec --clean`

### Issue: PySide6 not found

**Cause:** Incomplete PySide6 collection

**Solution:**
```bash
pip install PySide6 --force-reinstall
pyinstaller portowrite.spec --clean
```

### Issue: "DLL not found" errors

**Cause:** MSVC redistributables not installed

**Solution:**
- Include VC++ redistributable installer in distribution
- Or use cx_Freeze instead of PyInstaller for better Windows support

### Issue: Executable is very large (>300MB)

**Cause:** Unnecessary dependencies bundled

**Solution:**
- Remove unused packages from `requirements.txt`
- Use `--exclude-module` flags in spec file
- Consider directory distribution (Method 2) instead

## Release Checklist

Before distributing:

- [ ] All tests passing (`python -m pytest` or similar)
- [ ] No debug logging enabled
- [ ] Version number updated in `porto_write/__init__.py` or `main.py`
- [ ] CHANGELOG.md updated with release notes
- [ ] README.md has download/installation instructions
- [ ] Executable tested on clean Windows machine (if possible)
- [ ] File size acceptable (<300MB recommended)
- [ ] Startup time acceptable (<5 seconds)

## CI/CD Automation

For automated builds on each commit, consider:

1. **GitHub Actions:**
   ```yaml
   name: Build Windows Executable
   
   on: [push, pull_request]
   
   jobs:
     build:
       runs-on: windows-latest
       steps:
         - uses: actions/checkout@v2
         - uses: actions/setup-python@v2
           with:
             python-version: '3.10'
         - run: pip install -r requirements.txt pyinstaller
         - run: pyinstaller portowrite.spec
         - uses: actions/upload-artifact@v2
           with:
             name: PortoWrite
             path: dist/
   ```

2. **AppVeyor** or other CI services for similar workflows

## Version Management

Update version in these files for each release:

1. `main.py` or `porto_write/__init__.py`:
   ```python
   __version__ = "1.0.0"
   ```

2. `portowrite.spec` (optional, for info in exe properties):
   ```python
   version = "1.0.0"
   ```

3. `CHANGELOG.md` with release notes

4. Git tag:
   ```bash
   git tag -a v1.0.0 -m "Release version 1.0.0"
   git push origin v1.0.0
   ```

## Platform Support

This guide covers Windows. For cross-platform distribution:

- **macOS:** Create `.app` bundle with `py2app`
- **Linux:** Package with `py2exe`, `fpm`, or distribute as wheel

See PyInstaller documentation for platform-specific instructions.

## Support

For issues with PyInstaller:
- [PyInstaller Documentation](https://pyinstaller.org/)
- [PySide6 with PyInstaller](https://doc.qt.io/qtforpython/tutorials/basictutorial/complete_example.html)

For PortoWrite-specific issues:
- GitHub Issues: (add your repo)
- Email: (add support email)
