#!/usr/bin/env python3
"""Gera o sítio estático em docs/ e o guia de ficheiro único.

Uso:
    python tools/build.py            # gera
    python tools/build.py --check    # verifica se docs/ está actualizado (usado nos testes)

O sítio é determinístico: correr duas vezes seguidas produz o mesmo resultado. É isso que permite ao
teste de frescura comparar o que está em docs/ com o que o gerador produz.
"""

from __future__ import annotations

import argparse
import html
import json
import posixpath
import re
import shutil
import sys
from pathlib import Path

from markdown_it import MarkdownIt

RAIZ = Path(__file__).resolve().parent.parent
DOCS = RAIZ / 'docs'
GITHUB = 'https://github.com/TomasVSantos/genealogia-pt'
BASE_URL = 'https://tomasvsantos.github.io/genealogia-pt/'
GITHUB_BLOB = GITHUB + '/blob/main/'

# Páginas de método, por ordem, com o título curto usado nas listagens.
MODULOS = [
    ('00-como-usar', 'Como usar isto com um assistente'),
    ('01-entrevista', 'Entrevista'),
    ('02-territorio', 'Território'),
    ('03-nomes', 'Nomes'),
    ('04-paleografia', 'Paleografia'),
    ('05-prova', 'Prova'),
    ('06-diario', 'Diário'),
    ('07-arvore', 'Árvore e GEDCOM'),
    ('08-privacidade', 'Privacidade'),
    ('09-bloqueios', 'Bloqueios'),
    ('10-emigrantes', 'Emigrantes'),
    ('11-ilhas', 'Ilhas'),
    ('12-roteiro', 'O primeiro passo, hoje'),
]

CASOS = [
    ('oleiros', 'Qual dos três Joões era de Vale dos Pinheiros?', 'Portugal rural'),
    ('lisboa', 'Em que dia morreu Fernando Pessoa?', 'Portugal urbano'),
    ('moncao', 'Qual dos dois Manueis de Monção?', 'Identidade ambígua'),
    ('sinal', 'Maria da Conceição já estava batizada?', 'Documento contraditório'),
    ('ilhas', 'A ilha toda numa lista de 67 nomes', 'Madeira e Açores'),
    ('emigrantes', 'O passaporte que só diz o destino', 'Emigrantes'),
]

NIVEIS = {
    'imagem': ('imagem', 'Abriu-se a página digitalizada e leu-se o texto.'),
    'registo': ('registo', 'Leu-se uma transcrição ou ficha de índice.'),
    'catálogo': ('catálogo', 'Leu-se apenas a descrição arquivística.'),
    'informação': ('informação', 'Leu-se informação institucional.'),
    'bloqueado': ('bloqueado', 'Tentou-se e não foi possível. Fica registado.'),
}

CATEGORIA_NIVEL = {
    'imagem': 'imagem',
    'registo': 'registo',
    'catálogo': 'catálogo',
    'informação': 'informação',
    'bloqueado': 'bloqueado',
}


# --------------------------------------------------------------------------- markdown

def md_renderer() -> MarkdownIt:
    md = MarkdownIt('commonmark')
    md.enable(['table', 'strikethrough'])
    return md


def titulo_de(texto: str, fallback: str) -> str:
    for linha in texto.splitlines():
        if linha.startswith('# '):
            return linha[2:].strip()
    return fallback


def reescrever_links(html_texto: str, origem_rel: str) -> str:
    """Converte .md em .html, README.md em index.html e mantém o resto."""
    def troca(m: re.Match[str]) -> str:
        href = m.group(1)
        if href.startswith(('http://', 'https://', 'mailto:', '#')):
            return m.group(0)
        caminho, _, ancora = href.partition('#')
        if not caminho:
            return m.group(0)
        if caminho.endswith('.md'):
            base, _, ficheiro = caminho.rpartition('/')
            if ficheiro == 'README.md':
                ficheiro = 'index.html'
            else:
                ficheiro = ficheiro[:-3] + '.html'
            caminho = f"{base}/{ficheiro}" if base else ficheiro
        elif caminho.endswith('/'):
            caminho = caminho + 'index.html'
        novo = caminho + ('#' + ancora if ancora else '')
        return 'href="' + novo + '"'
    return re.sub(r'href="([^"]+)"', troca, html_texto)


def render(texto: str, origem_rel: str) -> str:
    corpo = md_renderer().render(texto)
    return reescrever_links(corpo, origem_rel)


# --------------------------------------------------------------------------- páginas

def pagina(shell: str, *, titulo: str, descricao: str, corpo: str, profundidade: int,
           lang: str = 'pt-PT', locale: str = 'pt_PT') -> str:
    raiz = '../' * profundidade
    return (shell
            .replace('{{title}}', html.escape(titulo))
            .replace('{{description}}', html.escape(descricao))
            .replace('{{body}}', corpo)
            .replace('{{raiz}}', raiz)
            .replace('{{lang}}', lang)
            .replace('{{locale}}', locale)
            .replace('{{github}}', GITHUB)
            .replace('{{base}}', BASE_URL))


def linha_indice(ficheiro: str, numero: str, titulo: str, texto: str) -> str:
    """Uma entrada de índice: número, título, fio de pontos, descrição."""
    return (f'<li><a href="{html.escape(ficheiro)}">'
            f'<span class="indice__num">{html.escape(numero)}</span>'
            f'<span class="indice__titulo">{html.escape(titulo)}</span>'
            f'<span class="indice__guia" aria-hidden="true"></span>'
            f'<span class="indice__desc">{html.escape(texto)}</span></a></li>')


