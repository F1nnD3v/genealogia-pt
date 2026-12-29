# Conflito

Para quando dois documentos discordam. A tentação é escolher o mais conveniente; o método é outro.

---

```
Tenho dois documentos que discordam. Não escolhas um deles: analisa.

Documento A: [cola aqui o texto, ou a transcrição, com arquivo, data e tipo de acto]
Documento B: [idem]

Faz assim:

1. Compara campo a campo numa tabela: data, nome, filiação, idade, lugar, estado civil, ofício,
   informante, quem escreveu e com que interesse.

2. Para cada divergência, classifica a explicação provável:
   (a) erro de escrita de um dos autores;
   (b) os documentos falam de coisas diferentes (nascimento vs batismo, residência vs naturalidade);
   (c) os documentos falam de pessoas diferentes com o mesmo nome;
   (d) um dos documentos copiou o outro, portanto não são duas testemunhas;
   (e) informação prestada por quem não tinha conhecimento directo.

3. Aplica estes critérios e ordena-os: proximidade ao acontecimento; conhecimento directo do autor;
   interesse de quem declarou; independência das fontes; coerência com o resto do que sei.

4. Dá a conclusão mais estreita que os documentos sustentam. Se não houver conclusão, diz «em
   conflito» e explica porquê. Não suavizes um conflito real para me agradar.

5. Lista os documentos que resolveriam o conflito, por ordem de probabilidade de existirem: dispensa
   de impedimento, habilitação matrimonial, testamento, inventário, processo de tutela, óbito com
   filiação, assento de irmão conhecido, participação em jornal, registo de passaporte.

6. Termina com:
   Diário: data | ramo | conflito | A vs B | nível | em conflito / resolvido | próximo passo
```

---

## O erro que este prompt evita

Quando se pede «qual destes é o correto?», um assistente escolhe — e escolhe pelo que parece mais
consistente, não pelo que está documentado. A pergunta certa não é qual é o correto; é **que
explicação cabe nos dois**.

O exemplo real está em [`../casos/sinal.md`](../casos/sinal.md): o bilhete diz que a criança está
batizada, a tira diz que não. Ambas podem ser verdade, se a tira registar uma verificação posterior.

## Quando o conflito é de identidade

Se a pergunta é «são a mesma pessoa?», use este bloco em vez do anterior:

```
Tenho dois registos que podem ser da mesma pessoa. Não concluas que sim por partilharem o nome.
Faz uma tabela de campos comparáveis — nome, filiação, cônjuge, idade, lugar, ofício, padrinhos,
testemunhas — e conta as coincidências que NÃO são o nome. Depois diz: são a mesma (com que
fundamento), provavelmente a mesma (com que reservas), ou são diferentes. Se faltar um documento
que decida, di-lo e nomeia-o.
```

Duas pessoas do mesmo livro, do mesmo ano, com o mesmo nome próprio, estão em
[`../casos/moncao.md`](../casos/moncao.md).
