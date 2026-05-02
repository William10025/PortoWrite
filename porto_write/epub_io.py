import os
import uuid
import logging
from ebooklib import epub
from lxml import etree, html
from porto_write.document import PortoDocument, Chapter, TextBlock
from porto_write.styles import StyleDefinition, StyleRegistry
from porto_write.epub_validator import EpubValidator, ValidationResult

logger = logging.getLogger(__name__)

def _add_document_metadata_to_epub(doc: PortoDocument, book: epub.EpubBook) -> None:
    """Add expanded metadata from PortoDocument to EpubBook OPF."""
    if doc.subtitle:
        book.add_metadata('DC', 'alternative', doc.subtitle)

    if doc.series_name:
        book.add_metadata('DC', 'relation', f"series:{doc.series_name}")
    if doc.series_number > 0:
        book.add_metadata('DC', 'relation', f"series:number:{doc.series_number}")

    if doc.description:
        book.add_metadata('DC', 'description', doc.description)

    if doc.isbn:
        book.add_metadata('DC', 'identifier', doc.isbn)

    if doc.publisher:
        book.add_metadata('DC', 'publisher', doc.publisher)

    if doc.publish_date:
        book.add_metadata('DC', 'issued', doc.publish_date)

    for keyword in doc.keywords:
        book.add_metadata('DC', 'subject', keyword)

    for contributor in doc.contributors:
        name = contributor.get('name', '')
        role = contributor.get('role', 'contributor').lower()
        if name:
            book.add_metadata('DC', 'creator' if role == 'author' else 'contributor', name)

def export_epub(doc: PortoDocument, file_path: str, project_dir: str = None, options: dict = None) -> ValidationResult:
    """Export a PortoDocument to an EPUB file and validate.

    Returns ValidationResult with validation status, errors, and warnings.
    'options' can contain profile-specific settings (e.g. for Kindle or Kobo).
    """
    options = options or {}
    book = epub.EpubBook()

    # 1. Metadata
    book.set_identifier(doc.get_metadata("uuid", str(uuid.uuid4())))
    book.set_title(doc.title)
    book.set_language(doc.language)
    book.add_author(doc.author)

    # 1.1 Cover Image
    cover_rel_path = doc.get_metadata("cover_image")
    if cover_rel_path and project_dir:
        full_cover_path = os.path.join(project_dir, cover_rel_path)
        if os.path.exists(full_cover_path):
            try:
                # set_cover(file_name, content, create_static_page=True)
                with open(full_cover_path, 'rb') as f:
                    book.set_cover("cover" + os.path.splitext(cover_rel_path)[1], f.read())
                logger.debug("Cover image embedded: %s", cover_rel_path)
            except Exception as e:
                logger.error("Failed to embed cover image: %s", e)
        else:
            logger.warning("Cover image metadata found but file missing: %s", full_cover_path)

    # 2. Styles (CSS)
    css_content = _generate_css(doc.styles)
    style_item = epub.EpubItem(
        uid="style_nav",
        file_name="style/style.css",
        media_type="text/css",
        content=css_content
    )
    book.add_item(style_item)

    # 3. Chapters
    epub_chapters = []
    for i, chapter in enumerate(doc.chapters):
        file_name = f"chap_{i+1}.xhtml"
        uid = f"chap_{i+1}"
        epub_chap = epub.EpubHtml(
            uid=uid,
            title=chapter.title,
            file_name=file_name,
            lang=doc.language
        )
        
        # Build HTML content
        content = ""
        if chapter.title:
            content += f'<h1 class="ChapterHeader">{chapter.title}</h1>'
            
        for block in chapter.blocks:
            if block.style_name == "SubHeader":
                content += f'<h2 class="SubHeader">{block.text}</h2>'
            elif block.style_name == "ChapterHeader":
                # Fallback for header blocks that aren't the main title
                content += f'<h1 class="ChapterHeader">{block.text}</h1>'
            else:
                content += f'<p class="{block.style_name}">{block.text}</p>'
            
        epub_chap.content = (
            f'<?xml version="1.0" encoding="utf-8"?>\n'
            f'<!DOCTYPE html>\n'
            f'<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="{doc.language}">\n'
            f'<head><title>{chapter.title}</title>'
            f'<link rel="stylesheet" href="style/style.css" type="text/css" /></head>\n'
            f'<body>{content}</body>\n'
            f'</html>'
        ).encode('utf-8')
        book.add_item(epub_chap)
        epub_chapters.append(epub_chap)

    # 4. Structure (EPUB3 format)
    book.toc = tuple(epub_chapters)

    # Add Nav for EPUB3 and include it in spine
    nav = epub.EpubNav()
    book.add_item(nav)

    # Spine: Nav first (required for EPUB3), then chapters
    # The nav ID is 'nav' by default in ebooklib
    book.spine = [nav] + epub_chapters

    # 4.5 Add expanded metadata
    _add_document_metadata_to_epub(doc, book)

    # 5. Write
    epub.write_epub(file_path, book, {})
    logger.info("Exported EPUB to %s", file_path)

    # 6. Validate
    validator = EpubValidator()
    result = validator.validate(file_path)
    logger.info("EPUB validation: %s", "PASS" if result.is_valid else "FAIL")
    return result

