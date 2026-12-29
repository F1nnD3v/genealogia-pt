"""A árvore de ficheiro único: um ficheiro, sem rede, com os vivos de fora."""

from __future__ import annotations

import datetime as dt
import json
import re
import tempfile
import unittest
from pathlib import Path

from comum import RAIZ, carregar_json, esquema

import tools.arvore as arvore
from jsonschema import Draft202012Validator

EXEMPLO = RAIZ / 'exemplos' / 'familia.json'
COMPROMETIDO = RAIZ / 'exemplos' / 'arvore.html'
HOJE = dt.date(2026, 12, 29)
NOMES = ('Manuel Augusto Crespo', 'Luciano António Crespo', 'Maria do Carmo da Cruz',
         'João', 'Ana de Jesus')


def familia_de_teste(pessoas: list[dict] | None = None,
                     familias: list[dict] | None = None) -> dict:
    """Bento Jatobá nasceu em 1880 e não tem óbito: pelas regras, já morreu."""
    bento = {'id': 'P-0001', 'nome': 'Bento', 'apelido': 'Jatobá', 'sexo': 'M',
             'eventos': [{'tipo': 'nascimento', 'gedcom': 'BIRT', 'data': '1880-05-02',
                          'qualificador': 'exata'}]}
    return {'pessoas': [bento] + (pessoas or []), 'familias': familias or []}


class Ficheiro(unittest.TestCase):
    def test_escreve_um_ficheiro_e_so_um(self):
        with tempfile.TemporaryDirectory() as pasta:
            destino = Path(pasta) / 'arvore.html'
            self.assertEqual(0, arvore.main([str(EXEMPLO), '-o', str(destino), '--hoje', '2026-12-29']))
            self.assertEqual(['arvore.html'], sorted(p.name for p in Path(pasta).iterdir()))
            self.assertGreater(destino.stat().st_size, 4000)

    def test_abre_sem_pedir_nada_a_ninguem(self):
        texto = COMPROMETIDO.read_text(encoding='utf-8')
        self.assertNotIn('src=', texto, 'a página não pode carregar nada de fora')
        self.assertNotIn('<link', texto)
        self.assertNotIn('@import', texto)
        externas = re.findall(r'<a ([^>]*)href="(https?://[^"]+)"', texto)
        self.assertTrue(externas, 'as citações devem poder abrir-se')
        for atributos, ligacao in externas:
            with self.subTest(ligacao=ligacao):
                self.assertIn('class="ligacao-fonte"', atributos)

    def test_e_pequeno_e_repetivel(self):
        dados = carregar_json(EXEMPLO)
        self.assertEqual(arvore.gerar(dados, HOJE), arvore.gerar(dados, HOJE))
        self.assertLess(COMPROMETIDO.stat().st_size, 300_000, 'o ficheiro deve caber num email')

    def test_o_exemplo_comprometido_esta_actualizado(self):
        """O ficheiro versionado tem de ser exactamente o que o programa escreve."""
        texto = COMPROMETIDO.read_text(encoding='utf-8')
        encontro = re.search(r'Limite aplicado em (\d{4}-\d{2}-\d{2})', texto)
        self.assertIsNotNone(encontro, 'o rodapé deve datar o filtro de privacidade')
        esperado = arvore.gerar(carregar_json(EXEMPLO), dt.date.fromisoformat(encontro.group(1)))
        self.assertEqual(esperado, texto, 'corra tools/arvore.py outra vez')