def ficha_caso(ficheiro: str, titulo: str, etiqueta: str) -> str:
    """Uma entrada de processo: a pergunta em cima, a etiqueta em baixo."""
    return (f'<a class="caso" href="{html.escape(ficheiro)}">'
            f'<h3>{html.escape(titulo)}</h3>'
            f'<p class="etiqueta">{html.escape(etiqueta)}</p></a>')


# --------------------------------------------------------------------------- guia

def absolutizar_links(texto: str, origem_rel: str) -> str:
    """Num guia de ficheiro único, as ligações relativas passam a apontar para o repositório."""
    def troca(m: re.Match[str]) -> str:
        alvo = m.group(1)
        if alvo.startswith(('http://', 'https://', 'mailto:', '#')):
            return m.group(0)
        caminho, _, ancora = alvo.partition('#')
        base = posixpath.dirname(origem_rel)
        resolvido = posixpath.normpath(posixpath.join(base, caminho))
        if resolvido.startswith('..'):
            return m.group(0)
        if caminho.endswith('/'):
            url = GITHUB + '/tree/main/' + resolvido.rstrip('/')
        else:
            url = GITHUB_BLOB + resolvido
        if ancora:
            url = url + '#' + ancora
        return '](' + url + ')'
    return re.sub(r']\(([^)]+)\)', troca, texto)


def guia_markdown() -> str:
    """Concatena o essencial num ficheiro único, com ligações absolutas."""
    partes: list[str] = []
    cabecalho = [
        '# Genealogia PT — guia completo',
        '',
        'Versão portátil de ficheiro único. Pode ser lida num editor de texto, impressa, ou colada numa',
        'conversa com o ChatGPT ou o Claude (em partes, porque é longa).',
        '',
        f'Repositório: {GITHUB}',
        '',
        'As ligações relativas deste guia apontam para o repositório. A versão portuguesa é a fonte de',
        'verdade.',
        '',
        '---',
        '',
    ]
    partes.append('\n'.join(cabecalho))

    ordem = [
        ('metodo/README.md', 'Parte I — O método'),
        ('metodo/00-como-usar.md', ''),
        ('metodo/01-entrevista.md', ''),
        ('metodo/02-territorio.md', ''),
        ('metodo/03-nomes.md', ''),
        ('metodo/04-paleografia.md', ''),
        ('metodo/05-prova.md', ''),
        ('metodo/06-diario.md', ''),
        ('metodo/07-arvore.md', ''),
        ('metodo/08-privacidade.md', ''),
        ('metodo/09-bloqueios.md', ''),
        ('metodo/10-emigrantes.md', ''),
        ('metodo/11-ilhas.md', ''),
        ('metodo/12-roteiro.md', ''),
        ('prompts/README.md', 'Parte II — Prompts'),
        ('prompts/01-arranque-curto.md', ''),
        ('prompts/02-arranque-completo.md', ''),
        ('prompts/03-leitura-de-assento.md', ''),
        ('prompts/04-conflito.md', ''),
        ('prompts/05-diario-e-arvore.md', ''),
        ('prompts/06-emigrantes.md', ''),
        ('prompts/07-telemovel.md', ''),
        ('casos/README.md', 'Parte III — Casos'),
        ('casos/oleiros.md', ''),
        ('casos/lisboa.md', ''),
        ('casos/moncao.md', ''),
        ('casos/sinal.md', ''),
        ('casos/ilhas.md', ''),
        ('casos/emigrantes.md', ''),
        ('exemplos/transcricao.md', 'Parte IV — Exemplos'),
        ('exemplos/diario.md', ''),
        ('exemplos/citacao.md', ''),
    ]

    for caminho, titulo in ordem:
        ficheiro = RAIZ / caminho
        if not ficheiro.exists():
            continue
        if titulo:
            partes.append(f'\n# {titulo}\n')
        texto = ficheiro.read_text(encoding='utf-8')
        texto = texto.lstrip('\ufeff')
        texto = absolutizar_links(texto, caminho)
        # O primeiro título já está no cabeçalho de parte; mantém-se para referência.
        partes.append(texto.rstrip() + '\n')
        partes.append('\n---\n')

    partes.append('\n# Parte V — Fontes verificadas\n')
    partes.append(diretorio_fontes_markdown())

    partes.append('\n---\n\nEste guia foi gerado por `tools/build.py` a partir dos ficheiros do '
                  'repositório. Se encontrar um erro, a correcção faz-se no ficheiro original.\n')
    return '\n'.join(partes)


def diretorio_fontes_markdown() -> str:
    linhas = [
        'Nível de leitura: `imagem` (leu-se a digitalização), `registo` (índice ou transcrição),',
        '`catálogo` (descrição arquivística), `informação` (página institucional), `bloqueado`',
        '(tentou-se e não foi possível).',
        '',
        '| id | Fonte | Região | Nível | Verificada |',
        '| --- | --- | --- | --- | --- |',
    ]
    for ficheiro in sorted((RAIZ / 'fontes').glob('*.json')):
        for entrada in json.loads(ficheiro.read_text(encoding='utf-8')):
            linhas.append('| `{id}` | [{name}]({url}) | {region} | `{level}` | {checked} |'.format(
                id=entrada['id'],
                name=entrada['name'].replace('|', '/'),
                url=entrada['url'],
                region=entrada['region'],
                level=entrada['level'],
                checked=entrada['checked'],
            ))
    return '\n'.join(linhas) + '\n'


