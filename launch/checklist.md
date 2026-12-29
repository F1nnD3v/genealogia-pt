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

## Sítio — feito em 2026-12-29

- [x] GitHub Pages configurado para o ramo `main`, pasta `/docs`, com HTTPS forçado.
- [x] `docs/index.html` abre e o menu funciona em ecrã de 390 px.
- [x] `og:image` em URL absoluto, a apontar para `assets/social.png` (1200 × 630).
- [x] `docs/guia/genealogia-pt-guia.md` é servido como `text/markdown`, sem processamento do Jekyll
      (graças ao `.nojekyll`).
- [x] `hreflang` entre `pt-PT` e `en` a apontar para páginas existentes.
- [x] Nenhuma ligação interna quebrada (teste automático e verificação por HTTP).
- [x] Página 404 personalizada, a responder com estado 404.

## Repositório

- [x] Descrição, `homepage` e doze tópicos aplicados.
- [ ] Imagem de pré-visualização social carregada em Settings → Social preview (passo manual; não há
      API para isto).
- [ ] Licença MIT seleccionada na interface, para o badge aparecer.
- [x] `CONTRIBUTING.md` referido no README.
- [x] Modelos de issue criados (`.github/ISSUE_TEMPLATE/`).
- [x] Acção de CI activa e verde. (A primeira execução falhou por um `.ged` ignorado; ver
      [`../PROGRESS.md`](../PROGRESS.md).)

## Decisão

- [x] O autor aprovou a publicação do sítio e do repositório, em 2026-12-29.
- [ ] Os anúncios foram aprovados. Pôr o sítio no ar não é anunciar.
- [ ] A data de publicação foi escolhida, e não é a seguir a uma alteração grande sem revisão.

A última linha é a mais importante. Publicar no mesmo dia em que se mexe em 80 ficheiros é a forma
mais eficiente de descobrir um erro à frente de todos.
