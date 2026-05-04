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

---

## Session 5 — 2026-05-02 (Continued)

### Context Session (No Code Changes)

After Gemini went offline due to token limits, Claude continued session as orchestrator to finalize documentation, planning, and session continuity setup.

### Accomplishments

#### Documentation Updates
- **EPICS.md**: Added Epic 15 (Phase 1+2 UX Improvements, 9 stories), Epic 16 (Phase 3 Kindle-Native Features, 6 stories), Epic 17 (Phase 4 Advanced Features, 4 stories)
- **README.md**: Updated Project Status section with detailed v0.2.0 (9 Phase 1+2 features), v0.3.0 (6 Phase 3 features), and v0.4+ (4 Phase 4 features) roadmaps
- **agent.md**: Enhanced with:
  - Expanded Startup Protocol (check for active plans, session memory, Ollama availability)
  - New **Ollama Delegation Policy** section (when to delegate, workflow, Phase 1+2 tasks pre-identified)
  - New **Token Optimization & Session Restart** section (thresholds, restart procedure, importance of CHANGELOG/MEMORY updates)
  - Current Session Status summary (Phase 1+2 in progress, waiting for Gemini, ready for safe shutdown)

#### Planning & Architecture
- **Phase 1+2 Implementation Plan** (`C:\Users\willi\.claude\plans\imperative-stargazing-tide.md`): Comprehensive plan covering:
  - 1.1: Display Font Override (render-time substitution in EditorWidget)
  - 1.2: Heading1/Heading2 Styles (new built-ins, no schema changes)
  - 1.3: Right-click Context Menus (style panel + editor)
  - 2.1: Cursor Position Restore (metadata persistence, load on open)
  - 2.2: Status Bar Enhancements (commas in counts, modified time, session timer)
  - 2.3: Active Typing Timer (5-minute idle detection, session persistence)
  - 2.4: Emergency Backup Toggle (forced backup on close)
  - 2.5: Font Toggle (View menu to switch display vs Kindle fonts)
  - 8 files to modify, dependencies mapped, Ollama tasks identified (8 items)

#### Session Continuity Setup
- Verified `MEMORY.md` index exists at user's memory path with prior session discoveries
- Confirmed `project_portowrite_session_progress.md` exists from 2026-05-02 session 1
- All setup complete for next restart to:
  1. Read agent.md (new Startup Protocol)
  2. Find Phase 1+2 plan automatically
  3. Check Ollama availability
  4. Post status and begin implementation

### Current State
- Core v0.1.0 features stable (17 tests passing)
- Phase 1+2 plan ready for implementation
- All documentation updated
- All agents understand Ollama delegation mandate
- Session memory and CHANGELOG ready for clean shutdown

### Next Steps (Restart Point)
1. **Verify Gemini available** — if online, proceed to step 2
2. **Invoke Ollama** for Phase 1+2 backend/boilerplate tasks (ParagraphSpacingDialog, timer utilities, emergency backup, Heading1/2 mapping, current_chapter_index)
3. **Claude**: Display font override wiring, timer QTimers with idle detection, cursor restore, closeEvent integration
4. **Gemini**: Status bar labels, style panel context menu, editor right-click menu, ParagraphSpacingDialog integration
5. **Integration**: Wire all components together, run smoke test
6. **Verification**: All Phase 1+2 stories marked `[x]` in EPICS.md when complete

---

## Session 6 — 2026-05-02 (Phase 1+2 Implementation)

### IN PROGRESS — Pre-implementation documentation (crash recovery point)

**Files about to be modified (backed up before any changes):**
- `porto_write/styles.py` — Add Heading1, Heading2 built-in styles
- `porto_write/epub_io.py` — Map Heading1→h1, Heading2→h2 in HTML generation
- `porto_write/settings.py` — Add `emergency_backup_enabled: bool = False`
- `porto_write/ui/editor_widget.py` — `set_display_font_override()`, `current_chapter_index()`, editor context menu
- `porto_write/ui/style_panel.py` — Right-click context menu (Gemini)
- `porto_write/ui/main_window.py` — Display fix, status bar, timers, cursor restore, font toggle, closeEvent
- `porto_write/project.py` — `emergency_backup` param in `save()`
- `porto_write/ui/dialogs.py` — Add `ParagraphSpacingDialog`