# --------------------------------------------------------------------------- home

def home(shell: str, fontes: list[dict]) -> str:
    total_mod = len(MODULOS)
    lidas = sum(1 for f in fontes if f['level'] == 'imagem')
    bloqueadas = sum(1 for f in fontes if f['level'] == 'bloqueado')
    indice = ''.join(linha_indice(f'metodo/{slug}.html', slug.split('-')[0], titulo, descricao)
                     for slug, titulo, descricao in MAPA_CARDS)
    casos = ''.join(ficha_caso(f'casos/{slug}.html', titulo, etiqueta)
                    for slug, titulo, etiqueta in CASOS)
    corpo = f'''
<section class="wrap hero">
  <div class="hero__texto">
    <p class="eyebrow">Genealogia portuguesa · com ChatGPT ou Claude</p>
    <h1>Descubra a sua ascendência sem inventar um único nome.</h1>
    <p class="lead">Um método de investigação escrito para ser usado numa conversa normal com o
    ChatGPT ou o Claude. Conta gratuita, telemóvel serve. Sem chaves de API, sem terminal, sem
    custos.</p>
    <div class="acoes">
      <a class="btn" href="comecar/index.html">Começar em três minutos</a>
      <a class="btn-texto" href="prompts/01-arranque-curto.html">ou copiar o prompt</a>
    </div>
    <p class="mote">Nenhum nome entra na árvore sem rasto.</p>
  </div>
  <aside class="imprint" aria-label="O que está aqui dentro">
    <p class="etiqueta">O que está aqui dentro</p>
    <dl>
      <div><dt>módulos de método</dt><dd>{total_mod}</dd></div>
      <div><dt>fontes com data</dt><dd>{len(fontes)}</dd></div>
      <div><dt>casos reais</dt><dd>{len(CASOS)}</dd></div>
    </dl>
  </aside>
</section>

<section class="wrap seccao" aria-labelledby="problema">
  <h2 id="problema">O problema que isto resolve</h2>
  <div class="dual">
    <div>
      <h3>Os guias antigos</h3>
      <p>Partem do princípio de que o leitor sabe o que é um fundo documental, tem cartão de
      investigador e paciência para visualizadores dos anos 2000.</p>
    </div>
    <div>
      <h3>Os guias de IA</h3>
      <p>Partem do princípio de que a IA sabe onde estão os documentos. Não sabe. E quando não sabe,
      inventa uma cota com muita segurança.</p>
    </div>
  </div>
  <p class="fecho">O resultado é sempre o mesmo: uma árvore com trinta nomes, nenhuma citação, e três
  pessoas que nunca existiram. Este projeto faz o contrário — ensina o assistente a conduzir a
  investigação e a parar quando não sabe.</p>
</section>

<section class="wrap seccao" aria-labelledby="tres">
  <h2 id="tres">Em três minutos</h2>
  <ol class="passos">
    <li><h3>Abra uma conversa</h3>
      <p>No ChatGPT ou no Claude. Uma conversa por ramo: juntos, os avós paternos e os maternos
      começam a trocar pessoas.</p></li>
    <li><h3>Cole o prompt</h3>
      <p>Um bloco curto que proíbe invenções e pede uma pergunta de cada vez.</p></li>
    <li><h3>Responda a uma pergunta</h3>
      <p>Só a uma. Lugares e pessoas primeiro; as datas vêm depois, e vêm mal.</p></li>
  </ol>
  <div class="acoes">
    <a class="btn btn--lacre" href="prompts/02-arranque-completo.html">Ver o prompt completo</a>
    <a class="btn-texto" href="guia/genealogia-pt-guia.md">ou descarregar o guia em Markdown</a>
  </div>
</section>

<section class="wrap seccao" aria-labelledby="metodo">
  <h2 id="metodo">O método, módulo a módulo</h2>
  <p class="sub">Treze módulos, na ordem em que se usam — do que perguntar em casa ao ficheiro que
  não se perde.</p>
  <ol class="indice">
    {indice}
  </ol>
  <p class="mais"><a href="metodo/index.html">Índice dos módulos, com um exemplo em cada</a></p>
</section>

<section class="wrap seccao" aria-labelledby="casos">
  <h2 id="casos">Seis investigações reais</h2>
  <p class="sub">Não são exemplos ilustrativos: são o trabalho de campo que gerou o método, com as
  falhas incluídas e as datas de consulta.</p>
  <div class="casos">
    {casos}
  </div>
</section>

<section class="wrap seccao" aria-labelledby="fontes">
  <h2 id="fontes">Fontes verificadas, com nível de leitura</h2>
  <p class="sub">São {len(fontes)} fontes registadas, e cada uma diz o que cobre, como se pesquisa, o
  que impede o acesso, e <strong>o que se conseguiu ler</strong> — com data. Uma fonte bloqueada fica
  no diretório: um código 200 não prova acesso.</p>
  <dl class="numeros">
    <div><dt>fontes registadas</dt><dd>{len(fontes)}</dd></div>
    <div><dt>lidas na imagem</dt><dd>{lidas}</dd></div>
    <div><dt>bloqueadas, com data</dt><dd>{bloqueadas}</dd></div>
  </dl>
  <div class="acoes"><a class="btn btn--ghost" href="fontes/index.html">Explorar as fontes</a></div>
</section>

<section class="wrap seccao" aria-labelledby="honesto">
  <h2 id="honesto">O que este projeto não faz</h2>
  <dl class="recusa">
    <div><dt>Não promete registos</dt>
      <dd>«Não encontrei» é o que se escreve. «Não existe» exige provas que raramente existem.</dd></div>
    <div><dt>Não confia no nome</dt>
      <dd>Duas pessoas com o mesmo nome são duas pessoas até haver duas coincidências independentes,
      uma delas não sendo o nome.</dd></div>
    <div><dt>Não substitui o arquivo</dt>
      <dd>Um email bem escrito resolve o que nenhum sítio resolve. Há modelo para copiar.</dd></div>
    <div><dt>Não redistribui imagens</dt>
      <dd>Cita e liga. As condições de reprodução variam, e algumas exigem autorização.</dd></div>
  </dl>
</section>
'''
    return pagina(shell, titulo='Caderneta · genealogia portuguesa sem inventar nomes',
                  descricao='Método de investigação para descobrir a ascendência portuguesa com '
                            'ChatGPT ou Claude. Fontes verificadas, casos reais, GEDCOM, privacidade.',
                  corpo=corpo, profundidade=0)


