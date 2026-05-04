import json
import re
import os
from pathlib import Path

try:
    from spylls.hunspell import Dictionary
    _DICT_PATH = Path(__file__).parent.parent / "dictionaries" / "en_US"
    _speller = Dictionary.from_files(str(_DICT_PATH))
except Exception:
    _speller = None

_WORD_RE = re.compile(r"\b\w+(?:'\w+)*\b")

import webview


class EditorBridge:
    def onContentChange(self, doc_json_str):
        if not _speller:
            return []
        try:
            doc = json.loads(doc_json_str)
        except Exception:
            return []
        words = []
        for block in doc.get("content", []):
            if block.get("type") != "paragraph":
                continue
            for inline in block.get("content", []):
                if inline.get("type") == "text":
                    text = inline.get("text", "")
                    for m in _WORD_RE.finditer(text):
                        words.append({"word": m.group(), "ok": _speller.lookup(m.group())})
        return words

    def spellcheckText(self, text):
        if not _speller:
            return []
        results = []
        for m in _WORD_RE.finditer(text):
            results.append({
                "word": m.group(),
                "ok": bool(_speller.lookup(m.group())),
                "start": m.start(),
                "end": m.end()
            })
        return results

    def updateGlobalStyleCSS(self, style_name, css_props):
        # Maps style_name → CSS custom property prefix
        prefix_map = {"body": "--body", "chapter": "--chapter", "heading2": "--heading2"}
        prefix = prefix_map.get(style_name)
        if not prefix:
            return
        font_size = css_props.get("font-size")
        if font_size:
            prop = f"{prefix}-size"
            webview.windows[0].evaluate_js(
                f"document.documentElement.style.setProperty('{prop}', '{font_size}')"
            )

    def getDocument(self):
        result = webview.windows[0].evaluate_js("window.editorGetJSON()")
        return result

    def getBlockList(self):
        doc = self.getDocument()
        blocks = []
        if not doc:
            return blocks
        for block in doc.get("content", []):
            if block.get("type") != "paragraph":
                continue
            text = "".join(
                n.get("text", "") for n in block.get("content", [])
                if n.get("type") == "text"
            )
            blocks.append({
                "style": block.get("attrs", {}).get("styleName", "body"),
                "text": text,
                "dropCap": block.get("attrs", {}).get("dropCap", False)
            })
        return blocks
