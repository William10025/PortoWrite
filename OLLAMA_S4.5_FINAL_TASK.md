# S4.5 Final — Metadata to EPUB Export (OPF Wiring)

## OBJECTIVE
Draft code to insert expanded metadata fields into EPUB OPF manifest using Dublin Core elements.

## SCOPE — DO ONLY THIS

### Task: Generate OPF Metadata Insertion Function

Create a function that takes a PortoDocument and an ebooklib EpubBook, and adds metadata to the book's OPF properties:

```python
def add_document_metadata_to_epub(doc: PortoDocument, book: EpubBook) -> None:
    """Add expanded metadata from PortoDocument to EpubBook OPF."""
```

The function should:

1. **Subtitle** maps to `dc:alternative` (Dublin Core element)
   - If doc.subtitle exists, set it

2. **Series** maps to Custom property or relation
   - series_name as dc:relation "series:name"
   - series_number as dc:relation "series:number:X"

3. **Description** maps to `dc:description`
   - Set from doc.description

4. **ISBN** maps to `dc:identifier` with type="ISBN"
   - If doc.isbn exists, add as identifier

5. **Publisher** maps to `dc:publisher`
   - If doc.publisher exists, set it

6. **Publish Date** maps to `dc:issued`
   - If doc.publish_date exists, set it (ISO 8601 format)

7. **Keywords** map to Multiple `dc:subject` elements
   - For each keyword in doc.keywords, add as subject

8. **Contributors** map to `dc:creator` or `dc:contributor`
   - For each contributor in doc.contributors (name, role):
     - name maps to dc:creator if role=="author", else dc:contributor
     - role as file-as attribute if possible

## SCOPE — DO NOT DO THIS
- Do NOT modify export_epub() directly (Claude will integrate)
- Do NOT create test files (Claude will test)
- Do NOT add new dependencies
- Do NOT modify existing metadata handling

## CONSTRAINTS
- Use ebooklib.epub API
- Output must be ready to call: `add_document_metadata_to_epub(doc, book)` inside export_epub()
- Keep under 100 lines
- Use proper DC namespace handling

## OUTPUT
Provide the complete function ready for copy-paste integration into epub_io.py
