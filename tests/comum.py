"""Utilitários partilhados pelos testes."""

from __future__ import annotations

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

FONTES = RAIZ / 'fontes'
DOCS = RAIZ / 'docs'


def carregar_json(caminho: Path):
    return json.loads(caminho.read_text(encoding='utf-8'))


def todas_as_fontes() -> list[dict]:
    entradas: list[dict] = []
    for ficheiro in sorted(FONTES.glob('*.json')):
        entradas.extend(carregar_json(ficheiro))
    return entradas


def esquema(nome: str) -> dict:
    return carregar_json(RAIZ / 'schemas' / nome)


def ficheiros_markdown() -> list[Path]:
    pastas = ['metodo', 'casos', 'exemplos', 'fontes']
    ficheiros = [RAIZ / 'README.md', RAIZ / 'README.en.md', RAIZ / 'CONTRIBUTING.md',
                 RAIZ / 'PROTOCOLO.md']
    for pasta in pastas:
        ficheiros.extend(sorted((RAIZ / pasta).rglob('*.md')))
    return [f for f in ficheiros if f.exists()]
