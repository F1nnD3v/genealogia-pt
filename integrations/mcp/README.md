# Servidor MCP

Um servidor MCP de leitura, em Python, sem dependências. Expõe as fontes verificadas, os módulos do
método e os casos como ferramentas e recursos.

## Porque existe

Para um agente poder responder «que fontes tens para a Madeira?» sem que o utilizador cole um ficheiro
de 40 KB na conversa. Nada mais. **Não** dá acesso aos arquivos portugueses, e não finge que dá.

## Arrancar

```bash
python integrations/mcp/genealogia_pt_mcp.py
```

Fica à escuta em stdio, com mensagens JSON-RPC 2.0 delimitadas por linha.

## Registar num cliente

Claude Desktop (`claude_desktop_config.json`), Vibe (`.vibe/config.json`) ou qualquer cliente
compatível:

```json
{
  "mcpServers": {
    "genealogia-pt": {
      "command": "python",
      "args": ["/caminho/absoluto/para/genealogia-pt/integrations/mcp/genealogia_pt_mcp.py"]
    }
  }
}
```

No Windows, use `python` ou o caminho completo do interpretador. Se o cliente não encontrar o
repositório, verifique que o caminho é absoluto — o servidor resolve a raiz a partir da própria
localização.

## Ferramentas

| Ferramenta | Argumentos | Devolve |
| --- | --- | --- |
| `listar_fontes` | `regiao?`, `nivel?` | Lista com identificador, região, nível e data. |
| `obter_fonte` | `id` | Ficha completa: cobertura, pesquisa, acesso, alternativa, evidência. |
| `pesquisar_fontes` | `termo` | Fontes cujo texto contém o termo. |
| `listar_modulos` | — | Os treze módulos. |
| `obter_modulo` | `slug` | Texto completo do módulo. |
| `listar_casos` | — | Os seis casos. |
| `obter_caso` | `slug` | Texto completo do caso. |

## Recursos

| URI | Conteúdo |
| --- | --- |
| `genealogia://fontes` | Diretório completo, em JSON. |
| `genealogia://guia` | Guia de ficheiro único, em Markdown (requer `tools/build.py`). |
| `genealogia://metodo/<slug>` | Um módulo. |
| `genealogia://casos/<slug>` | Um caso. |

## Testar à mão

```bash
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' \
  '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"listar_fontes","arguments":{"regiao":"Madeira"}}}' \
  | python integrations/mcp/genealogia_pt_mcp.py
```

## Limites

- **Só leitura.** Não escreve GEDCOM nem altera ficheiros. Para gerar GEDCOM use
  `tools/gedcom.py`.
- **Sem rede.** Se quiser que um agente leia uma página que exige JavaScript, o caminho continua a
  ser o utilizador abrir a página e colar o texto.
- **Versão do protocolo.** `2025-06-18`. O servidor responde a `initialize` com as capacidades
  `tools` e `resources` e ignora notificações, como manda a especificação.
