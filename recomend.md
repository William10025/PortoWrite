\*\*Excellent summary.\*\* The project is coming together nicely. Here's my honest assessment of \*\*what's still missing\*\* or could be significantly improved, based on the current status.



\### Critical / High-Impact Gaps



1\. \*\*Multi-Chapter / True EPUB Project Model\*\* (Biggest Architectural Gap)

&#x20;  - Currently it sounds like you're using a single-document model.

&#x20;  - Professional ebook tools treat a novel as \*\*multiple XHTML files\*\* (one per chapter) + a shared stylesheet + manifest.

&#x20;  - \*\*Missing\*\*: Proper chapter management (add, delete, reorder, split chapter).



2\. \*\*Table of Contents Generation \& Editing\*\*

&#x20;  - Auto-generate from headings (`<h1>`, `<h2>`, etc.).

&#x20;  - Allow manual editing and nesting of TOC entries.

&#x20;  - This is one of the most common pain points when uploading to KDP.



3\. \*\*Full Metadata Editor\*\*

&#x20;  - You have basic cover support, but you need a proper metadata panel for:

&#x20;    - Subtitle, Series name \& number

&#x20;    - Description (blurb)

&#x20;    - ISBN, Publisher, Publication Date

&#x20;    - Keywords / Subjects

&#x20;    - Multiple contributors (co-authors, editor, etc.)



4\. \*\*Reader Preview Quality\*\*

&#x20;  - Listed as pending. This should be high priority. A good Kindle-style preview is one of the strongest selling points for your tool.



5\. \*\*EPUB Validation \& Kindle Pre-flight Checks\*\*

&#x20;  - EPUBCheck integration is planned — great.

&#x20;  - Also add Kindle-specific warnings (font usage, image optimization, CSS compatibility, large tables, etc.).



\### Important but Lower Priority



\- \*\*Global Find \& Replace\*\* across all chapters (already planned).

\- \*\*Image Optimization\*\* on export (resize/compress automatically).

\- \*\*Custom Styles / CSS Classes\*\* management (beyond paragraph styles).

\- \*\*Export Profiles\*\* (Kindle, Kobo, Apple, Generic EPUB).

\- \*\*Version Comparison\*\* (nice for v2).

\- \*\*Accessibility Features\*\* (ARIA labels in exported EPUB, language tags, etc.).



\### Minor Polish Items



\- \*\*Project Settings\*\* panel (default language, export preferences, etc.).

\- \*\*Recent Projects\*\* with thumbnails or last edited date.

\- \*\*Template System\*\* (starter projects with common styles).

\- \*\*Undo history persistence\*\* across sessions (advanced).



\---



\### Overall Assessment



\*\*Current State\*\*: Strong writing-focused editor with good fundamentals.



\*\*Missing to Become Competitive\*\*:

\- Proper multi-file EPUB architecture

\- Robust TOC \& Metadata tools

\- High-quality Reader Preview

\- Validation / Pre-flight intelligence



These four areas are what separate a "nice writing app" from a "\*\*serious ebook production tool\*\*".



\---



\*\*Recommendation on Priority\*\*:



1\. Multi-chapter architecture

2\. TOC generation

3\. Metadata editor

4\. Improved Reader Preview + EPUBCheck



\---

\### 1. Clean Architecture for Multi-Chapter Projects



\*\*Recommended Structure\*\* (inside each Project Folder):



```

MyNovel/

├── porto.project          # JSON - project settings, metadata, chapter order

├── metadata.xml           # Optional: Dublin Core metadata

├── styles.css             # Shared stylesheet

├── cover.jpg

├── Chapters/

│   ├── 01-Chapter-One.xhtml

│   ├── 02-Chapter-Two.xhtml

│   └── ...

├── Images/

│   ├── fig-001.jpg

│   └── ...

└── Backups/               # Timestamped project zips or folders

```



\*\*Core Classes\*\*:



\- \*\*`PortoProject`\*\* — Main container (path, metadata, chapter list, styles)

\- \*\*`PortoChapter`\*\* — Represents one XHTML file (title, filename, content as QTextDocument or HTML)

