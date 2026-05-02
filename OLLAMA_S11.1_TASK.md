# S11.1 — Reader Preview Task for Ollama

## OBJECTIVE
Draft the styling and rendering logic for a simulated Kindle display within PortoWrite. This will be used in a split-screen view to show authors how their book looks in a professional e-reader environment.

## CONTEXT
- **PortoDocument**: Contains a list of `Chapter` objects. Each chapter has a `title` and a list of `TextBlock` objects.
- **TextBlock**: Has `text` (str) and `style_name` (str).
- **StyleDefinition**: Has attributes like `font_family`, `font_size`, `bold`, `italic`, `alignment`, `line_height`, `space_before`, `space_after`.

## SCOPE — DO ONLY THIS

### 1. Create Styling Dictionary
Define `KINDLE_THEMES` in a new file `porto_write/ui/kindle_preview.py`:
- **Paperwhite**: White background, black text.
- **Sepia**: Soft beige background (#f4ecd8), dark brown text (#5b4636).
- **Night**: Black background, light gray text (#cccccc).
- CSS should include:
  - Base body margins (e.g., 40px left/right).
  - Justified text with proper line-heights.
  - H1-H6 mapping for ChapterHeaders and SubHeaders.

### 2. Implement HTML Converter
Create `document_to_kindle_html(doc: PortoDocument) -> str`:
- Convert chapters to nested `<div>` or `<section>` tags.
- Use `<h1>` for chapter titles.
- Map each `TextBlock` to a `<p>` tag with a class name matching its `style_name`.
- Generate a `<style>` block at the top of the HTML string that maps `StyleDefinition` properties to CSS classes.

### 3. Implement Preview Widget
Define `KindlePreviewWidget(QTextBrowser)`:
- A read-only widget for displaying the generated HTML.
- Method `set_theme(theme_name: str)` to switch between KINDLE_THEMES.
- Method `update_preview(doc: PortoDocument)` that calls the converter and updates the display.

## SCOPE — DO NOT DO THIS
- Do NOT implement the split-screen logic in `MainWindow` (Gemini will do that).
- Do NOT touch `editor_widget.py`.
- Do NOT add external dependencies.

## CONSTRAINTS
- Use PySide6 syntax.
- Follow existing project coding style (no type hints in comments, use Python 3.10+ features).
- Keep it simple and focused on rendering accuracy.

## EXAMPLE OUTPUT
A complete, copy-paste ready `porto_write/ui/kindle_preview.py` file.
