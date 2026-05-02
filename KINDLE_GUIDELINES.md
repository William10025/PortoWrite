# PortoWrite — Kindle Compatibility & Simulation Guidelines

*This document consolidates findings from `kindle.md` and `kindleDisplay.md`. All format I/O and UI preview implementations must adhere to these principles.*

## 1. Export Principles (EPUB & DOCX)

### Semantic HTML (EPUB)
- **Headings**: Use standard `<h1>` through `<h6>` tags. Kindle uses these to generate the interactive Table of Contents.
  - `<h1>`: Chapter Titles
  - `<h2>`: Sub-sections
- **CSS**: Keep it clean and simple. Avoid advanced CSS3 that may be stripped.
- **Units**: Use relative units (`em`, `rem`, `%`). **Avoid fixed pixel widths** for main content.

### Built-in Styles (DOCX)
- Map PortoWrite styles to standard Word built-in styles:
  - `ChapterHeader` -> `Heading 1`
  - `SubHeader` -> `Heading 2`
  - `Body` -> `Normal`
  - `BlockQuote` -> `Quote`

## 2. Kindle Display Simulation (UI Preview)

### Visual Characteristics
- **Background**: `#f8f1e3` (Sepia paper feel) or `#ffffff` (Pure white).
- **Text Color**: `#111111` (High contrast).
- **Line Height**: `1.5` to `1.68`.
- **Alignment**: `justify` with `hyphens: auto`.
- **Viewport**: Approx. `600px` max-width to simulate e-ink width.

### Supported Fonts
| Type | Recommended Fonts |
|------|-------------------|
| **Serif (Body)** | Bookerly (Default), Georgia, Caecilia, Times New Roman |
| **Sans-Serif (Headers)** | Helvetica, Arial, Amazon Ember |
| **Monospace (Code)** | Courier, Courier New |

## 3. Implementation Checklist
- [ ] Export uses `<h1>`/`<h2>` tags.
- [ ] CSS uses `text-align: justify`.
- [ ] Preview window uses `max-width: 600px` and `#f8f1e3` background.
- [ ] Preview window supports font scaling simulation.
- [ ] Final validation is performed via official **Kindle Previewer**.
