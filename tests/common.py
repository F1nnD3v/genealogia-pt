"""Utilities shared by the tests."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

SOURCES = ROOT / 'fontes'
DOCS = ROOT / 'docs'


def load_json(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))


def all_sources() -> list[dict]:
    entries: list[dict] = []
    for file in sorted(SOURCES.glob('*.json')):
        entries.extend(load_json(file))
    return entries


def schema(name: str) -> dict:
    return load_json(ROOT / 'schemas' / name)


def markdown_files() -> list[Path]:
    folders = ['metodo', 'casos', 'exemplos', 'fontes']
    files = [ROOT / 'README.md', ROOT / 'README.en.md', ROOT / 'CONTRIBUTING.md',
                 ROOT / 'PROTOCOLO.md']
    for folder in folders:
        files.extend(sorted((ROOT / folder).rglob('*.md')))
    return [f for f in files if f.exists()]
