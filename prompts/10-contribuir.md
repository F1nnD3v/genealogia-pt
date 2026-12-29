# Transformar uma descoberta em ficha de fonte

O bloco que pega no que apareceu na conversa e o transforma numa entrada do directório — sem nada da
família de quem pesquisou. É o passo que faz o repositório crescer, e o único que exige permissão
explícita antes de algo sair do computador.

Serve também para o caso inverso: a fonte está no directório mas o endereço mudou, ou o nível que lá
está é outro. Nessa altura a ficha não entra em duplicado; corrige-se a que existe.

---

```
Apareceu nesta investigação uma fonte que serve a outras famílias. Ajuda-me a transformá-la numa
ficha do directório, e não mandes nada para lado nenhum sem eu dizer.

## 1. Veja se já existe

A fonte pode estar em `fontes/` com outro nome, ou pode ser a mesma instituição noutro endereço. Se
estiver, não escreva uma ficha nova: diga qual é e o que mudou — endereço, âmbito, nível.

## 2. Escreva a ficha

JSON válido contra `schemas/fonte.schema.json`, com todos estes campos:

- id — minúsculas com hífenes, estável: `ad-braganca`, `travessa-abm`.
- name, region, category — a categoria é uma das do esquema; não invente uma nova.
- url — o endereço que abriu, não a página inicial do ministério.
- coverage — lugar e anos que cobre. Se não souber os limites, escreva que não sabe.
- search — como se pesquisa, do primeiro ecrã até uma ficha concreta.
- access — o que impede o acesso: registo, pagamento, desafio, visualizador que não abre.
- api — se existe, ou «não aplicável».
- fallback — o que fazer quando falha.
- checked — o dia em que isto foi aberto. Ontem é ontem.
- level — o nível alcançado. Ver abaixo.
- evidence — o que viu, com números e datas: «li a lista de 67 locais e o aviso de que os registos
  posteriores a 1860 não estão conferidos». «Parece bom» não é evidência.

## 3. O nível não se arredonda para cima

- `imagem` — abri a página digitalizada e li o texto na imagem.
- `registo` — vi uma transcrição ou uma ficha de índice que descreve o assento.
- `catálogo` — vi só a descrição arquivística: sei onde procurar, não o que diz.
- `informação` — vi só a página institucional: horários, serviços, políticas.
- `bloqueado` — tentei e não consegui. O erro vai na ficha, com a data.

Se eu só vi a ficha do índice, o nível é `registo` e a ficha diz que a imagem não foi lida. Se eu não
consegui entrar, o nível é `bloqueado` e isso é uma contribuição, não uma derrota.

## 4. Tire a família de dentro disto

Não entra nome, apelido, data de nascimento, código de assento, matrícula, fotografia, nem ligação
para a ficha de uma pessoa concreta — nem de pessoas já falecidas. Entra o livro, não a folha do meu
avô. Onde precisar de exemplo, use família inventada: Bento Jatobá, Rita Curió, Oleiros, 1900.

## 5. Mostre, e pergunte

Mostre a ficha inteira, diga em duas linhas o que testou e o que não testou, e pergunte — com estas
palavras — se pode sair do meu computador. Diga que vai para um repositório público, com o meu nome
de utilizador, e que qualquer pessoa a pode ler. Enquanto eu não responder que sim, a ficha fica
aqui.
```

---

## Porque é que isto não vem num script

Um script exige um formato, e a pessoa tem uma memória da conversa. O bloco faz a tradução — da frase
«encontrei os livros no arquivo municipal, mas o índice está numa folha de cálculo» para treze campos
que passam o esquema.

O script é para o outro lado: `python -m unittest discover -s tests` diz se a ficha passou.

## O que fazer a seguir

- [`../CONTRIBUTING.md`](../CONTRIBUTING.md) tem o resto: onde entra cada tipo de contribuição.
- [`../fontes/a-verificar.md`](../fontes/a-verificar.md) é onde ficam as pistas que ainda não são
  ficha, e é onde muitas destas descobertas começam.
- [`09-protocolo.md`](09-protocolo.md) comanda a conversa; este bloco é um passo dentro dela.
