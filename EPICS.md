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
- [x] **S3.5** Implement highlight-and-send-externally: copy highlighted text to clipboard with format metadata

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
- [x] **S14.3** Project Portability — ensure all assets (fonts, covers) are relative to the project folder
- [x] **S14.4** Global Find & Replace — implement search functionality across all chapters (done as S17.3)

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
- [x] **S6.2** Style application test — apply each built-in style, verify `QTextBlockFormat` properties
- [x] **S6.3** Spell checker test — known misspellings return suggestions, known correct words pass
- [x] **S6.4** UI smoke test — implement programmatic launch verification (Revised Plan: include Sub-Agent Audit)

---

## Epic 7: Packaging & Distribution
*Goal: Single-folder exe buildable via PyInstaller; publishable to GitHub.*

- [x] **S7.1** Write `BUILD_EXE.md` with step-by-step PyInstaller instructions
- [x] **S7.2** Create `PortoWrite.spec` with `collect_all('PySide6')`, bundled dictionaries, and data files
- [x] **S7.3** Write `README.md` for GitHub — features, screenshots, how to run from source, how to build exe
- [ ] **S7.4** Final integration test — build exe, run on clean machine (or VM), verify all formats work

---

## Epic 8: Novel Project Management
*Goal: Each novel is a folder-based project with versioned saves and a project picker on startup.*

- [x] **S8.1** Implement `porto_write/project.py` — `NovelProject` class: create project folder, save (backup rotation), load, list backups, delete backup; `ProjectManager`: scan projects dir, list known projects, create/open/delete project
- [x] **S8.2** Implement Project Picker dialog (`ui/dialogs.py`) — on startup: list recent projects, New Project button, Open from Disk button; on New: prompt for title, author, max_backups
- [x] **S8.3** Implement native save format — serialize/deserialize `PortoDocument` to/from `project.json`; chapters, blocks, and styles round-trip cleanly
- [x] **S8.4** Wire project save into `main_window.py` — Ctrl+S saves current project (backup current, write new project.json, prune oldest if over limit); title bar shows project name + unsaved indicator
- [x] **S8.5** Settings: add `projects_dir` (default `~/PortoWrite/Projects`) and `default_max_backups` (default 10) to `AppSettings`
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
- [~] **S11.2** Kindle Optimization — add Kindle-safe CSS, drop caps, scene breaks, and font handling
- [x] **S11.3** Platform Optimization — add export profiles for Kobo and Apple Books

---

## Epic 12: Style Management
- [x] **S12.1** Implement Style Editor dialog — change font, size, alignment, spacing for existing styles
- [x] **S12.2** Custom Styles — allow users to add new named styles and save them to the project
- [x] **S12.3** "Update to Match" — implement ability to update a StyleDefinition globally based on the current selection's formatting

---

## Epic 13: Accessibility & Personalization
- [x] **S13.1** Accessibility Zoom — implement Ctrl+Scroll wheel zoom in `EditorWidget` and persist zoom level in `AppSettings`
- [x] **S13.2** Display Preferences — implement a dialog to select editor font, text color, and background color
- [x] **S13.3** Kindle Font Warning — implement logic to check if current display font is a standard Kindle font; update status bar warning accordingly
- [x] **S13.4** Visual Margins — implement user-defined left/right editor margins for display comfort (Includes dynamic centering)

---

## Epic 15: Phase 1+2 UX Improvements (v0.2)
*Goal: Fix critical UX issues, add per-paragraph formatting, restore session state.*

- [x] **S15.1** Display Font Override — bridge `editor_font` setting to render-time font substitution (non-destructive)
- [x] **S15.2** Heading1 / Heading2 Styles — add new built-in styles as aliases for ChapterHeader/SubHeader
- [x] **S15.3** Style Panel Context Menu — right-click styles to Edit, Duplicate, or Delete
- [x] **S15.4** Per-Paragraph Formatting — right-click editor to adjust spacing/font for selected paragraphs
- [x] **S15.5** Cursor Position Restore — save/restore cursor position and chapter on document open
- [x] **S15.6** Status Bar Enhancements — word/char count with commas, last modified time, session timer
- [x] **S15.7** Active Typing Timer — track typing time with 5-minute idle detection; persist across sessions
- [x] **S15.8** Font Toggle — View menu option to switch between display font and Kindle fonts
- [x] **S15.9** Emergency Backup — settings toggle for forced backup even when user declines save

---

## Epic 16: Phase 3 Kindle-Native Features (v0.3)
*Goal: Add Kindle-optimized formatting and export capabilities.*

- [x] **S16.1** Scene Breaks UI — implement visual break markers (⚬ ⚬ ⚬ or —) with auto-conversion to `<hr>`
- [x] **S16.2** Drop Caps — per-paragraph UI option for decorative first-letter enlargement
- [x] **S16.3** Kindle-Safe CSS — update export to use Layout.md CSS template; Bookerly fallback, relative units (em/rem)
- [x] **S16.4** Auto-Indent Logic — zero first-line indent after headings and scene breaks (automatic)
- [x] **S16.5** Hyphens Support — add `hyphens: auto` to EPUB CSS for soft-hyphenation
- [x] **S16.6** @media amzn-kf8 — optimize CSS for Kindle e-ink rendering

---

## Epic 17: Phase 4 Advanced Features (v0.4+)
*Goal: Footnotes, hyperlinks, and advanced publishing tools.*

- [ ] **S17.1** Footnotes/Endnotes — implement linked footnotes with auto-numbering and backlinks
- [ ] **S17.2** Hyperlinks — create internal (TOC) and external URL links with right-click UI
- [x] **S17.3** Find & Replace — global search across all chapters with regex support (Epic 14.4 deferred)
- [ ] **S17.4** Track Changes — implement change tracking and review mode (future)

---

## Epic 18: v2 Character & Story Management (v2 — future, do not implement in v1)
*Goal: Give authors structured tools to track cast and topics alongside the manuscript.*

- [ ] **S18.1** Character List — sidebar/panel to create and manage a cast of characters; link character names to occurrences in text
- [ ] **S18.2** Topic List — structured list of story topics, themes, or plot threads; taggable per chapter
- [ ] **S18.3** Drop Cap Visual Hint — render first letter of drop-cap paragraphs at ~3× size or with a coloured left border as a WYSIWYG approximation in the editor (export is already correct; this is editor-only feedback)
