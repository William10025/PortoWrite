# PortoWrite — Epics & Stories

## Status Legend
- `[ ]` Not started
- `[~]` In progress
- `[x]` Complete

---

## Epic 1: Project Foundation
*Goal: Runnable app shell with logging, settings, and project structure in place.*

- [x] **S1.1** Create project scaffolding (directories, `__init__.py` files, `requirements.txt`)
- [x] **S1.2** Implement `logger.py` — configurable log levels (detailed/light/none), file + console handlers
- [x] **S1.3** Implement `constants.py` — app name, version, file paths, defaults
- [x] **S1.4** Implement `settings.py` — dataclass with log level, last-used format, window geometry; JSON load/save
- [x] **S1.5** Implement `main.py` — entry point, argument parsing (`--self-test`), launches main window
- [x] **S1.6** Implement `ui/main_window.py` — bare shell: menu bar, status bar, central placeholder, log level toggle in menu

---

## Epic 2: Document Model & Styles
*Goal: In-memory representation of a PortoWrite document independent of any file format.*

- [x] **S2.1** Implement `styles.py` — `StyleDefinition` dataclass (font, size, bold, italic, alignment, spacing before/after, page break before/after); built-in styles: Body, ChapterHeader, SubHeader, BlockQuote
- [x] **S2.2** Implement `document.py` — `PortoDocument` class: title, author, chapters list, styles registry, metadata
- [x] **S2.3** Add user-defined style CRUD to `document.py` (create, rename, delete, clone from existing)
- [x] **S2.4** Write unit tests in `self_test.py` for document model (create doc, add chapters, apply styles, verify structure)

---

## Epic 3: Editor UI
*Goal: WYSIWYG editing with style application, undo/redo, and basic keyboard shortcuts.*

- [x] **S3.1** Implement `ui/editor_widget.py` — `QTextEdit` subclass; apply `StyleDefinition` to selection or current paragraph
- [x] **S3.2** Implement `ui/style_panel.py` — dropdown/list of available styles; clicking applies to editor
- [x] **S3.3** Implement `ui/toolbar.py` — bold, italic, underline, style picker, undo, redo, log level toggle
- [x] **S3.4** Finalize Editor Integration — wire shortcuts (Ctrl+B/I/U/Z/Y), style hotkeys (Ctrl+1..4), and bi-directional style sync
- [ ] **S3.5** Implement highlight-and-send-externally: copy highlighted text to clipboard with format metadata

---

## Epic 4: Format I/O
*Goal: Open and save documents in epub, Markdown, and docx formats.*

- [x] **S4.1** Implement `epub_io.py` — export `PortoDocument` → epub via `ebooklib`; import epub → `PortoDocument`
- [x] **S4.2** Implement `md_io.py` — export `PortoDocument` → Markdown; import Markdown → `PortoDocument` (map headings to styles)
- [x] **S4.3** Implement `docx_io.py` — export `PortoDocument` → docx via `python-docx`; import docx → `PortoDocument`
- [x] **S4.4** Table of Contents — implement auto-generation and manual editing of book TOC
- [x] **S4.5** Dublin Core Metadata — expand metadata support to include Description, ISBN, Publisher, and Pub Date
- [x] **S4.6** Wire File menu (New, Open, Save, Save As, Export As) into `main_window.py`

---

## Epic 14: Advanced Publishing (Quality & Portability)
- [x] **S14.1** Cover Image Management — implement UI to select and embed book covers
- [x] **S14.2** EPUBCheck Integration — automate validation of exported EPUBs
- [ ] **S14.3** Project Portability — ensure all assets (fonts, covers) are relative to the project folder
- [ ] **S14.4** Global Find & Replace — implement search functionality across all chapters

---

## Epic 5: Spell Checker
*Goal: Inline spell checking with suggestions, no external install required.*

- [x] **S5.1** Bundle `en_US.dic` / `en_US.aff` Hunspell dictionaries in `dictionaries/`
- [x] **S5.2** Implement `spell.py` — `SpellChecker` class using `spylls`; check word, get suggestions
- [x] **S5.3** Integrate spell checker into `editor_widget.py` — underline misspelled words on-the-fly
- [x] **S5.4** Right-click context menu on misspelled word shows suggestions + "Add to dictionary"