**Stories being implemented:** S15.1, S15.2, S15.3, S15.4, S15.5, S15.6, S15.7, S15.8, S15.9

**Plan reference:** `C:\Users\willi\.claude\plans\imperative-stargazing-tide.md`

**Implementation order:**
1. styles.py (Ollama) → epub_io.py (Ollama) → settings.py → editor_widget.py (Claude) → style_panel.py (Gemini) → main_window.py (Claude) → project.py (Ollama) → dialogs.py (Ollama)

**Recovery:** If crash occurs mid-session, restore from `PortoWrite/backups/` using timestamps recorded in `BACKUPS.md`. All 8 files will be backed up before first edit.

### Stories Completed

#### S15.1 — Display Font Override (Claude)
- `editor_widget.py`: Added `_display_font_override: Optional[str]`, `set_display_font_override(font_name)` method.
- `_style_to_char_format()` uses override font at render-time; Kindle export fonts unchanged.
- `main_window.py` `_apply_display_preferences()`: calls `editor.set_display_font_override(settings.editor_font)`.

#### S15.2 — Heading1 / Heading2 Built-in Styles (Claude)
- `styles.py`: Added `Heading1` (=ChapterHeader) and `Heading2` (=SubHeader) to `_BUILTIN_STYLES`.
- `epub_io.py`: Export maps Heading1→h1, Heading2→h2, Heading3-6→h3-h6; import round-trips class names.
- Chapter tracking in editor and sidebar updated to include `Heading1` as chapter-level block.

#### S15.3 — Style Panel Context Menu (Gemini)
- `style_panel.py`: Added right-click context menu (Apply Style, Edit Style..., Duplicate Style, Delete Style).
- Delete disabled for built-in styles. Duplicate opens StyleEditorDialog pre-filled with copy.

#### S15.4 — Per-Paragraph Formatting (Claude)
- `editor_widget.py`: Extended `contextMenuEvent` with "Paragraph Spacing..." and "Apply Style ▶" submenu.
- `apply_paragraph_spacing(before, after)` modifies `QTextBlockFormat` for selected blocks only (non-destructive to style definitions).
- `dialogs.py`: Added `ParagraphSpacingDialog` (space_before/space_after spinboxes).

#### S15.5 — Cursor Position Restore (Claude)
- `main_window.py`: `closeEvent` saves `cursor_char_pos` + `session_seconds` to `doc.metadata`.
- `_load_project()` calls `_restore_cursor_position()` after loading document.

#### S15.6 — Status Bar Enhancements (Claude)
- `main_window.py` `_setup_ui()`: Added `timer_label`, `modified_label` permanent widgets alongside `stats_label`.
- Word/char counts now formatted with commas (`{n:,}`).
- `modified_label` updated on every `textChanged` (ISO timestamp → "Modified: HH:MM").

#### S15.7 — Active Typing Timer (Claude)
- `main_window.py`: `_typing_timer` (1s tick), `_idle_timer` (5-min single-shot).
- `_on_text_changed` starts typing timer and restarts idle timer on every edit.
- Session seconds persisted to `doc.metadata["session_seconds"]` on close/load.

#### S15.8 — Font Toggle (Claude)
- `main_window.py` View menu: "Use Kindle Font" checkable action.
- Calls `editor.set_display_font_override(None)` when checked (show Kindle fonts); restores display font when unchecked.

#### S15.9 — Emergency Backup (Claude)
- `settings.py`: Added `emergency_backup_enabled: bool = False` field.
- `project.py` `save(emergency_backup=True)`: writes `emergency_YYYYMMDD_HHMMSS.json` alongside normal backup.
- `closeEvent`: if user discards changes and emergency backup is enabled, syncs and saves emergency copy.

