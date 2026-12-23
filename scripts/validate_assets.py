"""Validate all generated SVGs as well-formed XML and verify README asset paths."""

from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    svgs = sorted((ROOT / "assets").rglob("*.svg"))
    if not svgs:
        print("No SVG files found under assets/", file=sys.stderr)
        return 1

    for svg in svgs:
        ET.parse(svg)

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    refs = re.findall(r'(?:src|srcset)="\./([^"]+)"', readme)
    missing = [r for r in refs if not (ROOT / r).exists()]
    if missing:
        print(f"Missing referenced assets: {missing}", file=sys.stderr)
        return 1

    print(f"OK: {len(svgs)} SVGs valid XML, {len(refs)} README references verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
