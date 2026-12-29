# 00 · Como usar isto com um assistente

Este método foi escrito para ser usado dentro de uma conversa normal com o ChatGPT ou o Claude,
incluindo nas contas gratuitas e na aplicação do telemóvel. Não precisa de chaves de API, de
terminal, nem de instalar nada.

## O que o assistente consegue e não consegue

Um assistente de conversa faz muito bem três coisas:

1. **Perguntar.** Conduz uma entrevista familiar sem se cansar e sem se distrair.
2. **Organizar.** Transforma memórias soltas em tabelas, cronologias e listas de próximos passos.
3. **Interpretar.** Ajuda a ler uma imagem que você carrega, compara dois documentos e escreve a
   citação no formato certo.

E faz mal duas coisas, que é preciso vigiar:

1. **Inventar.** Se lhe pedirem «o assento de batismo de X», pode responder com um número de
   livro, uma cota e um endereço que parecem reais e não existem. Nunca aceite uma referência que
   não conseguiu abrir.
2. **Fingir que abriu.** Muitos assistentes não conseguem visitar sítios com JavaScript, catálogos
   que pedem sessão ou páginas com verificação de segurança. Às vezes dizem que consultaram.
   Pergunte sempre: «transcreve as duas linhas exatas que lês» e «diz-me o endereço completo».

## O prompt de arranque

Em [`../prompts/`](../prompts/) há um bloco para colar logo na primeira mensagem. Há uma versão
para conversas longas e uma versão curta para quando a aplicação limita o tamanho da mensagem.

O bloco faz quatro coisas: diz ao assistente que fontes portuguesas existem, proíbe-o de inventar
referências, obriga-o a fazer uma pergunta de cada vez, e define o formato do diário.

Se colar um bloco for impossível — por exemplo, num telemóvel com pouco espaço — digite só isto:

> Faz-me perguntas, uma de cada vez, para reconstruir a minha família portuguesa. Não inventes
> registos nem ligações. Para cada facto, diz se é documentado, provável ou hipótese. No fim de
> cada resposta, escreve a linha seguinte do meu diário de pesquisa.

Dá para começar com esta frase e construir o resto à medida.

## Uma linha de família por conversa

Uma conversa por cada linha: os avós paternos numa, os maternos noutra, um ramo difícil numa
terceira. Motivos práticos:

- As conversas longas perdem detalhe. O assistente começa a confundir pessoas com o mesmo nome.
- Quando uma conversa se estraga, perde-se menos.
- O diário de cada linha pode ser copiado para um ficheiro e reutilizado noutra sessão.

No início de cada nova conversa, cole o diário anterior e diga: «isto é o que já está feito; não
repitas estas pesquisas».

## Trabalhar com imagens

No telemóvel, fotografe o ecrã do computador com o assento aberto, ou descarregue a imagem e
anexe-a. Depois peça, por esta ordem:

1. «Descreve a estrutura desta página: cabeçalho, margem, corpo do assento, assinaturas.»
2. «Transcreve linha a linha, mantendo a grafia. Usa [...] para o que não conseguires ler.»
3. «Agora diz-me o que é que esta transcrição **não** permite concluir.»

A terceira pergunta é a mais importante e a que quase ninguém faz. É ela que impede uma leitura
de se transformar numa certeza.

Se a imagem estiver torta, escura ou cortada, corrija primeiro — recorte, aumente o contraste,
rode. Uma imagem tratada melhora a leitura mais do que qualquer prompt.

## Quando o assistente não abre a ligação

Acontece com frequência: o Digitarq precisa de JavaScript, alguns arquivos distritais têm
verificação de segurança, a Hemeroteca devolve erro 403. O caminho é este:

1. Diga: «não consegues abrir; diz-me exatamente o que precisas que eu copie».
2. Copie o texto da página — mesmo que seja só o título, a cota e as datas.
3. Cole no chat e continue.

Há um truque que funciona bem: as páginas preservadas no [Arquivo.pt](https://arquivo.pt/)
servem texto estático, e o Tombo.pt tem uma página por paróquia com a lista de livros e as datas.
Essas duas vias costumam dar ao assistente o que ele precisa sem qualquer plugin.

## Manter o diário

No fim de cada resposta útil, peça a linha do diário. Uma linha por consulta, mesmo quando nada
foi encontrado:

```
2026-12-29 | oleiros | batismos 1900 | PT/ADCTB/PRQ/POLR08/001/00012 | imagem lida fl.1v | assento n.º2 | João, n. 26/11/1899, mãe Ana de Jesus | próximo: óbito 1981 em Mosteiro
```

Copie estas linhas para as notas do telemóvel ou para um ficheiro. Ao fim de um mês, são o
documento mais valioso que tem — e a única coisa que sobrevive à conversa.

## Se a conversa começar a inventar

Sinais: aparecem cotas com um formato que os outros registos não têm; as datas ficam
surpreendentemente redondas; o assistente cita um livro sem conseguir dizer quantas imagens tem;
muda de resposta quando é questionado sem novos dados.

Procedimento:

1. Pare a linha de investigação.
2. Peça: «lista as afirmações que fizeste nesta conversa e classifica cada uma como documentada,
   provável ou não verificada».
3. Apague as não verificadas do diário e volte ao último ponto sólido.

## O que nunca delegar

A conclusão. O assistente ajuda a ler, a comparar e a escrever; a decisão de que duas pessoas são
a mesma pessoa tem de ser sua, com os documentos à frente. É a diferença entre uma árvore e uma
coleção de coincidências.

## Próximo passo

Já sabe como conduzir a conversa. O passo seguinte é saber o que perguntar: [01 · Entrevista](01-entrevista.md).
