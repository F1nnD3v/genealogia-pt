> English working edition. The Portuguese original in `metodo/` is the source of truth; this
> page keeps the same rules in a shorter form.

# 00 · Using this with an assistant

## What an assistant does well

1. **Asks.** It runs a family interview without tiring or drifting.
2. **Organises.** It turns loose memories into tables, timelines and next-step lists.
3. **Interprets.** It helps read an image you upload and compares two documents.

## What it does badly

1. **It invents.** Ask for "the baptism of X" and it may answer with a plausible book number, cota
   and URL that do not exist. Never accept a reference you could not open.
2. **It pretends it opened something.** Many assistants cannot reach JavaScript viewers, session-only
   catalogues or security challenges. Ask: "quote the two exact lines you read" and "give me the full
   URL".

## What to send

One thing: the block in
[the repository README](https://github.com/TomasVSantos/genealogia-pt/blob/main/README.en.md).
The first line is the repository address; the rest tells the assistant what to open there.

The assistant opens `AGENTS.md` (the rules), `PROTOCOLO.md` (how to talk to you) and the method, and
from then on picks the module it needs. There is no block per situation, and no prompt to choose:
the choice was the part that went wrong.

If the account cannot open links — common on phones and free plans — the assistant says so on the
first line. The fallback is to paste the single-file guide in parts.

## One family line per chat

Long chats lose detail and start confusing people with the same name. When you open a new chat, paste
the previous research log and say: "this is what is done; propose one next step; do not repeat these
searches."

## Working with images

On a phone, photograph the screen or attach the downloaded scan. Then ask, in this order:

1. "Describe the structure: header, margin, body, signatures."
2. "Transcribe line by line, keeping the original spelling. Use [...] for what you cannot read."
3. "Now tell me what this transcription does **not** allow me to conclude."

The third question is the one almost nobody asks, and the one that stops a reading from turning into a
certainty.

## When the assistant cannot open the link

Say: "you can't open it; tell me exactly what to copy". Then paste the page text — even if it is only
the title, cota and dates. Two useful workarounds: pages preserved in [Arquivo.pt](https://arquivo.pt/)
serve plain text, and Tombo.pt has one page per parish listing books and date ranges.

## Keep the log

Ask for the log line after every useful answer, including negative ones:

```
2026-12-29 | oleiros | baptisms 1900 | PT/ADCTB/PRQ/POLR08/001/00012 | imagem |
fl.1v no.2: João, b. 26/11/1899, mother Ana de Jesus | next: 1981 death in Mosteiro
```

Copy these into your phone notes. After a month they are the most valuable document you have, and the
only thing that survives the chat.

## If the chat starts inventing

Signals: cotas with a format no other record has; suspiciously round dates; a book cited with no image
count; answers that change when questioned without new data.

Stop the line. Ask: "list every claim you made in this chat and label each documented, probable or
unverified." Delete the unverified and return to the last solid point.

## What never to delegate

The conclusion. The assistant helps read, compare and write; deciding that two people are one person
requires your eyes on the documents.