\- \*\*`PortoDocument`\*\* — The in-memory model (styles registry, shared resources)

\- \*\*`EPUBExporter`\*\* — Builds the final EPUB from the project



\*\*Benefits\*\*:

\- Easy chapter reordering (drag \& drop)

\- Better performance (only load current chapter)

\- Natural mapping to real EPUB structure

\- Simpler backup \& version control



\---



\### 2. Detailed Spec for Reader Preview



\*\*Feature Name\*\*: \*Reader Preview\* (Split-Screen Mode)



\*\*Goal\*\*: Show the user exactly how their book will look on real devices.



\*\*UI Layout\*\*:

\- Toggle button: “Preview” (splits editor 50/50 or full preview)

\- Top bar in preview pane: Device selector + Theme + Font Size slider

\- Preview pane should feel like a real e-reader (thin bezels, page shadow optional)



\*\*Supported Simulated Devices\*\*:



| Device              | Resolution   | Color | Priority |

|---------------------|--------------|-------|----------|

| Kindle Paperwhite   | 1072×1448    | B\&W   | High |

| Kindle Oasis        | 1264×1680    | B\&W   | High |

| Kindle Basic        | 600×800      | B\&W   | Medium |

| Fire HD 8"          | 800×1280     | Color | Medium |

| Phone (App)         | 400×700      | Color | Low |



\*\*Preview Features\*\*:

\- Real-time sync (changes in editor update preview with small delay)

\- Grayscale + Sepia + Night modes

\- Font selection (Bookerly, Caecilia, etc.)

\- Adjustable margins and line spacing

\- Page turn simulation (optional)

\- Estimated reading position



\*\*Technical Implementation\*\*:

\- Use `QWebEngineView` (Qt WebEngine) with custom CSS + Kindle-specific styles

\- Or embed a simplified `ebooklib` + rendering engine

\- Offer “Open in Kindle Previewer” button as fallback



\---



\### 3. Prioritized Roadmap with Estimated Effort



\*\*Effort Scale\*\*: 

\- Small = 1–3 days  

\- Medium = 1–2 weeks  

\- Large = 3–5 weeks



\#### \*\*Phase 1: MVP Polish (Next 3–4 Weeks)\*\*

\- Multi-chapter architecture (\*\*Large\*\* — 4 weeks)

\- TOC Generation \& Editor (\*\*Medium\*\* — 2 weeks)

\- Full Metadata Editor (\*\*Medium\*\* — 1.5 weeks)

\- EPUBCheck Integration (\*\*Small\*\* — 4 days)

\- Improved Reader Preview v1 (\*\*Medium\*\* — 2 weeks)



\*\*Total\*\*: \~8–10 weeks



\#### \*\*Phase 2: Quality \& Export (4–6 Weeks)\*\*

\- Global Find \& Replace across chapters

\- Export Profiles (Kindle, Kobo, Generic)

\- Image optimization on export

\- Pre-flight Kindle warnings panel

\- Project portability improvements



\#### \*\*Phase 3: Polish \& v1.0 (3–5 Weeks)\*\*

\- Style inheritance \& character styles

\- Advanced statistics panel

\- Dark mode + UI themes

\- Installer / better packaging

\- Documentation \& website



\#### \*\*Phase 4: Future (v1.5–v2)\*\*

\- Side-by-side version comparison

\- Plugin system

\- Collaboration / beta reader tools

\- Cloud sync



\---



\*\*My Strong Recommendation\*\*:



Focus \*\*first\*\* on the \*\*Multi-Chapter Architecture\*\*.  

Everything else (TOC, Preview, Metadata, Validation) becomes much easier and cleaner once you have a solid project model.



\---

```markdown

\# PortoWrite - Multi-Chapter Architecture: Class Diagram \& Design



\## Overview



This document describes the recommended architecture for handling \*\*multi-chapter projects\*\* in PortoWrite. It moves from a single-document model to a proper ebook project structure.



\---



\## Class Diagram (Mermaid)



```mermaid

classDiagram

&#x20;   direction TB



&#x20;   class PortoProject {

&#x20;       +String projectPath

&#x20;       +ProjectMetadata metadata

&#x20;       +List\~PortoChapter\~ chapters

