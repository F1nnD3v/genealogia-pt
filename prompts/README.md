# Prompts

Blocos para copiar e colar numa conversa com o ChatGPT ou o Claude. Sem instalar nada, sem chaves de
API, sem conta paga. Funcionam também na aplicação do telemóvel.

## Qual usar

| Situação | Ficheiro |
| --- | --- |
| Quero começar agora, numa mensagem curta | [`01-arranque-curto.md`](01-arranque-curto.md) |
| Quero o método completo desde a primeira mensagem | [`02-arranque-completo.md`](02-arranque-completo.md) |
| Tenho a fotografia de um assento e não consigo ler | [`03-leitura-de-assento.md`](03-leitura-de-assento.md) |
| Dois documentos dizem coisas diferentes | [`04-conflito.md`](04-conflito.md) |
| Quero o diário e um ficheiro GEDCOM | [`05-diario-e-arvore.md`](05-diario-e-arvore.md) |
| O ramo emigrou | [`06-emigrantes.md`](06-emigrantes.md) |
| Estou no telemóvel e com pressa | [`07-telemovel.md`](07-telemovel.md) |
| Quero colar uma ligação e deixar o assistente ir buscar o resto | [`08-colar-a-ligacao.md`](08-colar-a-ligacao.md) |
| Só há espaço para uma coisa, ou o assistente está a resumir em vez de trabalhar | [`09-protocolo.md`](09-protocolo.md) |
| Descobri uma fonte que não está no directório e quero deixá-la em ficha | [`10-contribuir.md`](10-contribuir.md) |

## Como usar, em quatro passos

1. **Abra uma conversa nova.** Uma por linha de família. Ver
   [`../metodo/00-como-usar.md`](../metodo/00-como-usar.md).
2. **Cole o bloco** inteiro, tal como está, como primeira mensagem.
3. **Responda à primeira pergunta** e só a essa. O bloco pede uma pergunta de cada vez, e é assim
   que funciona melhor.
4. **No fim da sessão**, peça o resumo e copie as linhas do diário para as suas notas.

## O que estes prompts fazem

- Dizem ao assistente que fontes portuguesas existem, para não inventar um roteiro genérico.
- Proíbem a invenção de referências, cotas e assentos.
- Obrigam a marcar cada afirmação como documentada, provável ou hipótese.
- Impõem uma pergunta de cada vez.
- Definem um formato de diário que sobrevive à conversa.
- Pedem o que o documento **não** permite concluir — a pergunta que quase ninguém faz.

## O que não fazem

- Não dão acesso aos arquivos. Se o assistente não consegue abrir o DigitArq, o bloco também não.
- Não substituem a leitura da imagem. Nenhum prompt transforma uma leitura duvidosa em certa.
- Não garantem que a conta gratuita tenha visão de imagens ou navegação. Os blocos foram escritos
  para funcionar **sem** essas capacidades, com o utilizador a copiar e colar.

## Se quiser acrescentar as fontes

Depois do bloco de arranque, pode colar o conteúdo de
[`../fontes/nacional.json`](../fontes/nacional.json) ou de outro ficheiro de fontes e dizer:

> Estas são as fontes verificadas do meu projecto, com o nível de leitura e a data. Usa só estas
> quando citares arquivos, e diz-me quando precisares de uma que não esteja aqui.

É a forma mais fiel de manter a mesma base de conhecimento em qualquer assistente. E é o que a
integração opcional faz automaticamente, para quem quiser: [`../integrations/`](../integrations/).

## Uma nota sobre honestidade

Nenhum destes blocos promete resultados. O que prometem é um processo: perguntas melhores,
referências que se podem abrir, e a diferença clara entre o que está provado e o que se espera.
