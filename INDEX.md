# PortoWrite — Code Index

*Updated after each session. Covers all public symbols.*

---

## `main.py`

| Function | Signature | Description |
|----------|-----------|-------------|
| `main` | `main() -> None` | Entry point: parse args, setup logging, launch UI |

---

## `porto_write/constants.py`

| Constant | Value | Description |
|----------|-------|-------------|
| `APP_NAME` | `"PortoWrite"` | Application title |
| `APP_VERSION`| `"0.1.0"` | Current version |
| `KINDLE_FONTS`| `list[str]` | List of Bookerly, Georgia, etc. |
| `STYLE_NAME_PROPERTY`| `0x1001` | custom QTextFormat property |

---

## `porto_write/settings.py`

| Class/Method | Signature | Description |
|-------------|-----------|-------------|
| `AppSettings` | dataclass | Global configuration (JSON) |
| `.log_level` | `str` | `"detailed"` \| `"light"` \| `"none"` |
| `.last_directory` | `str` | Last used file directory |
| `.last_format` | `str` | Last used format: `"epub"` \| `"md"` \| `"docx"` |
| `.window_width` | `int` | Saved window width (px) |
| `.window_height` | `int` | Saved window height (px) |
| `.editor_font` | `str` | Editor font family |
| `.zoom_steps` | `int` | Current editor magnification steps (persisted) |
| `.display_text_color`| `str` | Hex color code for editor text |
| `.display_bg_color`  | `str` | Hex color code for editor background |
| `.editor_margin_left`| `int` | Min left visual margin (px) |
| `.editor_margin_right`| `int` | Min right visual margin (px) |
| `.dynamic_margins`   | `bool` | Enable Kindle-style responsive centering |
| `.max_content_width` | `int` | Target width for centering (px, default 600) |
| `.autosave_interval_minutes` | `int` | Interval between auto-saves (default 5; 0 to disable) |
| `.recent_files` | `list[str]` | MRU file list (max 10) |
| `.projects_dir` | `str` | Root folder for novel projects |
| `.default_max_backups` | `int` | Default backup limit per project |
| `.load()` | `load() -> AppSettings` | Loads settings from JSON; returns self |
| `.save()` | `save() -> None` | Persists settings to JSON |
| `.add_recent_file()` | `add_recent_file(path: str, max_recent: int = 10) -> None` | Prepends to MRU list, prunes to limit, saves |

---

## `porto_write/styles.py`

| Class/Method | Signature | Description |
|-------------|-----------|-------------|
| `StyleDefinition` | dataclass | One named paragraph style |
| `.name` | `str` | Style name (unique key) |
| `.font_family` | `str` | Font family (default `"Georgia"`) |
| `.font_size` | `int` | Font size in points (default `12`) |
| `.bold` | `bool` | Bold weight |
| `.italic` | `bool` | Italic slant |
| `.underline` | `bool` | Underline decoration |
| `.alignment` | `str` | `"left"` \| `"center"` \| `"right"` \| `"justify"` |
| `.line_height`| `float`| Multiplier for line spacing (default 1.5) |
| `.space_before` | `int` | Spacing before paragraph (points) |
| `.space_after` | `int` | Spacing after paragraph (points, default `6`) |
| `.page_break_before` | `bool` | Insert page break before paragraph |
| `.page_break_after` | `bool` | Insert page break after paragraph |
| `StyleRegistry` | class | Manages built-in + user-defined styles |
| `.get()` | `get(name: str) -> StyleDefinition \| None` | Look up style by name |
| `.is_builtin()`| `is_builtin(name) -> bool` | Returns true for protected Kindle styles |
| `.all()` | `all() -> list[StyleDefinition]` | All styles sorted (built-ins first) |
| `.names()` | `names() -> list[str]` | All style names |
| `.add()` | `add(style: StyleDefinition) -> None` | Add or replace a style |
| `.remove()` | `remove(name: str) -> None` | Remove user style; raises `ValueError` for built-ins |
| `.rename()` | `rename(old_name: str, new_name: str) -> None` | Rename user style; raises `ValueError` for built-ins |
| `.clone()` | `clone(source_name: str, new_name: str) -> StyleDefinition` | Copy style under a new name |

