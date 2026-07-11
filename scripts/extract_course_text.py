"""Extract text from the local Bailu course .doc files.

The source .doc files in this corpus are actually Office Open XML zip files.
This script reads word/document.xml and writes plain UTF-8 text files.
"""

from __future__ import annotations

import argparse
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

WORD_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def natural_doc_key(path: Path) -> tuple[int, str]:
    match = re.search(r"(\d+)$", path.stem)
    return (int(match.group(1)) if match else 9999, path.name)


def extract_docx_text(path: Path) -> str:
    with zipfile.ZipFile(path) as archive:
        xml = archive.read("word/document.xml")
    tree = ET.fromstring(xml)
    paragraphs: list[str] = []
    for paragraph in tree.iter(WORD_NS + "p"):
        text = "".join(node.text or "" for node in paragraph.iter(WORD_NS + "t")).strip()
        if text:
            paragraphs.append(text)
    return "\n".join(paragraphs)


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract Bailu course transcripts from .doc files.")
    parser.add_argument("source", nargs="?", default=".", help="Directory containing .doc files.")
    parser.add_argument("--out", default="extracted-text", help="Output directory for .txt files.")
    args = parser.parse_args()

    source = Path(args.source)
    output = Path(args.out)
    output.mkdir(parents=True, exist_ok=True)

    files = sorted(source.glob("*.doc"), key=natural_doc_key)
    for path in files:
        try:
            text = extract_docx_text(path)
        except Exception as exc:  # noqa: BLE001
            print(f"skip {path.name}: {exc}")
            continue
        target = output / f"{path.stem}.txt"
        target.write_text(text, encoding="utf-8")
        print(f"wrote {target} ({len(text)} chars)")


if __name__ == "__main__":
    main()

