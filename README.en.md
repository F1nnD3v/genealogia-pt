# Genealogia PT

**Trace your Portuguese ancestry with the ChatGPT or Claude you already have.**

No API keys. No terminal. No installation. No recurring cost. It works on a free account, on a
phone.

> **No name enters the tree without a trail.**

The site published from here is called **Caderneta** — a field notebook, with the pages you searched.
The repository keeps the descriptive name.

[Versão portuguesa](README.md) · [Method](metodo/en/) · [Sources](fontes/) · [Cases](casos/) ·
[Prompts](prompts/)

---

## The problem

Most Portuguese genealogy guides assume you know what an archival fond is, that you have a reader's
card, and that you enjoy viewers built in 2007. Most AI genealogy guides assume the model knows
where the documents are. Neither is true.

The result is always the same: a tree with thirty names, no citations, and three people who never
existed.

This project does the opposite. It teaches a chat assistant to run a Portuguese investigation —
interview, territory, names, palaeography, evidence, research log, GEDCOM — and teaches it to stop
when it does not know.

## Start in three minutes

1. **Open a new chat** in ChatGPT or Claude.
2. **Paste a starter prompt:** [short](prompts/01-arranque-curto.md) ·
   [full](prompts/02-arranque-completo.md) · [mobile](prompts/07-telemovel.md) · or
   [paste the repository link](prompts/08-colar-a-ligacao.md).
3. **Answer one question.** Only one.

Then follow the [first hour](metodo/12-roteiro.md). At the end you have one documented name and one
written next step — which is more than most trees have.

## What is here

| Directory | What it is |
| --- | --- |
| [`metodo/`](metodo/) | The method in thirteen modules, in European Portuguese. |
| [`metodo/en/`](metodo/en/) | English working editions of every module. |
| [`prompts/`](prompts/) | Copy-paste blocks for ChatGPT and Claude. |
| [`fontes/`](fontes/) | 49 verified Portuguese sources, with access level and check date. |
| [`casos/`](casos/) | Six real investigations, failures included. |
| [`schemas/`](schemas/) | JSON schemas for sources, people, citations, research logs. |
| [`exemplos/`](exemplos/) | GEDCOM, transcription, person cards and log, ready to copy. |
| [`skills/`](skills/) | An agent skill for Claude, ChatGPT, Vibe, Cursor. |
| [`integrations/`](integrations/) | Optional MCP server, for people who want automation. |
| [`tools/`](tools/) | Build the single-file guide, the site, and GEDCOM. |
| [`docs/`](docs/) | The generated GitHub Pages site. |
| [`launch/`](launch/) | Metadata, social image, announcements. Not published. |

## Why this is not just "ask the AI"

Because the model cannot open most Portuguese archives. DigitArq's viewer needs JavaScript; some
district archives sit behind a security challenge; the Lisbon hemeroteca returns 403. A model that
claims otherwise is inventing.

So every rule in this project pushes the same way:

- **No invented references.** No cota, no reference code, no folio, no register number that was not
  read or quoted from a page that actually opened.
- **One question at a time.** Twenty questions produce twenty bad answers.
- **Four labels, always:** documented, probable, hypothesis, discarded. "Discarded" is the one
  nobody writes and everybody needs.
- **Two coincidences, one of them not the name,** before two records become one person.
- **Birth is not baptism.** Ages in death records are approximate. Write "about".
- **The citation must be openable** by someone else, with archive, book, folio, entry and date.

The method also says what it cannot do: it will not promise a record exists, and it will not
redistribute archive images.

## Real cases

Fieldwork, not illustrations.

- **[Which of the three Joãos was from Vale dos Pinheiros?](casos/oleiros.md)** — three boys named
  João baptised in Oleiros in 1900. The margin of the entry decides.
- **[What day did Fernando Pessoa die?](casos/lisboa.md)** — a 1935 newspaper, an adverb split across
  a line break, and a viewer that will not load.
- **[Which of the two Manuels of Monção?](casos/moncao.md)** — two compatible baptisms, same book,
  same year.
- **[Was Maria da Conceição already baptised?](casos/sinal.md)** — two inscriptions contradicting each
  other on the same object. Conclusion: unresolved.
- **[A whole island in a list of 67 names](casos/ilhas.md)** — the Madeiran marriage index that tells
  you where it is unreliable.
- **[The passport that only gives a destination](casos/emigrantes.md)** — "Manuel Rodrigues, Ilha de
  São Tomé, passport 447 MM". A discovery that is not yet proof.

## Sources, and what "verified" means

[`fontes/`](fontes/) holds 49 entries: the National Archive and DigitArq, the district archives,
GeneaPT, Tombo.pt, FamilySearch, Arquivo.pt, the military archive's GERMIL project, Lisbon's Santa
Casa, the Casa Comum newspaper archive, Madeira's Travessa and DRABL, the Azores archives, and the
passport registers.

Each entry states coverage, how to search, what blocks access, what to do instead, and **what was
actually reached** — on an explicit scale:

`imagem` (read the scan) → `registo` (read an index entry) → `catálogo` (read the archival
description) → `informação` (read institutional pages) → `bloqueado` (tried, failed, recorded).

Blocked sources stay in the file. An HTTP 200 does not prove access, and a stuck viewer is a result,
not an embarrassment.

## Honest limits

- **No promises of records.** Much was lost between 1911 and today; more before 1911. The method
  writes "not found", never "does not exist" without proof.
- **No merging on names.** Same name, same parish, same year is normal in Portugal.
- **No substitute for the archive.** A precise email to a reference service resolves what no website
  resolves. There is a template in [09 · Bloqueios](metodo/09-bloqueios.md).
- **Not verified yet:** diocesan archives, most emigration destinations, notarial fonds, local press.
  Listed openly in [`fontes/a-verificar.md`](fontes/a-verificar.md).

The site is generated into [`docs/`](docs/) for GitHub Pages. **It has not been published**, and no
announcement has been sent: nothing ships without the author's approval.

## Contributing

Verified sources, new cases, translations and palaeography review are all welcome. If you know an
archive better than this document does, that is the most valuable contribution available. See
[CONTRIBUTING.md](CONTRIBUTING.md).

## Credit and licence

Inspired by [Genealogia Brasil](https://github.com/jotage0410/genealogia-brasil) by **jotage0410**,
released under the MIT licence. The working structure — one question at a time, evidence separated
from hypothesis, failures recorded — comes from there, and the credit is his. The Portuguese text is
written anew and deals with Portuguese sources.

Code and text under the [MIT licence](LICENSE). Archive images referenced here belong to their
holders and are **not** redistributed.
