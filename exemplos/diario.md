# Modelo de diário

Uma linha por consulta, incluindo as que não deram nada. As linhas abaixo são reais, tiradas dos casos
deste repositório.

```markdown
| data | linha | pergunta | onde | nível | resultado | próximo |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-29 | oleiros | batismos 1900 | PT/ADCTB/PRQ/POLR08/001/00012 | imagem | fl.1v assento 2: João, n. 26/11/1899, mãe Ana de Jesus, Vale dos Pinheiros | óbito 1981 em Mosteiro |
| 2026-12-29 | oleiros | batismos 1900 | mesma imagem, fl.2 | imagem | assento 3: João, n. 14/10/1899, margem diz Oleiros, mãe diferente | descartado: não é o de Vale dos Pinheiros |
| 2026-12-29 | moncao | batismos 1875 | geneapt /ato/aqa6v2wab0dsb | registo | Manuel Inácio, n.18/02, b.21/02, pais António Barreiro e Rita Inácia | ver imagem no Digitarq |
| 2026-12-29 | moncao | batismos 1875 | geneapt /ato/ae2xqs1waqw6a | registo | Manuel Augusto, n.20/03, b.27/03, pais Luciano Crespo e Maria do Carmo | comparar com o casamento do adulto |
| 2026-12-29 | moncao | casamento do Manuel adulto | — | nada | não pesquisado | perguntar à avó em que ano casou |
| 2026-12-29 | lisboa | óbito de Fernando Pessoa | digitarq 5b59b684abce4e31aa68df2a2e64e7d6 | bloqueado | visualizador em «A atualizar dados»; livro localizado, assento não lido | pedir referência por email ou tentar noutra rede |
| 2026-12-29 | emigrantes | passaporte de Manuel Rodrigues | PT/TT/AC/GCL/H-D/001/0009/00001 | catálogo | requerente Manuel Rodrigues, destino Ilha de São Tomé, passaporte 447 MM, 1871-01-02 | confirmar no acto antes de qualquer conclusão |
```

## Regras

- **Sete campos**, sempre na mesma ordem.
- **`nível`** usa a escala do método: `imagem`, `registo`, `catálogo`, `informação`, `bloqueado`, `nada`.
- **`próximo`** nunca fica vazio. É o que faz a sessão seguinte existir.
- **`nada`** e **`não pesquisado`** são resultados. Registam uma decisão.
- A linha regista **factos**, não interpretações. «Mãe Ana de Jesus» é facto; «provavelmente órfão» é
  conversa.

## Versão CSV

Para folha de cálculo:

```csv
data,linha,pergunta,onde,nivel,resultado,proximo
2026-12-29,oleiros,batismos 1900,PT/ADCTB/PRQ/POLR08/001/00012,imagem,"fl.1v assento 2: João, n. 26/11/1899, mãe Ana de Jesus",óbito 1981 em Mosteiro
```

## No fim de cada sessão

Peça ao assistente o resumo em três partes — documentado, hipótese, próximas três perguntas — e cole as
linhas novas no ficheiro. Sem isto, a investigação recomeça do zero em cada conversa.
