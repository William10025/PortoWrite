# PortoWrite: Project Status & Vision Summary

This document provides a comprehensive overview of the PortoWrite project, its current implementation status, and the remaining roadmap. It is intended for review by AI agents or human stakeholders to align on the project vision.

---

## 1. Project Overview (What it is)
**PortoWrite** is a lightweight, self-contained WYSIWYG desktop editor specifically designed for authors to write ebooks. 

### Key Objectives:
- **Distraction-Free Writing**: A simple, focused UI for creative work.
- **Native Ebook Formats**: Built-in support for Opening/Saving/Exporting `.epub`, `.docx`, and `.md` without external dependencies (no Calibre or MS Office required).
- **WYSIWYG Experience**: What you see in the editor is what you get in the published book.
- **Self-Contained**: Distributed as a single-folder Windows executable with zero user-side installs.
- **Kindle-First**: Optimized for Amazon Kindle (KDP) compliance, including semantic HTML/CSS and font awareness.

---

## 2. Implemented Features (So Far)

### Core Engine & Model
- **Document Model**: In-memory representation of chapters, styles, and metadata (`PortoDocument`).
- **Style System**: Robust paragraph style registry (Body, Headers, BlockQuotes) with attributes like font, size, alignment, spacing, and page breaks.
- **Novel Project Management**: Folder-based project structure with automated backup rotation and a project picker on startup.

### Editor UI
- **WYSIWYG Editor**: Based on `QTextEdit`, supporting paragraph styles and real-time formatting.
- **Sidebar & Navigation**: Left sidebar for chapter navigation and quick jumping.
- **Style Management**: UI for creating and editing named styles.
- **Toolbars & Panels**: Fully functional formatting toolbar and dockable style panel.
- **Accessibility**: Ctrl+Scroll zoom for the entire editor display.
- **Live Stats**: Real-time word and character counts in the status bar.

### Features & Services
- **Format I/O**: High-fidelity import/export for EPUB, DOCX, and Markdown.
- **Spell Checker**: Inline spell checking using Hunspell (`spylls`), with right-click suggestions and custom dictionary support.
- **Cover Image Management**: UI to select, copy, and embed book covers into projects and EPUB exports.
- **Kindle Optimization Pass**: Relative font sizes (`em`), proportional line heights, and "Kindle-native" font awareness/warnings.
- **Auto-Save & Safe Exit**: Background auto-saving and prompts for unsaved changes on exit.
- **Self-Test Suite**: Comprehensive `--self-test` mode verifying round-trip fidelity for all formats and core logic.

---

## 3. Pending Roadmap (What's Left)

### Immediate Priorities (Epic 14)
- **S14.2 EPUBCheck Integration**: Automating validation of exported EPUBs to ensure 100% compliance with industry standards.
- **S14.3 Project Portability**: Ensuring all assets (custom fonts, etc.) are stored relative to the project folder.
- **S14.4 Global Find & Replace**: Search functionality across the entire novel (all chapters).

### Advanced Editor Features (Epic 10 & 11)
- **S11.1 Reader Preview**: A split-screen mode simulating a Kindle/e-reader display.
- **S11.2 Platform Profiles**: Specific export profiles tailored for Kobo, Apple Books, etc.
- **S3.5 Highlight-and-Send**: Copying text with formatting metadata for external use.

### Refinement & Packaging (Epic 7)
- **S7.1 - S7.4 Packaging**: Building the single-folder executable via PyInstaller and final integration testing on clean environments.
- **S4.5 Expanded Metadata**: Supporting Dublin Core fields like ISBN, Description, and Publisher.

### Future (v2)
- **Side-by-Side Version Comparison**: Comparing two project backups/versions with diff highlighting.

---

## 4. Technical Stack
- **Language**: Python 3.12
- **UI Framework**: PySide6 (Qt)
- **I/O Libraries**: `ebooklib` (EPUB), `python-docx` (DOCX), `mistune` (Markdown)
- **Spell Checker**: `spylls` (Hunspell)
- **Packaging**: `PyInstaller`
- **AI Collaboration**: Claude (Orchestrator), Gemini (UI Lead), Ollama (Local Implementation).
