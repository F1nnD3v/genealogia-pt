#!/usr/bin/env python3
"""Gera e valida GEDCOM 5.5.1 a partir de um ficheiro JSON de família.

Uso:
    python tools/gedcom.py exemplos/familia.json                 # escreve exemplos/familia.ged
    python tools/gedcom.py exemplos/familia.json --out x.ged
    python tools/gedcom.py exemplos/familia.json --check         # só valida, não escreve

O objectivo é produzir um ficheiro honesto: onde falta o pai, não se cria um pai.
"""

from __future__ import annotations

import argparse
import calendar
import json
import re
import sys
from pathlib import Path

MESES = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN',
         'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']

QUALIFICADORES = {
    'exata': '',
    'aproximada': 'ABT ',
    'antes': 'BEF ',
    'depois': 'AFT ',
}


def _mes(numero: int) -> str:
    if not 1 <= numero <= 12:
        raise ValueError(f'mês inválido: {numero}')
    return MESES[numero - 1]


def _dia_mes_ano(dia: int, mes: int, ano: int) -> str:
    """Recusa dias que não existem. Até 1582 os anos bissextos são os do calendário juliano."""
    nome_mes = _mes(mes)
    bissexto = calendar.isleap(ano) or (ano <= 1582 and ano % 4 == 0)
    ultimo = 29 if mes == 2 and bissexto else calendar.mdays[mes]
    if not 1 <= dia <= ultimo:
        raise ValueError(f'dia inválido: {dia:02d}/{mes:02d}/{ano}')
    return f'{dia:02d} {nome_mes} {ano}'


def data_gedcom(texto: str, qualificador: str = 'exata') -> str:
    """Converte 26/11/1899 ou 1875-03-27 numa data GEDCOM, com qualificador."""
    texto = (texto or '').strip()
    if not texto:
        return ''
    prefixo = QUALIFICADORES.get(qualificador, '')

    m = re.fullmatch(r'(\d{1,2})[/-](\d{1,2})[/-](\d{4})', texto)
    if m:
        dia, mes, ano = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return prefixo + _dia_mes_ano(dia, mes, ano)

    m = re.fullmatch(r'(\d{4})-(\d{2})-(\d{2})', texto)
    if m:
        ano, mes, dia = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return prefixo + _dia_mes_ano(dia, mes, ano)

    m = re.fullmatch(r'(\d{4})', texto)
    if m:
        return f'{prefixo}{m.group(1)}'

    # Intervalo explícito: "1893-1895"
    m = re.fullmatch(r'(\d{4})\s*[–-]\s*(\d{4})', texto)
    if m:
        return f'BET {m.group(1)} AND {m.group(2)}'

    raise ValueError(f'data não reconhecida: {texto!r}')


def _xref(identificador: str) -> str:
    """GEDCOM só aceita letras, dígitos e underscore dentro de @...@."""
    return '@' + re.sub(r'[^A-Za-z0-9_]', '', identificador) + '@'


def _limpar(texto: str) -> str:
    """GEDCOM 5.5.1 não gosta de quebras de linha dentro de valores."""
    return ' '.join(str(texto).split())


def _nome_gedcom(pessoa: dict) -> str:
    nome = _limpar(pessoa['nome'])
    apelido = _limpar(pessoa.get('apelido', ''))
    if apelido and not nome.endswith(f'/{apelido}/'):
        if apelido not in nome:
            return f'{nome} /{apelido}/'
    if '/' in nome:
        return nome
    partes = nome.rsplit(' ', 1)
    if len(partes) == 2 and len(partes[1]) > 2:
        return f'{partes[0]} /{partes[1]}/'
    return nome


def validar(dados: dict) -> list[str]:
    """Devolve a lista de problemas encontrados. Lista vazia significa válido."""
    problemas: list[str] = []
    pessoas = dados.get('pessoas', [])
    familias = dados.get('familias', [])

    if not pessoas:
        problemas.append('sem pessoas')

    ids = [p.get('id') for p in pessoas]
    if len(ids) != len(set(ids)):
        problemas.append('identificadores de pessoa repetidos')
    for i in ids:
        if not re.fullmatch(r'P-\d{4}', i or ''):
            problemas.append(f'identificador inválido: {i!r}')

    conhecidos = set(ids)
    filhos_por_pessoa: dict[str, int] = {}
    for fam in familias:
        fid = fam.get('id', '?')
        if not re.fullmatch(r'F-\d{4}', fid):
            problemas.append(f'identificador de família inválido: {fid!r}')
        for chave in ('marido_id', 'mulher_id'):
            ref = fam.get(chave)
            if ref and ref not in conhecidos:
                problemas.append(f'{fid}: {chave} aponta para pessoa inexistente ({ref})')
        for filho in fam.get('filhos', []):
            if filho not in conhecidos:
                problemas.append(f'{fid}: filho inexistente ({filho})')
            filhos_por_pessoa[filho] = filhos_por_pessoa.get(filho, 0) + 1
        if not fam.get('marido_id') and not fam.get('mulher_id'):
            problemas.append(f'{fid}: família sem nenhum cônjuge')

    for pessoa, n in filhos_por_pessoa.items():
        if n > 1:
            problemas.append(f'{pessoa}: aparece como filho em {n} famílias')

    for pessoa in pessoas:
        for evento in pessoa.get('eventos', []):
            if 'data' in evento:
                try:
                    data_gedcom(evento['data'], evento.get('qualificador', 'exata'))
                except ValueError as erro:
                    problemas.append(f'{pessoa.get("id")}: {erro}')
    return problemas