---

## Epic 6: Self-Test Suite
*Goal: App can verify its own correctness via `--self-test` or menu option.*

- [x] **S6.1** Expand `self_test.py` — round-trip test for each format (create → export → import → compare)
- [ ] **S6.2** Style application test — apply each built-in style, verify `QTextBlockFormat` properties
- [x] **S6.3** Spell checker test — known misspellings return suggestions, known correct words pass
- [x] **S6.4** UI smoke test — implement programmatic launch verification (Revised Plan: include Sub-Agent Audit)

---

## Epic 7: Packaging & Distribution
*Goal: Single-folder exe buildable via PyInstaller; publishable to GitHub.*

- [ ] **S7.1** Write `BUILD_EXE.md` with step-by-step PyInstaller instructions
- [ ] **S7.2** Create `PortoWrite.spec` with `collect_all('PySide6')`, bundled dictionaries, and data files
- [ ] **S7.3** Write `README.md` for GitHub — features, screenshots, how to run from source, how to build exe
- [ ] **S7.4** Final integration test — build exe, run on clean machine (or VM), verify all formats work

---

## Epic 8: Novel Project Management
*Goal: Each novel is a folder-based project with versioned saves and a project picker on startup.*

- [x] **S8.1** Implement `porto_write/project.py` — `NovelProject` class: create project folder, save (backup rotation), load, list backups, delete backup; `ProjectManager`: scan projects dir, list known projects, create/open/delete project
- [x] **S8.2** Implement Project Picker dialog (`ui/dialogs.py`) — on startup: list recent projects, New Project button, Open from Disk button; on New: prompt for title, author, max_backups
- [x] **S8.3** Implement native save format — serialize/deserialize `PortoDocument` to/from `project.json`; chapters, blocks, and styles round-trip cleanly
- [x] **S8.4** Wire project save into `main_window.py` — Ctrl+S saves current project (backup current, write new project.json, prune oldest if over limit); title bar shows project name + unsaved indicator
- [ ] **S8.5** Settings: add `projects_dir` (default `~/PortoWrite/Projects`) and `default_max_backups` (default 10) to `AppSettings`
- [x] **S8.6** Safe Exit & Auto-Save: prompt to save on exit if dirty; implement timer-based background auto-save to project backups

---

## Epic 9: Version Comparison (v2 — future, do not implement in v1)
*Goal: Allow authors to compare two versions of the same novel side-by-side.*

- [ ] **S9.1** Version browser — list backups for the current project with timestamps; open any backup as read-only
- [ ] **S9.2** Side-by-side view — split the window to show two versions simultaneously
- [ ] **S9.3** Diff highlighting — highlight paragraphs/blocks that differ between the two loaded versions (Beyond Compare style)

---

## Epic 10: Advanced Editor Features
- [x] **S10.1** Live Statistics — implement real-time word and character count in the status bar
- [x] **S10.2** Chapter Navigation — implement a left sidebar for chapter navigation

---

## Epic 11: Reader Preview & Optimization
- [x] **S11.1** Reader Preview — implement a split-screen mode simulating a Kindle/e-reader display
- [ ] **S11.2** Platform Optimization — add export profiles for Kindle (KF8/ET) and Kobo

---

## Epic 12: Style Management
- [x] **S12.1** Implement Style Editor dialog — change font, size, alignment, spacing for existing styles
- [x] **S12.2** Custom Styles — allow users to add new named styles and save them to the project
- [ ] **S12.3** "Update to Match" — implement ability to update a StyleDefinition globally based on the current selection's formatting

---

## Epic 13: Accessibility & Personalization
- [x] **S13.1** Accessibility Zoom — implement Ctrl+Scroll wheel zoom in `EditorWidget` and persist zoom level in `AppSettings`
- [x] **S13.2** Display Preferences — implement a dialog to select editor font, text color, and background color
- [x] **S13.3** Kindle Font Warning — implement logic to check if current display font is a standard Kindle font; update status bar warning accordingly
- [x] **S13.4** Visual Margins — implement user-defined left/right editor margins for display comfort (Includes dynamic centering)