MAPA_CARDS = [
    ('00-como-usar', 'Como usar', 'O que colar, e como não perder o fio entre sessões.'),
    ('01-entrevista', 'Entrevista', 'O que perguntar em casa antes de tocar num arquivo.'),
    ('02-territorio', 'Território', 'De «Vale dos Pinheiros» até ao livro certo.'),
    ('03-nomes', 'Nomes', 'Porque o mesmo avô aparece com quatro apelidos.'),
    ('04-paleografia', 'Paleografia', 'Como ler a letra e o que não inventar.'),
    ('05-prova', 'Prova', 'Quando dois documentos discordam.'),
    ('06-diario', 'Diário', 'Onde escrever o que falhou.'),
    ('07-arvore', 'Árvore e GEDCOM', 'Transformar isto num ficheiro que não se perde.'),
    ('08-privacidade', 'Privacidade', 'O que não se publica, e porquê.'),
    ('09-bloqueios', 'Bloqueios', 'Porque o documento existe e o sítio não abre.'),
    ('10-emigrantes', 'Emigrantes', 'Atravessar a fronteira quando o nome muda de forma.'),
    ('11-ilhas', 'Ilhas', 'Madeira e Açores: índices por nome, menos arquivos.'),
    ('12-roteiro', 'Roteiro', 'Dez passos, uma hora, um nome documentado.'),
]


# --------------------------------------------------------------------------- fontes

def pagina_fontes(shell: str, fontes: list[dict]) -> str:
    blocos = []
    ordem_nivel = {'imagem': 0, 'registo': 1, 'catálogo': 2, 'informação': 3, 'bloqueado': 4}
    for entrada in sorted(fontes, key=lambda e: (ordem_nivel.get(e['level'], 9), e['name'].lower())):
        nivel = entrada['level']
        ligacoes = ''.join(
            f'<li><a href="{html.escape(u)}" rel="noopener">{html.escape(u)}</a></li>'
            for u in entrada.get('links', [])
        )
        blocos.append(f'''
<article class="fonte" data-nivel="{nivel}" data-regiao="{html.escape(entrada['region'])}">
  <h3>{html.escape(entrada['name'])}</h3>
  <p class="meta"><span class="badge badge--{CATEGORIA_NIVEL[nivel]}">{nivel}</span>
  · {html.escape(entrada['region'])} · {html.escape(entrada['category'])}
  · verificada em {entrada['checked']} · <code>{entrada['id']}</code></p>
  <dl>
    <dt>Cobertura</dt><dd>{html.escape(entrada['coverage'])}</dd>
    <dt>Como pesquisar</dt><dd>{html.escape(entrada['search'])}</dd>
    <dt>Acesso</dt><dd>{html.escape(entrada['access'])}</dd>
    <dt>API</dt><dd>{html.escape(entrada['api'])}</dd>
    <dt>Se falhar</dt><dd>{html.escape(entrada['fallback'])}</dd>
    <dt>O que se verificou</dt><dd>{html.escape(entrada['evidence'])}</dd>
  </dl>
  <p class="pequeno"><a href="{html.escape(entrada['url'])}" rel="noopener">{html.escape(entrada['url'])}</a></p>
  {f'<ul class="pequeno">{ligacoes}</ul>' if ligacoes else ''}
</article>''')

    contagem = {n: sum(1 for f in fontes if f['level'] == n) for n in NIVEIS}
    botoes = [f'<button data-filtro="todas" aria-pressed="true">Todas ({len(fontes)})</button>']
    for nivel, (_, descricao) in NIVEIS.items():
        botoes.append(f'<button data-filtro="{nivel}" aria-pressed="false" '
                      f'title="{html.escape(descricao)}">{nivel} ({contagem[nivel]})</button>')

    corpo = f'''
<section class="wrap doc doc--largo">
  <p class="breadcrumb"><a href="../index.html">Início</a> › Fontes</p>
  <h1>Fontes</h1>
  <p>{len(fontes)} entradas verificadas. Nenhuma é apenas uma ligação: cada uma diz o que cobre, como se
  pesquisa, o que impede o acesso, o que fazer quando falha, e o que se conseguiu ler na data da
  verificação.</p>

  <div class="aviso"><strong>Um código 200 não prova acesso.</strong> Em Dezembro de 2026, várias
  fichas do DigitArq devolveram apenas «A atualizar dados». Isso está registado como
  <code>bloqueado</code>, com data, em vez de ser escondido.</div>

  <div class="filtros" role="group" aria-label="Filtrar fontes por nível de leitura">
    {''.join(botoes)}
  </div>
  <p class="pequeno">A mostrar <span id="contador-fontes">{len(fontes)}</span> fontes.</p>

  {''.join(blocos)}

  <h2>Como acrescentar uma fonte</h2>
  <p>Escolha o ficheiro em <code>fontes/</code>, preencha todos os campos do esquema
  <code>fontes/../schemas/fonte.schema.json</code>, verifique de facto, e descreva em
  <code>evidence</code> o que viu, com nomes e datas. Se não conseguiu entrar, use
  <code>level: "bloqueado"</code> e o erro exacto. Corra os testes antes de propor a alteração.</p>
</section>
'''
    return pagina(shell, titulo='Fontes verificadas · Caderneta',
                  descricao='49 fontes portuguesas verificadas com nível de leitura: Torre do Tombo, '
                            'DigitArq, GeneaPT, Tombo.pt, arquivos distritais, ilhas, emigração.',
                  corpo=corpo, profundidade=1)


