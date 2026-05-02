\*\*Kindle (via KDP EPUB upload/conversion) fully supports all 6 standard HTML header levels: `<h1>` through `<h6>`.\*\*



\### Header Support Details

\- \*\*All 6 levels\*\* (`<h1>` to `<h6>`) are officially supported in Kindle Format 8 (KF8) and Enhanced Typesetting.

\- \*\*Practical usage\*\*:

&#x20; - `<h1>` — Typically used for chapter titles (main TOC entries).

&#x20; - `<h2>` / `<h3>` — Common for subsections.

&#x20; - `<h4>`–`<h6>` — Supported but less common due to screen size and TOC nesting.



Kindle automatically uses these headings to generate the interactive Table of Contents.



\### Custom Styles Support

Kindle supports custom CSS styling with some limitations.



\- You can include a custom stylesheet and style headings freely (font size, color, alignment, margins, etc.).

\- \*\*Supported\*\*: Most common CSS properties (`font-size`, `color`, `text-align`, `margin`, `padding`, `@font-face`, etc.).

\- \*\*Limitations\*\*:

&#x20; - Some advanced CSS3 features may be ignored or rendered inconsistently.

&#x20; - Older Kindle devices have stricter support.

&#x20; - Overly complex styles may be partially stripped during conversion.



\*\*Best Practice\*\*: Use semantic HTML headings + clean CSS. Always test with \*\*Kindle Previewer\*\*.



\---



For the latest official details, refer to Amazon KDP documentation on \[HTML \& CSS support](https://kdp.amazon.com/en\_US/help/topic/GG5R7N649LECKP7U).



\---

\*\*Here's a comprehensive guide for writing a program that generates DOCX or EPUB for Kindle Direct Publishing (KDP).\*\*



\### 1. Choose Your Primary Output Format



| Format | Recommendation       | Pros                              | Cons                              |

|--------|----------------------|-----------------------------------|-----------------------------------|

| EPUB   | Strongly preferred   | Best control, predictable results | Requires proper packaging \& validation |

| DOCX   | Good fallback        | Simpler for basic books           | Less predictable conversion       |



\*\*Recommendation\*\*: Prioritize \*\*EPUB\*\* (EPUB 3 preferred).



\### 2. Core Structural Requirements

\*\*For EPUB:\*\*

\- Valid EPUB 2 or (better) EPUB 3 package.

\- Correct folder structure: `mimetype`, `META-INF/container.xml`, `OEBPS/` with `.opf`, `.xhtml`, and `toc.xhtml`.

\- Semantic HTML with proper headings (`<h1>` to `<h6>`).

\- Clean `content.opf` (metadata, manifest, spine).

\- Navigation document for TOC.



\*\*For DOCX:\*\*

\- Use built-in Word styles (`Heading 1`, `Heading 2`, `Normal`, etc.).

\- Avoid manual/direct formatting where possible.



\### 3. Critical Features to Implement

\- \*\*Table of Contents\*\*: Generate both visible inline TOC and proper navigation TOC using headings.

\- \*\*Reflowable Design\*\*: Use relative units (`em`, `rem`, `%`). Avoid fixed pixel layouts for body text.

\- \*\*Images\*\*: Optimize size/resolution, use proper HTML (`<figure>`, `<img>` with alt text).

\- \*\*CSS\*\*: Keep it simple. Follow Amazon's supported properties. Provide fallbacks.

\- \*\*Metadata\*\*: Title, author, language, publisher, cover reference.

\- \*\*Footnotes/Endnotes\*\*: Handle conversion properly.

\- \*\*Front/Back Matter\*\*: Title page, copyright, etc.



\### 4. Validation \& Testing (Essential)

\- Run \*\*EPUBCheck\*\* on every file.

\- Use \*\*Kindle Previewer\*\* (desktop app) for final validation.

\- Test on e-ink Kindles, Kindle apps, and Fire tablets.

\- Watch for:

&#x20; - Broken links

&#x20; - Invalid HTML/CSS

&#x20; - File size limits

&#x20; - `display:none` overuse

&#x20; - TOC issues



\### 5. Common Pitfalls to Avoid



\- Overly complex or non-standard HTML/CSS.

\- Heavy embedded fonts (file size + licensing).

\- Fixed page numbers or print-specific layouts.

\- Large/complex tables.

\- Missing or incorrect cover reference in OPF.



\### 6. Technical Recommendations



\- \*\*Libraries\*\*:

&#x20; - Python: `ebooklib`, `lxml`, `python-docx`

&#x20; - Other: Use mature EPUB/OpenXML libraries.

\- Generate minimal, clean, standards-compliant output.

\- Offer template-based styling options.

\- Build a pre-flight validator in your tool.



\### 7. Official Resources



\- Kindle Publishing Guidelines

\- HTML \& CSS Supported in KF8

\- Enhanced Typesetting Attributes

\- EPUB spec compliance





