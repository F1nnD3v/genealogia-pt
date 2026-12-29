#!/usr/bin/env python3
"""Confere se os endereços do directório de fontes ainda abrem.

Um 404 é avaria. Um 403, um 429 ou um desafio de segurança é um robot a ser
recusado, e não prova nada sobre o documento. E um 200 prova menos do que
parece: "A atualizar dados" é um 200.

O verificador nunca mexe em `checked` nem em `level`: diz, por fonte, o nível
de hoje, o que observou e o nível que propõe. Sem `--rede` não faz pedidos.

Uso:
  python tools/verificar_links.py                # o plano, sem rede
  python tools/verificar_links.py --rede         # pedidos e relatório em relatorios/
  python tools/verificar_links.py --rede --json
"""

from __future__ import annotations

import argparse
import json
import socket
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
RELATORIOS = RAIZ / 'relatorios'
AGENTE = ('Mozilla/5.0 (compatible; GenealogiaPTLinkCheck/1.0; '
          '+https://github.com/TomasVSantos/genealogia-pt)')
PAUSA = 0.4

# O que um servidor diz quando recusa programas em vez de servir páginas.
# "cloudflare" fica de fora: vem no cabeçalho de sítios que abrem bem.
ROBO = ('just a moment', 'checking your browser', 'enable javascript and cookies',
        'pardon our interruption', 'access denied', 'captcha', 'are you a robot',
        'verify you are human', 'unusual traffic', 'cf-mitigated', 'incapsula',
        'verificação de segurança', 'não é um robô')

# Um 200 que não mostra conteúdo. Não é avaria, mas também não é leitura.
VAZIO = ('a atualizar dados', 'em manutenção', 'temporariamente indisponível')

# Falhas sem resposta HTTP: o motivo decide se é avaria ou ignorância nossa.
MOTIVOS = {
    'dns': ('erro real', 'DNS: o nome não resolve'),
    'tempo': ('desconhecido', 'tempo esgotado'),
    'tls': ('desconhecido', 'certificado recusado'),
    'recusa': ('desconhecido', 'ligação recusada'),
    'outro': ('desconhecido', 'sem resposta'),
}


def classificar(status: int | None, cabecalhos: dict | None = None,
                corpo: str = '') -> tuple[str, str]:
    """Classifica um endereço em abre, bloqueado a robôs, erro real ou desconhecido.

    Pura: não faz pedidos. `status` é o código HTTP, ou None quando não houve
    resposta — e nesse caso `corpo` traz o motivo, uma chave de `MOTIVOS`.
    """
    if status is None:
        return MOTIVOS.get(corpo, MOTIVOS['outro'])

    texto = (corpo or '').lower()
    # Nomes e valores dos cabeçalhos: um desafio vem às vezes só no nome.
    tudo = (texto + ' ' + ' '.join(f'{k} {v}' for k, v in (cabecalhos or {}).items())).lower()

    if status in (401, 403, 429):
        return 'bloqueado a robôs', f'HTTP {status}'
    if 400 <= status < 500:
        return 'erro real', f'HTTP {status}'
    marca = next((m for m in ROBO if m in tudo), '')
    if marca:
        return 'bloqueado a robôs', f'HTTP {status} + {marca}'
    if status >= 500:
        return 'desconhecido', f'HTTP {status}'
    vazio = next((v for v in VAZIO if v in texto), '')
    if vazio:
        return 'desconhecido', f'HTTP {status} + {vazio}'
    return 'abre', f'HTTP {status}'


def propor(classificacao: str, nivel: str) -> str | None:
    """O nível que a observação sugere, ou None se não há nada a mudar.

    Um endereço que abre não sobe o nível de ninguém: só a leitura sobe. Um
    bloqueio propõe `bloqueado` porque nada se confirmou, e é isso que a
    escala quer dizer.
    """
    novo = {'erro real': 'bloqueado', 'bloqueado a robôs': 'bloqueado'}.get(classificacao)
    return None if novo is None or novo == nivel else novo


def _url_segura(url: str) -> str:
    """Acentos e host internacional em ASCII; o resto passa como está."""
    return urllib.parse.quote(urllib.parse.urlsplit(url).geturl(),
                              safe=":/?#[]@!$&'()*+,;=-._~%")


def _motivo(erro: Exception) -> str:
    causa = getattr(erro, 'reason', erro)
    if isinstance(causa, ssl.SSLError):
        return 'tls'
    if isinstance(causa, socket.gaierror):
        return 'dns'
    if isinstance(causa, (TimeoutError, socket.timeout)):
        return 'tempo'
    if isinstance(causa, ConnectionRefusedError):
        return 'recusa'
    return 'outro'


def pedir_url(url: str, tempo: int = 15) -> tuple[int | None, dict, str]:
    """Um pedido, com o corpo truncado. Só é chamada com `--rede`."""
    pedido = urllib.request.Request(
        _url_segura(url), headers={'User-Agent': AGENTE, 'Accept': 'text/html,*/*;q=0.8'})
    try:
        with urllib.request.urlopen(pedido, timeout=tempo,
                                    context=ssl.create_default_context()) as resposta:
            return (getattr(resposta, 'status', 200), dict(resposta.headers),
                    resposta.read(4096).decode('utf-8', 'ignore'))
    except urllib.error.HTTPError as erro:
        try:
            corpo = erro.read(4096).decode('utf-8', 'ignore')
        except Exception:
            corpo = ''
        return erro.code, dict(erro.headers or {}), corpo
    except Exception as erro:
        return None, {}, _motivo(erro)