# --------------------------------------------------------------------------- outras páginas

def pagina_comecar(shell: str) -> str:
    corpo = '''
<section class="wrap doc narrow">
  <p class="breadcrumb"><a href="../index.html">Início</a> › Começar</p>
  <h1>Começar em três minutos</h1>
  <p>Sem chaves de API, sem terminal, sem instalar nada. Uma conta gratuita do ChatGPT ou do Claude
  chega, e o telemóvel também.</p>

  <h2>1. Abra uma conversa nova</h2>
  <p>Uma por linha de família. Se estiver a fazer os avós paternos e os maternos, use duas conversas:
  as conversas longas começam a confundir pessoas com o mesmo nome.</p>

  <h2>2. Cole o prompt de arranque</h2>
  <p>Este bloco diz ao assistente que fontes portuguesas existem, proíbe-o de inventar referências, e
  obriga-o a fazer uma pergunta de cada vez.</p>
  <div class="promptbox">
    <button class="copiar" data-copiar="#prompt-curto">Copiar</button>
    <pre id="prompt-curto">Ajuda-me a investigar a minha família portuguesa. Regras, sem excepção:

1. Uma pergunta de cada vez, e espera pela minha resposta.
2. Nunca inventes referências: cotas, números de assento, fólios, livros ou endereços. Se não souberes, diz «não sei».
3. Se não conseguires abrir uma ligação, diz isso e pede-me o texto da página. Não descrevas o que não abriste.
4. Marca cada afirmação: documentado (com citação) / provável / hipótese / descartado.
5. Não concluas que duas pessoas são a mesma por terem o mesmo nome. Pede duas coincidências independentes, uma delas não sendo o nome.
6. Distingue nascimento de batismo e data lida de data calculada.
7. No fim de cada resposta, escreve:
   Diário: data | ramo | o que se procurou | onde | nível | resultado | próximo passo
   Próxima pergunta: ...
8. Privacidade: evita dados de pessoas vivas.

Fontes portuguesas que existem e que podes usar quando eu as abrir: Tombo.pt (mapa dos livros paroquiais), Digitarq (catálogo dos arquivos, com cotas e imagens), GeneaPT (índice de assentos), FamilySearch (microfilmes), Arquivo.pt (páginas preservadas), CRAV (pedidos de reprodução). Na Madeira: Travessa e DRABL. Nos Açores: arquivos.azores.gov.pt.

Começa por me perguntar o nome e a terra da pessoa mais antiga de quem tenho memória.</pre>
  </div>

  <h2>3. Responda a uma pergunta</h2>
  <p>Só a uma. Comece pelo lugar e pelas pessoas: «a minha avó era de Oleiros, a mãe dela chamava-se
  Ana de Jesus». As datas vêm depois, e vêm mal — quase ninguém se lembra do ano, e quem se lembra
  costuma errar dois ou três.</p>

  <h2>Depois disso</h2>
  <p>Siga o <a href="../metodo/12-roteiro.html">roteiro da primeira hora</a>: dez passos, uma hora, e
  no fim tem um nome documentado e um próximo passo escrito. Se quiser o método completo antes de
  começar, o <a href="../metodo/index.html">método</a> tem treze módulos.</p>

  <h2>Se preferir colar uma ligação</h2>
  <p>Alguns assistentes leem um endereço e resumem-no. Cole o do guia e peça a leitura:</p>
  <div class="promptbox">
    <button class="copiar" data-copiar="#prompt-ligacao">Copiar</button>
    <pre id="prompt-ligacao">Lê este documento e usa-o como método para a minha investigação:

https://tomasvsantos.github.io/genealogia-pt/guia/genealogia-pt-guia.md

Depois de o leres, diz-me em três linhas o que entendeste, e faz-me a primeira pergunta. Uma pergunta de cada vez. Não inventes referências de arquivo: se não estiveres certo, diz que não sabes.</pre>
  </div>
  <p class="pequeno">Se o assistente disser que não consegue abrir ligações, o caminho é descarregar o
  guia e colar por partes. Ver <a href="../prompts/08-colar-a-ligacao.html">colar a ligação</a>.</p>

  <h2>Se a conta não aceitar mensagens longas</h2>
  <p>Use o <a href="../prompts/01-arranque-curto.html">prompt curto</a>. Há também uma versão para
  <a href="../prompts/07-telemovel.html">telemóvel</a>, e uma linha única que funciona em qualquer
  sítio:</p>
  <blockquote><p>Faz-me perguntas, uma de cada vez, para reconstruir a minha família portuguesa. Não
  inventes registos nem ligações. Para cada facto, diz se é documentado, provável ou hipótese.</p></blockquote>
</section>
'''
    return pagina(shell, titulo='Começar · Caderneta',
                  descricao='Comece a investigar a sua família portuguesa em três minutos, com um '
                            'prompt para colar no ChatGPT ou no Claude.',
                  corpo=corpo, profundidade=1)


