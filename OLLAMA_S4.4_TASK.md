# S4.4 Table of Contents Generation — Ollama Task

## OBJECTIVE
Draft backend logic for auto-generating and managing a table of contents (TOC) from PortoDocument chapter structure.

## SCOPE — DO ONLY THIS

### Task: TOC Generation Logic Module

Create a new Python module `porto_write/toc_generator.py` that:

**1. TOC Data Structure**
   - Create a `TableOfContents` dataclass with:
     - `chapters: list[TocEntry]` — list of chapter entries
     - `user_modified: bool` — tracks if user manually edited TOC
   - Create a `TocEntry` dataclass with:
     - `chapter_index: int` — index into PortoDocument.chapters
     - `title: str` — display title (may differ from chapter.title if edited)
     - `custom_title: str | None` — user's custom override (None if not edited)
     - `level: int` — hierarchy level (1=chapter, 2=subheading, 3=deeper) for future subsection support

**2. Auto-Generation Function**
   ```python
   def generate_toc(doc: PortoDocument) -> TableOfContents:
       """Auto-generate TOC from chapter structure."""
   ```
   - Walk all chapters in doc.chapters
   - For each chapter, create a TocEntry with:
     - chapter_index = its position in doc.chapters
     - title = chapter.title
     - custom_title = None (fresh generation)
     - level = 1
   - Return TableOfContents with all entries, user_modified=False

**3. User Edit Tracking**
   - When a user edits a title via MetadataDialog (Gemini will call this), mark TOC as user_modified=True
   - Store custom_title when user overrides a title

**4. Serialization Support**
   - `toc_to_dict(toc: TableOfContents) -> dict` — convert to JSON-safe format
   - `toc_from_dict(data: dict) -> TableOfContents` — restore from dict
   - Structure must support project.json storage (Claude will integrate)

**5. EPUB Navigation Integration**
   - Function: `generate_ncx_nav_items(toc: TableOfContents) -> list[dict]`
   - Return list of nav items for EPUB NCX generation with structure:
     ```python
     {"chapter_index": int, "title": str, "file_name": str}
     ```
   - Each entry points to its chapter's XHTML file (`chap_N.xhtml`)

## SCOPE — DO NOT DO THIS
- Do NOT modify PortoDocument class (Claude will extend)
- Do NOT modify export_epub() (Claude will integrate)
- Do NOT create test files (Claude will test)
- Do NOT add UI/dialog code (Gemini handles that)
- Do NOT add new dependencies
- Do NOT implement subsection/heading-level extraction (flat chapter list only)

## CONSTRAINTS
- Keep it under 150 lines
- Use Python dataclasses for data structures
- Follow existing code style (see document.py, styles.py)
- Assume PortoDocument always has at least one chapter
- No external dependencies beyond stdlib

## OUTPUT
Provide the complete `toc_generator.py` module ready for copy-paste into `porto_write/`.

## Testing Notes
- Claude will test by: (1) generating TOC from a 3-chapter document, (2) verifying serialization roundtrip, (3) verifying EPUB nav generation
- **Provide occasional status updates** as you work so we know progress is happening. Short updates are fine ("Working on TocEntry dataclass...", "Serialization functions drafted...").