def gerar(dados: dict) -> str:
    pessoas = dados['pessoas']
    familias = dados.get('familias', [])
    fontes = dados.get('fontes', [])

    pai_de: dict[str, str] = {}
    conjuge_de: dict[str, list[str]] = {}
    for fam in familias:
        for filho in fam.get('filhos', []):
            pai_de[filho] = fam['id']
        for chave in ('marido_id', 'mulher_id'):
            if fam.get(chave):
                conjuge_de.setdefault(fam[chave], []).append(fam['id'])

    linhas: list[str] = [
        '0 HEAD',
        '1 SOUR genealogia-pt',
        '2 VERS 1.0',
        '2 NAME Genealogia PT',
        '1 GEDC',
        '2 VERS 5.5.1',
        '2 FORM LINEAGE-LINKED',
        '1 CHAR UTF-8',
        f'1 DATE {data_gedcom("2026-12-29")}',
    ]

    for fonte in fontes:
        linhas.append(f'0 {_xref("S" + str(fonte["id"]))} SOUR')
        if fonte.get('titulo'):
            linhas.append(f'1 TITL {_limpar(fonte["titulo"])}')
        if fonte.get('autor'):
            linhas.append(f'1 AUTH {_limpar(fonte["autor"])}')
        if fonte.get('publicacao'):
            linhas.append(f'1 PUBL {_limpar(fonte["publicacao"])}')
        if fonte.get('nota'):
            linhas.append(f'1 NOTE {_limpar(fonte["nota"])}')

    for pessoa in pessoas:
        linhas.append(f'0 {_xref(pessoa["id"])} INDI')
        linhas.append(f'1 NAME {_nome_gedcom(pessoa)}')
        if pessoa.get('sexo') in ('M', 'F'):
            linhas.append(f'1 SEX {pessoa["sexo"]}')
        for evento in pessoa.get('eventos', []):
            linhas.append(f'1 {evento["gedcom"]}')
            if evento.get('data'):
                linhas.append(f'2 DATE {data_gedcom(evento["data"], evento.get("qualificador", "exata"))}')
            if evento.get('lugar'):
                linhas.append(f'2 PLAC {_limpar(evento["lugar"])}')
            if evento.get('fonte'):
                linhas.append(f'2 SOUR {_xref("S" + str(evento["fonte"]))}')
                if evento.get('pagina'):
                    linhas.append(f'3 PAGE {_limpar(evento["pagina"])}')
        if pessoa['id'] in pai_de:
            linhas.append(f'1 FAMC {_xref(pai_de[pessoa["id"]])}')
        for fam_id in conjuge_de.get(pessoa['id'], []):
            linhas.append(f'1 FAMS {_xref(fam_id)}')

    for fam in familias:
        linhas.append(f'0 {_xref(fam["id"])} FAM')
        if fam.get('marido_id'):
            linhas.append(f'1 HUSB {_xref(fam["marido_id"])}')
        if fam.get('mulher_id'):
            linhas.append(f'1 WIFE {_xref(fam["mulher_id"])}')
        for filho in fam.get('filhos', []):
            linhas.append(f'1 CHIL {_xref(filho)}')
        casamento = fam.get('casamento') or {}
        if casamento.get('data') or casamento.get('lugar'):
            linhas.append('1 MARR')
            if casamento.get('data'):
                linhas.append(f'2 DATE {data_gedcom(casamento["data"])}')
            if casamento.get('lugar'):
                linhas.append(f'2 PLAC {_limpar(casamento["lugar"])}')
            if casamento.get('fonte'):
                linhas.append(f'2 SOUR {_xref("S" + str(casamento["fonte"]))}')

    linhas.append('0 TRLR')
    return '\r\n'.join(linhas) + '\r\n'


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Gera GEDCOM 5.5.1 a partir de JSON.')
    parser.add_argument('origem', type=Path, help='ficheiro JSON de família')
    parser.add_argument('--out', type=Path, default=None, help='ficheiro .ged de saída')
    parser.add_argument('--check', action='store_true', help='validar sem escrever')
    args = parser.parse_args(argv)

    dados = json.loads(args.origem.read_text(encoding='utf-8'))
    problemas = validar(dados)
    if problemas:
        for p in problemas:
            print(f'ERRO: {p}', file=sys.stderr)
        return 1

    ged = gerar(dados)
    if args.check:
        print(f'{args.origem}: {len(dados["pessoas"])} pessoas, '
              f'{len(dados.get("familias", []))} famílias, sem problemas')
        return 0

    destino = args.out or args.origem.with_suffix('.ged')
    destino.write_text(ged, encoding='utf-8', newline='')
    print(f'escrito {destino} ({len(ged)} bytes)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