def pagina_guia(shell: str, caracteres: int) -> str:
    milhares = f'{caracteres // 1000:.0f} mil'
    corpo = f'''
<section class="wrap doc narrow">
  <p class="breadcrumb"><a href="../index.html">Início</a> › Guia</p>
  <h1>Guia completo, num ficheiro</h1>
  <p>Todo o método, os prompts, os casos, os exemplos e o diretório de fontes num único ficheiro
  Markdown. Serve para ler sem rede, imprimir, guardar, ou colar numa conversa em partes.</p>

  <div class="acoes">
    <a class="btn" href="genealogia-pt-guia.md" download>Descarregar o Markdown</a>
    <a class="btn btn--ghost" href="genealogia-pt-guia.html">Ler no navegador</a>
  </div>

  <h2>Para que serve</h2>
  <ul>
    <li><strong>Sem rede.</strong> Markdown abre em qualquer editor de texto, inclusive no telemóvel.</li>
    <li><strong>Sem depender de um modelo.</strong> O texto é o mesmo, seja qual for o assistente.</li>
    <li><strong>Como contexto.</strong> Pode colar secções no início de uma conversa, quando o
      assistente precisa de saber o método.</li>
  </ul>

  <h2>Como colar numa conversa</h2>
  <p>O ficheiro tem cerca de {milhares} caracteres. Cole por partes, nesta ordem, dizendo sempre o que
  está a colar:</p>
  <ol>
    <li>«Vou colar-te a parte I do método. Lê-a e confirma em duas linhas.»</li>
    <li>«Agora a parte II, os prompts. Aplica o de arranque.»</li>
    <li>«Agora a parte V, as fontes. Usa só estas quando citares arquivos.»</li>
  </ol>

  <div class="aviso"><strong>Um aviso honesto.</strong> Colar um guia não torna um assistente capaz de
  abrir arquivos que exigem JavaScript ou sessão. O que o guia faz é impedi-lo de inventar quando não
  consegue abrir. Essa é a parte que interessa.</div>

  <h2>O que está lá dentro</h2>
  <ul>
    <li>Parte I — O método, treze módulos.</li>
    <li>Parte II — Os sete prompts.</li>
    <li>Parte III — Os seis casos.</li>
    <li>Parte IV — Exemplos: transcrição, diário, citação.</li>
    <li>Parte V — Tabela das 49 fontes verificadas, com nível e data.</li>
  </ul>
</section>
'''
    return pagina(shell, titulo='Guia completo · Caderneta',
                  descricao='Descarregue todo o método, prompts, casos e fontes num único ficheiro '
                            'Markdown autónomo.',
                  corpo=corpo, profundidade=1)


def pagina_sobre(shell: str, fontes: list[dict]) -> str:
    corpo = f'''
<section class="wrap doc narrow">
  <p class="breadcrumb"><a href="../index.html">Início</a> › Sobre</p>
  <h1>Sobre, crédito e licença</h1>

  <h2>O que é isto</h2>
  <p>Um método de investigação genealógica portuguesa, escrito para ser usado dentro de uma conversa
  com o ChatGPT ou o Claude. O produto não é o código: é o método verificado — o que procurar, em que
  ordem, e como não concluir o que os documentos não sustentam.</p>

  <h2>Crédito</h2>
  <p>Inspirado no <a href="https://github.com/jotage0410/genealogia-brasil">Genealogia Brasil</a>, de
  <strong>jotage0410</strong>, publicado sob licença MIT. A estrutura de trabalho — entrevistar uma
  pessoa de cada vez, separar prova de hipótese, registar o que falhou — vem de lá, e o crédito é
  dele. O texto português é escrito de novo e trata fontes portuguesas.</p>

  <h2>Licença</h2>
  <p>Código e texto sob licença MIT. Ver o ficheiro <code>LICENSE</code> no repositório. As imagens de
  arquivo citadas pertencem aos respectivos detentores e <strong>não</strong> são redistribuídas: são
  citadas e ligadas, porque as condições de reprodução variam e algumas exigem autorização.</p>

  <h2>Estado</h2>
  <p>O que está verificado tem data. O que não está, está dito. Em {fontes[0]["checked"] if fontes else "2026"},
  o diretório tem {len(fontes)} entradas, e falta verificar os arquivos diocesanos, os destinos de
  emigração, os fundos notariais e a imprensa local — a lista de pistas está em
  <code>fontes/a-verificar.md</code>.</p>

  <h2>Como contribuir</h2>
  <p>Fontes verificadas, casos novos, traduções e revisão de paleografia são bem-vindos. Se sabe mais
  do que este documento sobre um arquivo, essa é a contribuição mais valiosa que pode dar.</p>

  <h2>Contacto</h2>
  <p>Correcções e remoções: abra uma issue no <a href="{GITHUB}">repositório</a>. Um projeto de
  genealogia que não tem forma de ser corrigido não é um projeto comunitário.</p>
</section>
'''
    return pagina(shell, titulo='Sobre · Caderneta',
                  descricao='Crédito, licença e estado do projeto Genealogia PT.',
                  corpo=corpo, profundidade=1)