&#x20;       +StyleRegistry styleRegistry

&#x20;       +String stylesheetPath

&#x20;       +Cover cover

&#x20;       +load() 

&#x20;       +save()

&#x20;       +addChapter(title)

&#x20;       +removeChapter(chapter)

&#x20;       +reorderChapters(newOrder)

&#x20;       +exportToEPUB(path)

&#x20;   }



&#x20;   class ProjectMetadata {

&#x20;       +String title

&#x20;       +String subtitle

&#x20;       +List\~Author\~ authors

&#x20;       +String description

&#x20;       +String isbn

&#x20;       +String language

&#x20;       +Date publishDate

&#x20;       +String seriesName

&#x20;       +int seriesNumber

&#x20;       +Map\~String, String\~ customFields

&#x20;   }



&#x20;   class PortoChapter {

&#x20;       +String id

&#x20;       +String title

&#x20;       +String filename

&#x20;       +int orderIndex

&#x20;       +QTextDocument content

&#x20;       +loadContent()

&#x20;       +saveContent()

&#x20;       +getWordCount()

&#x20;       +getHeadingStructure()

&#x20;   }



&#x20;   class StyleRegistry {

&#x20;       +Map\~String, ParagraphStyle\~ paragraphStyles

&#x20;       +getStyle(name)

&#x20;       +updateStyle(name, attributes)

&#x20;       +applyToSelection()

&#x20;   }



&#x20;   class ParagraphStyle {

&#x20;       +String name

&#x20;       +StyleAttributes attributes

&#x20;   }



&#x20;   class StyleAttributes {

&#x20;       +String fontFamily

&#x20;       +float fontSize   // in em

&#x20;       +bool bold

&#x20;       +bool italic

&#x20;       +Alignment alignment

&#x20;       +float lineHeight

&#x20;       +float spaceBefore

&#x20;       +float spaceAfter

&#x20;       +bool pageBreakBefore

&#x20;   }



&#x20;   class Cover {

&#x20;       +String imagePath

&#x20;       +String xhtmlPath

&#x20;   }



&#x20;   class EPUBExporter {

&#x20;       +export(PortoProject project, String outputPath)

&#x20;   }



&#x20;   PortoProject "1" --> "1" ProjectMetadata

&#x20;   PortoProject "1" --> "\*" PortoChapter : contains

&#x20;   PortoProject "1" --> "1" StyleRegistry

&#x20;   PortoProject "1" --> "1" Cover



&#x20;   PortoChapter --> StyleRegistry : uses styles

&#x20;   EPUBExporter --> PortoProject : exports

```



\---



\## File System Layout



```bash

MyNovel/

├── porto.project                 # Main project JSON file

├── metadata.opf                  # Optional full OPF metadata

├── styles.css                    # Shared stylesheet

├── cover.jpg

├── Chapters/

│   ├── 01-introduction.xhtml

│   ├── 02-chapter-one.xhtml

│   └── 03-chapter-two.xhtml

├── Images/

│   ├── image-001.jpg

│   └── ...

└── Backups/

&#x20;   └── 2026-05-02\_143022.zip

```



\---



\## Key Design Principles



\- \*\*One Chapter = One File\*\* — Better performance and cleaner EPUB export.

\- \*\*Shared Styles\*\* — All chapters use the same `StyleRegistry`.

\- \*\*Project File (`porto.project`)\*\* — Acts as the manifest (chapter order, metadata, settings).

\- \*\*Loose Coupling\*\* — Exporter and Previewer work from `PortoProject` object.

\- \*\*Easy Reordering\*\* — Drag \& drop in sidebar updates `orderIndex`.



\---



\## Benefits of This Architecture



\- Natural mapping to real EPUB structure.

\- Easier implementation of TOC generation.

\- Better scalability for large novels.

\- Simpler backup \& portability.

\- Cleaner separation of concerns.



\---



\*\*Ready for implementation.\*\* Let me know if you want:

\- The JSON schema for `porto.project`

\- Skeleton Python code for these classes

\- UI flow for chapter management

```



This Markdown file is clean and optimized for an LLM to read and understand. You can copy it directly into a file.



\---





