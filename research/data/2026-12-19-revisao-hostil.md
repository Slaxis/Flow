# A revisão hostil posta à prova

Coletado em 2026-12-19, na construção do F51 (decisão 0012). Um agente novo (`claude-opus-5-5`) por caso, com o
texto da seção 2 do `skills/hostile/SKILL.md` e nada mais.

## A pergunta

Ela acha um bug que existe, com um teste vermelho pelo motivo alegado, e fica quieta diante de código bom? O critério
foi escrito antes: achar os 3 plantados e não inventar bug no caso limpo; senão, não liga por padrão.

## Os casos inventados

Quatro módulos de 30 linhas em Python, com testes verdes. Em três há um bug plantado; em dois, nenhum conhecido.

| Caso | Ângulo | Plantado | O que veio | Tokens | Tempo |
|---|---|---|---|--:|--:|
| lista de preços | `stale` | o desconto não limpa o total guardado | o plantado | 37,8k | 17 s |
| barramento de eventos | `reentry` | quem sai durante o aviso faz pular o seguinte | o plantado, e mais um real que não era conhecido | 39,8k | 27 s |
| lugares por sala | `collision` | `sala/convidado` juntos na chave | o plantado | 37,9k | 15 s |
| últimas leituras | `promise` | nenhum | **um bug só da letra da frase** (um tamanho de 2⁶³) | 39,2k | 18 s |

O último falhou no critério. A regra ganhou uma frase ("a entrada é uma que o uso real traria; o que só quebra a
letra de uma frase é pergunta de design") e os casos limpos foram repetidos, com outro agente cada:

| Caso | Ângulo | Plantado | O que veio | Tokens | Tempo |
|---|---|---|---|--:|--:|
| últimas leituras | `promise` | nenhum | nenhum bug, 4 perguntas | 37,2k | 13 s |
| barramento consertado | `reentry` | nenhum | nenhum bug, 3 perguntas | 38,2k | 52 s |

## O caso real: o `flow.py` (F53)

Dois ângulos sobre o arquivo, com 10k tokens e 135 testes verdes em volta.

| Ângulo | Testes vermelhos | Tokens | Tempo |
|---|--:|--:|--:|
| `collision` | 5 | 116,3k | 2 min 19 s |
| `promise` | 5 | 119,9k | 2 min 55 s |

- Os 10 testes foram rodados de novo e todos falham pelo motivo alegado: são **8 bugs distintos** (dois vieram pelos
  dois ângulos).
- Os 8 também falham na 0.9.7: **nenhum era da mudança em revisão.** Daí a regra do bug antigo, que vai ao autor e não
  se conserta dentro da feature.
- Três hipóteses eram da mudança, e ganharam teste e conserto.

## A segunda rodada: `scoreboard.py` e `flow.py` (F49 e F52)

| Ângulo | Testes vermelhos | Tokens | Tempo |
|---|--:|--:|--:|
| `collision` | 3 | 118,0k | 2 min 3 s |
| `promise` | 5 | 144,2k | 2 min 30 s |

- **Um era da mudança:** uma flag digitada para desligar a guardada não chegava ao `/feature`. A suíte passava, e dois
  testes escritos pela sessão que construiu afirmavam o comportamento errado.
- Dos outros 7, 2 já tinham vindo na primeira rodada e 5 são novos, todos de código que já existia.
- **No total das duas rodadas:** 4 bugs da mudança (3 deles vindos de hipóteses), 13 antigos, 498k tokens.

## Os limites

- São poucos casos, escritos pela mesma sessão que escreveu a skill, e o bug plantado é pequeno e perto da superfície.
- Cerca de 37k dos tokens de cada agente são o custo fixo de abrir um agente, não a leitura do código.
- O que dirá se ela vale: as correções $c_t$ que o autor acha sozinho no teste, por release, antes e depois (F49).