def pagina_en_home(shell: str, fontes: list[dict]) -> str:
    corpo = f'''
<section class="wrap hero">
  <div class="hero__texto">
    <p class="eyebrow">Portuguese genealogy · with ChatGPT or Claude</p>
    <h1>Trace your Portuguese ancestry without inventing a single name.</h1>
    <p class="lead">A research method written to be used inside an ordinary chat with ChatGPT or
    Claude. Free accounts and phones included. No API keys, no terminal, no recurring cost.</p>
    <div class="acoes">
      <a class="btn" href="../prompts/02-arranque-completo.html">The starter prompt</a>
      <a class="btn-texto" href="../index.html">Read it in Portuguese</a>
    </div>
    <p class="mote">No name enters the tree without a trail.</p>
  </div>
  <aside class="imprint" aria-label="What is in here">
    <p class="etiqueta">What is in here</p>
    <dl>
      <div><dt>method modules</dt><dd>{len(MODULOS)}</dd></div>
      <div><dt>sources with a date</dt><dd>{len(fontes)}</dd></div>
      <div><dt>real cases</dt><dd>{len(CASOS)}</dd></div>
    </dl>
  </aside>
</section>

<section class="wrap seccao" aria-labelledby="what">
  <h2 id="what">What this is</h2>
  <p class="sub">Most Portuguese genealogy guides assume you have a reader's card and enjoy viewers
  built in 2007. Most AI genealogy guides assume the model knows where the documents are. Neither is
  true. This project teaches the assistant to run the investigation and to stop when it does not
  know.</p>
  <div class="aviso"><strong>English editions are working editions.</strong> The Portuguese pages are
  the source of truth. Where the two disagree, the Portuguese wins.</div>
</section>

<section class="wrap seccao" aria-labelledby="read">
  <h2 id="read">Three modules to start with</h2>
  <ol class="indice">
    {linha_indice('../metodo/en/01-entrevista.html', '01', 'Interview',
                  'What to ask at home before touching an archive.')}
    {linha_indice('../metodo/en/02-territorio.html', '02', 'Territory',
                  'From a hamlet name to the right book.')}
    {linha_indice('../metodo/en/05-prova.html', '05', 'Evidence',
                  'When two documents disagree.')}
  </ol>
  <p class="mais"><a href="../metodo/en/index.html">All thirteen modules</a></p>
</section>
'''
    return pagina(shell, titulo='Caderneta · Portuguese genealogy without invented names',
                  descricao='A method for tracing Portuguese ancestry with ChatGPT or Claude. '
                            'Verified sources, real cases, GEDCOM, privacy.',
                  corpo=corpo, profundidade=1, lang='en', locale='en_GB')


# --------------------------------------------------------------------------- build

def escrever(caminho: Path, texto: str) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(texto, encoding='utf-8', newline='\n')


def recolher_fontes() -> list[dict]:
    fontes: list[dict] = []
    for ficheiro in sorted((RAIZ / 'fontes').glob('*.json')):
        fontes.extend(json.loads(ficheiro.read_text(encoding='utf-8')))
    return fontes


