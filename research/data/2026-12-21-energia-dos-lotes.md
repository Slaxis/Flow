# A energia dos primeiros lotes medidos

Coletado em 2026-12-21 do ledger do Flow e, para os nove lotes de antes do F3, da tabela da decisão 0017, feita com o
mesmo código. Os números crus estão em `2026-12-21-energia-dos-lotes.json`. A energia está em milhares de tokens de
entrada (a unidade da decisão 0017); os tokens da revisão hostil são os que o agente informou, sem peso, e não se
comparam com ela.

**É uma leitura exploratória.** Nenhuma hipótese foi escrita antes de olhar estes números. As hipóteses que saíram
daqui (H15 a H18) precisam de lotes novos.

| Versão | Itens | Energia | Agentes | Linhas | Energia por linha | Bugs do lote / antigos |
|---|---|--:|--:|--:|--:|--:|
| 0.11.4 | F88 | 623k | 165k | 240 | 2,6k | 3 / 2 |
| 0.11.5 | F90 | 769k | 0 | 65 | 11,8k | — |
| 0.11.6 | F91, F21, F92 | 1200k | 524k | 205 | 5,9k | 1 / 1 |
| 0.11.7 | F94 | 108k | 0 | 41 | 2,6k | — |
| 0.11.8 | F95 | 716k | 450k | 71 | 10,1k | 1 / 2 |
| 0.12.0 | F93 | 501k | 173k | 102 | 4,9k | 0 / 2 |
| 0.12.1 | F96, F97, F98 | 1200k | 686k | 144 | 8,3k | 2 / 3 |
| 0.12.2 | F99, F100, F101 | 1200k | 690k | 266 | 4,5k | 4 / 0 |
| 0.12.3 | F103 | 1500k | 482k | 195 | 7,7k | 3 / 1 |
| 0.12.4 | F3, F105, F106 | 3083k | 1442k | 1230 | 2,5k | 16 / 2 |
| 0.13.0 | F111 a F115 | 5331k | 4165k | 1421 | 3,8k | 14 / 6 |
| 0.13.1 | F113 (conserto) | 54k | 0 | 37 | 1,5k | — |
| 0.13.2 | F71, F70, F64, F77, F74 | 2453k | 1613k | 588 | 4,2k | 4 / 10 |

> **Acréscimo, 2026-12-27 (T94).** A inclinação de 0,94 tem erro padrão de 0,16 (13 lotes). Sem os tokens dos agentes ela é
> 0,66, com erro padrão de 0,14; nos 10 primeiros lotes, 0,74, com 0,19.

## O que se lê

- **O tamanho explica a maior parte.** A correlação entre o log da energia e o log das linhas mudadas é 0,87 nos 13
  lotes. Tirando um lote de cada vez, fica entre 0,84 e 0,90. Nos 10 primeiros era 0,81.
- **O expoente é perto de 1.** Na reta dos logs, a inclinação é 0,94 nos 13 lotes e 0,74 nos 10 primeiros. A equação
  da teoria prevê 1 com a massa e a qualidade paradas, e aqui nenhuma das duas foi controlada.
- **A energia por linha varia 8 vezes,** de 1,5k a 11,8k. É nesse resto que um efeito da instrução apareceria.
- **A revisão hostil gastou 77 mil tokens por bug do lote:** 3,70M em 10 lotes, 48 bugs. Contando os 29 antigos que ela
  também achou, 48 mil. Por lote, de 31 mil a 191 mil, e um lote não teve bug nenhum.

## A energia até fechar

A soma dos lotes de um release com o fechamento dele, dividida pelas features que o teste na mão aprovou:

| Release | Lotes | Fechamento | Features | Por feature | Com a conversa antes de cada lote |
|---|--:|--:|--:|--:|--:|
| 0.12.4 | 7484k | 991k | 11 | 770k | 844k |
| 0.13.2 | 7838k | 227k | 10 | 807k | 898k |

Dois pontos não fazem uma tendência.

## O que estes números não dizem

- Um repo, um operador, três dias e, onde ficou gravado, uma casa só (`manual` com effort `medium`): nada sobre os
  outros modos e efforts.
- A energia inclui a revisão hostil, que também cresce com o tamanho do lote.
- As linhas contam código, testes e documentos juntos.
- Os valores dos nove primeiros lotes vieram arredondados da decisão 0017.