#### smoke_test.py Fix
- Fixed `run_ui_smoke_test()` to instantiate `MainWindow(settings, project)` correctly with temp project.

### Current State
- All Phase 1+2 stories complete: S15.1–S15.9 all `[x]` in EPICS.md
- 18/18 self-tests passing (was 17 before this session)
- Files modified: styles.py, epub_io.py, settings.py, project.py, editor_widget.py, style_panel.py, main_window.py, dialogs.py, ui/smoke_test.py

---

## Session 7 — 2026-05-03 (Phase 3 Kindle-Native Features)

### Stories Completed

#### S16.1 — Scene Breaks UI (Gemini)
- `editor_widget.py`: Added `insert_scene_break()`, inserts "⚬ ⚬ ⚬" with specific style.
- `main_window.py`: Added "Insert > Scene Break" menu item (Ctrl+Shift+Return).
- `epub_io.py`: Exports SceneBreak style as `<hr class="SceneBreak">`.

#### S16.3 — Kindle-Safe CSS & Optimization (Gemini)
- `epub_io.py`: Complete rewrite of CSS generation.
- Implemented Bookerly fallback, relative units (em), and responsive font sizing.
- Added `@media amzn-kf8` block for Kindle e-ink devices.
- Merged S16.5 (Hyphens) and S16.6 (@media) into this story.

#### S16.4 — Auto-Indent Logic (Gemini)
- `editor_widget.py`: Updated `_style_to_block_format` to suppress indentation for "Body" blocks following Headers, Scene Breaks, or Page Breaks.
- Updated callers: `refresh_styling`, `apply_style`, `load_document`, `insert_page_break`, `insert_scene_break`.
- Implemented cascading indent refresh in `apply_style` to update the following block when a header is applied.

#### Page Break Implementation (Gemini)
- `editor_widget.py`: Added `insert_page_break()`, inserts "── Page Break ──" marker.
- `main_window.py`: Added "Insert > Page Break" menu item (Ctrl+Enter).
- `epub_io.py`: Exports PageBreak style as CSS `page-break-before: always`.

#### S16.2 — Drop Caps (Gemini)
- `constants.py`: Added `DROP_CAP_PROPERTY = 0x20001`.
- `editor_widget.py`: Added "Toggle Drop Cap" to right-click context menu for "Body" paragraphs.
- `editor_widget.py`: Implemented `toggle_drop_cap()` to toggle property on block format and update document model.
- `editor_widget.py`: Updated `sync_to_document` to read and persist `drop_cap` property.

### Current State
- Phase 3 is substantially complete. S16.1, S16.2, S16.3, S16.4, S16.5, S16.6 done.
- 18/18 self-tests passing.
- Files modified: `porto_write/constants.py`, `porto_write/ui/editor_widget.py`, `EPICS.md`, `CHANGELOG.md`.

### Next Steps
- Phase 4 (Epic 17): Footnotes, hyperlinks, Find & Replace.

---

## Session 8 — 2026-05-03 (Phase 4 Advanced Features)

### Stories Completed

#### S17.3 — Find & Replace (Gemini)
- `dialogs.py`: Added `FindReplaceDialog` with Find Next/Prev, Replace, and Replace All.
- `editor_widget.py`: Implemented `find_next()`, `find_prev()`, `replace_current()`, and `replace_all()` with regex, case sensitivity, and whole word support.
- `main_window.py`: Added "Edit" menu with Find (Ctrl+F) and Find & Replace (Ctrl+R).

#### Beta Warning Splash (Gemini)
- `porto_write/ui/dialogs.py`: Added `BetaWarningDialog` (non-closeable, fixed 550×420, exact disclaimer text, OK/Exit buttons) and `BetaInitialsDialog` (5-char uppercase initials, Confirm enabled only when non-empty).
- `porto_write/ui/dialogs.py`: Extended `DisplayPreferencesDialog` with "Show beta warning at startup" checkbox; unchecking opens `BetaInitialsDialog` for confirmation.
- `main.py`: Added startup check — if `settings.show_beta_warning`, shows `BetaWarningDialog`; Exit Application calls `sys.exit(0)`.
- `porto_write/ui/main_window.py`: `_on_display_prefs` passes and saves `show_beta_warning` + `beta_warning_initials` through settings.

