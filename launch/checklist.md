# Checklist antes de tornar público

Cada linha é verificável. Nenhuma é uma opinião.

## Código e conteúdo

- [ ] `python -m unittest discover -s tests` passa sem falhas.
- [ ] `python tools/build.py` corre e `docs/` fica actualizado (o teste de frescura confirma).
- [ ] `python tools/gedcom.py exemplos/familia.json` não reporta problemas.
- [ ] Nenhum ficheiro tem `TODO`, `TBD` ou texto de exemplo por substituir.
- [ ] Nenhum segredo, caminho pessoal ou credencial no repositório.
      (`git grep -n "C:\\\\Users"` e `git grep -ni "token\\|password\\|api_key"`)
- [ ] `.scratch/` e `.venv/` estão no `.gitignore` e fora do índice.

## Fontes

- [ ] Todas as entradas validam contra `schemas/fonte.schema.json`.
- [ ] Cada entrada tem `checked`, `level` e `evidence` preenchidos.
- [ ] Nenhuma data de verificação no futuro.
- [ ] As entradas `bloqueado` explicam o erro concreto, não apenas que falhou.
- [ ] `fontes/a-verificar.md` continua a existir e a dizer a verdade.

## Conteúdo editorial

- [ ] O crédito ao Genealogia Brasil, de jotage0410, está no `README.md`, no `README.en.md`, no
      `LICENSE` e na página «Sobre».
- [ ] Nenhuma imagem de arquivo é redistribuída; todas são ligadas.
- [ ] Nenhum nome de pessoa viva aparece sem consentimento.
- [ ] Nenhum caso apresenta uma hipótese como facto.
- [ ] Os anúncios não prometem resultados que o método não entrega.

## Sítio

- [ ] GitHub Pages configurado para o ramo `main`, pasta `/docs`.
- [ ] `docs/index.html` abre e o menu funciona em ecrã de 390 px.
- [ ] `og:image` aponta para `docs/assets/social.png` e a imagem existe.
- [ ] `docs/guia/genealogia-pt-guia.md` descarrega e abre num editor de texto.
- [ ] `hreflang` entre `pt-PT` e `en` aponta para páginas existentes.
- [ ] Nenhuma ligação interna quebrada (teste automático).

## Repositório

- [ ] Descrição, tópicos e imagem social carregados (ver [`metadados.md`](metadados.md)).
- [ ] Licença MIT seleccionada na interface.
- [ ] `CONTRIBUTING.md` referido no README.
- [ ] Modelos de issue criados (`.github/ISSUE_TEMPLATE/`).
- [ ] Acção de CI activa e verde no primeiro push.

## Decisão

- [ ] O autor aprovou a publicação.
- [ ] A data de publicação foi escolhida, e não é a seguir a uma alteração grande sem revisão.

A última linha é a mais importante. Publicar no mesmo dia em que se mexe em 80 ficheiros é a forma
mais eficiente de descobrir um erro à frente de todos.
