# Competência para agentes

Uma competência portátil que ensina um agente a conduzir investigação genealógica portuguesa: as
regras, os níveis de leitura, a sequência de trabalho, o directório de fontes e as ajudas de
paleografia.

Serve Claude, ChatGPT, Vibe, Cursor e qualquer agente que aceite ficheiros `SKILL.md` com
frontmatter YAML.

## O que está aqui

```
skills/genealogia-pt/
├── SKILL.md                 as regras e o modo de trabalho
└── referencias/
    ├── fontes.md            o directório em tabela, com nível de leitura
    └── paleografia.md       letras, abreviaturas, fórmulas e latim
```

## Instalar

**Claude Code / Vibe (âmbito do projecto):** copie a pasta para `.claude/skills/` ou `.vibe/skills/`.

```bash
mkdir -p .vibe/skills
cp -r skills/genealogia-pt .vibe/skills/
```

**Vibe (âmbito global):**

```bash
mkdir -p ~/.vibe/skills
cp -r skills/genealogia-pt ~/.vibe/skills/
```

**Claude.ai (projecto ou conta com competências):** carregue `SKILL.md` como instrução de projecto e
anexe os dois ficheiros de `referencias/`.

**ChatGPT:** as competências não são um formato suportado. Cole o `SKILL.md` como instrução do GPT
personalizado ou como primeira mensagem de uma conversa. É equivalente para efeitos práticos.

**Cursor, Zed, outros:** qualquer agente que leia ficheiros do repositório pode usar a pasta como
documentação de referência. Não precisa de instalação.

## Porque a competência é curta

O `SKILL.md` tem cerca de 6 KB. É deliberado: uma competência longa é lida uma vez e esquecida; uma
curta é seguida. O detalhe fica nas referências, que o agente abre quando precisa.

## O que a competência não faz

- Não abre arquivos. Se a página exige JavaScript ou sessão, o agente diz isso e pede o texto.
- Não substitui o método completo. Para o detalhe, o agente deve ler
  [`../metodo/`](../metodo/).
- Não promete registos. O comportamento esperado é dizer «não encontrei» e escrever o próximo passo.
