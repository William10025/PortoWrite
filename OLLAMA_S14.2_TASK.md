# S14.2 — EPUBCheck Integration Task for Ollama

## OBJECTIVE
Create `porto_write/epub_validator.py` — a validation wrapper for EPUB files using ebooklib's built-in validation.

## SCOPE — DO ONLY THIS
1. Create `ValidationResult` dataclass (pass: bool, warnings: list[str], errors: list[str])
2. Create `EpubValidator` class with `validate(epub_path: str) -> ValidationResult` method
3. Use ebooklib's built-in validation or simple structural checks (proper opf.xml, content.opf, chapters exist)
4. Return detailed error/warning messages
5. Write 3 unit tests: valid EPUB, EPUB with missing files, EPUB with bad manifest

## SCOPE — DO NOT DO THIS
- Do NOT modify epub_io.py (Claude will integrate)
- Do NOT create UI dialogs (Gemini will do that)
- Do NOT add Kindle-specific checks (that's Phase 2)
- Do NOT refactor existing code
- Do NOT add dependencies beyond ebooklib

## CONSTRAINTS
- Single file: `porto_write/epub_validator.py`
- Keep it under 150 lines
- Use existing logging infrastructure
- Follow existing code style (no docstrings, minimal comments)
- Import from porto_write.document if needed

## EXAMPLE INTERFACE
```python
@dataclass
class ValidationResult:
    is_valid: bool
    errors: list[str]
    warnings: list[str]

class EpubValidator:
    def validate(self, epub_path: str) -> ValidationResult:
        # Check EPUB structure, return result
        pass
```

## TESTS (also in same file, at bottom)
- test_validate_valid_epub() — known good EPUB should pass
- test_validate_missing_files() — corrupted EPUB should fail with errors
- test_validate_bad_manifest() — manifest issues should produce warnings

## DONE WHEN
- File created and committed
- 3 unit tests pass
- Logging works (import logger from porto_write.logger)
