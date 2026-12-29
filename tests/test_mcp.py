"""Testes ao servidor MCP: fala JSON-RPC por stdio e devolve dados reais."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest

from comum import RAIZ

SERVIDOR = RAIZ / 'integrations' / 'mcp' / 'genealogia_pt_mcp.py'


def conversar(pedidos: list[dict]) -> list[dict]:
    entrada = '\n'.join(json.dumps(p, ensure_ascii=False) for p in pedidos) + '\n'
    resultado = subprocess.run(
        [sys.executable, str(SERVIDOR)],
        input=entrada.encode('utf-8'),
        capture_output=True,
        timeout=60,
    )
    if resultado.returncode != 0:
        raise AssertionError(resultado.stderr.decode('utf-8', 'replace'))
    respostas = []
    for linha in resultado.stdout.decode('utf-8').splitlines():
        linha = linha.strip()
        if linha:
            respostas.append(json.loads(linha))
    return respostas


class TestesMCP(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.respostas = conversar([
            {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {}},
            {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list'},
            {'jsonrpc': '2.0', 'id': 3, 'method': 'tools/call',
             'params': {'name': 'listar_fontes', 'arguments': {'regiao': 'Madeira'}}},
            {'jsonrpc': '2.0', 'id': 4, 'method': 'tools/call',
             'params': {'name': 'obter_fonte', 'arguments': {'id': 'passaportes'}}},
            {'jsonrpc': '2.0', 'id': 5, 'method': 'resources/list'},
            {'jsonrpc': '2.0', 'id': 6, 'method': 'tools/call',
             'params': {'name': 'obter_caso', 'arguments': {'slug': 'oleiros'}}},
            {'jsonrpc': '2.0', 'id': 7, 'method': 'metodo/inexistente'},
        ])

    def resposta(self, id_pedido: int) -> dict:
        for r in self.respostas:
            if r.get('id') == id_pedido:
                return r
        self.fail(f'sem resposta para id {id_pedido}')

    def test_initialize(self):
        resultado = self.resposta(1)['result']
        self.assertEqual('genealogia-pt', resultado['serverInfo']['name'])
        self.assertIn('tools', resultado['capabilities'])
        self.assertTrue(resultado['protocolVersion'])

    def test_tools_list(self):
        ferramentas = {f['name'] for f in self.resposta(2)['result']['tools']}
        for esperada in ('listar_fontes', 'obter_fonte', 'obter_modulo', 'obter_caso'):
            with self.subTest(ferramenta=esperada):
                self.assertIn(esperada, ferramentas)

    def test_listar_fontes_filtra_por_regiao(self):
        texto = self.resposta(3)['result']['content'][0]['text']
        self.assertIn('Madeira', texto)
        self.assertNotIn('Arquivo Distrital de Beja', texto)

    def test_obter_fonte_devolve_nivel_e_evidencia(self):
        texto = self.resposta(4)['result']['content'][0]['text']
        self.assertIn('Nível de leitura', texto)
        self.assertIn('O que se verificou', texto)
        self.assertIn('passaporte', texto.lower())

    def test_resources_list(self):
        recursos = {r['uri'] for r in self.resposta(5)['result']['resources']}
        self.assertIn('genealogia://fontes', recursos)
        self.assertTrue(any(u.startswith('genealogia://metodo/') for u in recursos))

    def test_obter_caso_devolve_texto(self):
        texto = self.resposta(6)['result']['content'][0]['text']
        self.assertIn('Vale dos Pinheiros', texto)

    def test_metodo_desconhecido_da_erro(self):
        resposta = self.resposta(7)
        self.assertEqual(-32601, resposta['error']['code'])

    def test_json_invalido_nao_derruba(self):
        resultado = subprocess.run(
            [sys.executable, str(SERVIDOR)],
            input=b'isto nao e json\n{"jsonrpc":"2.0","id":9,"method":"ping"}\n',
            capture_output=True, timeout=60,
        )
        self.assertEqual(0, resultado.returncode)
        linhas = [json.loads(l) for l in resultado.stdout.decode('utf-8').splitlines() if l.strip()]
        self.assertEqual(-32700, linhas[0]['error']['code'])
        self.assertEqual({}, linhas[1]['result'])


if __name__ == '__main__':
    unittest.main()
