"""Testes do método, do bloco de arranque, dos casos e da competência para agentes."""

from __future__ import annotations

import re
import unittest

from comum import RAIZ, ficheiros_markdown, todas_as_fontes

import tools.build as build

MODULOS = sorted((RAIZ / 'metodo').glob('[0-9][0-9]-*.md'))
CASOS = [f for f in sorted((RAIZ / 'casos').glob('*.md')) if f.stem != 'README']
PROTOCOLO = RAIZ / 'PROTOCOLO.md'
READMES = (RAIZ / 'README.md', RAIZ / 'README.en.md')
BLOCOS = re.compile(r'```\n(https://github\.com/TomasVSantos/genealogia-pt\n.*?)```', re.S)


def bloco(caminho) -> str:
    """O bloco que se manda, entre as crases do ficheiro."""
    encontrado = BLOCOS.search(caminho.read_text(encoding='utf-8'))
    assert encontrado, f'{caminho.name} já não tem o bloco de arranque'
    return encontrado.group(1).strip('\n')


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


class TestesBlocoDeArranque(unittest.TestCase):
    """Um bloco, e o assistente vai buscar o resto ao repositório. Não há menu."""

    ALVOS = ('AGENTS.md', 'PROTOCOLO.md', 'metodo/README.md', 'skills/genealogia-pt/SKILL.md')

    def test_nao_ha_pasta_de_prompts(self):
        self.assertFalse((RAIZ / 'prompts').exists(),
                         'a pasta prompts/ era um menu; o bloco vive no README')

    def test_cada_readme_tem_um_bloco_so(self):
        for caminho in READMES:
            with self.subTest(readme=caminho.name):
                self.assertEqual(1, len(BLOCOS.findall(caminho.read_text(encoding='utf-8'))))

    def test_o_bloco_aponta_para_ficheiros_que_existem(self):
        texto = bloco(RAIZ / 'README.md')
        for alvo in self.ALVOS:
            with self.subTest(alvo=alvo):
                self.assertIn(alvo, texto)
                self.assertTrue((RAIZ / alvo).is_file(), f'{alvo} não existe')

    def test_o_bloco_proibe_invencao_e_pede_uma_pergunta(self):
        texto = bloco(RAIZ / 'README.md').lower()
        self.assertIn('não inventes', texto)
        self.assertIn('uma pergunta de cada vez', texto)
        self.assertIn('a tua primeira resposta é uma pergunta', texto)

    def test_o_bloco_do_readme_e_o_do_modulo_00_sao_o_mesmo(self):
        """Quem cola o guia em vez do README tem de encontrar a mesma frase."""
        self.assertEqual(bloco(RAIZ / 'README.md'),
                         bloco(RAIZ / 'metodo' / '00-como-usar.md'))

    def test_o_sitio_publica_o_bloco_a_partir_do_readme(self):
        """A página Começar e o README não podem divergir: é o mesmo texto."""
        self.assertEqual(bloco(RAIZ / 'README.md'), build.bloco_de_arranque())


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


