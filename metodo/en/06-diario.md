> English working edition. The Portuguese original in `metodo/` is the source of truth; this
> page keeps the same rules in a shorter form.

# 06 · Research log

A genealogy does not fail for lack of sources. It fails because, three weeks later, nobody knows what
was already tried. The log is what prevents repeating work, and the only thing that survives when the
chat is lost.

## The log line

One line per consultation. **Including the ones that produced nothing.** Especially those.

```
2026-12-29 | oleiros | baptisms 1900 | PT/ADCTB/PRQ/POLR08/001/00012 | imagem |
fl.1v entry 2: João, b. 26/11/1899, mother Ana de Jesus, Vale dos Pinheiros | next: 1981 death in Mosteiro
```

Seven fields, always the same order:

| Field | What it is | Example |
| --- | --- | --- |
| `date` | Day of the consultation | `2026-12-29` |
| `branch` | Family branch | `oleiros`, `moncao`, `lisbon-paternal` |
| `question` | What you were looking for | `baptisms 1900` |
| `where` | Reference code, cota, or site | `PT/ADCTB/PRQ/POLR08/001/00012` |
| `level` | `imagem`, `registo`, `catálogo`, `informação`, `bloqueado`, `nada` | `imagem` |
| `result` | What was seen, in facts | `fl.1v entry 2: João, b. 26/11/1899...` |
| `next` | The next question, already formulated | `1981 death in Mosteiro` |

The `next` field turns a record into a plan. Write it always, even if it is "re-read the image with more
contrast".

## A template to copy

```markdown
| date | branch | question | where | level | result | next |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-29 | moncao | baptisms 1875 | geneapt /ato/aqa6v2wab0dsb | registo | Manuel Inácio, b.18/02, bapt.21/02, parents António Barreiro and Rita Inacia | view image in DigitArq |
| 2026-12-29 | moncao | baptisms 1875 | geneapt /ato/ae2xqs1waqw6a | registo | Manuel Augusto, b.20/03, bapt.27/03, parents Luciano Crespo and Maria do Carmo | compare with the adult's marriage |
| 2026-12-29 | moncao | adult Manuel's marriage | - | nada | not searched | ask grandmother which year she married |
```

The third row matters: `nada` and "not searched" are results too. They record a conscious decision.

## The log as the chat's memory

An assistant forgets. If the work spans sessions, start the new chat like this:

> I am continuing an investigation. I will paste the log. Read it, tell me in two lines where I stopped,
> and propose one next step. Do not repeat any search already listed.

This solves the most expensive problem of research with assistants: starting from zero.

At the end of every session, ask:

> Summarise the session in three parts: (1) what is now documented, with a citation for each fact;
> (2) what remains hypothesis; (3) the three next questions, ordered by chance of success.

The third part is what moves the work forward.

## Identifiers

- **People**: `P-0001`, `P-0002`. Never reuse a number. If two cards turn out to be one person, merge and
  write `P-0007 → P-0012 (merged 2026-12-30, on a death entry giving parentage)`.
- **Sources**: the `id` from [`../fontes/`](../../fontes/), for example `digitarq` or `ad-castelo-branco`.

With these two, a log line points at everything without writing archive names in full.

## What else to keep

1. Transcriptions, in the format of [`../exemplos/transcricao.md`](../../exemplos/transcricao.md).
2. Full citations for every documented fact.
3. **The list of what was discarded, with the reason.** The chapter nobody writes and everybody needs.
4. Photographs of family documents, with provenance ("aunt Amelia's drawer, 12/2026").
5. **Open questions for the living.** A separate list, because it has a deadline: the people who know are
   ageing.

## Where to store it

1. **A text file** on your computer, synced or not. Markdown or CSV. It lasts decades.
2. **Phone notes**, for the immediate record when you are in front of the archive screen.
3. **A git repository**, if you want history. The `git log` shows how conclusions evolved, including the
   ones you corrected.

What does not work: only the chat. Chats close, models change, attachments are lost.

## The ten-minute routine

At the end of every session, without exception:

1. Paste the new lines into the file.
2. Write the three-part summary you asked for.
3. Update the discarded list.
4. Leave the first sentence of the next session written down.

That sentence is what separates a hobby from an investigation.
