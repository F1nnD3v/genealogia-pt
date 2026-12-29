# Integrações

Tudo aqui é **opcional**. O método funciona colando texto numa conversa. Esta pasta é para quem
quiser ligar as fontes verificadas a um agente, sem as copiar à mão.

| O que | Para quem | Precisa de |
| --- | --- | --- |
| [MCP](mcp/) | Quem usa um cliente com suporte a MCP (Claude Desktop, Vibe, Cursor, Zed) | Python 3.10 |
| [Skill](../skills/) | Quem usa um agente que aceita competências (Claude, ChatGPT, Vibe) | Nada |

## Porque não há mais nada

Não há servidor, base de dados, autenticação nem API paga. O projeto é um repositório de texto e
dados. Um serviço a correr seria custo recorrente e um ponto de falha — exactamente o que este
projeto promete não ter.

É por isso que o caminho principal é copiar e colar, e o caminho avançado é local.

## MCP e honestidade

O servidor MCP não fala com os arquivos portugueses. Não tem, nem pode ter, acesso ao DigitArq, ao
GeneaPT ou aos visualizadores que exigem JavaScript, sessão ou verificação de segurança. O que ele
faz é servir **o diretório verificado**, com o nível de leitura e a data de cada entrada.

A consequência é deliberada: quando um agente diz «a fonte X está bloqueada», isso é informação real
do repositório, e não uma desculpa inventada. Quando precisa do assento, tem de pedir ao utilizador
que o abra.

## Contribuir com uma integração

Um cliente novo, um formato de exportação, um script de importação de GEDCOM — todos cabem. Os
requisitos:

1. Só biblioteca padrão, ou dependências declaradas e leves.
2. Nada de escrita fora de uma pasta indicada pelo utilizador.
3. Nada de contornar protecções técnicas dos arquivos.
4. Um teste em `tests/` que corra sem rede.