def recolher(raiz: Path = RAIZ) -> list[dict]:
    fontes: list[dict] = []
    for ficheiro in sorted((raiz / 'fontes').glob('*.json')):
        fontes.extend(json.loads(ficheiro.read_text(encoding='utf-8')))
    return fontes


def verificar(fontes: list[dict], pedir=pedir_url, pausa=PAUSA, aviso=None) -> list[dict]:
    """Uma linha por fonte, com o que se observou e o que se propõe."""
    linhas: list[dict] = []
    for fonte in fontes:
        status, cabecalhos, corpo = pedir(fonte['url'])
        if pausa:
            time.sleep(pausa)
        classificacao, marcador = classificar(status, cabecalhos, corpo)
        linhas.append({
            'id': fonte['id'], 'url': fonte['url'], 'nivel': fonte['level'],
            'classificacao': classificacao, 'status': status, 'marcador': marcador,
            'proposto': propor(classificacao, fonte['level']),
        })
        if aviso:
            aviso(linhas[-1])
    return linhas


def baixaram(linhas: list[dict]) -> list[dict]:
    """Fontes que se tinham lido e agora propõem `bloqueado`: o CI fica vermelho."""
    return [linha for linha in linhas
            if linha['proposto'] == 'bloqueado' and linha['nivel'] in ('imagem', 'registo')]


def relatorio(linhas: list[dict], dia: str) -> str:
    contagem: dict[str, int] = {}
    for linha in linhas:
        contagem[linha['classificacao']] = contagem.get(linha['classificacao'], 0) + 1
    resumo = ', '.join(f'{n} {c}' for c, n in sorted(contagem.items()))
    pedacos = [
        f'# Endereços das fontes, {dia}', '', f'{len(linhas)} fontes: {resumo}.', '',
        'Nenhum `checked` e nenhum `level` foram alterados. A última coluna é uma sugestão.',
        '', '| fonte | nível | classificação | status | marcador | nível proposto |',
        '| --- | --- | --- | --- | --- | --- |',
    ]
    for linha in linhas:
        pedacos.append(
            f"| `{linha['id']}` | {linha['nivel']} | {linha['classificacao']} | "
            f"{linha['status'] or '—'} | {linha['marcador']} | {linha['proposto'] or '—'} |")
    mudam = [linha for linha in linhas if linha['proposto']]
    pedacos += ['', '## O que pede uma decisão', '']
    if not mudam:
        pedacos.append('Nada. Todos os endereços responderam como antes.')
    for linha in mudam:
        pedacos.append(f"- `{linha['id']}` ({linha['nivel']} → {linha['proposto']}): "
                       f"{linha['url']} — {linha['marcador']}.")
    return '\n'.join(pedacos) + '\n'


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description='Confere os endereços do directório de fontes.')
    ap.add_argument('--rede', action='store_true', help='faz os pedidos (sem isto, só o plano)')
    ap.add_argument('--json', action='store_true', help='imprime os resultados em JSON')
    ap.add_argument('--saida', type=Path, help='relatório (padrão: relatorios/links-AAAAMMDD.md)')
    ap.add_argument('--tempo', type=int, default=15, help='segundos por endereço')
    args = ap.parse_args(argv)

    fontes = recolher()
    if not args.rede:
        for fonte in fontes:
            print(f"{fonte['id']:24} {fonte['level']:12} {fonte['url']}")
        print(f'\n{len(fontes)} endereços. Nenhum pedido foi feito: use --rede.')
        return 0

    dia = time.strftime('%Y-%m-%d')
    linhas = verificar(fontes, pedir=lambda url: pedir_url(url, tempo=args.tempo),
                       aviso=lambda linha: print(
                           f"[{linha['classificacao']}] {linha['id']} ({linha['marcador']})",
                           file=sys.stderr, flush=True))
    texto = relatorio(linhas, dia)
    destino = args.saida or RELATORIOS / f"links-{dia.replace('-', '')}.md"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(texto, encoding='utf-8')
    print(json.dumps(linhas, ensure_ascii=False, indent=2) if args.json else texto, end='\n')
    print(f'Relatório em {destino}', file=sys.stderr)

    sem_confianca = sum(1 for linha in linhas if linha['marcador'] == 'certificado recusado')
    if sem_confianca > max(2, len(linhas) // 5):
        print(f'{sem_confianca} endereços recusaram o certificado. Isso costuma ser o '
              'computador de quem faz os pedidos a não confiar na cadeia TLS (proxy ou '
              'antivírus a interceptar), não vinte sítios mortos ao mesmo tempo. Não mexa '
              'em níveis antes de repetir isto numa rede limpa.', file=sys.stderr)

    caidas = baixaram(linhas)
    if caidas:
        print(f'{len(caidas)} fontes em imagem ou registo deixaram de responder: '
              + ', '.join(linha['id'] for linha in caidas), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
