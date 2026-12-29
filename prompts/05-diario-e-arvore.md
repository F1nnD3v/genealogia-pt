# Diário e árvore

Três prompts para o fim de cada sessão. São o que impede que o trabalho se perca.

---

## 1. Fechar a sessão

```
Faz o ponto da situação. Três partes, sem introdução:

1. O que ficou DOCUMENTADO: cada facto com a citação completa (arquivo, livro, fólio, assento, data,
   endereço). Se falta um elemento, diz qual.
2. O que ficou em HIPÓTESE ou PROVÁVEL: porquê, e o que falta para passar a documentado.
3. As três próximas perguntas, por ordem de probabilidade de sucesso, cada uma com a pesquisa
   concreta que a responde (arquivo, série, anos, variantes de nome a testar).

Depois, dá-me a tabela do diário com todas as linhas desta sessão, pronta a copiar:

| data | ramo | pergunta | onde | nível | resultado | próximo |
```

O ponto 3 é o que faz a sessão seguinte existir. Se o assistente der vinte próximos passos, peça só
os três primeiros.

---

## 2. Passar a limpo

```
Aqui está o meu diário. Faz três coisas:

Diário:
[cola a tabela]

A. Lista as contradições internas: a mesma pessoa com duas filiações, duas datas incompatíveis, um
   filho nascido antes do casamento sem nota, idades impossíveis.

B. Identifica as pessoas que aparecem numa linha mas não têm ficha própria, e propõe o esqueleto de
   ficha para cada uma (nome no registo, datas, filiação, fontes).

C. Diz quais são as linhas em que a mesma pessoa aparece com nomes diferentes, e o que sustenta (ou
   não) essa equivalência.

Não acrescentes factos que não estejam no diário.
```

A alínea A encontra, normalmente, um erro por cada dez linhas. Vale sempre a pena.

---

## 3. Gerar GEDCOM

```
Converte esta lista de pessoas e eventos num GEDCOM 5.5.1 válido.

Regras:
- `0 HEAD` com `1 CHAR UTF-8`, `1 GEDC` / `2 VERS 5.5.1`, e `0 TRLR` no fim.
- Identificadores `@P1@`, `@P2@` para pessoas e `@F1@` para famílias.
- Nome com apelido entre barras: `1 NAME João /de Jesus/`.
- `BIRT`, `BAPM`, `MARR`, `DEAT`, `BURI` conforme os eventos que existem. Não inventes eventos.
- Datas calculadas com `ABT`, limites com `BEF` e `AFT`, intervalos com `BET ... AND`.
- Onde falta o pai, NÃO cries um pai. Onde falta a mãe, NÃO cries uma mãe.
- Liga cada facto documentado a uma fonte `@S1@` com `3 PAGE` a indicar fólio e número do assento.

Pessoas e eventos:
[cola as fichas]

No fim, responde a três perguntas: quantos indivíduos escreveste, quantas famílias, e quais são as
pessoas com filiação incompleta. Se o número de indivíduos não corresponder ao que eu colei, diz-me
antes de eu importar o ficheiro.
```

Valide sempre o ficheiro num programa gratuito (**Gramps** é a escolha óbvia) antes de o usar como
arquivo definitivo. Neste repositório, `tools/gedcom.py` faz a conversão e a validação a partir de
[`../exemplos/familia.json`](../exemplos/familia.json).

---

## 4. Escrever a história

```
Com base só no que está documentado, escreve duas páginas sobre [pessoa ou casal]: onde viviam, que
ofício tinham, como era a freguesia naquele tempo, que documentos existem sobre eles, e o que não se
sabe.

Regras: nada de adjectivos que os documentos não sustentam. Cada parágrafo com factos deve ter a
fonte entre parênteses, em forma curta. Onde houver lacuna, escreve a lacuna — «o que se perdeu» é
parte da história.
```

É este texto, e não a tabela, que a família vai ler. Vale a pena escrevê-lo.
