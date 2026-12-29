"""Testes da construção do sítio: frescura, ligações internas e guia de ficheiro único."""

from __future__ import annotations

import re
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

from comum import DOCS, RAIZ, carregar_json
from jsonschema import Draft202012Validator

import tools.build as build


class RecolherLigacoes(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ligacoes: list[str] = []
        self.recursos: list[str] = []

    def handle_starttag(self, tag, attrs):
        dados = dict(attrs)
        if tag == 'a' and 'href' in dados:
            self.ligacoes.append(dados['href'])
        if tag in ('link', 'script', 'img') and ('href' in dados or 'src' in dados):
            self.recursos.append(dados.get('href') or dados.get('src'))


def paginas_html() -> list[Path]:
    return sorted(DOCS.rglob('*.html'))


# A árvore de ficheiro único é um documento autónomo: abre de file:// e não pode
# depender do domínio do sítio, por isso não leva cartão nem ligação canónica.
AUTONOMAS = {'exemplos/arvore.html'}


def paginas_do_sitio() -> list[Path]:
    return [p for p in paginas_html() if p.relative_to(DOCS).as_posix() not in AUTONOMAS]


class TestesBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.paginas = paginas_html()

    def test_docs_esta_actualizado(self):
        """docs/ tem de ser exactamente o que o gerador produz."""
        with tempfile.TemporaryDirectory() as tmp:
            build.construir(Path(tmp))
            gerado = {p.relative_to(tmp) for p in Path(tmp).rglob('*') if p.is_file()}
            existente = {p.relative_to(DOCS) for p in DOCS.rglob('*') if p.is_file()}
            self.assertEqual(gerado, existente,
                             'ficheiros em docs/ diferentes do gerado; corra tools/build.py')
            for rel in sorted(gerado):
                with self.subTest(ficheiro=str(rel)):
                    self.assertEqual((Path(tmp) / rel).read_bytes(), (DOCS / rel).read_bytes())

    def test_existe_uma_pagina_por_modulo(self):
        for ficheiro in sorted((RAIZ / 'metodo').glob('[0-9][0-9]-*.md')):
            with self.subTest(modulo=ficheiro.name):
                self.assertTrue((DOCS / 'metodo' / (ficheiro.stem + '.html')).exists())

    def test_existe_uma_pagina_por_caso(self):
        for ficheiro in sorted((RAIZ / 'casos').glob('[a-z]*.md')):
            if ficheiro.name in ('README.md',):
                continue
            with self.subTest(caso=ficheiro.name):
                self.assertTrue((DOCS / 'casos' / (ficheiro.stem + '.html')).exists())

    def test_ligacoes_e_recursos_internos_resolvem(self):
        """Nenhuma ligação relativa pode apontar para o vazio."""
        problemas: list[str] = []
        for pagina in self.paginas:
            parser = RecolherLigacoes()
            parser.feed(pagina.read_text(encoding='utf-8'))
            for alvo in parser.ligacoes + parser.recursos:
                if not alvo or alvo.startswith(('http://', 'https://', 'mailto:', '#', 'data:')):
                    continue
                caminho = alvo.split('#')[0].split('?')[0]
                if not caminho:
                    continue
                resolvido = (pagina.parent / caminho).resolve()
                if not resolvido.exists():
                    problemas.append(f'{pagina.relative_to(DOCS)} → {alvo}')
        self.assertEqual([], problemas[:15], '\n'.join(problemas[:15]))

    def test_ligacoes_markdown_so_para_ficheiros_existentes(self):
        """Só é aceitável uma ligação .md quando é um download real."""
        problemas = []
        for pagina in self.paginas:
            for alvo in re.findall(r'href="([^"]+\.md)"', pagina.read_text(encoding='utf-8')):
                if alvo.startswith('http'):
                    continue
                if not (pagina.parent / alvo).exists():
                    problemas.append(f'{pagina.relative_to(DOCS)} → {alvo}')
        self.assertEqual([], problemas)

    def test_guia_tem_todas_as_partes(self):
        guia = (DOCS / 'guia' / 'genealogia-pt-guia.md').read_text(encoding='utf-8')
        for parte in ['Parte I', 'Parte II', 'Parte III', 'Parte IV', 'Parte V']:
            with self.subTest(parte=parte):
                self.assertIn(parte, guia)
        self.assertGreater(len(guia), 100_000, 'o guia deve ser substancial')

    def test_guia_tem_todas_as_fontes(self):
        guia = (DOCS / 'guia' / 'genealogia-pt-guia.md').read_text(encoding='utf-8')
        fontes = []
        for ficheiro in sorted((RAIZ / 'fontes').glob('*.json')):
            fontes.extend(carregar_json(ficheiro))
        for entrada in fontes:
            with self.subTest(fonte=entrada['id']):
                self.assertIn(f'`{entrada["id"]}`', guia)

    def test_home_lista_os_numeros_certos(self):
        home = (DOCS / 'index.html').read_text(encoding='utf-8')
        fontes = []
        for ficheiro in sorted((RAIZ / 'fontes').glob('*.json')):
            fontes.extend(carregar_json(ficheiro))
        self.assertIn(f'{len(fontes)} fontes', home)
        self.assertIn('Nenhum nome entra na árvore sem rasto', home)

    def test_paginas_tem_meta_e_idioma(self):
        for pagina in self.paginas:
            texto = pagina.read_text(encoding='utf-8')
            with self.subTest(pagina=str(pagina.relative_to(DOCS))):
                self.assertIn('<meta name="viewport"', texto)
                self.assertIn('<meta name="description"', texto)
                self.assertRegex(texto, r'<html lang="(pt-PT|en)"')

    def test_a_versao_canonica_de_um_indice_e_a_pasta(self):
        """Uma página, um endereço: é por ele que um cartão de partilha se identifica."""
        for pagina in paginas_do_sitio():
            with self.subTest(pagina=str(pagina.relative_to(DOCS))):
                texto = pagina.read_text(encoding='utf-8')
                canonica = re.search(r'<link rel="canonical" href="([^"]+)">', texto)
                self.assertIsNotNone(canonica, 'falta a ligação canónica')
                self.assertNotIn('index.html', canonica.group(1),
                                 'a canónica de um índice é a pasta, não o ficheiro')
                og_url = re.search(r'<meta property="og:url" content="([^"]+)">', texto)
                self.assertIsNotNone(og_url, 'falta o og:url')
                self.assertEqual(canonica.group(1), og_url.group(1), 'og:url e canonical divergem')

    def test_cada_pagina_tem_cartao_para_partilha(self):
        for pagina in paginas_do_sitio():
            with self.subTest(pagina=str(pagina.relative_to(DOCS))):
                texto = pagina.read_text(encoding='utf-8')
                self.assertIn('<meta name="twitter:card" content="summary_large_image">', texto)
                for nome, padrao in (('og:image', r'<meta property="og:image" content="([^"]+)">'),
                                     ('twitter:image', r'<meta name="twitter:image" content="([^"]+)">')):
                    imagem = re.search(padrao, texto)
                    self.assertIsNotNone(imagem, f'falta o {nome}')
                    self.assertTrue(imagem.group(1).startswith('https://'),
                                    f'{nome} tem de ser absoluto')


    def test_sem_marcadores_por_preencher(self):
        problemas: list[str] = []
        for pagina in self.paginas:
            texto = pagina.read_text(encoding='utf-8')
            for marcador in ('TODO', 'TBD', 'FIXME', 'XXX', 'Lorem ipsum'):
                if re.search(r'' + marcador + r'', texto):
                    problemas.append(f'{pagina.relative_to(DOCS)}: {marcador}')
        self.assertEqual([], problemas)


if __name__ == '__main__':
    unittest.main()
