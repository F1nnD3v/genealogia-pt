#!/usr/bin/env python3
"""Servidor MCP mínimo para a Genealogia PT.

Transporte: stdio, mensagens JSON-RPC 2.0 delimitadas por linha.
Só usa a biblioteca padrão do Python — não precisa de instalar o SDK do MCP.

Expõe as fontes verificadas, os casos e o método como ferramentas e recursos, para que um agente
possa consultar o diretório sem o copiar e colar.

Uso:
    python integrations/mcp/genealogia_pt_mcp.py

Registo num cliente MCP (exemplo genérico):
    {
      "mcpServers": {
        "genealogia-pt": {
          "command": "python",
          "args": ["/caminho/para/genealogia-pt/integrations/mcp/genealogia_pt_mcp.py"]
        }
      }
    }

Este servidor é de leitura. Não escreve ficheiros, não acede à rede, e não substitui a verificação
das fontes: devolve o que está no repositório, com a data de verificação de cada entrada.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[2]
VERSAO_PROTOCOLO = '2025-06-18'
NOME = 'genealogia-pt'


# --------------------------------------------------------------------------- dados

def _fontes() -> list[dict[str, Any]]:
    entradas: list[dict[str, Any]] = []
    for ficheiro in sorted((RAIZ / 'fontes').glob('*.json')):
        entradas.extend(json.loads(ficheiro.read_text(encoding='utf-8')))
    return entradas


def _fontes_por_id() -> dict[str, dict[str, Any]]:
    return {f['id']: f for f in _fontes()}


def _casos() -> list[dict[str, str]]:
    casos = []
    for ficheiro in sorted((RAIZ / 'casos').glob('*.md')):
        if ficheiro.stem == 'README':
            continue
        texto = ficheiro.read_text(encoding='utf-8')
        titulo = next((l[2:].strip() for l in texto.splitlines() if l.startswith('# ')), ficheiro.stem)
        casos.append({'slug': ficheiro.stem, 'titulo': titulo, 'ficheiro': str(ficheiro)})
    return casos


def _modulos() -> list[dict[str, str]]:
    modulos = []
    for ficheiro in sorted((RAIZ / 'metodo').glob('[0-9][0-9]-*.md')):
        texto = ficheiro.read_text(encoding='utf-8')
        titulo = next((l[2:].strip() for l in texto.splitlines() if l.startswith('# ')), ficheiro.stem)
        modulos.append({'slug': ficheiro.stem, 'titulo': titulo, 'ficheiro': str(ficheiro)})
    return modulos


# --------------------------------------------------------------------------- ferramentas

FERRAMENTAS = [
    {
        'name': 'listar_fontes',
        'title': 'Listar fontes verificadas',
        'description': 'Lista as fontes portuguesas verificadas, com nível de leitura e data. '
                       'Filtra por região e por nível.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'regiao': {'type': 'string', 'description': 'Ex.: Portugal, Madeira, Açores, Lisboa.'},
                'nivel': {'type': 'string',
                          'enum': ['imagem', 'registo', 'catálogo', 'informação', 'bloqueado']},
            },
            'additionalProperties': False,
        },
    },
    {
        'name': 'obter_fonte',
        'title': 'Obter uma fonte',
        'description': 'Devolve a ficha completa de uma fonte: cobertura, como pesquisar, acesso, '
                       'alternativa e o que se verificou.',
        'inputSchema': {
            'type': 'object',
            'required': ['id'],
            'properties': {'id': {'type': 'string', 'description': 'Identificador da fonte.'}},
            'additionalProperties': False,
        },
    },
    {
        'name': 'pesquisar_fontes',
        'title': 'Pesquisar fontes',
        'description': 'Procura um termo no nome, cobertura, pesquisa e evidência das fontes.',
        'inputSchema': {
            'type': 'object',
            'required': ['termo'],
            'properties': {'termo': {'type': 'string'}},
            'additionalProperties': False,
        },
    },
    {
        'name': 'listar_modulos',
        'title': 'Listar módulos do método',
        'description': 'Lista os treze módulos do método, com título e caminho.',
        'inputSchema': {'type': 'object', 'properties': {}, 'additionalProperties': False},
    },
    {
        'name': 'obter_modulo',
        'title': 'Obter um módulo do método',
        'description': 'Devolve o texto completo de um módulo do método (Markdown).',
        'inputSchema': {
            'type': 'object',
            'required': ['slug'],
            'properties': {'slug': {'type': 'string', 'description': 'Ex.: 02-territorio.'}},
            'additionalProperties': False,
        },
    },
    {
        'name': 'listar_casos',
        'title': 'Listar casos',
        'description': 'Lista as investigações reais incluídas no repositório.',
        'inputSchema': {'type': 'object', 'properties': {}, 'additionalProperties': False},
    },
    {
        'name': 'obter_caso',
        'title': 'Obter um caso',
        'description': 'Devolve o texto completo de um caso (Markdown), incluindo o que ficou por '
                       'confirmar.',
        'inputSchema': {
            'type': 'object',
            'required': ['slug'],
            'properties': {'slug': {'type': 'string', 'description': 'Ex.: oleiros, lisboa, ilhas.'}},
            'additionalProperties': False,
        },
    },
]


def _texto(conteudo: str) -> dict[str, Any]:
    return {'content': [{'type': 'text', 'text': conteudo}]}


def ferramenta_listar_fontes(args: dict[str, Any]) -> dict[str, Any]:
    fontes = _fontes()
    if args.get('regiao'):
        fontes = [f for f in fontes if f['region'].lower() == str(args['regiao']).lower()]
    if args.get('nivel'):
        fontes = [f for f in fontes if f['level'] == args['nivel']]
    if not fontes:
        return _texto('Nenhuma fonte corresponde aos filtros.')
    linhas = [f"{len(fontes)} fontes:", '']
    for f in sorted(fontes, key=lambda x: x['name']):
        linhas.append(f"- `{f['id']}` — {f['name']} ({f['region']}, nível `{f['level']}`, "
                      f"verificada em {f['checked']})")
    return _texto('\n'.join(linhas))


def ferramenta_obter_fonte(args: dict[str, Any]) -> dict[str, Any]:
    fonte = _fontes_por_id().get(str(args.get('id', '')))
    if not fonte:
        return _texto(f"Fonte não encontrada: {args.get('id')!r}. Use `listar_fontes`.")
    partes = [
        f"# {fonte['name']}",
        f"Identificador: `{fonte['id']}`",
        f"Região: {fonte['region']} · Categoria: {fonte['category']}",
        f"Nível de leitura: `{fonte['level']}` · Verificada em: {fonte['checked']}",
        f"Endereço: {fonte['url']}",
        '',
        f"Cobertura: {fonte['coverage']}",
        f"Como pesquisar: {fonte['search']}",
        f"Acesso: {fonte['access']}",
        f"API: {fonte['api']}",
        f"Se falhar: {fonte['fallback']}",
        f"O que se verificou: {fonte['evidence']}",
    ]
    if fonte.get('links'):
        partes.append('Ligações: ' + ' '.join(fonte['links']))
    return _texto('\n'.join(partes))


def ferramenta_pesquisar_fontes(args: dict[str, Any]) -> dict[str, Any]:
    termo = str(args.get('termo', '')).strip().lower()
    if not termo:
        return _texto('Indique um termo.')
    campos = ('name', 'coverage', 'search', 'access', 'evidence', 'region', 'category')
    achadas = [f for f in _fontes() if any(termo in str(f.get(c, '')).lower() for c in campos)]
    if not achadas:
        return _texto(f'Nada encontrado para {termo!r}.')
    return _texto('\n'.join(
        [f"{len(achadas)} resultados para {termo!r}:", ''] +
        [f"- `{f['id']}` — {f['name']} ({f['region']}, `{f['level']}`)" for f in achadas]
    ))


def ferramenta_listar_modulos(_: dict[str, Any]) -> dict[str, Any]:
    return _texto('\n'.join(
        [f"{len(_modulos())} módulos:", ''] +
        [f"- `{m['slug']}` — {m['titulo']}" for m in _modulos()]
    ))


def ferramenta_obter_modulo(args: dict[str, Any]) -> dict[str, Any]:
    slug = str(args.get('slug', ''))
    for modulo in _modulos():
        if modulo['slug'] == slug:
            return _texto(Path(modulo['ficheiro']).read_text(encoding='utf-8'))
    return _texto(f"Módulo não encontrado: {slug!r}. Use `listar_modulos`.")


def ferramenta_listar_casos(_: dict[str, Any]) -> dict[str, Any]:
    return _texto('\n'.join(
        [f"{len(_casos())} casos:", ''] +
        [f"- `{c['slug']}` — {c['titulo']}" for c in _casos()]
    ))


def ferramenta_obter_caso(args: dict[str, Any]) -> dict[str, Any]:
    slug = str(args.get('slug', ''))
    for caso in _casos():
        if caso['slug'] == slug:
            return _texto(Path(caso['ficheiro']).read_text(encoding='utf-8'))
    return _texto(f"Caso não encontrado: {slug!r}. Use `listar_casos`.")


EXECUTORES = {
    'listar_fontes': ferramenta_listar_fontes,
    'obter_fonte': ferramenta_obter_fonte,
    'pesquisar_fontes': ferramenta_pesquisar_fontes,
    'listar_modulos': ferramenta_listar_modulos,
    'obter_modulo': ferramenta_obter_modulo,
    'listar_casos': ferramenta_listar_casos,
    'obter_caso': ferramenta_obter_caso,
}


# --------------------------------------------------------------------------- recursos

def _recursos() -> list[dict[str, str]]:
    recursos = [
        {'uri': 'genealogia://fontes', 'name': 'Directório de fontes',
         'description': 'Todas as fontes verificadas, com nível e data.',
         'mimeType': 'application/json'},
        {'uri': 'genealogia://guia', 'name': 'Guia completo',
         'description': 'O guia de ficheiro único, em Markdown.',
         'mimeType': 'text/markdown'},
    ]
    for m in _modulos():
        recursos.append({'uri': f"genealogia://metodo/{m['slug']}", 'name': m['titulo'],
                         'description': 'Módulo do método.', 'mimeType': 'text/markdown'})
    for c in _casos():
        recursos.append({'uri': f"genealogia://casos/{c['slug']}", 'name': c['titulo'],
                         'description': 'Caso de investigação.', 'mimeType': 'text/markdown'})
    return recursos


def ler_recurso(uri: str) -> dict[str, Any]:
    if uri == 'genealogia://fontes':
        return {'contents': [{'uri': uri, 'mimeType': 'application/json',
                              'text': json.dumps(_fontes(), ensure_ascii=False, indent=2)}]}
    if uri == 'genealogia://guia':
        guia = RAIZ / 'docs' / 'guia' / 'genealogia-pt-guia.md'
        if not guia.exists():
            return {'contents': [{'uri': uri, 'mimeType': 'text/markdown',
                                  'text': 'O guia ainda não foi gerado. Corra `python tools/build.py`.'}]}
        return {'contents': [{'uri': uri, 'mimeType': 'text/markdown',
                              'text': guia.read_text(encoding='utf-8')}]}
    if uri.startswith('genealogia://metodo/'):
        slug = uri.rsplit('/', 1)[-1]
        ficheiro = RAIZ / 'metodo' / f'{slug}.md'
        if ficheiro.exists():
            return {'contents': [{'uri': uri, 'mimeType': 'text/markdown',
                                  'text': ficheiro.read_text(encoding='utf-8')}]}
    if uri.startswith('genealogia://casos/'):
        slug = uri.rsplit('/', 1)[-1]
        ficheiro = RAIZ / 'casos' / f'{slug}.md'
        if ficheiro.exists():
            return {'contents': [{'uri': uri, 'mimeType': 'text/markdown',
                                  'text': ficheiro.read_text(encoding='utf-8')}]}
    raise ValueError(f'recurso desconhecido: {uri}')


# --------------------------------------------------------------------------- JSON-RPC

def responder(id_pedido: Any, resultado: Any) -> dict[str, Any]:
    return {'jsonrpc': '2.0', 'id': id_pedido, 'result': resultado}


def erro(id_pedido: Any, codigo: int, mensagem: str) -> dict[str, Any]:
    return {'jsonrpc': '2.0', 'id': id_pedido, 'error': {'code': codigo, 'message': mensagem}}


def tratar(pedido: dict[str, Any]) -> dict[str, Any] | None:
    metodo = pedido.get('method')
    id_pedido = pedido.get('id')
    params = pedido.get('params') or {}

    if metodo == 'initialize':
        return responder(id_pedido, {
            'protocolVersion': VERSAO_PROTOCOLO,
            'capabilities': {'tools': {'listChanged': False}, 'resources': {'listChanged': False}},
            'serverInfo': {'name': NOME, 'version': '1.0.0'},
            'instructions': 'Directório verificado de fontes de genealogia portuguesa, com nível de '
                            'leitura e data. Cada entrada diz o que se conseguiu ler. Use `bloqueado` '
                            'como resultado, não como falha.',
        })
    if metodo in ('notifications/initialized', 'notifications/cancelled'):
        return None
    if metodo == 'ping':
        return responder(id_pedido, {})
    if metodo == 'tools/list':
        return responder(id_pedido, {'tools': FERRAMENTAS})
    if metodo == 'tools/call':
        nome = params.get('name')
        executar = EXECUTORES.get(nome)
        if not executar:
            return erro(id_pedido, -32602, f'ferramenta desconhecida: {nome}')
        try:
            return responder(id_pedido, executar(params.get('arguments') or {}))
        except Exception as falha:  # noqa: BLE001 — o protocolo exige resposta, não crash
            return erro(id_pedido, -32603, f'{type(falha).__name__}: {falha}')
    if metodo == 'resources/list':
        return responder(id_pedido, {'resources': _recursos()})
    if metodo == 'resources/read':
        try:
            return responder(id_pedido, ler_recurso(str(params.get('uri', ''))))
        except ValueError as falha:
            return erro(id_pedido, -32602, str(falha))
    if metodo in ('prompts/list', 'completion/complete'):
        return responder(id_pedido, {'prompts': []} if metodo == 'prompts/list' else {'completion': {}})
    if id_pedido is None:
        return None
    return erro(id_pedido, -32601, f'método não suportado: {metodo}')


def principal() -> int:
    # O protocolo MCP é UTF-8; no Windows a consola usa a code page local e rebentaria nos acentos.
    for fluxo in (sys.stdin, sys.stdout):
        if hasattr(fluxo, 'reconfigure'):
            fluxo.reconfigure(encoding='utf-8')
    for linha in sys.stdin:
        linha = linha.strip()
        if not linha:
            continue
        try:
            pedido = json.loads(linha)
        except json.JSONDecodeError:
            print(json.dumps(erro(None, -32700, 'JSON inválido')), flush=True)
            continue
        resposta = tratar(pedido)
        if resposta is not None:
            print(json.dumps(resposta, ensure_ascii=False), flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(principal())