---

## `porto_write/document.py`

| Class/Method | Signature | Description |
|-------------|-----------|-------------|
| `TextBlock` | dataclass | One paragraph: style reference + text |
| `Chapter` | dataclass | Ordered list of TextBlocks with a title |
| `PortoDocument` | class | In-memory novel document |
| `.add_chapter()` | `add_chapter(title: str = "Chapter") -> Chapter` | Append chapter, return it |
| `.remove_chapter()` | `remove_chapter(index: int) -> None` | Remove chapter by index |
| `.rename_style()` | `rename_style(old, new)` | Rename style + sync all block references |

---

## `porto_write/project.py`

| Class/Method | Signature | Description |
|-------------|-----------|-------------|
| `NovelProject` | class | Folder-based novel project with versioned saves |
| `.save()` | `save() -> None` | Backup current file, write new project.json, prune oldest |
| `.set_cover()` | `set_cover(path: str) -> str` | Copies image to project folder and updates metadata |
| `ProjectManager` | class | Manages all projects in a directory |

---

## `porto_write/epub_io.py`

| Function | Signature | Description |
|----------|-----------|-------------|
| `export_epub` | `export_epub(doc, file_path, project_dir)` | Export EPUB using semantic headings and embedded cover |
| `import_epub` | `import_epub(file_path) -> PortoDocument` | Import EPUB to PortoDocument with style inference |

---

## `porto_write/ui/main_window.py`

| Class/Method | Signature | Description |
|-------------|-----------|-------------|
| `MainWindow` | `QMainWindow` subclass | App shell: menus, status bar, docks, editor |
| `._on_save()` | `._on_save()` | Sync editor → model, then save project |
| `._on_style_added()` | `_on_style_added(data)` | Create new StyleDefinition and refresh UI |
| `._on_style_updated()`| `_on_style_updated(old, data)`| Update StyleDefinition, sync model, and refresh editor styling |

---

## `porto_write/ui/editor_widget.py`

| Class/Method | Signature | Description |
|-------------|-----------|-------------|
| `EditorWidget` | `QTextEdit` subclass | WYSIWYG editor with style, zoom, and spelling support |
| `.load_document()` | `load_document(doc)` | Populate editor; tracks chapter block positions |
| `.scroll_to_chapter()`| `scroll_to_chapter(idx)`| Navigates chapter header to TOP of screen |
| `.sync_to_document()`| `sync_to_document(doc)`| Parses editor content back into PortoDocument model |
| `.apply_style()` | `apply_style(style)` | Surgical block-based application to avoid leakage |
| `.set_zoom_steps()` | `set_zoom_steps(steps)` | Apply global magnification factor to all blocks |
| `.refresh_styling()`| `refresh_styling()`| Re-renders all blocks using current zoom/style rules |

---

## `porto_write/ui/style_panel.py`

| Class/Method | Signature | Description |
|-------------|-----------|-------------|
| `StylePanel` | `QWidget` subclass | Sidebar for style selection and management (CRUD) |
| `.style_added` | `Signal(dict)` | User created new style |
| `.style_updated` | `Signal(str, dict)` | User modified existing style |
| `.style_deleted` | `Signal(str)` | User deleted custom style |

---

## `porto_write/ui/dialogs.py`

| Class/Method | Signature | Description |
|-------------|-----------|-------------|
| `StyleEditorDialog` | `QDialog` | Edit font, size, align, spacing, line height, page breaks |
| `MetadataDialog` | `QDialog` | Edit Title, Author, and Cover Image |
| `ProjectPickerDialog`| `QDialog` | Startup project selection |