### Current State
- Beta Warning Splash complete. S17.3 + Beta Splash done this phase.
- 18/18 self-tests passing.
- Files modified: `porto_write/ui/dialogs.py`, `porto_write/ui/main_window.py`, `main.py`.

---

## Session 9 — 2026-05-03 (Phase 4 Cleanup + Platform Export)

### Stories Completed

#### Trivial/Already-done (marked done)
- S14.4 Global Find & Replace — already done as S17.3
- S8.5 Settings fields — already in settings.py
- S14.3 Project Portability — already implemented (cover always filename-only, project_dir passed to export)

#### S6.2 — Style Application Self-Test (Claude + Ollama)
- `self_test.py`: Added `test_style_application` — applies all 6 built-in styles via EditorWidget, verifies STYLE_NAME_PROPERTY on QTextBlockFormat.
- 19/19 self-tests passing.

#### Beta Warning Splash (Gemini)
- `dialogs.py`: `BetaWarningDialog` (non-closeable, fixed size, exact disclaimer) and `BetaInitialsDialog` (uppercase initials, Confirm gated on non-empty).
- `dialogs.py`: `DisplayPreferencesDialog` extended with beta warning checkbox + initials confirmation flow.
- `main.py`: Startup check shows `BetaWarningDialog` if `settings.show_beta_warning`.
- `main_window.py`: Display prefs dialog saves `show_beta_warning` + `beta_warning_initials` back to settings.

#### S12.3 — "Update to Match" (Gemini + Ollama)
- `editor_widget.py`: `style_updated` signal, `update_style_to_match()` reads font/size/bold/italic/alignment/margins from current block.
- Right-click context menu: "Update Style '{name}' to Match".
- `main_window.py`: Wired `style_updated` signal to `_on_style_updated`.

#### S11.3 — Platform Optimization: Kobo + Apple Books (Claude + Gemini)
- `epub_io.py`: `_generate_css_kobo()` (Georgia stack, -epub-hyphens, no amzn media) and `_generate_css_apple_books()` (-apple-system stack, -webkit-hyphens, no amzn media).
- `export_epub()`: Added `platform: str = "kindle"` param; CSS dispatched via dict lookup.
- `settings.py`: Added `export_platform: str = "kindle"` (load + save).
- `dialogs.py`: `ExportOptionsDialog` — Kindle/Kobo/Apple Books selector shown before EPUB export.
- `main_window.py`: Passes `self.settings.export_platform` as default, saves selection back.

### Current State
- 19/19 self-tests passing.
- S17.1, S17.2 deferred to v2. S17.4, Epic 9 future.
- Remaining v1: S3.5 (highlight-and-send), S7.4 (exe build test).

#### S3.5 — Highlight-and-send-externally (Claude + Gemini + Ollama)
- `editor_widget.py`: Added `copy_with_format()` — copies selected text as plain text + `application/x-portowrite-block` JSON MIME (style_name, font_family, font_size zoom-corrected, bold, italic, underline). Paragraph separator (U+2029) normalized to newline.
- Right-click context menu: "Copy with Format" visible only when text is selected.

### Current State
- 19/19 self-tests passing.
- All v1 stories complete except S7.4 (exe build test — requires clean machine).

### Next Steps
- S7.4 Final integration test / build exe (user decision).

---

## Session 10 — 2026-05-03 (Bug Fixes + Autosave Redesign)

### Bug Fixes

#### KeyError 'max_with' crash on Display Preferences (Claude)
- `main_window.py` line 309: `data["max_width"]` → `data["max_content_width"]` — key mismatch between `DisplayPreferencesDialog.get_data()` and the consumer.

