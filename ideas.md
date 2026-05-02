\*\*Solid foundation.\*\* Your tool has a clean, focused scope. Here’s a \*\*critical gap analysis\*\* — what you’re likely missing for an ebook editor targeting indie authors who publish on Kindle.



\### High-Priority Missing Features



\*\*1. True EPUB Structure Awareness (Biggest Gap)\*\*

\- EPUBs are not single HTML files. They have chapters (XHTML files), images, fonts, stylesheets, metadata, etc.

\- \*\*Missing\*\*: Proper multi-file project view (show all chapters as separate documents inside the project).

\- Users expect to see \*\*Chapter 1.xhtml\*\*, \*\*Chapter 2.xhtml\*\*, etc., with the ability to reorder them.



\*\*2. Professional Table of Contents Generation\*\*

\- Auto-generate NCX + XHTML TOC based on heading styles.

\- Allow manual TOC editing and nesting (Chapter → Section).



\*\*3. Metadata Editor\*\*

\- Full Dublin Core metadata: title, subtitle, author(s), publisher, description, ISBN, language, pub date, tags/series, etc.

\- Cover image management (add/replace/cover.xhtml).



\*\*4. Advanced Style System\*\*

\- Current style system is good, but add:

&#x20; - \*\*Character styles\*\* (for inline emphasis, small caps, etc.).

&#x20; - \*\*Class-based styling\*\* (`.special-paragraph`, `.author-note`).

&#x20; - CSS export with proper Kindle-safe rules.



\*\*5. Better Reader Preview\*\*

\- Your "Kindle-style display" is listed — make sure it actually emulates:

&#x20; - Real Kindle margins

&#x20; - Bookerly font

&#x20; - Grayscale e-ink mode

&#x20; - Multiple device sizes (Paperwhite, Oasis, Fire)



\*\*6. Validation \& Kindle-Specific Checks\*\*

\- Built-in \*\*EPUBCheck\*\* integration.

\- Kindle-specific warnings:

&#x20; - Non-supported fonts

&#x20; - Large images

&#x20; - Invalid CSS

&#x20; - `display:none` abuse

&#x20; - Table complexity



\### Medium-Priority Nice-to-Haves



\- \*\*Image Manager\*\* — insert, optimize, alt text, list all images.

\- \*\*Find \& Replace\*\* across all chapters.

\- \*\*Chapter Templates\*\* (e.g., "Standard Chapter", "No Scene Break").

\- \*\*Import from DOCX with style mapping\*\*.

\- \*\*Export Presets\*\* (Kindle, Kobo, Apple Books, Google Play).

\- \*\*Dark Mode\*\* for the editor.

\- \*\*Spellcheck dictionaries\*\* per project or language.

\- \*\*Comments / Annotations\*\* system (great for beta readers).

\- \*\*Git integration\*\* (optional but loved by technical users).



\### Technical / Distribution Considerations



\- \*\*Single EXE\*\* is great, but watch file size (PyInstaller can bloat).

\- Consider \*\*portable mode\*\* (everything inside project folder).

\- \*\*Auto-backup\*\* on close is good — add cloud sync option (OneDrive/Google Drive) later.

\- \*\*Update mechanism\*\* for your own app.



\### Questions for You



1\. Are you treating each novel as one big HTML file or multiple XHTML files?

2\. How are you handling the EPUB packaging (ebooklib, or custom)?

3\. Is the WYSIWYG based on Qt WebEngine or QTextEdit?



\---



