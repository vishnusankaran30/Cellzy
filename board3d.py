"""Builds the 3D board: each cell of the file is one tile in a tray."""
import base64
import json
import re
from functools import lru_cache
from pathlib import Path

from tamil import tr

PAGE = """<!doctype html>
<html lang="__LANG__"><meta charset="utf-8">
<style>
  @font-face { font-family: Outfit; font-weight: 100 900; src: url(data:font/woff2;base64,__FONT__) format("woff2"); }
  @font-face { font-family: Tamil; font-weight: 100 900; src: url(data:font/woff2;base64,__TAMIL__) format("woff2"); }
  html, body { margin: 0; height: 100%; overflow: hidden; background: transparent;
    font: 15px/1.4 Outfit, Tamil, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; color: #f5f2ff; }
  body { display: flex; flex-direction: column; }
  #stage { flex: 1; min-height: 0; cursor: grab; }
  #stage:active { cursor: grabbing; }
  canvas { display: block; }
  ul { display: flex; flex-wrap: wrap; gap: 4px 20px; margin: 0; padding: 8px 4px; list-style: none; }
  li { display: flex; align-items: center; gap: 7px; }
  i { width: 18px; height: 11px; border-radius: 3px; box-shadow: 0 1px 2px #0005; }
  #tip { position: fixed; max-width: 280px; padding: 5px 10px; border-radius: 6px; background: #f5f2ff;
    color: #1b1a2b; pointer-events: none; overflow-wrap: anywhere; }
</style>
<div id="stage" role="img" aria-label="3D view of the file. Problem cells stand out from the other cells."></div>
<ul>
  <li><i style="background:#0c0b16; outline: 1px solid #5d5890"></i>__MISSING__</li>
  <li><i style="background:#b3261e"></i>__INVALID__</li>
  <li><i style="background:#e3a21a"></i>__SPACES__</li>
  <li><i style="background:#2b5c9e"></i>__DUPLICATE__</li>
</ul>
<div id="tip" hidden></div>
<script id="data" type="application/json">__DATA__</script>
<script>__SCRIPT__</script>
</html>"""


@lru_cache
def font_data(name: str) -> str:
    """A font file as text, because the 3D frame cannot load files of the app."""
    return base64.b64encode((Path(__file__).parent / "static" / name).read_bytes()).decode()


@lru_cache
def _script() -> str:
    return (Path(__file__).parent / "scene.bundle.js").read_text(encoding="utf-8")


def build_html(columns: list, rows: list, lang: str = "en") -> str:
    text = json.dumps({"columns": columns, "rows": rows}, ensure_ascii=False)
    # The Tamil font goes in only when the language or the file needs it
    tamil = lang == "ta" or re.search("[\u0b80-\u0bff]", text)
    parts = {
        "__LANG__": lang, "__FONT__": font_data("Outfit.woff2"),
        "__TAMIL__": font_data("NotoSansTamil.woff2") if tamil else "",
        "__MISSING__": tr("Empty slot: missing", lang), "__INVALID__": tr("Invalid", lang),
        "__SPACES__": tr("Extra spaces", lang), "__DUPLICATE__": tr("Duplicate", lang), "__SCRIPT__": _script(),
    }
    page = PAGE
    for key, value in parts.items():
        page = page.replace(key, value)
    # Escaping "<" stops text in an uploaded file from running as HTML or script.
    return page.replace("__DATA__", text.replace("<", "\\u003c"))