#### Default log level (Claude)
- `settings.py`: `log_level` default changed from `"detailed"` → `"none"` (Gemini had set to "light" this session; reverted).

#### Code style ignoring Courier font (Claude)
- `editor_widget.py`: Added `_MONOSPACE_STYLES = {"Code"}` exemption set; display font override is no longer applied to monospace styles.

### Autosave Redesign (Claude + Gemini)

#### project.py — Autosave API (Claude)
- Added `_AUTOSAVE_FILE = "autosave.json"` constant and `autosave_path` instance attribute.
- Added `has_autosave() → bool`, `save_autosave()` (writes `autosave.json`, never touches `project.json`), `load_autosave() → PortoDocument`, `delete_autosave()`.

#### main_window.py — Autosave wiring (Gemini)
- `_on_autosave()`: calls `save_autosave()` instead of `save()`; no longer clears `is_dirty` or updates title.
- `closeEvent()`: Save path → `delete_autosave()` on success; Discard path → `save_autosave()` for recovery; clean close → `delete_autosave()`.
- `_load_project()`: checks `has_autosave()` after loading; prompts user to restore or discard.
- **Known bug (pending fix)**: `__init__` loads the project directly and bypasses `_load_project()`, so the autosave prompt is skipped on app startup. Fix spec sent to Gemini.

### Chapter Sidebar Multi-Level (Gemini)
- `chapter_sidebar.py`: Updated `refresh()` to accept `list[tuple[str, int]]`. Level-2 items rendered via `ChapterItemDelegate` — indented 30px, italic, `#5d6d7e`.
- `main_window.py` `_on_structure_changed()`: Extended scan to include SubHeader + Heading2 as level-2 tuples alongside ChapterHeader + Heading1 as level-1.

### Display Preferences (Gemini)
- Max content width unit changed from pixels to character count (default 65).
- Added "Base Font Size (pt)" field.

### EPICS (Claude)
- Added **Epic 18** (v2 future): S18.1 Character List, S18.2 Topic List, S18.3 Drop Cap Visual Hint.

### Pending (specs sent to Gemini, not yet confirmed complete)
- Contraction spell check: tokenizer regex `\b\w+\b` → `\b\w+(?:'\w+)*\b` in `editor_widget.py`.
- Paragraph spacing fields in pt (not px) in Display Preferences dialog.
- Autosave check in `MainWindow.__init__()` to fix startup bypass bug.

### Current State
- 19/19 self-tests passing.
- All v1 stories complete (autosave redesign done, pending minor fixes above).
- S7.4 exe build pending user decision.
- S17.1 Footnotes, S17.2 Hyperlinks deferred to v2. S17.4 Track Changes future.

### Next Steps
1. Gemini confirms pending fixes (contractions, pt spacing, autosave startup check).
2. Run 19/19 self-tests to verify.
3. User decides on S7.4 exe build.

---

## Session 11 — 2026-05-03 (Qt Evaluation + v2 Spike)

### Gemini Confirmations
All 3 pending tasks from Session 10 confirmed complete by Gemini:
- Contraction spell check: `\b\w+(?:'\w+)*\b` regex already correct in `editor_widget.py`
- Paragraph spacing: px→pt conversion removed from `StyleEditorDialog`
- Autosave startup: `MainWindow.__init__` unified through `_load_project()` — `has_autosave()` now called on every load path

**Self-test baseline: 19/19 passing.**

### Qt Limitations Analysis
User flagged two Qt/QTextEdit ceilings blocking v2 goals:
1. **Global style reflow** — changing a style triggers O(n) re-render across all blocks; noticeable on large documents
2. **Drop cap rendering** — `QTextEdit` has no `::first-letter` support; drop caps only appear in EPUB export, not live in the editor

External LLM architecture search concluded: **ProseMirror/TipTap embedded in pywebview** is the recommended replacement, addressing both limitations via native CSS and single-transaction bulk updates.

