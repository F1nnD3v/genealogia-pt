#!/usr/bin/env python3
"""Gera a árvore de uma família num único ficheiro HTML, que abre sem internet.

Uso:
    python tools/arvore.py exemplos/familia.json -o exemplos/arvore.html
    python tools/arvore.py minha-familia.json -o arvore.html --raiz P-0007
    python tools/arvore.py minha-familia.json -o arvore.html --incluir-vivos

O ficheiro tem três vistas — leque, fichas e linha do tempo — com o CSS e o
JavaScript embutidos e nenhum pedido externo. O mapa não existe: o esquema não
guarda coordenadas e não se inventa uma latitude.

Cada ligação e cada facto levam o estado que o método lhes dá: documentado
quando a fonte foi lida na imagem, provável quando só um índice ou uma
transcrição o diz, hipótese quando só a descrição do livro ou nada. O nível
está escrito na nota da fonte (`Nível: imagem`); quando falta, conta como
hipótese.

Pessoas vivas não entram. Entra quem tem óbito, quem nasceu há mais de 110
anos, e quem é pai ou mãe de alguém que nasceu há mais de 110 anos. O resto
fica de fora e é contado no rodapé. `--incluir-vivos` mostra tudo.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import re
import sys
from html import escape as esc
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LIMITE_VIVOS = 110
GERACOES = 4

NIVEIS = ('imagem', 'registo', 'catálogo', 'informação', 'bloqueado')
PESO = {'imagem': 0, 'registo': 1, 'catálogo': 2, 'informação': 3, 'bloqueado': 4}
ESTADOS = {'documentado': 'estado--documentado', 'provável': 'estado--provavel',
           'hipótese': 'estado--hipotese'}
RAMOS = ('paterno', 'paterno', 'materno', 'materno')

RE_NIVEL = re.compile(
    r'n[íi]vel\s*:?\s*\**\s*(imagem|registo|cat[áa]logo|informa[çc][ãa]o|bloqueado)', re.I)
RE_URL = re.compile(r'https?://[^\s<>)\]]+')
RE_DATA = re.compile(r'(?P<dia>\d{1,2})[/-](?P<mes>\d{1,2})[/-](?P<ano>\d{4})')
RE_ISO = re.compile(r'(?P<ano>\d{4})-(?P<mes>\d{2})-(?P<dia>\d{2})')
RE_INTERVALO = re.compile(r'(?P<de>\d{4})\s*[–-]\s*(?P<ate>\d{4})')
RE_ANO = re.compile(r'(?P<ano>\d{4})')
MESES = ('janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho',
         'agosto', 'setembro', 'outubro', 'novembro', 'dezembro')
QUALIFICADORES = {'exata': '', 'aproximada': 'cerca de ', 'antes': 'antes de ',
                  'depois': 'depois de ', 'intervalo': ''}


def data_lida(texto: str, qualificador: str = 'exata') -> tuple[int | None, int | None, str]:
    """Devolve (primeiro ano, último ano, texto legível) de uma data do esquema."""
    texto = (texto or '').strip()
    if not texto:
        return None, None, ''
    prefixo = QUALIFICADORES.get(qualificador, '')
    encontro = RE_INTERVALO.fullmatch(texto)
    if encontro:
        return int(encontro['de']), int(encontro['ate']), f"{encontro['de']}–{encontro['ate']}"
    encontro = RE_DATA.fullmatch(texto) or RE_ISO.fullmatch(texto)
    if encontro:
        ano, mes, dia = int(encontro['ano']), int(encontro['mes']), int(encontro['dia'])
        if 1 <= mes <= 12:
            return ano, ano, f'{prefixo}{dia:02d}/{mes:02d}/{ano}'
        return ano, ano, f'{prefixo}{ano}'
    encontro = RE_ANO.fullmatch(texto)
    if encontro:
        ano = int(encontro['ano'])
        return ano, ano, f'{prefixo}{ano}'
    return None, None, f'{prefixo}{texto}'


def evento(pessoa: dict, tipos: tuple[str, ...]) -> dict | None:
    for actual in pessoa.get('eventos', []):
        if actual.get('tipo') in tipos:
            return actual
    return None


def anos(pessoa: dict, tipos: tuple[str, ...]) -> tuple[int | None, int | None]:
    achado = evento(pessoa, tipos)
    if not achado or not achado.get('data'):
        return None, None
    primeiro, ultimo, _ = data_lida(achado['data'], achado.get('qualificador', 'exata'))
    return primeiro, ultimo


def nascido_ha_mais_de_cem(pessoa: dict, hoje: dt.date) -> bool:
    _, ultimo = anos(pessoa, ('nascimento', 'batismo'))
    return ultimo is not None and hoje.year - ultimo >= LIMITE_VIVOS


def falecido(pessoa: dict, familia: dict, hoje: dt.date) -> bool:
    """Óbito lido, ou nascimento antigo, ou pai/mãe de quem nasceu há mais de 110 anos."""
    obito = evento(pessoa, ('óbito', 'sepultura'))
    if obito and obito.get('data'):
        return True
    if nascido_ha_mais_de_cem(pessoa, hoje):
        return True
    return any(nascido_ha_mais_de_cem(familia['pessoas'][filho], hoje)
               for filho in familia['filhos'].get(pessoa['id'], ()))


def nivel_da_fonte(fonte: dict | None) -> str | None:
    if not fonte:
        return None
    encontro = RE_NIVEL.search(fonte.get('nota', ''))
    return encontro.group(1).lower() if encontro else None


def estado(pessoa: dict, fontes: dict) -> str:
    melhor = len(NIVEIS)
    for facto in pessoa.get('eventos', []):
        nivel = nivel_da_fonte(fontes.get(facto.get('fonte')))
        if nivel in PESO:
            melhor = min(melhor, PESO[nivel])
    if melhor == 0:
        return 'documentado'
    return 'provável' if melhor == 1 else 'hipótese'


def url_da_nota(fonte: dict | None) -> str:
    encontro = RE_URL.search((fonte or {}).get('nota', ''))
    return encontro.group().rstrip('.,;') if encontro else ''


def validar(dados: dict) -> list[str]:
    """Problemas que impedem gerar uma árvore honesta."""
    problemas: list[str] = []
    pessoas = dados.get('pessoas') or []
    if not pessoas:
        problemas.append('sem pessoas')
    ids = [p.get('id') for p in pessoas]
    for identificador in ids:
        if not re.fullmatch(r'P-\d{4}', identificador or ''):
            problemas.append(f'identificador de pessoa inválido: {identificador!r}')
    if len(set(ids)) != len(ids):
        problemas.append('identificadores de pessoa repetidos')
    conhecidos = set(ids)
    for familia in dados.get('familias') or []:
        for chave in ('marido_id', 'mulher_id'):
            referencia = familia.get(chave)
            if referencia and referencia not in conhecidos:
                problemas.append(f"{familia.get('id')}: {chave} aponta para {referencia}, que não existe")
        for filho in familia.get('filhos') or []:
            if filho not in conhecidos:
                problemas.append(f"{familia.get('id')}: filho {filho} não existe")
    fontes = {fonte.get('id') for fonte in dados.get('fontes') or []}
    for pessoa in pessoas:
        for facto in pessoa.get('eventos') or []:
            if facto.get('fonte') and facto['fonte'] not in fontes:
                problemas.append(f"{pessoa.get('id')}: o facto cita a fonte {facto['fonte']}, que não está no ficheiro")
    return problemas


def modelo(dados: dict) -> dict:
    """Índices de parentesco, para não os recalcular em cada vista."""
    familia = {'pessoas': {p['id']: p for p in dados['pessoas']},
               'fontes': {f['id']: f for f in dados.get('fontes') or []},
               'pai': {}, 'mae': {}, 'filhos': {}, 'conjuges': {}, 'irmaos': {}}
    for uniao in dados.get('familias') or []:
        if uniao.get('marido_id') and uniao.get('mulher_id'):
            familia['conjuges'].setdefault(uniao['marido_id'], []).append(uniao['mulher_id'])
            familia['conjuges'].setdefault(uniao['mulher_id'], []).append(uniao['marido_id'])
        filhos = list(uniao.get('filhos') or [])
        for pai_ou_mae in (uniao.get('marido_id'), uniao.get('mulher_id')):
            if pai_ou_mae:
                familia['filhos'].setdefault(pai_ou_mae, []).extend(filhos)
        for filho in filhos:
            if uniao.get('marido_id'):
                familia['pai'][filho] = uniao['marido_id']
            if uniao.get('mulher_id'):
                familia['mae'][filho] = uniao['mulher_id']
            familia['irmaos'][filho] = [outro for outro in filhos if outro != filho]
    for chave in ('filhos', 'irmaos', 'conjuges'):
        for pessoa, lista in familia[chave].items():
            familia[chave][pessoa] = list(dict.fromkeys(lista))
    return familia


def visiveis(familia: dict, hoje: dt.date, incluir_vivos: bool = False) -> tuple[list[str], int]:
    """As pessoas que podem aparecer, por ordem de identificador, e quantas ficaram de fora."""
    ficam = []
    for identificador in sorted(familia['pessoas']):
        pessoa = familia['pessoas'][identificador]
        if incluir_vivos or falecido(pessoa, familia, hoje):
            ficam.append(identificador)
    return ficam, len(familia['pessoas']) - len(ficam)


def ascendentes(familia: dict, raiz: str, geracoes: int = GERACOES) -> dict[int, str]:
    """Numeração de Ahnentafel: 1 é a raiz, o pai é 2n, a mãe 2n+1."""
    lugares = {1: raiz}
    for geracao in range(1, geracoes + 1):
        for lugar in range(2 ** geracao, 2 ** (geracao + 1)):
            filho = lugares.get(lugar // 2)
            if not filho:
                continue
            pai = familia['pai'].get(filho) if lugar % 2 == 0 else familia['mae'].get(filho)
            if pai:
                lugares[lugar] = pai
    return lugares


def escolher_raiz(familia: dict, mostrar: list[str], pedida: str | None) -> str:
    if pedida:
        return pedida
    ordem = {identificador: posicao for posicao, identificador in enumerate(mostrar)}
    return min(mostrar, key=lambda pid: (-len(ascendentes(familia, pid)), ordem[pid]))


def nome(pessoa: dict) -> str:
    return ' '.join(parte for parte in (pessoa.get('nome'), pessoa.get('apelido')) if parte)


# --------------------------------------------------------------------------- leque

def _ponto(angulo: float, raio: float, centro_x: float, centro_y: float) -> str:
    return f'{centro_x + raio * math.cos(angulo):.1f} {centro_y + raio * math.sin(angulo):.1f}'


def _fatia(interior: float, exterior: float, a0: float, a1: float,
           centro_x: float, centro_y: float) -> str:
    largo = 1 if (a1 - a0) > math.pi + 1e-9 else 0
    return ('M ' + _ponto(a0, interior, centro_x, centro_y)
            + ' L ' + _ponto(a0, exterior, centro_x, centro_y)
            + f' A {exterior:.1f} {exterior:.1f} 0 {largo} 1 {_ponto(a1, exterior, centro_x, centro_y)}'
            + ' L ' + _ponto(a1, interior, centro_x, centro_y)
            + f' A {interior:.1f} {interior:.1f} 0 {largo} 0 ' + _ponto(a0, interior, centro_x, centro_y)
            + ' Z')


def _ramo(lugar: int, geracao: int) -> str:
    """Um lado, uma cor: a metade esquerda do leque é o pai, a direita é a mãe."""
    if geracao == 0:
        return 'rama-0'
    return 'rama-0' if (lugar - 2 ** geracao) * 2 < 2 ** geracao else 'rama-1'


def leque(familia: dict, raiz: str, mostrar: list[str], largura: int = 780) -> str:
    """O leque dos ascendentes, em SVG gerado aqui: nenhum gráfico emprestado.

    A linha de uma fatia diz o que se sabe da ligação ao filho que está uma
    geração abaixo, não da ficha da pessoa: é o assento dele que a nomeia como
    pai ou mãe, e é esse assento que tem de ser lido.
    """
    lugares = ascendentes(familia, raiz)
    raio0, passo = 54.0, 64.0
    centro_x, centro_y = largura / 2, 356.0
    pecas = [f'<svg class="leque" viewBox="0 0 {largura} 380" role="img" '
             'aria-label="Leque dos ascendentes">']
    for lugar in sorted(lugares):
        geracao = lugar.bit_length() - 1
        if geracao == 0:
            continue
        pessoa = familia['pessoas'][lugares[lugar]]
        if pessoa['id'] not in mostrar:
            continue
        largo = 2 ** geracao
        a0 = math.pi + math.pi * (lugar - largo) / largo
        a1 = math.pi + math.pi * (lugar - largo + 1) / largo
        interior = raio0 + passo * (geracao - 1)
        exterior = raio0 + passo * geracao
        ligacao = estado(familia['pessoas'][lugares[lugar // 2]], familia['fontes'])
        pecas.append(
            f'<path class="fatia {ligacao} {_ramo(lugar, geracao)}" '
            f'd="{_fatia(interior, exterior, a0, a1, centro_x, centro_y)}">'
            f'<title>{esc(nome(pessoa))} — ligação {ligacao}</title></path>')
        angulo = (a0 + a1) / 2
        raio = (interior + exterior) / 2
        espaco = 2 * math.pi * raio / largo
        limite = max(6, int(espaco / 6.4))
        texto = nome(pessoa)
        texto = texto if len(texto) <= limite else texto[:limite - 1].rstrip() + '…'
        if espaco >= 42:
            pecas.append(f'<text class="nome-no-leque" x="{centro_x + raio * math.cos(angulo):.1f}" '
                         f'y="{centro_y + raio * math.sin(angulo):.1f}">{esc(texto)}</text>')

    pessoa = familia['pessoas'][raiz]
    ficha = estado(pessoa, familia['fontes'])
    pecas.append(f'<circle class="raiz rama-0 {ficha}" cx="{centro_x:.1f}" '
                 f'cy="{centro_y:.1f}" r="{raio0:.1f}"><title>{esc(nome(pessoa))} — '
                 f'ficha {ficha}</title></circle>')
    pecas.append(f'<text class="nome-na-raiz" x="{centro_x:.1f}" y="{centro_y:.1f}">'
                 f'{esc(nome(pessoa))}</text>')
    pecas.append('</svg>')
    return '\n'.join(pecas)


ESTADOS_LEGENDA = (
    ('documentado', 'linha cheia', 'o assento foi lido na imagem.'),
    ('provável', 'linha tracejada', 'só um índice ou uma transcrição o diz.'),
    ('hipótese', 'linha pontilhada', 'só a descrição do livro, ou nada.'),
)


def legenda() -> str:
    linhas = ''.join(
        f'<li><span class="amostra {estado_}"></span><b>{estado_}</b>: {rotulo} — {texto}</li>'
        for estado_, rotulo, texto in ESTADOS_LEGENDA)
    ramos = ''.join(
        f'<li><span class="amostra rama-{indice}"></span>{rotulo}</li>'
        for indice, rotulo in enumerate(('lado do pai', 'lado da mãe')))
    return (f'<div class="legenda"><h3>Como ler as linhas</h3><ul>{linhas}</ul>'
            f'<h3>Como ler as cores</h3><ul class="ramos">{ramos}</ul>'
            '<p class="pequeno">Uma cor por ramo; a linha diz o que se sabe. Um leque bonito '
            'que esconda a diferença entre um batismo e um boato de família é um defeito.</p></div>')


# --------------------------------------------------------------------------- fichas

def _facto(familia: dict, facto: dict) -> str:
    fonte = familia['fontes'].get(facto.get('fonte'))
    nivel = nivel_da_fonte(fonte)
    _, _, data = data_lida(facto.get('data', ''), facto.get('qualificador', 'exata'))
    citacao = esc((fonte or {}).get('titulo') or 'sem fonte')
    if facto.get('pagina'):
        citacao += f"<br>{esc(facto['pagina'])}"
    estado_facto = esc(nivel or 'sem nível')
    ligacao = url_da_nota(fonte)
    if ligacao:
        citacao += (f'<br><a class="ligacao-fonte" href="{esc(ligacao)}">'
                    f'{esc(ligacao.split("//")[-1][:46])}</a>')
    return (f'<tr><th>{esc(facto.get("tipo", "").capitalize())}</th>'
            f'<td>{esc(data) or "sem data"}</td>'
            f'<td>{esc(facto.get("lugar", "")) or "sem lugar"}</td>'
            f'<td class="citacao">{citacao}<br><span class="nivel">{estado_facto}</span></td></tr>')


def _parentes(familia: dict, mostrar: list[str], chave: str, pessoa_id: str, rotulo: str) -> str:
    alvos = familia[chave].get(pessoa_id) or []      # pai e mãe são um só; o resto é lista
    if isinstance(alvos, str):
        alvos = [alvos]
    nomes = [familia['pessoas'][outro] for outro in alvos if outro in mostrar]
    if not nomes:
        return ''
    itens = ''.join(f'<li><a href="#{esc(outro["id"])}">{esc(nome(outro))}</a></li>' for outro in nomes)
    return f'<div class="parentes"><h4>{rotulo}</h4><ul>{itens}</ul></div>'


SEM_PARENTES = '<p class="vazio">Sem parentes neste ficheiro.</p>'
SEXOS = {'M': 'homem', 'F': 'mulher', 'U': 'sexo não indicado'}


def fichas(familia: dict, mostrar: list[str]) -> str:
    pecas = []
    for pessoa_id in mostrar:
        pessoa = familia['pessoas'][pessoa_id]
        estado_pessoa = estado(pessoa, familia['fontes'])
        factos = ''.join(_facto(familia, facto) for facto in pessoa.get('eventos', []))
        tabela = (f'<table class="factos"><caption>Factos</caption><thead><tr><th>Acto</th>'
                  f'<th>Data</th><th>Lugar</th><th>Citação e nível</th></tr></thead>'
                  f'<tbody>{factos}</tbody></table>' if factos
                  else '<p class="vazio">Sem factos documentados. É uma ficha sem prova.</p>')
        parentes = ''.join((
            _parentes(familia, mostrar, 'pai', pessoa_id, 'Pai'),
            _parentes(familia, mostrar, 'mae', pessoa_id, 'Mãe'),
            _parentes(familia, mostrar, 'conjuges', pessoa_id, 'Cônjuge'),
            _parentes(familia, mostrar, 'filhos', pessoa_id, 'Filhos'),
            _parentes(familia, mostrar, 'irmaos', pessoa_id, 'Irmãos'))
        ) or SEM_PARENTES
        pecas.append(
            f'<article class="ficha" id="{esc(pessoa_id)}">'
            f'<h3>{esc(nome(pessoa))} <span class="estado {ESTADOS[estado_pessoa]}">'
            f'{estado_pessoa}</span></h3>'
            f'<p class="pequeno">{esc(pessoa_id)} · {esc(SEXOS.get(pessoa.get("sexo"), "sexo não indicado"))}</p>'
            f'{tabela}<div class="parentes-linha">{parentes}</div></article>')
    return '\n'.join(pecas)


# --------------------------------------------------------------------------- linha do tempo

def ultimo_ano(pessoa: dict) -> int | None:
    """O último ano em que há um documento sobre esta pessoa."""
    anos_conhecidos = [data_lida(facto.get('data', ''), facto.get('qualificador', 'exata'))[1]
                       for facto in pessoa.get('eventos', [])]
    return max((ano for ano in anos_conhecidos if ano), default=None)


def linha_tempo(familia: dict, mostrar: list[str]) -> tuple[str, str]:
    """Devolve (html da lista de vidas, html do controlo do ano).

    A barra de quem não tem óbito conhecido acaba no último ano em que há um
    documento: uma barra até ao fim do eixo diria que a pessoa lá vivia.
    """
    nascimentos = [anos(familia['pessoas'][pid], ('nascimento', 'batismo'))[0] for pid in mostrar]
    mortes = [anos(familia['pessoas'][pid], ('óbito', 'sepultura'))[1] for pid in mostrar]
    com_data = [ano for ano in nascimentos if ano]
    if not com_data:
        return '<p class="vazio">Nenhuma pessoa desta árvore tem data de nascimento.</p>', ''
    inicio = min(com_data) - 2
    fim = max([ano for ano in mortes if ano] + com_data) + 2
    largo = max(1, fim - inicio)

    linhas, sem_data = [], []
    for pessoa_id in mostrar:
        pessoa = familia['pessoas'][pessoa_id]
        primeiro, _ = anos(pessoa, ('nascimento', 'batismo'))
        _, morte = anos(pessoa, ('óbito', 'sepultura'))
        if not primeiro:
            sem_data.append(f'<li><a href="#{esc(pessoa_id)}">{esc(nome(pessoa))}</a></li>')
            continue
        esquerda = (primeiro - inicio) / largo * 100
        direita = ((morte or ultimo_ano(pessoa) or primeiro) - inicio) / largo * 100
        largura = max(0.6, direita - esquerda)
        estado_pessoa = estado(pessoa, familia['fontes'])
        linhas.append(
            f'<li class="vida {estado_pessoa}" data-nasc="{primeiro}" '
            f'data-morte="{morte or ""}" data-nome="{esc(nome(pessoa))}">'
            f'<a class="quem" href="#{esc(pessoa_id)}">{esc(nome(pessoa))}</a>'
            f'<span class="barra barra--{estado_pessoa}" style="left:{esquerda:.2f}%;'
            f'width:{largura:.2f}%"><span></span></span>'
            f'<span class="datas">{primeiro}–{morte or "?"}</span></li>')

    controlo = (f'<div class="controlo"><label for="ano">Ano</label>'
                f'<input type="range" id="ano" min="{inicio}" max="{fim}" value="{max(com_data)}" '
                f'step="1"><output id="ano-saida">{max(com_data)}</output>'
                '<p id="quem-vivia" class="pequeno"></p></div>')
    lista = f'<ol class="vidas">{"".join(linhas)}</ol>'
    if sem_data:
        lista += ('<h3>Sem datas conhecidas</h3><p class="pequeno">Não aparecem no '
                  f'controlo do ano porque não se sabe quando viveram.</p><ul>{"".join(sem_data)}</ul>')
    return lista, controlo


# --------------------------------------------------------------------------- página

CSS = """
:root{--papel:#f8f3e8;--papel-alto:#fffdf8;--tinta:#1f1913;--tinta-fraca:#6f6252;
--azul:#1c3f6e;--lacre:#96271c;--ocre:#8a6122;--verde:#46543a;--linha:#d8cbb2;
--serif:"Iowan Old Style","Palatino Linotype","Book Antiqua",Palatino,Georgia,serif;
--sans:ui-sans-serif,system-ui,"Segoe UI",Roboto,Arial,sans-serif;
--mono:ui-monospace,Consolas,"Liberation Mono",monospace}
*{box-sizing:border-box}
body{margin:0;background:var(--papel);color:var(--tinta);font:1rem/1.55 var(--serif)}
header.cabeca{padding:1.5rem 1.2rem .9rem;border-bottom:1px solid var(--linha)}
header.cabeca h1{margin:0 0 .3rem;font-size:1.45rem}
header.cabeca p{margin:.15rem 0 0;color:var(--tinta-fraca);font-family:var(--sans);font-size:.82rem}
nav.vistas{display:flex;flex-wrap:wrap;gap:.4rem;padding:.9rem 1.2rem}
nav.vistas button{font:inherit;font-family:var(--sans);font-size:.85rem;cursor:pointer;
background:var(--papel-alto);color:var(--azul);border:1px solid var(--linha);
border-radius:2px;padding:.4rem .8rem}
nav.vistas button[aria-selected=true]{background:var(--azul);color:var(--papel-alto);border-color:var(--azul)}
main{padding:0 1.2rem 2.5rem;max-width:64rem}
section[hidden]{display:none}
h2{font-size:1.1rem;margin:1.6rem 0 .6rem}
h3{font-size:1rem;margin:0 0 .2rem}
h4{margin:0 0 .1rem;font-size:.78rem;text-transform:uppercase;letter-spacing:.04em;
color:var(--tinta-fraca);font-family:var(--sans)}
a{color:var(--azul)}
.pequeno{font-family:var(--sans);font-size:.78rem;color:var(--tinta-fraca)}
.vazio{font-family:var(--sans);font-size:.85rem;color:var(--tinta-fraca);font-style:italic}
/* leque */
.leque{width:100%;height:auto;max-width:46rem;display:block}
.fatia,.raiz{stroke:var(--tinta);stroke-width:1.4;fill-opacity:.9;stroke-linejoin:round}
.fatia.provável,.raiz.provável{stroke-dasharray:7 4}
.fatia.hipótese,.raiz.hipótese{stroke-dasharray:2 3;fill-opacity:.55}
.nome-no-leque{font:600 11px var(--sans);fill:var(--papel-alto);text-anchor:middle;
dominant-baseline:middle;pointer-events:none}
.nome-na-raiz{font:600 11px var(--sans);fill:var(--papel-alto);text-anchor:middle;
dominant-baseline:middle;pointer-events:none}
.rama-0{fill:#1c3f6e}.rama-1{fill:#96271c}
.legenda{margin-top:1rem;border-top:1px solid var(--linha);padding-top:.8rem}
.legenda ul{list-style:none;margin:0 0 .8rem;padding:0;display:flex;flex-wrap:wrap;gap:.2rem 1.4rem;
font-family:var(--sans);font-size:.82rem}
.legenda .amostra{display:inline-block;width:2.2rem;height:0;border-top:2.5px solid var(--tinta);
vertical-align:middle;margin-right:.4rem}
.legenda .amostra.provável{border-top-style:dashed}
.legenda .amostra.hipótese{border-top-style:dotted}
.legenda .amostra.rama-0,.legenda .amostra.rama-1{height:11px;border:0;border-radius:2px}
/* fichas */
.ficha{background:var(--papel-alto);border:1px solid var(--linha);border-radius:2px;
padding:.9rem 1rem;margin:0 0 .9rem}
.estado{font-family:var(--sans);font-size:.7rem;text-transform:uppercase;letter-spacing:.05em;
padding:.12rem .45rem;border-radius:2px;border:1px solid;vertical-align:middle}
.estado--documentado{color:var(--azul);border-color:var(--azul)}
.estado--provavel{color:var(--lacre);border-color:var(--lacre)}
.estado--hipotese{color:var(--ocre);border-color:var(--ocre)}
table.factos{width:100%;border-collapse:collapse;margin:.6rem 0;font-family:var(--sans);font-size:.82rem}
table.factos caption{text-align:left;font-size:.78rem;color:var(--tinta-fraca);padding-bottom:.2rem}
table.factos th,table.factos td{text-align:left;vertical-align:top;padding:.35rem .5rem;
border-top:1px solid var(--linha)}
table.factos th{font-weight:600;white-space:nowrap}
.citacao{max-width:22rem}
.citacao .nivel{font-family:var(--mono);font-size:.72rem;color:var(--tinta-fraca)}
.parentes-linha{display:flex;flex-wrap:wrap;gap:.4rem 1.6rem}
.parentes ul{list-style:none;margin:0;padding:0;font-family:var(--sans);font-size:.84rem}
/* linha do tempo */
.controlo{display:flex;flex-wrap:wrap;align-items:center;gap:.6rem;font-family:var(--sans);
font-size:.85rem;margin:.4rem 0 1rem}
.controlo input[type=range]{flex:1 1 18rem;accent-color:var(--azul)}
.controlo output{font-family:var(--mono);font-weight:700;min-width:3.4rem}
.controlo p{flex:1 0 100%;margin:0}
.vidas{list-style:none;margin:0;padding:0}
.vida{display:flex;align-items:center;gap:.6rem;padding:.18rem 0;font-family:var(--sans);font-size:.84rem}
.vida .quem{flex:0 0 12rem;color:var(--tinta);text-decoration:none;white-space:nowrap;
overflow:hidden;text-overflow:ellipsis}
.vida .barra{position:relative;flex:1 1 auto;height:.7rem;background:var(--linha);
border-radius:2px;min-width:6rem}
.vida .barra span{position:absolute;top:0;bottom:0;border-radius:2px}
.barra--documentado span{background:var(--azul)}
.barra--provavel span{background:var(--lacre);opacity:.55}
.barra--hipotese span{background:var(--ocre);opacity:.45}
.vida .datas{flex:0 0 5.5rem;text-align:right;color:var(--tinta-fraca);font-family:var(--mono);font-size:.76rem}
.vida.vivo .quem{font-weight:700;color:var(--lacre)}
footer{border-top:1px solid var(--linha);padding:1.2rem;font-family:var(--sans);
font-size:.78rem;color:var(--tinta-fraca)}
footer p{margin:.2rem 0}
@media print{nav.vistas{display:none}section[hidden]{display:block}body{background:#fff}}
"""

JS = """
const botoes = [...document.querySelectorAll('nav.vistas button')];
const vistas = [...document.querySelectorAll('main section')];
botoes.forEach(botao => botao.addEventListener('click', () => {
  botoes.forEach(outro => outro.setAttribute('aria-selected', String(outro === botao)));
  vistas.forEach(vista => { vista.hidden = vista.id !== botao.dataset.vista; });
}));
const ano = document.getElementById('ano');
if (ano) {
  const vidas = [...document.querySelectorAll('.vida')];
  const saida = document.getElementById('ano-saida');
  const quem = document.getElementById('quem-vivia');
  const lista = (nomes) => nomes.join(', ');
  const actualiza = () => {
    const valor = Number(ano.value);
    const certos = [];
    const semObito = [];
    vidas.forEach(linha => {
      const nasceu = Number(linha.dataset.nasc);
      const morreu = Number(linha.dataset.morte) || 0;
      const nascido = nasceu <= valor;
      linha.classList.toggle('vivo', nascido && (!morreu || valor <= morreu));
      if (!nascido) return;
      if (morreu && valor <= morreu) certos.push(linha.dataset.nome);
      if (!morreu) semObito.push(linha.dataset.nome);
    });
    saida.textContent = String(valor);
    const partes = [];
    if (certos.length) partes.push(`vivia${certos.length > 1 ? 'm' : ''} ${lista(certos)}`);
    if (semObito.length) {
      partes.push(`já tinha${semObito.length > 1 ? 'm' : ''} nascido, sem óbito conhecido, `
        + lista(semObito));
    }
    quem.textContent = partes.length
      ? `Em ${valor}: ${partes.join('. ')}.`
      : `Em ${valor} nenhuma das pessoas com data conhecida tinha nascido.`;
  };
  ano.addEventListener('input', actualiza);
  actualiza();
}
document.querySelectorAll('a[href^="#P-"]').forEach(ligacao => {
  ligacao.addEventListener('click', () => {
    const botao = botoes.find(b => b.dataset.vista === 'fichas');
    if (botao) botao.click();
  });
});
"""


def pagina(titulo: str, corpo: str, rodape: str) -> str:
    return f"""<!doctype html>
<html lang="pt-PT">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{esc(titulo)}: árvore de ficheiro único, gerada por tools/arvore.py, que abre sem internet.">
<title>{esc(titulo)}</title>
<style>{CSS}</style>
</head>
<body>
<header class="cabeca">
<h1>{esc(titulo)}</h1>
<p>Um ficheiro só. Abre sem internet, sem instalar nada e sem conta. O que não está provado, diz que não está.</p>
</header>
<nav class="vistas" role="tablist" aria-label="Vistas da árvore">
<button role="tab" aria-selected="true" data-vista="leque">Leque</button>
<button role="tab" aria-selected="false" data-vista="fichas">Fichas</button>
<button role="tab" aria-selected="false" data-vista="linha">Linha do tempo</button>
</nav>
<main>
{corpo}
</main>
<footer>
{rodape}
</footer>
<script>{JS}</script>
</body>
</html>
"""


def gerar(dados: dict, hoje: dt.date, raiz: str | None = None,
          incluir_vivos: bool = False) -> str:
    familia = modelo(dados)
    mostrar, omitidas = visiveis(familia, hoje, incluir_vivos)
    if not mostrar:
        raise SystemExit('Nenhuma pessoa pode ser mostrada: todas sem óbito e com menos de '
                         f'{LIMITE_VIVOS} anos. Use --incluir-vivos para as ver.')
    if raiz is not None and raiz not in familia['pessoas']:
        raise SystemExit(f'{raiz} não existe no ficheiro.')
    raiz_escolhida = escolher_raiz(familia, mostrar, raiz)
    if raiz_escolhida not in mostrar:
        raise SystemExit(f'{raiz_escolhida}: pediu essa raiz, mas a pessoa é viva ou não está no ficheiro.')

    lista_vidas, controlo = linha_tempo(familia, mostrar)
    corpo = f"""<section id="leque">
<h2>Leque dos ascendentes de {esc(nome(familia['pessoas'][raiz_escolhida]))}</h2>
{leque(familia, raiz_escolhida, mostrar)}
{legenda()}
</section>
<section id="fichas" hidden>
<h2>Fichas</h2>
<p class="pequeno">Cada facto com a sua citação e o nível que se alcançou. Um parentesco sem
documento não entra na árvore; fica na lista de pistas.</p>
{fichas(familia, mostrar)}
</section>
<section id="linha" hidden>
<h2>Linha do tempo</h2>
{controlo}
{lista_vidas}
</section>"""

    vivas = '' if incluir_vivos else (
        f'{omitidas} pessoa{"" if omitidas == 1 else "s"} viva{"" if omitidas == 1 else "s"} '
        f'não {"é mostrada" if omitidas == 1 else "são mostradas"}'
        if omitidas else 'Nenhuma pessoa ficou de fora por estar viva')
    rodape = (f'<p>{esc(vivas)}. Limite aplicado em {hoje.isoformat()}: quem não tem óbito, '
              f'nasceu há menos de {LIMITE_VIVOS} anos, ou não é pai nem mãe de quem nasceu há '
              f'mais de {LIMITE_VIVOS} anos.</p>'
              f'<p>Gerado por <code>tools/arvore.py</code> a partir do JSON da família, sem '
              f'geocodificação e sem dados inventados. Nenhum pedido externo: o CSS e o '
              f'JavaScript estão neste ficheiro.</p>'
              '<p>Um leque não é uma prova. Abra a ficha, leia a citação, e vá à imagem.</p>')
    return pagina(dados.get('titulo', 'Árvore de família').split(':')[0].strip()[:90], corpo, rodape)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description='Gera a árvore de família num único ficheiro HTML.')
    ap.add_argument('origem', type=Path, help='JSON da família (ver schemas/familia.schema.json)')
    ap.add_argument('-o', '--saida', type=Path, help='ficheiro HTML a escrever')
    ap.add_argument('--raiz', help='pessoa por onde o leque começa')
    ap.add_argument('--incluir-vivos', action='store_true', help='mostra também quem pode estar vivo')
    ap.add_argument('--hoje', type=dt.date.fromisoformat, default=None,
                    help='data de referência do limite de privacidade (AAAA-MM-DD)')
    args = ap.parse_args(argv)

    dados = json.loads(args.origem.read_text(encoding='utf-8'))
    problemas = validar(dados)
    if problemas:
        for problema in problemas:
            print(f'ERRO: {problema}', file=sys.stderr)
        return 1

    hoje = args.hoje or dt.date.today()
    texto = gerar(dados, hoje, args.raiz, args.incluir_vivos)
    destino = args.saida or args.origem.with_suffix('.html')
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(texto, encoding='utf-8', newline='\n')
    print(f'escrito {destino} ({len(texto.encode("utf-8")) / 1024:.0f} KB, '
          f'{len(dados["pessoas"])} pessoas, {len(dados.get("familias", []))} famílias)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
