# S4.5 — Metadata Expansion Task for Ollama

## OBJECTIVE
Define expanded metadata schema for PortoWrite to support professional ebook publishing with Dublin Core metadata.

## SCOPE — DO ONLY THIS

### 1. Update `PortoDocument` Class
Add these fields to the PortoDocument dataclass:
```
subtitle: str = ""
series_name: str = ""
series_number: int = 0
description: str = ""
isbn: str = ""
publisher: str = ""
publish_date: str = ""
keywords: list[str] = field(default_factory=list)
contributors: list[dict] = field(default_factory=list)  # [{"name": str, "role": str}]
```

### 2. Update `project.json` Schema
Document the new project.json structure with metadata section:
```json
{
  "title": "My Novel",
  "author": "Jane Author",
  "subtitle": "A Gripping Tale",
  "series_name": "The Chronicles",
  "series_number": 1,
  "description": "An epic story...",
  "isbn": "978-1-234567-89-0",
  "publisher": "Self Published",
  "publish_date": "2026-05-02",
  "language": "en",
  "keywords": ["fantasy", "adventure"],
  "contributors": [
    {"name": "John Editor", "role": "editor"},
    {"name": "Maria Translator", "role": "translator"}
  ],
  "chapters": [...],
  "styles": {...},
  "metadata": {...}
}
```

### 3. Update `document.py`
- Add `from dataclasses import dataclass, field`
- Update PortoDocument with new fields
- Ensure `get_metadata()` and `set_metadata()` still work
- No breaking changes to existing code

### 4. Migration Helper (Optional)
Create a function that migrates old project.json (without new fields) to new schema:
```python
def migrate_metadata(project_json: dict) -> dict:
    """Add new fields to old project.json if missing."""
    # Set defaults for any missing fields
    return project_json
```

## SCOPE — DO NOT DO THIS
- Do NOT modify UI (Gemini will do that)
- Do NOT touch epub_io.py export logic (Claude will enhance)
- Do NOT modify existing methods or break backward compatibility
- Do NOT add validation (just define fields)
- Do NOT create test files (will be integrated by Claude)

## CONSTRAINTS
- Keep it under 100 lines of schema definition
- Use dataclass field() with proper defaults
- Follow existing code style (no type hints in comments)
- Use list[dict] not List[Dict] (Python 3.10+ syntax)

## EXAMPLE OUTPUT
The task is complete when you provide:
1. Updated PortoDocument class definition (copy-paste ready)
2. Updated project.json schema as JSON example
3. Migration function (if needed)

All as a code block ready for claude to integrate into document.py.