class TestesProtocolo(unittest.TestCase):
    """O protocolo é o texto canónico; a competência aponta para ele e não o repete."""

    PROTOCOLO = RAIZ / 'PROTOCOLO.md'
    COMPETENCIA = RAIZ / 'skills' / 'genealogia-pt' / 'SKILL.md'
    PERGUNTAS = ('Onde está?', 'Quem leu?', 'O que é que isto prova')
    NIVEIS = ('imagem', 'registo', 'catálogo', 'informação', 'bloqueado')

    def test_colado_sozinho_abre_com_uma_pergunta(self):
        texto = self.PROTOCOLO.read_text(encoding='utf-8').lower()
        self.assertIn('a tua primeira resposta é uma pergunta', texto)
        self.assertIn('uma pergunta de cada vez', texto)
        self.assertIn('não resumas', texto)

    def test_protocolo_e_competencia_concordam_nas_tres_perguntas(self):
        for ficheiro in (self.PROTOCOLO, self.COMPETENCIA):
            texto = ficheiro.read_text(encoding='utf-8')
            for pergunta in self.PERGUNTAS:
                with self.subTest(ficheiro=ficheiro.name, pergunta=pergunta):
                    self.assertIn(pergunta, texto, 'as duas versões divergiram')

    def test_protocolo_e_competencia_concordam_nos_cinco_niveis(self):
        for ficheiro in (self.PROTOCOLO, self.COMPETENCIA):
            texto = ficheiro.read_text(encoding='utf-8')
            for nivel in self.NIVEIS:
                with self.subTest(ficheiro=ficheiro.name, nivel=nivel):
                    self.assertIn('`' + nivel + '`', texto, 'as duas versões divergiram')

    def test_a_competencia_aponta_para_o_protocolo(self):
        self.assertIn('../../PROTOCOLO.md', self.COMPETENCIA.read_text(encoding='utf-8'))

    def test_a_tabela_de_encaminhamento_tem_os_treze_modulos(self):
        competencia = self.COMPETENCIA.read_text(encoding='utf-8')
        self.assertEqual([f'{numero:02d}' for numero in range(13)],
                         re.findall(r'^\| (\d\d) \|', competencia, re.M))
        for modulo in MODULOS:
            with self.subTest(modulo=modulo.name):
                self.assertIn(f'metodo/{modulo.name}', competencia)

    def test_a_tabela_de_encaminhamento_aponta_para_o_que_existe(self):
        competencia = self.COMPETENCIA.read_text(encoding='utf-8')
        alvos = re.findall(r'\]\(\.\./\.\./([^)#]+)\)', competencia)
        self.assertTrue(alvos, 'a tabela deve encaminhar para o método')
        for alvo in alvos:
            with self.subTest(alvo=alvo):
                self.assertTrue((RAIZ / alvo).exists(), f'{alvo} não existe')


class TestesAgentes(unittest.TestCase):
    def test_agents_md_e_curto(self):
        texto = (RAIZ / 'AGENTS.md').read_text(encoding='utf-8')
        self.assertLessEqual(len(texto.splitlines()), 15, 'AGENTS.md tem de caber em quinze linhas')

    def test_agents_md_diz_onde_estao_as_regras(self):
        texto = (RAIZ / 'AGENTS.md').read_text(encoding='utf-8')
        for alvo in ('metodo/README.md', 'PROTOCOLO.md'):
            with self.subTest(alvo=alvo):
                self.assertIn(alvo, texto)
        self.assertIn('checked', texto)
        self.assertIn('inventado', texto)


class TestesContribuicao(unittest.TestCase):
    FORMULARIO = RAIZ / '.github' / 'ISSUE_TEMPLATE' / 'fonte-nova.yml'

    def test_o_formulario_de_fonte_forca_o_que_se_leu_e_o_nivel(self):
        texto = self.FORMULARIO.read_text(encoding='utf-8')
        self.assertIn('O que conseguiu ler', texto)
        self.assertIn('Em que nível', texto)
        for campo in ('leu', 'nivel'):
            with self.subTest(campo=campo):
                bloco = texto.split(f'id: {campo}')[1].split('- type:')[0]
                self.assertIn('required: true', bloco, f'{campo} deixou de ser obrigatório')

    def test_ha_um_so_formulario_de_fonte(self):
        modelos = sorted(p.name for p in self.FORMULARIO.parent.glob('fonte-nova.*'))
        self.assertEqual(['fonte-nova.yml'], modelos, 'o modelo antigo voltou a aparecer')

    def test_a_politica_de_seguranca_da_um_caminho_privado(self):
        texto = (RAIZ / 'SECURITY.md').read_text(encoding='utf-8')
        self.assertIn('security/advisories/new', texto)
        self.assertIn('pessoa viva', texto)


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
