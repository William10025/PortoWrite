# PortoWrite — Changelog & Session Log

---

## Session 1 — 2026-04-26

### Implemented
- `agent.md` — master rules file covering agent roles, coding principles, logging, self-test, session continuity, and chat protocol
- `EPICS.md` — 7 epics with full story breakdown (S1.1 through S7.4)
- `CHANGELOG.md` — this file
- Project directory created at `G:\Programs\PortoWrite`

### Stories Completed (Session 1)
- [x] S1.1 — scaffolding (directories, `__init__.py` files, `requirements.txt`)
- [x] S1.2 — `logger.py`
- [x] S1.3 — `constants.py`
- [x] S1.4 — `settings.py`

---

## Session 3 — 2026-05-01

### Stories Completed

#### S4.1, S4.2, S4.3 — Format I/O (Claude)
- `porto_write/epub_io.py` — Export to epub via `ebooklib`, import from epub.
- `porto_write/md_io.py` — Export to Markdown, import from Markdown with heading-to-style mapping.
- `porto_write/docx_io.py` — Export to docx via `python-docx`, import from docx.
- All format I/O includes logging and error handling.

#### S3.1 — `porto_write/ui/editor_widget.py` (Gemini)
- `EditorWidget` (QTextEdit) implemented.
- Basic style application (Paragraph-level).
- Zooming (Ctrl+Scroll) and word/char stats calculation.
- Static visual margins implementation.

#### S3.2 — `porto_write/ui/style_panel.py` (Gemini)
- `StylePanel` implemented as a dockable list of available styles.
- Signal `style_selected` connects to editor.

#### S3.3 — `porto_write/ui/toolbar.py` (Gemini)
- `EditorToolbar` implemented with Bold, Italic, Underline actions.
- Integrated style picker dropdown.

#### S13.1, S13.2, S13.4 — Personalization (Gemini)
- Accessibility Zoom (S13.1) implemented and persisted.
- Display Preferences Dialog (S13.2) implemented (Font, Colors, Margins).
- Visual Margins (S13.4) implemented (static pixel-based).

### Current State
- Format I/O for EPUB, MD, and DOCX is functional and verified via self-tests.
- Editor UI is fully assembled with toolbar, style panel, and preferences.
- Self-test suite expanded to 12/12 passing tests.

---

## Session 4 — 2026-05-02

### Stories Completed

#### S3.4 — Finalize Editor Integration (Gemini)
- Implemented bi-directional UI synchronization for paragraph styles.
- Hotkeys (Ctrl+1..4) and Toolbar dropdown now update the Style Panel and vice versa.
- Connected Toolbar Undo/Redo actions to the Editor.
- Added custom property `0x1001` to `QTextBlockFormat` to track applied style names.
- Verified that all formatting changes correctly trigger the "dirty" project state.

#### S13.4 — Dynamic Responsive Margins (Gemini)
- Implemented responsive centering in `EditorWidget`.
- Updated `AppSettings` and `DisplayPreferencesDialog` to support configurable dynamic margins.

#### S8.6 — Safe Exit & Auto-Save (Gemini)
- Implemented `closeEvent` in `MainWindow` to prompt for unsaved changes (Save/Discard/Cancel).
- Added background auto-save using `QTimer` (default 5 minutes).
- Auto-save creates project backups and clears the dirty flag.
- Added `autosave_interval_minutes` to `AppSettings`.

#### Kindle Optimization Pass (S13.3+) (Gemini)
- Updated `StyleDefinition` to support `line_height` (Kindle-optimized default: 1.5).
- Enabled `justify` alignment and set it as the default for `Body` style.
- Updated `epub_io.py` to export font sizes and margins in relative `em` units (base 12pt).
- Implemented **S13.3 (Kindle Font Warning)**: status bar shows styled warning for non-native fonts.
- Refactored `EditorWidget` to apply proportional line heights.

#### Spell Checker Completion (S5.1 - S5.4) (Gemini)
- Bundled Hunspell `en_US.dic` and `en_US.aff` in `dictionaries/`.
- Implemented `porto_write/spell.py` with `SpellChecker` class using `spylls`.
- Added support for persistent user dictionary at `~/.portowrite/user_dict.txt`.
- Implemented `SpellCheckHighlighter` for real-time red underlines.
- Overrode `contextMenuEvent` for right-click suggestions and "Add to Dictionary".
- Added automated self-test (13/13 tests now passing).

#### Stability & Diagnostic Hardening (Gemini)
- Fixed `TypeError` in `EditorWidget.apply_style` caused by strict type checking in PySide6 for `QTextBlockFormat.setLineHeight`. Resolved by explicitly using `.value` for the `LineHeightTypes` enum and casting height to `float`.
- Fixed `RuntimeError` in `DisplayPreferencesDialog` using `QFontDatabase`.
- Fixed missing `QDialog` import in `main_window.py` causing crashes on save.
- Refactored `EditorWidget` zoom logic (Ctrl+Scroll) to use bitwise AND for modifier detection, ensuring compatibility with complex input states.
- Added global `exception_hook` to `main.py` to catch and log any silent launch crashes.
- Created `run.bat` to ensure the correct local `.venv` Python is always used.

