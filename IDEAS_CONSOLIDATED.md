# PortoWrite — Gap Analysis & Advanced Requirements

*Consolidated from `ideas.md`. These points represent critical requirements for ebook authors targeting Kindle and professional publishing.*

## 1. Structural Awareness (High Priority)
- **Multi-File Mindset**: Even if editing in a single view, the underlying project must treat chapters as distinct entities (mappable to EPUB XHTML files).
- **Chapter Reordering**: Drag-and-drop or up/down controls for chapters.
- **TOC Integrity**: Automatic generation of both NCX (navigation) and HTML (inline) Tables of Contents based on semantic headings.

## 2. Professional Metadata
- **Dublin Core Support**: Beyond Title/Author, support Publisher, Description, ISBN, Language, and Publication Date.
- **Cover Management**: A dedicated interface to select, resize, and embed a cover image (generating the standard `cover.xhtml`).

## 3. Advanced Styling
- **Character Styles**: Ability to define and apply named styles to specific words/spans (not just entire paragraphs).
- **Class-Based CSS**: Ensure exported CSS uses clean, class-based rules that Kindle devices can't easily strip.

## 4. Quality Control
- **EPUBCheck Integration**: Automated validation of the generated EPUB within the app.
- **Kindle Pre-flight**: Warn users about large images, unsupported fonts (implemented), or overly complex CSS before they export.

## 5. User Workflow
- **Global Find & Replace**: Search across all chapters in a project.
- **Dark Mode**: High-contrast dark theme for the editor itself to reduce eye strain.
- **Project Portability**: All project assets (fonts, images, dictionaries) should live within the project folder.

---

## Technical Baseline (Current Status)
1. **novel-per-html vs multiple files?** Currently PortoDocument holds all chapters, but `epub_io` exports them as separate `chap_N.xhtml` files.
2. **Packaging**: Using `ebooklib`.
3. **Editor**: Based on `QTextEdit` (lighter/faster than WebEngine).