### v2 Architecture Decision
- **Selected stack:** TipTap v2 + pywebview (Qt backend via PySide6/QtWebEngine on Windows)
- **Python domain unchanged:** `document.py`, `project.py`, `epub_io.py`, `md_io.py`, `docx_io.py`, `styles.py` remain authoritative; ProseMirror JSON becomes the bridge
- **CEF dropped:** `cefpython3` caps at Python 3.9; spike uses `--backend=qt` (PySide6 QtWebEngine)
- **Scope:** Full v2 UI rewrite; v1 Qt editor stays in maintenance mode

### Spike Created (parked, not validated yet)
`spike-tiptap/` directory created with working prototype:
- `editor/index.html` — CDN TipTap, toolbar (Body/Chapter/Heading2/DropCap/Benchmark)
- `editor/styles.css` — named para styles + `::first-letter` drop cap via CSS custom properties
- `editor/editor.js` — `CustomParagraph` node (`Node.create()`), single-transaction `runStyleBench`, debounced pywebview bridge
- `bridge.py` — `EditorBridge`: spellcheck (spylls), CSS var update, `getDocument`, `getBlockList`
- `app.py` — pywebview host, `--backend=` flag (use `--backend=qt`)

**To run spike:** `.\.venv\Scripts\pip.exe install pywebview && .\.venv\Scripts\python.exe spike-tiptap/app.py --backend=qt`

**Spike deferred** — user decision to park v2 investigation and return to v1.

### Current State
- v1 feature-complete. 19/19 tests.
- Only open item: **S7.4 Exe Build** (PyInstaller) — awaiting user go-ahead.
- v2 spike scaffolding exists in `spike-tiptap/` for future resumption.

### Next Steps
- User decides on S7.4 exe build.

---

## Session 12 — 2026-05-03 (Projects Folder + FEATURES.md)

### Change Projects Root Folder (Gemini)
- `dialogs.py` `DisplayPreferencesDialog`: Added "Projects Root Folder" row — `QLabel` showing current path + "Browse..." button (`QFileDialog.getExistingDirectory`).
- `main_window.py` `_on_display_prefs()`: reads `projects_dir` from dialog data, updates `self.settings.projects_dir`, calls `self.settings.save()`.
- New projects now created in whichever folder the user selects; setting persists across restarts.

### FEATURES.md Created (Claude)
- New file `FEATURES.md` — full feature reference: 10 sections covering project management, editor, styles, sidebar, export, spell check, find & replace, display preferences, licensing, and application features.
- Planned v2 table included.

### Current State
- 19/19 self-tests passing.
- v1 fully feature-complete including projects folder selection.
- Only open item: S7.4 Exe Build (PyInstaller) — awaiting user go-ahead.

---

## Session 13 — 2026-05-03 (Dark Mode Sidebar Fix)

### Chapter Sidebar Dark Mode Fix (Gemini)
- `chapter_sidebar.py` stylesheet: removed hardcoded `color: #2c3e50` (dark navy, invisible on dark backgrounds).
- `chapter_sidebar.py` stylesheet: `border-bottom` changed to `rgba(128,128,128,0.2)`; hover background changed to `rgba(128,128,128,0.12)` — both theme-neutral.
- `ChapterItemDelegate.paint`: level-2 color changed from `#5d6d7e` → `QPalette.ColorRole.PlaceholderText` — OS-native subdued text, adapts automatically to light/dark theme.

### Current State
- 19/19 self-tests passing.
- Sidebar readable in both light and dark mode.

---

## Session 14 — 2026-05-03 ("Untitled*" Startup Bug Fix)

### Dirty Flag False Positive on Startup (Gemini)
- `editor_widget.py` `load_document()`: Wrapped loading body in `self.document().blockSignals(True/False)` with try/finally to cover the early-return empty-doc path.
- Root cause: `cursor.endEditBlock()` posted a deferred `textChanged` signal that fired after `_load_project` reset `is_dirty = False`, causing title to show "Untitled*" on every startup with no user action.

### Current State
- 19/19 self-tests passing.
- App opens with clean title on startup.