#### S6.4 — UI Smoke Test & Sub-Agent Audit (Gemini)
- Implemented programmatic UI smoke test in `porto_write/ui/smoke_test.py`.
- Verified component initialization (Editor, Style Panel, Toolbar, Spell Checker).
- Verified basic functional flow (style selection).
- Integrated UI smoke test into the main self-test suite (`main.py --self-test`).
- Performed sub-agent audit: fixed `Qt` imports, consolidated magic numbers into `constants.py` (`STYLE_NAME_PROPERTY`), and ensured safe variable initialization in `StylePanel`.
- Total self-tests expanded to 14/14 passing.

#### S14.1 — Cover Image Management (Gemini + Ollama)
- Implemented `NovelProject.set_cover(source_path)` to copy cover images into the project folder for portability.
- Added `MetadataDialog` to `porto_write/ui/dialogs.py` for editing Novel Title, Author, and selecting/browsing Cover Images.
- Updated `MainWindow` with "Project Metadata..." action in the File menu.
- Enhanced `export_epub` to embed cover images from project metadata using `ebooklib`.
- Added automated self-test `test_epub_with_cover` to verify correct embedding during export.
- Leveraged local **Ollama (qwen2.5-coder:14b)** to draft the UI components with minimal context/high timeout.
- Verified 15/15 self-tests passing.

#### S10.2 — Chapter Sidebar (Gemini + Ollama)
- Implemented `ChapterSidebar` in `porto_write/ui/chapter_sidebar.py`.
- Integrated sidebar as a left-side `QDockWidget` in `MainWindow`.
- Wired sidebar signals to `EditorWidget` for structural navigation.
- Updated `EditorWidget.scroll_to_chapter` to scroll target headers to the **TOP** of the screen.
- Updated `EditorWidget` to track chapter block positions dynamically during editing.

#### Epic 12 — Style Management (Gemini + Ollama)
- Implemented **Style Editor Dialog**: full CRUD for paragraph styles (Font, Size, Alignment, Spacing, Page Breaks).
- Added protection for built-in Kindle styles (cannot be deleted or renamed).
- Added **Heading 3 through Heading 6** built-in styles for full Kindle compatibility.
- Implemented **Global Zoom Factor**: refactored editor to use a document-wide scaling multiplier.
- Fixed **Style Leakage**: refactored `apply_style` to apply formats surgically block-by-block.
- Fixed **Spelling Refresh**: dictionary updates now trigger immediate document re-highlighting.
- Leveraged the **`ollama-subagent` skill** to draft all new UI components, saving significant context tokens.

#### S11.1 — Reader Preview (Gemini + Ollama)
- Implemented `porto_write/ui/kindle_preview.py` with `KindlePreviewWidget` (QTextBrowser) and Kindle simulation logic.
- Added 3 Kindle Themes: **Paperwhite**, **Sepia**, and **Night**.
- Implemented `document_to_kindle_html` converter for high-fidelity simulation of semantic HTML/CSS.
- Integrated Reader Preview into `MainWindow` via a horizontal `QSplitter`.
- Added "Reader Preview" toggle (Ctrl+P) and "Preview Theme" selection to the View menu.
- Implemented debounced synchronization (1s) between Editor and Preview for real-time WYSIWYG feedback.
- Leveraged Ollama for initial theme drafting and widget boilerplate to optimize cloud tokens.

#### S4.4 — TOC Generation (Gemini + Ollama)
- Implemented `porto_write/toc.py` with `TocEntry` and auto-generation logic scanning for ChapterHeader and SubHeader styles.
- Integrated TOC into `PortoDocument` with `refresh_toc()` method.
- Implemented `TocEditorDialog` in `porto_write/ui/dialogs.py` allowing authors to manually rename TOC entries.
- Wired TOC Editor into `MainWindow` File menu.
- Added `test_toc_generation` to the self-test suite (17 engine tests passing).
- Leveraged Ollama for initial drafting of the generation logic to save cloud tokens.

### Current State
- Engine, Format I/O, and UI are verified healthy (17 engine tests pass).
- Table of Contents is fully functional with auto-generation and manual editing.
- Reader Preview is fully functional with split-screen and theme support.
- EPUB validation is fully integrated and provides real-time feedback.
- Metadata expansion is complete, supporting professional publishing fields.
- Editor is fully customizable with user-defined styles and robust navigation.
- Accessibility (Zoom) and Structure (H1-H6) are Kindle-ready.

### Next Steps (Restart Point)
1. **Packaging & Distribution:** Begin **Epic 7** (Packaging) with **S7.1** (BUILD_EXE.md) and PyInstaller setup.