def construir(destino: Path = DOCS) -> dict:
    shell = (RAIZ / 'tools' / 'templates' / 'base.html').read_text(encoding='utf-8')
    fontes = recolher_fontes()
    gerados: list[Path] = []

    def emit(rel: str, texto: str) -> None:
        caminho = destino / rel
        # A versão canónica de uma página de índice é a pasta, com barra. É essa
        # que se partilha, e é por essa que um cartão de rede social se identifica:
        # apontar para index.html dá três endereços à mesma página.
        absoluto = BASE_URL + (rel[:-len('index.html')] if rel.endswith('index.html') else rel)
        escrever(caminho, texto.replace('{{absolute}}', absoluto))
        gerados.append(caminho)

    if destino.exists():
        shutil.rmtree(destino)
    destino.mkdir(parents=True)

    # assets
    for nome in ('style.css', 'app.js', 'marca.svg', 'social.png'):
        origem = RAIZ / 'tools' / 'assets' / nome
        if not origem.exists():
            raise FileNotFoundError(f'falta o asset tools/assets/{nome}')
        (destino / 'assets').mkdir(parents=True, exist_ok=True)
        shutil.copy2(origem, destino / 'assets' / nome)
        gerados.append(destino / 'assets' / nome)

    # páginas de markdown, mantendo a estrutura de directorias
    fontes_md = [
        'metodo/README.md', 'metodo/en/README.md',
        'prompts/README.md', 'casos/README.md', 'exemplos/README.md', 'fontes/README.md',
        'fontes/a-verificar.md', 'CONTRIBUTING.md',
        'metodo/en/00-como-usar.md', 'metodo/en/01-entrevista.md', 'metodo/en/02-territorio.md',
        'metodo/en/03-nomes.md', 'metodo/en/04-paleografia.md', 'metodo/en/05-prova.md',
        'metodo/en/06-diario.md', 'metodo/en/07-arvore.md', 'metodo/en/08-privacidade.md',
        'metodo/en/09-bloqueios.md', 'metodo/en/10-emigrantes.md', 'metodo/en/11-ilhas.md',
        'metodo/en/12-roteiro.md',
    ]
    fontes_md += [f'metodo/{slug}.md' for slug, _ in MODULOS]
    fontes_md += sorted(str(p.relative_to(RAIZ)).replace('\\', '/')
                        for p in (RAIZ / 'prompts').glob('[0-9]*.md'))
    fontes_md += [f'casos/{slug}.md' for slug, _, _ in CASOS]
    fontes_md += ['exemplos/transcricao.md', 'exemplos/diario.md', 'exemplos/citacao.md']
    fontes_md += ['integrations/README.md', 'integrations/mcp/README.md', 'skills/README.md',
                  'skills/genealogia-pt/SKILL.md',
                  'skills/genealogia-pt/referencias/fontes.md',
                  'skills/genealogia-pt/referencias/paleografia.md']

    for rel in dict.fromkeys(fontes_md):
        ficheiro = RAIZ / rel
        if not ficheiro.exists():
            print(f'aviso: falta {rel}', file=sys.stderr)
            continue
        texto = ficheiro.read_text(encoding='utf-8')
        titulo = titulo_de(texto, ficheiro.stem)
        corpo = render(texto, rel)
        profundidade = rel.count('/')
        if rel.startswith('metodo/en/'):
            lang, locale = 'en', 'en_GB'
        else:
            lang, locale = 'pt-PT', 'pt_PT'
        saida = rel[:-3] + '.html'
        if saida.endswith('README.html'):
            saida = saida.replace('README.html', 'index.html')
        emit(saida, pagina(shell, titulo=titulo + ' · Caderneta',
                           descricao=f'{titulo} — método de genealogia portuguesa.',
                           corpo=f'<section class="wrap doc">{corpo}</section>',
                           profundidade=profundidade, lang=lang, locale=locale))

    # páginas próprias
    emit('index.html', home(shell, fontes))
    emit('comecar/index.html', pagina_comecar(shell))
    guia = guia_markdown()
    emit('guia/index.html', pagina_guia(shell, len(guia)))
    emit('sobre/index.html', pagina_sobre(shell, fontes))
    emit('fontes/index.html', pagina_fontes(shell, fontes))
    emit('en/index.html', pagina_en_home(shell, fontes))

    # ficheiros estáticos descarregáveis (esquemas, dados, licença)
    estaticos = [
        *[(f, 'schemas/' + f.name) for f in sorted((RAIZ / 'schemas').glob('*.json'))],
        *[(f, 'fontes/' + f.name) for f in sorted((RAIZ / 'fontes').glob('*.json'))],
        *[(f, 'exemplos/' + f.name) for f in sorted((RAIZ / 'exemplos').glob('*.json'))],
        *[(f, 'exemplos/' + f.name) for f in sorted((RAIZ / 'exemplos').glob('*.ged'))],
        *[(f, 'exemplos/' + f.name) for f in sorted((RAIZ / 'exemplos').glob('*.html'))],
        (RAIZ / 'LICENSE', 'LICENSE'),
        (RAIZ / 'tools' / 'assets' / 'nojekyll', '.nojekyll'),
    ]
    for origem, rel in estaticos:
        if not origem.exists():
            raise FileNotFoundError(
                f'falta o ficheiro estático {origem.relative_to(RAIZ)}: o sítio publicado teria '
                f'uma ligação morta para {rel}')
        destino_ficheiro = destino / rel
        destino_ficheiro.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(origem, destino_ficheiro)
        gerados.append(destino_ficheiro)

    emit('404.html', pagina(
        shell,
        titulo='Página não encontrada · Caderneta',
        descricao='Esta página não existe. Volte ao início ou procure nas fontes verificadas.',
        corpo='<section class="wrap doc narrow"><h1>Esta página não existe</h1>'
              '<p>Pode ter mudado de endereço, ou nunca ter existido. Nada aqui é inventado, '
              'incluindo esta página.</p>'
              '<div class="acoes"><a class="btn" href="' + BASE_URL + '">Voltar ao início</a>'
              '<a class="btn btn--ghost" href="' + BASE_URL + 'fontes/">Ver as fontes</a></div>'
              '</section>',
        profundidade=0))

    # guia de ficheiro único
    emit('guia/genealogia-pt-guia.md', guia)
    emit('guia/genealogia-pt-guia.html',
         pagina(shell, titulo='Guia completo · Caderneta',
                descricao='Guia completo de genealogia portuguesa num ficheiro.',
                corpo='<section class="wrap doc">' + render(guia, 'guia.md') + '</section>',
                profundidade=1))

    return {'ficheiros': len(gerados), 'fontes': len(fontes), 'guia_chars': len(guia)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true',
                        help='falha se docs/ não corresponder ao gerado')
    args = parser.parse_args(argv)

    if not args.check:
        info = construir()
        print(f"docs/: {info['ficheiros']} ficheiros, {info['fontes']} fontes, "
              f"guia com {info['guia_chars']} caracteres")
        return 0

    # modo verificação: gera para um sítio temporário e compara
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        construir(Path(tmp))
        temporario = Path(tmp)
        problemas = []
        for ficheiro in sorted(temporario.rglob('*')):
            if ficheiro.is_dir():
                continue
            rel = ficheiro.relative_to(temporario)
            actual = DOCS / rel
            if not actual.exists():
                problemas.append(f'falta em docs/: {rel}')
            elif actual.read_bytes() != ficheiro.read_bytes():
                problemas.append(f'desactualizado: {rel}')
        if DOCS.exists():
            for ficheiro in DOCS.rglob('*'):
                if ficheiro.is_file() and not (temporario / ficheiro.relative_to(DOCS)).exists():
                    problemas.append(f'a mais em docs/: {ficheiro.relative_to(DOCS)}')
    if problemas:
        for p in problemas[:20]:
            print(f'ERRO: {p}', file=sys.stderr)
        print('corra `python tools/build.py` para regenerar', file=sys.stderr)
        return 1
    print('docs/ está actualizado')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
