"""Testes do método, dos prompts, dos casos e da competência para agentes."""

from __future__ import annotations

import re
import unittest

from comum import RAIZ, ficheiros_markdown, todas_as_fontes

MODULOS = sorted((RAIZ / 'metodo').glob('[0-9][0-9]-*.md'))
CASOS = [f for f in sorted((RAIZ / 'casos').glob('*.md')) if f.stem != 'README']
PROMPTS = sorted((RAIZ / 'prompts').glob('0*.md'))

RE_DATA_LONGA = r'em \d{1,2} de [a-zçãéíóúâêô]+ de \d{4}'
RE_DATA_ISO = r'em \d{4}-\d{2}-\d{2}'
RE_DATA_ANO = r'em \d{4}\b'
RE_DATA_BARRA = r'em \d{1,2}/\d{1,2}/\d{4}'
MARCAS_DE_LIMITE = (
    'o que falta', 'não permite concluir', 'não prova', 'em conflito', 'não se conseguiu',
    'não confirmad', 'por confirmar', 'em aberto', 'desconheço', 'não foi possível',
)


class TestesMetodo(unittest.TestCase):
    def test_existem_treze_modulos(self):
        self.assertEqual(13, len(MODULOS), [m.name for m in MODULOS])

    def test_modulos_tem_titulo_e_tamanho(self):
        for ficheiro in MODULOS:
            with self.subTest(modulo=ficheiro.name):
                texto = ficheiro.read_text(encoding='utf-8')
                self.assertTrue(texto.startswith('# '), 'o módulo deve começar por um título')
                self.assertGreater(len(texto), 2500, 'módulo demasiado curto para ser útil')

    def test_cada_modulo_tem_edicao_inglesa(self):
        ingleses = {f.stem for f in (RAIZ / 'metodo' / 'en').glob('[0-9][0-9]-*.md')}
        for ficheiro in MODULOS:
            with self.subTest(modulo=ficheiro.name):
                self.assertIn(ficheiro.stem, ingleses)

    def test_indice_lista_todos_os_modulos(self):
        indice = (RAIZ / 'metodo' / 'README.md').read_text(encoding='utf-8')
        for ficheiro in MODULOS:
            with self.subTest(modulo=ficheiro.name):
                self.assertIn(ficheiro.name, indice)

    def test_a_escala_de_niveis_esta_definida(self):
        indice = (RAIZ / 'metodo' / 'README.md').read_text(encoding='utf-8')
        for nivel in ('imagem', 'registo', 'catálogo', 'informação', 'bloqueado'):
            with self.subTest(nivel=nivel):
                self.assertIn('`' + nivel + '`', indice)

    def test_modulos_terminam_com_proximo_passo(self):
        sem_saida = []
        for ficheiro in MODULOS[:-1]:
            texto = ficheiro.read_text(encoding='utf-8').lower()
            if 'próximo passo' not in texto:
                sem_saida.append(ficheiro.name)
        self.assertEqual([], sem_saida)


class TestesPrompts(unittest.TestCase):
    def test_existem_prompts(self):
        self.assertGreaterEqual(len(PROMPTS), 6)

    def test_cada_prompt_tem_bloco_copiavel(self):
        for ficheiro in PROMPTS:
            with self.subTest(prompt=ficheiro.name):
                self.assertIn('```', ficheiro.read_text(encoding='utf-8'))

    def test_blocos_proibem_invencao(self):
        for ficheiro in PROMPTS:
            if ficheiro.name.startswith(('05', '07')):
                continue
            with self.subTest(prompt=ficheiro.name):
                texto = ficheiro.read_text(encoding='utf-8').lower()
                self.assertIn('invent', texto, 'o prompt deve proibir invenções')

    def test_arranque_completo_pede_uma_pergunta_de_cada_vez(self):
        texto = (RAIZ / 'prompts' / '02-arranque-completo.md').read_text(encoding='utf-8').lower()
        self.assertIn('uma pergunta de cada vez', texto)

    def test_arranque_completo_referencia_fontes_portuguesas(self):
        texto = (RAIZ / 'prompts' / '02-arranque-completo.md').read_text(encoding='utf-8')
        for fonte in ('Tombo.pt', 'Digitarq', 'GeneaPT', 'FamilySearch', 'Arquivo.pt', 'CRAV'):
            with self.subTest(fonte=fonte):
                self.assertIn(fonte, texto)