class Vistas(unittest.TestCase):
    def test_as_cinco_pessoas_do_exemplo(self):
        texto = COMPROMETIDO.read_text(encoding='utf-8')
        for nome in NOMES:
            with self.subTest(nome=nome):
                self.assertIn(nome, texto)

    def test_a_legenda_nomeia_os_tres_estados(self):
        texto = COMPROMETIDO.read_text(encoding='utf-8')
        for estado_ in ('documentado', 'provável', 'hipótese'):
            with self.subTest(estado=estado_):
                self.assertIn(f'<b>{estado_}</b>', texto)

    def test_o_estado_vem_do_nivel_da_fonte(self):
        familia = arvore.modelo(carregar_json(EXEMPLO))
        estados = {pessoa: arvore.estado(familia['pessoas'][pessoa], familia['fontes'])
                   for pessoa in ('P-0001', 'P-0002', 'P-0004')}
        self.assertEqual({'P-0001': 'provável', 'P-0002': 'hipótese', 'P-0004': 'documentado'},
                         estados)

    def test_o_leque_centra_a_pessoa_escolhida(self):
        dados = carregar_json(EXEMPLO)
        familia = arvore.modelo(dados)
        lugares = arvore.ascendentes(familia, 'P-0004')
        self.assertEqual('P-0004', lugares[1])
        self.assertEqual('P-0005', lugares[3], 'a mãe é o lugar 3')
        self.assertNotIn(2, lugares, 'o pai não é nomeado no assento')

    def test_a_raiz_do_leque_troca_de_pessoa(self):
        texto = arvore.gerar(carregar_json(EXEMPLO), HOJE, raiz='P-0004')
        self.assertIn('Leque dos ascendentes de João', texto)
        self.assertIn('Ana de Jesus — ligação documentado', texto)

    def test_a_linha_do_tempo_tem_controlo_de_ano(self):
        texto = COMPROMETIDO.read_text(encoding='utf-8')
        self.assertRegex(texto, r'<input type="range" id="ano" min="\d{4}" max="\d{4}"')
        self.assertIn('data-nasc="1875"', texto)

    def test_nao_ha_mapa_porque_nao_ha_coordenadas(self):
        """A vista de mapa não existe: o esquema não guarda coordenadas."""
        esquema_familia = json.dumps(esquema('familia.schema.json'), ensure_ascii=False)
        self.assertNotRegex(esquema_familia, r'"(lat|lon|latitude|longitude|coordenadas)"')
        self.assertNotIn('vista-mapa', COMPROMETIDO.read_text(encoding='utf-8'))


class Privacidade(unittest.TestCase):
    def test_quem_esta_vivo_fica_de_fora(self):
        dados = familia_de_teste([{'id': 'P-0002', 'nome': 'Rita', 'apelido': 'Curió',
                                   'sexo': 'F', 'eventos': [
                                       {'tipo': 'nascimento', 'gedcom': 'BIRT',
                                        'data': '1990-01-09', 'qualificador': 'exata'}]}])
        texto = arvore.gerar(dados, HOJE)
        self.assertIn('Bento', texto)
        self.assertNotIn('Rita', texto)
        self.assertIn('1 pessoa viva não é mostrada', texto)
        com_vivos = arvore.gerar(dados, HOJE, incluir_vivos=True)
        self.assertIn('Rita', com_vivos)

    def test_pai_de_quem_nasceu_ha_mais_de_cem_anos_conta_como_falecido(self):
        dados = familia_de_teste([{'id': 'P-0002', 'nome': 'Rita', 'sexo': 'F', 'eventos': []}],
                                 [{'id': 'F-0001', 'mulher_id': 'P-0002', 'filhos': ['P-0001']}])
        familia = arvore.modelo(dados)
        self.assertTrue(arvore.falecido(familia['pessoas']['P-0002'], familia, HOJE))

    def test_o_rodape_diz_o_limite_e_a_data(self):
        texto = COMPROMETIDO.read_text(encoding='utf-8')
        self.assertIn(f'nasceu há menos de {arvore.LIMITE_VIVOS} anos', texto)
        self.assertRegex(texto, r'Limite aplicado em \d{4}-\d{2}-\d{2}')


class Dados(unittest.TestCase):
    def test_o_exemplo_valida_o_esquema(self):
        validador = Draft202012Validator(esquema('familia.schema.json'))
        erros = sorted(validador.iter_errors(carregar_json(EXEMPLO)), key=lambda e: list(e.path))
        self.assertEqual([], [f'{list(e.path)}: {e.message}' for e in erros])

    def test_datas_nos_formatos_do_esquema(self):
        self.assertEqual((1875, 1875, '20/03/1875'), arvore.data_lida('1875-03-20'))
        self.assertEqual((1899, 1899, '26/11/1899'), arvore.data_lida('26/11/1899'))
        self.assertEqual((1866, 1866, 'cerca de 1866'), arvore.data_lida('1866', 'aproximada'))
        self.assertEqual((1893, 1895, '1893–1895'), arvore.data_lida('1893-1895'))
        self.assertEqual((None, None, ''), arvore.data_lida(''))

    def test_referencia_a_fonte_inexistente_e_erro(self):
        dados = {'pessoas': [{'id': 'P-0001', 'nome': 'Bento', 'eventos': [
            {'tipo': 'nascimento', 'gedcom': 'BIRT', 'data': '1880', 'fonte': '99'}]}],
            'familias': []}
        self.assertTrue(any('99' in problema for problema in arvore.validar(dados)))


if __name__ == '__main__':
    unittest.main()
