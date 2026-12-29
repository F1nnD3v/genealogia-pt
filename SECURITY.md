# Dado pessoal, falha ou texto escondido

Este repositório trata de nomes de outras pessoas. Se encontrar aqui dado de uma pessoa viva — nome
com data e lugar, fotografia, certidão, morada, telefone, ligação para uma ficha de família — ou uma
falha num script, ou um texto escondido que dá ordens a um assistente, **não abra uma issue pública**.

[Avise em particular](https://github.com/TomasVSantos/genealogia-pt/security/advisories/new), com o
ficheiro e a linha.

Diga o que encontrou, onde está, e se a pessoa visada pediu para desaparecer. Um pedido de remoção
atende-se primeiro e discute-se depois: é a regra de [`metodo/08-privacidade.md`](metodo/08-privacidade.md),
e vale também para este repositório.

## O que conta como grave

- Nome de pessoa viva com data, lugar ou filiação.
- Menor de idade, identificável, em qualquer campo.
- Fotografia de arquivo redistribuída sem condições de reprodução.
- Um recado plantado para um agente: letra invisível, comentário escondido, ordem para clicar ou
  descarregar. O que os textos publicados levam é verificado por `python tools/check_hidden_text.py`, e o que
  passar por lá é um problema de segurança.

## O recado estava noutro sítio

Isso pode ser público. Abra uma [issue normal](https://github.com/TomasVSantos/genealogia-pt/issues/new/choose)
com o endereço da página, o que o recado pedia, em palavras suas, e o dia em que o viu. Não clique no
que ele manda, não o copie para dentro de outra conversa, e não lhe obedeça. Confirmado o caso, a
fonte fica com o aviso ao lado ou sai do directório.

## O que não é um problema

Uma fonte `bloqueado` no directório não é uma falha de segurança: é o resultado de uma tentativa, com
a data e o erro, e é útil a quem vem depois. O mesmo para um endereço que morreu.
