"""Testes do gerador e validador de GEDCOM."""

from __future__ import annotations

import json
import re
import unittest

from comum import RAIZ

import tools.gedcom as gedcom

DADOS = json.loads((RAIZ / 'exemplos' / 'familia.json').read_text(encoding='utf-8'))


class TestesDatas(unittest.TestCase):
    def test_data_com_barras(self):
        self.assertEqual('26 NOV 1899', gedcom.data_gedcom('26/11/1899'))

    def test_data_iso(self):
        self.assertEqual('27 MAR 1875', gedcom.data_gedcom('1875-03-27'))

    def test_aproximada(self):
        self.assertEqual('ABT 1866', gedcom.data_gedcom('1866', 'aproximada'))

    def test_limites(self):
        self.assertEqual('BEF 1911', gedcom.data_gedcom('1911', 'antes'))
        self.assertEqual('AFT 1893', gedcom.data_gedcom('1893', 'depois'))

    def test_intervalo(self):
        self.assertEqual('BET 1893 AND 1895', gedcom.data_gedcom('1893-1895'))

    def test_data_invalida_falha(self):
        with self.assertRaises(ValueError):
            gedcom.data_gedcom('39 do segundo mês')

    def test_mes_invalido_falha(self):
        with self.assertRaises(ValueError):
            gedcom.data_gedcom('01/13/1900')

    def test_dia_inexistente_falha(self):
        for data in ('45/01/1900', '1900-02-31', '29/02/1900', '00/05/1880'):
            with self.subTest(data), self.assertRaises(ValueError):
                gedcom.data_gedcom(data)

    def test_ano_bissexto(self):
        self.assertEqual('29 FEB 1896', gedcom.data_gedcom('29/02/1896'))

    def test_ano_bissexto_juliano(self):
        """1500 foi bissexto no calendário juliano, em uso em Portugal até 1582."""
        self.assertEqual('29 FEB 1500', gedcom.data_gedcom('29/02/1500'))


class TestesNomes(unittest.TestCase):
    def test_nao_inventa_apelido(self):
        self.assertEqual('Maria da Conceição', gedcom._nome_gedcom({'nome': 'Maria da Conceição'}))

    def test_apelido_composto_fica_inteiro(self):
        for nome in ('João', 'João Dias Antunes'):
            with self.subTest(nome):
                self.assertEqual('João /Dias Antunes/',
                                 gedcom._nome_gedcom({'nome': nome, 'apelido': 'Dias Antunes'}))

    def test_nome_ja_com_barras(self):
        self.assertEqual('João /Ferreira/', gedcom._nome_gedcom({'nome': 'João /Ferreira/'}))


class TestesValidacao(unittest.TestCase):
    def test_exemplo_e_valido(self):
        self.assertEqual([], gedcom.validar(DADOS))

    def test_detecta_referencia_inexistente(self):
        dados = json.loads(json.dumps(DADOS))
        dados['familias'][0]['marido_id'] = 'P-9999'
        problemas = gedcom.validar(dados)
        self.assertTrue(any('inexistente' in p for p in problemas))

    def test_detecta_identificadores_repetidos(self):
        dados = json.loads(json.dumps(DADOS))
        dados['pessoas'][1]['id'] = dados['pessoas'][0]['id']
        self.assertTrue(any('repetidos' in p for p in gedcom.validar(dados)))

    def test_detecta_filho_em_duas_familias(self):
        dados = json.loads(json.dumps(DADOS))
        dados['familias'].append({'id': 'F-0003', 'marido_id': 'P-0002',
                                  'filhos': ['P-0001']})
        self.assertTrue(any('filho em' in p for p in gedcom.validar(dados)))

    def test_detecta_familia_sem_conjuges(self):
        dados = json.loads(json.dumps(DADOS))
        dados['familias'].append({'id': 'F-0004', 'filhos': []})
        self.assertTrue(any('sem nenhum cônjuge' in p for p in gedcom.validar(dados)))


class TestesGeracao(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ged = gedcom.gerar(DADOS)
        cls.linhas = cls.ged.replace('\r\n', '\n').split('\n')

    def test_estrutura_minima(self):
        self.assertTrue(self.ged.startswith('0 HEAD'))
        self.assertEqual('0 TRLR', self.linhas[-2])
        self.assertIn('1 CHAR UTF-8', self.linhas)
        self.assertIn('2 VERS 5.5.1', self.linhas)

    def test_niveis_consecutivos(self):
        anterior = 0
        for linha in self.linhas:
            if not linha.strip():
                continue
            nivel = int(linha.split(' ', 1)[0])
            self.assertLessEqual(nivel - anterior, 1, f'salto de nível em: {linha!r}')
            anterior = nivel

    def test_todas_as_referencias_estao_definidas(self):
        definidos = set(re.findall(r'^0 @([A-Za-z0-9_]+)@', self.ged, re.M))
        usados = set(re.findall(r'@([A-Za-z0-9_]+)@', self.ged))
        self.assertEqual(set(), usados - definidos, 'referência para objecto não definido')

    def test_uma_linha_por_pessoa(self):
        individuos = re.findall(r'^0 @(P[0-9]+)@ INDI', self.ged, re.M)
        self.assertEqual(len(DADOS['pessoas']), len(individuos))

    def test_nao_inventa_pai(self):
        """A família de João tem apenas mulher e filho: o gerador não pode criar um marido."""
        bloco = self.ged.split('0 @F0002@ FAM')[1].split('0 @')[0]
        self.assertIn('1 WIFE', bloco)
        self.assertNotIn('1 HUSB', bloco)
        self.assertNotIn('UNKNOWN', self.ged)

    def test_fonte_ligada_ao_batismo(self):
        self.assertIn('2 SOUR @S2@', self.ged)
        self.assertIn('3 PAGE fl. 1v', self.ged)

    def test_ficheiro_do_repositorio_esta_actualizado(self):
        actual = (RAIZ / 'exemplos' / 'familia.ged').read_text(encoding='utf-8')
        self.assertEqual(self.ged.replace(chr(13), ''), actual.replace(chr(13), ''),
                         'exemplos/familia.ged desactualizado: corra tools/gedcom.py')


if __name__ == '__main__':
    unittest.main()
