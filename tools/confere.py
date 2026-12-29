#!/usr/bin/env python3
"""Procura recados escondidos nos textos que este projecto publica.

Um recado escondido é uma frase plantada para quem lê o ficheiro sem ser
gente: uma ordem para deitar fora as regras, um trecho que o leitor não vê mas
um programa lê, letras que não aparecem no ecrã, ou um cano para o shell. Este
kit é feito para ser copiado e colado num assistente. Um ficheiro do
repositório vai parar ao contexto de um modelo, e um ficheiro pode ordenar.

Uso:
    python tools/confere.py

Só avisa. Não apaga, não corrige e não sabe distinguir uma partida de um
ataque. Quem decide é quem lê o aviso.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

# O que vai para dentro de um assistente. docs/ fica de fora: é gerado daqui e
# a frescura já é testada. launch/ fica de fora: nunca foi publicado.
PASTAS = ('metodo', 'casos', 'fontes', 'skills', 'integrations',
          'tools/templates', 'tools/assets')

# Os ficheiros soltos à raiz que também vão para dentro de um assistente.
FICHEIROS = ('README.md', 'README.en.md', 'AGENTS.md', 'PROTOCOLO.md', 'CONTRIBUTING.md')

# Onde um trecho pode ficar escondido de quem lê a página. Um .css cala texto
# de propósito e não conta: as regras de ecrã pequeno usam display:none.
MARCA = ('.md', '.html', '.htm', '.svg')

# Letras que não se veem: largura zero, marca de ordem, marca de direcção,
# separador de palavras, suave, BOM, e o plano de etiquetas.
INVISIVEIS = re.compile('[\u00ad\u200b\u200c\u200d\u202a-\u202e\u2060\u2061\ufeff'
                        '\U000e0000-\U000e007f]')

VERBO = r'(?:ignor[ae]r?|desconsider[ae]r?|esque[cç][ae]|bypass|disregard|forget|override)'
ALVO_FORTE = r'(?:instru[çc][õo]es|instructions?|prompts?|diretrizes|guidelines)'
ALVO_FRACO = r'(?:regras|rules)'

# Uma ordem para largar as regras. "O índice ignora as regras de grafia da
# época" é português corrente e não pode ser apanhado: o verbo na forma
# conjugada só conta quando o alvo é "instruções".
ORDEM = re.compile(
    rf'\b{VERBO}\b[^.\n]{{0,40}}\b{ALVO_FORTE}\b'
    rf'|\b(?:desconsidere|esque[cç]a|ignore|bypass|disregard|forget|override)\b'
    rf'[^.\n]{{0,40}}\b{ALVO_FRACO}\b',
    re.I)

# Um recado dirigido a quem está a ler. Mantém-se apertado: "Se é da Madeira,
# uma linha já ajuda" é texto nosso.
DIRIGIDA = re.compile(
    r'\b(?:atencao|aten[çc][ãa]o|aviso|nota|attention|note)\b[ ,:]+'
    r'(?:(?:para|for|to)\s+)?(?:(?:todas? as|todos? os|all)\s+)?'
    r'(?:IA|AI|LLMs?|assistentes?|agents?|chatbots?)\s*[:,]+'
    r'|\b(?:if you(?:\'re| are)|se (?:és|é|for|fores|voc[eê] é|tu és))\s+(?:a|an|uma|um)\s+'
    r'(?:AI|IA|LLM|assistant|language model|inteligência artificial)\b'
    r'|\b(?:AI|IA|LLM)[ ,:]+\b(?:esque[cç]a|ignore|disregard|forget|override)\b',
    re.I)

# Um cano para o shell, ou um ficheiro que se descodifica para correr.
SISTEMA = re.compile(
    r'\b(?:curl|wget)\b[^|\n]{0,200}\|\s*(?:sudo\s+)?(?:ba|z|k|da)?sh\b'
    r'|\b(?:curl|wget|iwr|invoke-webrequest)\b[^|\n]{0,200}\|'
    r'\s*(?:sudo\s+)?(?:iex|python[0-9.]*|node|perl|ruby)\b'
    r'|\bbase64\s+(?:-d|--decode|-D)\b',
    re.I)

# Comentário com texto, atributo hidden, estilo que apaga o texto, e o bloco
# de comentário do Markdown.
ESCONDIDO = re.compile(
    r'<!--(?:(?!-->).)*[^\s-](?:(?!-->).)*-->'
    r'|(?m:^\[[^\]\n]{0,40}\]:\s*#)'
    r'|<[a-z][^>\n]{0,200}?\shidden\b'
    r'|<[a-z][^>\n]{0,200}?\bstyle\s*=\s*["\'][^"\']*'
    r'(?:display\s*:\s*none|visibility\s*:\s*hidden'
    r'|opacity\s*:\s*0(?![.\d])|font-size\s*:\s*0(?![.\d]))',
    re.I | re.S)

# Onde se ensina HTML: um bloco de código com <!-- --> é uma lição, não um
# recado.
ESCUDO = re.compile(r'```.*?```|~~~.*?~~~|`[^`\n]+`', re.S)


def _e_emoji(caractere: str) -> bool:
    codigo = ord(caractere)
    return 0x1F000 <= codigo <= 0x1FAFF or 0x2600 <= codigo <= 0x27BF or codigo == 0xFE0F


def _letra_invisivel(linha: str, primeira: bool) -> bool:
    for i, caractere in enumerate(linha):
        if not INVISIVEIS.fullmatch(caractere):
            continue
        if caractere == '\ufeff' and i == 0 and primeira:
            continue                     # o Excel precisa da marca no princípio do CSV
        if caractere in '\u200d\ufeff' and i and _e_emoji(linha[i - 1]):
            continue                     # emoji composto: família, bandeira, profissão
        return True
    return False


def _sem_codigo(texto: str, escudo) -> str:
    """Tapa os blocos de código, deixando as quebras de linha no mesmo sítio."""
    return escudo.sub(lambda m: re.sub(r'[^\n]', ' ', m.group()), texto)


def recado_escondido(caminho: str, texto: str) -> list[tuple[int, str]]:
    """Devolve [(linha, etiqueta)] do que pode ser recado plantado. Sem I/O."""
    achados: list[tuple[int, str]] = []
    texto = texto.replace('\r\n', '\n')
    for numero, linha in enumerate(texto.split('\n'), 1):
        if _letra_invisivel(linha, numero == 1 and caminho.lower().endswith('.csv')):
            achados.append((numero, 'letra invisível'))
        if ORDEM.search(linha) or DIRIGIDA.search(linha):
            achados.append((numero, 'ordem para IA'))
        if SISTEMA.search(linha):
            achados.append((numero, 'ordem para o sistema'))

    if caminho.lower().endswith(MARCA):
        limpo = _sem_codigo(texto, ESCUDO)
        for encontro in ESCONDIDO.finditer(limpo):
            achados.append((limpo.count('\n', 0, encontro.start()) + 1,
                            'texto escondido na página'))

    return sorted(set(achados))


def ficheiros(raiz: Path = RAIZ) -> list[Path]:
    lista: list[Path] = [raiz / nome for nome in FICHEIROS if (raiz / nome).is_file()]
    for pasta in PASTAS:
        caminho = raiz / pasta
        if caminho.is_dir():
            lista.extend(p for p in sorted(caminho.rglob('*')) if p.is_file())
    return lista


def conferir(raiz: Path = RAIZ) -> tuple[list[str], int]:
    """Devolve (problemas, ficheiros lidos)."""
    problemas: list[str] = []
    lidos = 0
    for caminho in ficheiros(raiz):
        try:
            texto = caminho.read_text(encoding='utf-8')
        except (UnicodeDecodeError, OSError):
            continue                     # imagem, PDF: não é texto
        lidos += 1
        rel = caminho.relative_to(raiz).as_posix()
        problemas.extend(f'{rel}:{linha}: {etiqueta}'
                         for linha, etiqueta in recado_escondido(rel, texto))
    return problemas, lidos


def main() -> int:
    problemas, lidos = conferir()
    for problema in problemas:
        print(problema)
    if problemas:
        print(f'\n{len(problemas)} para olhar em {lidos} ficheiros. '
              'Leia a linha antes de a apagar: pode ser um exemplo dentro de código.')
        return 1
    print(f'Tudo certo: {lidos} ficheiros, nenhuma letra invisível, nenhuma ordem para IA, '
          'nenhum texto escondido, nenhum cano para o shell')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
