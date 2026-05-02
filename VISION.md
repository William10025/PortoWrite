# PortoWrite — Vision Document

*Required reading before any coding. All implementation decisions must align with this document.*

---

## Purpose

PortoWrite is a lightweight, self-contained WYSIWYG desktop editor for writing ebooks. It targets authors who want a simple, distraction-free tool that can open and save epub, Markdown, and Word documents — without installing Office, Calibre, or any plugins. It ships as a single-folder Windows exe distributable via GitHub.

---

## User-Facing Features

1. **Novel Projects** — each novel is a project folder; startup shows a Project Picker (recent projects, New, Open from disk)
2. **Versioned saves** — saving never overwrites; creates a timestamped backup; user sets max backups to keep per project
3. **WYSIWYG text editing** — what you type looks like what you'll publish
4. **Named paragraph styles** — ChapterHeader, SubHeader, Body, BlockQuote, and user-defined styles
5. **Style attributes** — font, size, bold/italic/underline, alignment (left/center/right), spacing before/after paragraph, page break before/after
6. **Style Management** — ability to apply styles locally to selection or update style definitions globally to match current selection ("Update Style to Match")
7. **Hotkeys** — standard shortcuts for Bold (Ctrl+B), Italic (Ctrl+I), Underline (Ctrl+U), Undo (Ctrl+Z), Redo (Ctrl+Y), and Style Hotkeys (e.g. Ctrl+1..4 for built-in styles)
7. **Multi-format export** — export to `.epub`, `.md`, and `.docx`; import from those formats into a project
7. **Inline spell checking** — misspelled words underlined; right-click for suggestions; "Add to dictionary"
8. **Undo/redo** — full history, built into QTextEdit
8. **Live Statistics** — real-time character count and word count visible in the status bar
9. **Chapter Navigation** — a collapsible sidebar on the left showing the document's chapter structure for quick jumping
10. **Reader Preview** — a split-screen mode showing the current text in a simulated Kindle-style display
11. **Platform Optimization** — tailored export settings for Kindle (KF8/Enhanced Typesetting), Kobo, and other major e-readers
12. **Accessibility Zoom** — use Ctrl + Scroll Wheel to magnify the entire editor display without changing document font sizes; zoom level persists between sessions
13. **Display Personalization** — user-selectable editor font, text color, and background color
14. **Kindle Font Awareness** — automatic detection of non-Kindle fonts in the editor display; shows a warning in the status bar if the selected font isn't natively supported on Kindle
15. **Highlight-and-send-externally** — copy selected text with format metadata to clipboard
16. **Log level toggle** — Detailed / Light / None (in menu; persists in settings)
17. **Self-test mode** — `--self-test` flag or menu option verifies round-trip fidelity for all formats

12. **Exe distribution** — single-folder PyInstaller build, no Python install required

---

## System Architecture

```
PortoWrite
├── UI Layer (Gemini owns)
│   ├── MainWindow          — app shell, menus, status bar
│   ├── EditorWidget        — QTextEdit WYSIWYG, style application
│   ├── StylePanel          — style picker sidebar
│   ├── Toolbar             — bold/italic, style picker, undo/redo
│   └── Dialogs             — Open/Save, metadata, export options
│
├── Project Layer (Claude owns)
│   ├── NovelProject        — folder-based project: metadata, save/load, backup rotation
│   └── ProjectManager      — list known projects, create, open, delete
│
├── Document Model (Claude owns)
│   ├── PortoDocument       — in-memory doc: title, author, chapters, metadata
│   ├── StyleDefinition     — named style with all format attributes
│   └── StyleRegistry       — built-in + user styles, CRUD
│
├── Format I/O (Claude owns)
│   ├── epub_io             — ebooklib: PortoDocument ↔ epub
│   ├── md_io               — mistune/plain: PortoDocument ↔ Markdown
│   └── docx_io             — python-docx: PortoDocument ↔ docx
│
├── Services
│   ├── SpellChecker        — spylls + bundled Hunspell dictionaries
│   └── SelfTest            — round-trip + style + spell tests
│
└── Foundation
    ├── constants.py        — paths, defaults
    ├── settings.py         — AppSettings dataclass, JSON persistence
    └── logger.py           — three-level logging
```

---

## Data Model

### NovelProject (disk representation)
```
project_dir/
├── project.json          # full PortoDocument serialized as JSON (native format)
└── backups/
    ├── 2026-04-26_16-20-00.json
    └── ...               # rolling window; user sets max_backups in settings
```

### project.json structure
```json
{
  "title": "My Novel",
  "author": "Jane Author",
  "language": "en",
  "max_backups": 10,
  "metadata": {},
  "chapters": [ ... ],
  "styles": { ... }
}
```

### PortoDocument (in-memory)
```
title: str
author: str
language: str
chapters: List[Chapter]
styles: StyleRegistry
metadata: dict
```

### Chapter
```
title: str
blocks: List[TextBlock]
```

### TextBlock
```
style_name: str       # references a StyleDefinition
text: str
```

### StyleDefinition
```
name: str
font_family: str
font_size: int
bold: bool
italic: bool
alignment: str        # "left" | "center" | "right"
space_before: int     # points
space_after: int      # points
page_break_before: bool
page_break_after: bool
```

---

## Future Features (v2 — do not code in v1, but design must not block them)

- **Side-by-side version comparison** — load two backups of the same project, display them in split panes
- **Diff view** — highlight differences between two versions (Beyond Compare style)
- **Design note:** `project.json` is a full serialized document; any two versions can be loaded independently and diffed at the `PortoDocument` level without schema changes

---

## Integration Points

| Dependency | Purpose | Notes |
|------------|---------|-------|
| `PySide6` | UI framework | Qt WYSIWYG editing, dialogs |
| `ebooklib` | epub I/O | Pure Python, well-maintained |
| `python-docx` | docx I/O | Pure Python, no Office needed |
| `mistune` | Markdown rendering | Pure Python, fast |
| `spylls` | Spell checking | Pure Python, uses Hunspell .dic/.aff |
| `PyInstaller` | Packaging | Bundles everything into exe |

All dependencies are pure Python — no native installs, no DLL hell, clean PyInstaller bundling.

---

## Design Rationale

| Decision | Chosen | Rejected | Why |
|----------|--------|----------|-----|
| UI toolkit | PySide6 QTextEdit | QWebEngineView | Smaller exe, faster startup, no Chromium |
| Spell checker | spylls | pyenchant | No libenchant native dependency |
| Doc format | pkg-agnostic model | format-native | One model → any format, easier testing |
| Logging | 3-level toggle | always-on | User control, no log spam in production |
| Packaging | --onedir PyInstaller | --onefile | PySide6 starts faster from onedir |

---

## Non-Goals (out of scope for v1)

- Images / figures in documents
- Tables
- Track changes / comments
- Cloud sync
- Multi-user editing
- PDF export
- Mobile / web version

---

## Platform & Compatibility

- **Kindle Primary** — full support for KDP EPUB and DOCX upload; adhere to [KINDLE_GUIDELINES.md](./KINDLE_GUIDELINES.md) for semantic HTML and CSS.
- **Kobo & Others** — (Future) add ePub 3 profiles for Kobo-specific features (e.g. kepub).
- **Self-Contained** — zero external dependencies for the end user; no Java/runtime installs.