class TestesCasos(unittest.TestCase):
    def test_existem_seis_casos(self):
        self.assertEqual(6, len(CASOS), [c.name for c in CASOS])

    def test_caso_tem_data_de_consulta(self):
        for ficheiro in CASOS:
            with self.subTest(caso=ficheiro.name):
                texto = ficheiro.read_text(encoding='utf-8')
                tem_data = any(re.search(padrao, texto)
                               for padrao in (RE_DATA_LONGA, RE_DATA_ISO, RE_DATA_ANO, RE_DATA_BARRA))
                self.assertTrue(tem_data, 'falta a data de consulta')
                self.assertRegex(texto.lower(), r'consult|verifica', 'falta a palavra de verificação')

    def test_caso_diz_o_que_falta(self):
        for ficheiro in CASOS:
            with self.subTest(caso=ficheiro.name):
                texto = ficheiro.read_text(encoding='utf-8').lower()
                self.assertTrue(any(m in texto for m in MARCAS_DE_LIMITE),
                                'o caso deve dizer o que não ficou provado')

    def test_casos_cobrem_as_situacoes_pedidas(self):
        nomes = {c.stem for c in CASOS}
        for esperado in ('oleiros', 'lisboa', 'ilhas', 'emigrantes', 'moncao', 'sinal'):
            with self.subTest(caso=esperado):
                self.assertIn(esperado, nomes)


class TestesCompetencia(unittest.TestCase):
    def test_frontmatter_valido(self):
        texto = (RAIZ / 'skills' / 'genealogia-pt' / 'SKILL.md').read_text(encoding='utf-8')
        self.assertTrue(texto.startswith('---\n'), 'frontmatter ausente')
        bloco = texto.split('---')[1]
        nome = re.search(r'^name:\s*(\S+)$', bloco, re.M)
        descricao = re.search(r'^description:\s*(.+)$', bloco, re.M)
        self.assertIsNotNone(nome)
        self.assertIsNotNone(descricao)
        self.assertRegex(nome.group(1), r'^[a-z0-9]+(-[a-z0-9]+)*$')
        self.assertLessEqual(len(descricao.group(1)), 1024)

    def test_nome_igual_ao_directorio(self):
        pasta = RAIZ / 'skills' / 'genealogia-pt'
        texto = (pasta / 'SKILL.md').read_text(encoding='utf-8')
        nome = re.search(r'^name:\s*(\S+)$', texto.split('---')[1], re.M).group(1)
        self.assertEqual(pasta.name, nome)

    def test_referencias_da_competencia_existem(self):
        pasta = RAIZ / 'skills' / 'genealogia-pt'
        texto = (pasta / 'SKILL.md').read_text(encoding='utf-8')
        alvos = re.findall(r'\((referencias/[^)]+)\)', texto)
        self.assertTrue(alvos, 'a competência deve apontar para as referências')
        for alvo in alvos:
            with self.subTest(referencia=alvo):
                self.assertTrue((pasta / alvo).exists())

    def test_competencia_cita_fontes_reais(self):
        texto = (RAIZ / 'skills' / 'genealogia-pt' / 'referencias' / 'fontes.md').read_text(
            encoding='utf-8')
        ids = {f['id'] for f in todas_as_fontes()}
        citados = set(re.findall(r'^\| `([a-z0-9-]+)` \|', texto, re.M))
        self.assertTrue(citados, 'a tabela da competência deve citar identificadores')
        self.assertEqual(set(), citados - ids, 'a competência cita fontes que não existem')


class TestesRepositorio(unittest.TestCase):
    def test_readme_credita_o_original(self):
        for nome in ('README.md', 'README.en.md'):
            with self.subTest(ficheiro=nome):
                texto = (RAIZ / nome).read_text(encoding='utf-8')
                self.assertIn('jotage0410', texto)
                self.assertIn('MIT', texto)

    def test_licenca_preserva_o_aviso_original(self):
        texto = (RAIZ / 'LICENSE').read_text(encoding='utf-8')
        self.assertIn('jotage0410', texto)
        self.assertIn('MIT License', texto)

    def test_markdown_sem_marcadores(self):
        for ficheiro in ficheiros_markdown():
            with self.subTest(ficheiro=str(ficheiro.relative_to(RAIZ))):
                texto = ficheiro.read_text(encoding='utf-8')
                for marcador in ('TODO', 'TBD', 'FIXME', 'Lorem ipsum'):
                    self.assertNotIn(marcador, texto)

    def test_sem_emojis(self):
        padrao = re.compile('[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F]')
        problemas = [str(f.relative_to(RAIZ)) for f in ficheiros_markdown()
                     if padrao.search(f.read_text(encoding='utf-8'))]
        self.assertEqual([], problemas)

    def test_ficheiros_de_projecto(self):
        for nome in ('requirements-dev.txt', '.gitignore', 'CONTRIBUTING.md', 'PROGRESS.md'):
            with self.subTest(ficheiro=nome):
                self.assertTrue((RAIZ / nome).exists())


if __name__ == '__main__':
    unittest.main()
