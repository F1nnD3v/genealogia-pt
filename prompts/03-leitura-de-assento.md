# Leitura de assento

Para usar quando tiver a imagem de um assento — manuscrito, digitalização escura, ou uma fotografia
tirada ao ecrã. Anexe a imagem e cole o bloco.

---

```
Vou dar-te a imagem de um assento de registo paroquial ou civil português. Lê-a por fases e não
salte fases.

Fase 1 — Estrutura. Sem transcrever, descreve: que tipo de acto é (batismo, casamento, óbito), onde
estão o cabeçalho e a margem, quantas linhas tem o corpo, se há assinaturas, se há averbamentos ou
notas de outra mão.

Fase 2 — Transcrição. Transcreve linha a linha, numerando as linhas. Regras:
- Mantém a grafia original: `Baptismo`, `Anna`, `Valle`, `Ant.º`.
- Não acrescentes acentos nem completes abreviaturas.
- `[...]` para o que não se lê; `[... ilegível: n palavras]` quando souberes o tamanho; `[?]` para
  dúvida de letra.
- Marca a margem com `[margem:]` e as notas posteriores com `[averbamento:]`.

Fase 3 — Dúvidas. Tabela com três colunas: palavra duvidosa | a tua leitura | alternativa possível
| confiança (alta/média/baixa). Se não conseguires ler, escreve `[ilegível]`. Não inventes.

Fase 4 — Leitura de conteúdo. Extrai, em lista: data do acto, data de nascimento (se declarada),
nome, filiação com as palavras exactas usadas («filho legítimo de», «filho natural de», «exposto»),
avós se nomeados, naturalidades, moradas, padrinhos ou testemunhas, e o celebrante.

Fase 5 — Limites. Diz-me o que esta transcrição NÃO permite concluir. Sê específico: paternidade,
identidade com outra pessoa, idade, sobrevivência, apelido usado em adulto.

Fase 6 — Diário. Termina com:
Diário: data | ramo | assento | arquivo e cota (se visíveis) | imagem | resumo em factos | próximo passo

Não escrevas nenhuma cota, código de referência ou número de fólio que não esteja visível na imagem
ou que eu não te tenha dado.
```

---

## Antes de colar

Três coisas melhoram a leitura mais do que qualquer prompt:

1. **Endireite a imagem.** Rode, recorte as margens, aumente o contraste. Uma digitalização torta
   lê-se mal e o assistente não a vai corrigir.
2. **Uma imagem, um assento.** Se a página tem seis assentos, recorte o que interessa.
3. **Diga o contexto.** «Livro de baptismos de 1900, freguesia de Oleiros» ajuda o modelo a esperar
   as fórmulas certas.

## Depois de colar

Verifique a Fase 3. Se a confiança for baixa em nomes próprios, não use a transcrição para a árvore:
volte à imagem e confirme letra a letra. Assistentes de visão são bons em fórmulas e fracos em
nomes.

E verifique a Fase 5. Se o assistente disser que o assento «confirma» a filiação, e o assento só diz
«filho de Ana de Jesus», a resposta está errada. Corrija: «o assento nomeia o pai?».

## Modelo de transcrição

O formato para guardar o resultado está em
[`../exemplos/transcricao.md`](../exemplos/transcricao.md).