def import_epub(file_path: str) -> PortoDocument:
    """Import an EPUB file into a PortoDocument."""
    book = epub.read_epub(file_path)
    
    doc = PortoDocument(
        title=book.get_metadata('DC', 'title')[0][0] if book.get_metadata('DC', 'title') else "Untitled",
        author=book.get_metadata('DC', 'creator')[0][0] if book.get_metadata('DC', 'creator') else "",
        language=book.get_metadata('DC', 'language')[0][0] if book.get_metadata('DC', 'language') else "en"
    )
    
    # Try to find our identifier
    ids = book.get_metadata('DC', 'identifier')
    if ids:
        doc.set_metadata("uuid", ids[0][0])

    # TODO: Parse CSS to reconstruct StyleRegistry if it's a PortoWrite EPUB
    # For now, we use the default registry and match by class name

    for item in book.get_items_of_type(epub.ebooklib.ITEM_DOCUMENT):
        if item is None:
            continue
        name = item.get_name()
        if name.startswith("nav") or name.startswith("toc"):
            continue
            
        # Parse HTML
        content = item.get_content()
        if not content or not content.strip():
            continue
            
        tree = html.fromstring(content)
        
        # Extract title from h1.ChapterHeader or <h1> or <title>
        title = ""
        h1s = tree.xpath("//h1[@class='ChapterHeader'] | //h1")
        if h1s:
            title = h1s[0].text or ""
        else:
            title_tags = tree.xpath("//title")
            if title_tags:
                title = title_tags[0].text or ""
        
        chapter = doc.add_chapter(title or "Chapter")
        
        # Extract blocks (h1, h2, p)
        # We walk all children of body to preserve order
        for body in tree.xpath("//body"):
            for element in body.iterchildren():
                tag = element.tag
                style_name = element.get("class")
                text = element.text or ""
                
                if not text and len(element) > 0:
                    text = element.text_content()
                
                if tag == "h1":
                    if text != title:
                        chapter.add_block("ChapterHeader", text)
                elif tag == "h2":
                    chapter.add_block("SubHeader", text)
                elif tag == "p":
                    chapter.add_block(style_name or "Body", text)
            
    logger.info("Imported EPUB from %s", file_path)
    return doc

def _generate_css(registry: StyleRegistry) -> str:
    """Convert StyleRegistry to CSS string using relative em units."""
    lines = []
    # Kindle recommends 12pt as the base size (1em)
    base_size = 12.0
    
    for style in registry.all():
        lines.append(f".{style.name} {{")
        lines.append(f"  font-family: '{style.font_family}', serif;")
        
        # Relative font size
        em_size = style.font_size / base_size
        lines.append(f"  font-size: {em_size:.2f}em;")
        
        if style.bold:
            lines.append("  font-weight: bold;")
        if style.italic:
            lines.append("  font-style: italic;")
        if style.underline:
            lines.append("  text-decoration: underline;")
            
        align_map = {"left": "left", "center": "center", "right": "right", "justify": "justify"}
        lines.append(f"  text-align: {align_map.get(style.alignment, 'left')};")
        
        # Line height
        lines.append(f"  line-height: {style.line_height};")
        
        # Margins in em for scaling
        lines.append(f"  margin-top: {style.space_before / base_size:.2f}em;")
        lines.append(f"  margin-bottom: {style.space_after / base_size:.2f}em;")
        
        if style.page_break_before:
            lines.append("  page-break-before: always;")
        if style.page_break_after:
            lines.append("  page-break-after: always;")
            
        lines.append("}")
        lines.append("")
    return "\n".join(lines)
