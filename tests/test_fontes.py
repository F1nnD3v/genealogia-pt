"""Os testes do diretório de fontes verificadas."""

from __future__ import annotations

import datetime as dt
import unittest

from comum import RAIZ, todas_as_fontes, esquema, carregar_json
from jsonschema import Draft202012Validator

HOJE = dt.date(2026, 12, 29)
NIVEIS = {'imagem', 'registo', 'catálogo', 'informação', 'bloqueado'}


class TestesFontes(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.fontes = todas_as_fontes()
        cls.validador = Draft202012Validator(esquema('fonte.schema.json'))

    def test_existem_fontes(self):
        self.assertGreaterEqual(len(self.fontes), 40, 'o diretório deve ter pelo menos 40 fontes')

    def test_todas_validam_o_esquema(self):
        for entrada in self.fontes:
            with self.subTest(fonte=entrada.get('id')):
                erros = sorted(self.validador.iter_errors(entrada), key=lambda e: list(e.path))
                self.assertEqual(
                    [], [f'{list(e.path)}: {e.message}' for e in erros],
                    f'{entrada.get("id")} não valida'
                )

    def test_identificadores_unicos(self):
        ids = [f['id'] for f in self.fontes]
        repetidos = {i for i in ids if ids.count(i) > 1}
        self.assertEqual(set(), repetidos)

    def test_datas_de_verificacao_plausiveis(self):
        for entrada in self.fontes:
            with self.subTest(fonte=entrada['id']):
                data = dt.date.fromisoformat(entrada['checked'])
                self.assertLessEqual(data, HOJE, 'data de verificação no futuro')
                self.assertGreaterEqual(data, dt.date(2020, 1, 1), 'data de verificação antiga')

    def test_nivel_coerente_com_o_esquema(self):
        for entrada in self.fontes:
            with self.subTest(fonte=entrada['id']):
                self.assertIn(entrada['level'], NIVEIS)

    def test_fonte_bloqueada_explica_o_erro(self):
        """Uma entrada bloqueada tem de dizer o que falhou, não apenas que falhou."""
        for entrada in self.fontes:
            if entrada['level'] != 'bloqueado':
                continue
            with self.subTest(fonte=entrada['id']):
                texto = (entrada['access'] + ' ' + entrada['evidence']).lower()
                indicios = ['erro', 'falh', 'não resolv', 'não respondeu', 'tempo', '403', 'desafio',
                            'verificação', 'manutenção', 'certificad', 'não abriu', 'não foi possível',
                            'timeout', 'dns']
                self.assertTrue(
                    any(i in texto for i in indicios),
                    f'{entrada["id"]}: entrada bloqueada sem descrição do erro'
                )

    def test_ligacoes_sao_absolutas(self):
        for entrada in self.fontes:
            with self.subTest(fonte=entrada['id']):
                self.assertTrue(entrada['url'].startswith('http'), 'url deve ser absoluto')
                for ligacao in entrada.get('links', []):
                    self.assertTrue(ligacao.startswith('http'), f'ligação relativa em {entrada["id"]}')

    def test_cada_regiao_tem_pelo_menos_uma_fonte(self):
        regioes = {f['region'] for f in self.fontes}
        for esperada in ['Portugal', 'Madeira', 'Açores', 'Lisboa', 'Porto']:
            with self.subTest(regiao=esperada):
                self.assertIn(esperada, regioes)

    def test_ha_fontes_em_todos_os_niveis_principais(self):
        niveis = {f['level'] for f in self.fontes}
        for esperado in ['imagem', 'catálogo', 'bloqueado']:
            with self.subTest(nivel=esperado):
                self.assertIn(esperado, niveis)

    def test_os_json_de_fontes_sao_listas(self):
        for ficheiro in sorted((RAIZ / 'fontes').glob('*.json')):
            with self.subTest(ficheiro=ficheiro.name):
                self.assertIsInstance(carregar_json(ficheiro), list)


if __name__ == '__main__':
    unittest.main()
