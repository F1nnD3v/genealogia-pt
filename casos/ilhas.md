# A ilha toda numa lista de 67 nomes

Um formulário de pesquisa parece mobília. Neste caso, é um documento: a lista de locais do índice
de casamentos da Madeira diz-nos o que existe, o que foi indexado, e — numa frase escondida no fim
da página — onde é que o índice não é fiável.

## O que o formulário revela

A página `https://drabl.madeira.gov.pt/pesquisa/casamento/` tem quatro campos: marido, mulher,
local e data, mais o livro. O campo «local» é uma lista fechada com **67 entradas** (verificação em
29/12/2026):

| Tipo | Quantas | O que significa |
| --- | --- | --- |
| `Paróquia de …` / `Paróquia da …` | 53 | Os livros paroquiais da ilha, de todas as freguesias. |
| `C.R.C. …` (Conservatória do Registo Civil) | 11 | O registo civil depois de 1911, por conservatória. |
| `Administração do Concelho do Funchal` | 1 | Uma terceira camada administrativa, do início do século XX. |
| `Igreja Inglesa da Madeira` | 1 | Registos não católicos. |
| `Igreja Presbiteriana da Madeira` | 1 | Registos não católicos. |

Três conclusões que valem por uma tarde de pesquisa:

1. **A Madeira tem um índice de casamentos por nome, para toda a ilha, desde 1539.** No continente
   isso quase não existe. Quem tem um ramo madeirense deve começar por aqui, e não pelo livro.
2. **O registo civil de 1911 a 1962 está indexado por conservatória.** É a ponte entre o mundo
   paroquial e o mundo moderno, e resolve o problema clássico de «a partir de 1911 já não encontro
   nada».
3. **Havia protestantes e estrangeiros no Funchal, e os seus registos estão indexados.** A
   comunidade britânica do vinho da Madeira deixou igreja, cemitério e livros. Quase nenhum guia
   português o menciona, e é a diferença entre encontrar e não encontrar um ramo inteiro.

## A frase que muda o uso do índice

No fim da página, o próprio arquivo escreve:

> «Registos de casamentos de todas as freguesias do arquipélago da Madeira entre 1539 e 1911, bem
> como de todas as Conservatórias do Registo Civil de 1911 a 1962. Os registos a partir de 1860 não
> estão conferidos. Porém, optámos por disponibilizá-los para facilitar as pesquisas aos nossos
> leitores. Caso detete alguma incorreção, por favor informe-nos.»

Isto é transparência exemplar, e é uma instrução de método. Traduzida em prática:

- Um casamento encontrado em **1800** é uma pista forte; confirme na imagem quando puder.
- Um casamento encontrado em **1895** é uma **pista**, e tem de ser confirmado antes de entrar na
  árvore.
- O índice não é uma autoridade; é uma porta.

Compare com a tentação oposta: muitos índices comerciais não dizem se estão conferidos, e o
utilizador trata tudo como igual. Aqui, o arquivo disse-nos onde confiar mais e onde confiar menos.
Aproveite a informação e cite-a.

## O que não se conseguiu

A pesquisa exige interacção no navegador — os campos são submetidos por um formulário que devolve a
página, e não foi possível obter um resultado concreto em modo automatizado. Portanto este caso
**não apresenta um casal madeirense identificado**. Apresenta o instrumento, verificado, e o
percurso para o usar.

É preferível isto a inventar um casal. Se quiser contribuir com um caso completo, o
[CONTRIBUTING](../CONTRIBUTING.md) diz como.

## Percurso para um ramo madeirense

1. **Reunir** dois nomes e uma paróquia provável, pela entrevista familiar
   ([01 · Entrevista](../metodo/01-entrevista.md)).
2. **Pesquisar** no DRABL pela paróquia e por uma década, não por um ano exacto. Grafias variam;
   anos também.
3. **Anotar** os campos exactos da entrada: nomes dos dois, data, livro, e o fólio se aparecer.
4. **Confirmar** na imagem do livro, através da pesquisa integrada da Travessa
   (`travessa-abm.madeira.gov.pt`), que reúne arquivos e bibliotecas da Madeira, incluindo a área de
   genealogia com batismos, nascimentos, casamentos e **processos de passaportes**.
5. **Subir** aos batismos, que o DRABL não indexa. Aqui volta ao método do continente: Tombo.pt,
   Digitarq, imagem.
6. **Cruzar** o casamento com o processo de passaporte, se o casal teve filhos que emigraram. A
   emigração madeirense para o Havaí, a Guiana e o Brasil deixou rasto nos dois lados.

## O que este caso ensina, em três linhas

- Ler o formulário de pesquisa é investigação: diz-lhe o que existe antes de procurar.
- Um aviso do arquivo sobre a fiabilidade do índice é informação genealógica de primeira ordem.
- Ilhas não são províncias atrasadas da investigação: em casamentos, a Madeira está à frente do
  continente.

## Nota de verificação

Consultados em 29 de dezembro de 2026: a página de pesquisa do DRABL (lista de 67 locais e aviso
sobre os registos posteriores a 1860), a página inicial da Travessa, e a listagem regional do
Tombo.pt, que indica 8 849 registos para a Madeira e 5 588 para os Açores. Não foi possível abrir
`abm.madeira.gov.pt` (DNS) nem `repositoriohistorico.pt` (certificado); `arquivos.azores.gov.pt`
apresentou verificação de segurança.
