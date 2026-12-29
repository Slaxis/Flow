# Um agente abre com o nome, o modelo e a carga que o Flow escolher?

Teste de fumaça do T88 (decisão 0024), em 2026-12-29, no Claude Code 2.1.358, com a sessão em Opus 5.6 e carga `medium`.
**As hipóteses foram escritas e salvas no git antes de abrir o primeiro agente.**

## O que se espera

Da documentação do Claude Code, lida inteira em 2026-12-26 (`2026-12-26-praticas-de-skills-e-agentes.md`):

| # | Hipótese | Cai se |
|:-:|---|---|
| E1 | Um agente criado em `.claude/agents/` com a sessão já aberta pode ser chamado pelo nome, sem reiniciar | a chamada não acha o nome |
| E2 | Sem nada na chamada, valem o modelo e a carga escritos no arquivo do agente | roda no modelo ou na carga da sessão |
| E3 | O modelo e a carga da chamada vencem os do arquivo | valem os do arquivo |
| E4 | Sem carga no arquivo nem na chamada, no modelo da sessão, vale a carga da sessão | aparece outra carga |
| E5 | Sem carga no arquivo nem na chamada, em outro modelo, a carga da sessão **não** vale | aparece `medium` por herança |
| E6 | O Claude Code não impõe teto: uma chamada com carga acima da sessão roda acima dela | a carga é cortada na da sessão |
| E7 | O modelo que rodou fica no registro que o ledger lê; a carga, não se sabe | o modelo não aparece, ou é outro |
| E8 | A carga da sessão pode ser lida por uma skill e por um script | nenhum dos dois a vê |

Como se mede: cada agente roda um só comando, que imprime a carga que ele enxerga (`CLAUDE_EFFORT`), e o modelo vem do registro da
sessão, nunca do que o agente diz de si. Um agente por caso: mostra o que acontece, não com que frequência.

## O que aconteceu

Medido depois das hipóteses. Modelo e carga saíram do registro da sessão; a carga impressa pelo agente bateu com ele em todos os
casos. "Arquivo" é o que está escrito no agente; "—" é nada.

| Caso | Sessão | Arquivo | Chamada | Rodou em |
|:-:|---|---|---|---|
| a | Opus 5.6, medium | sonnet, low | — | Sonnet 5.6, low |
| b | Opus 5.6, medium | sonnet, low | opus, high | Opus 5.6, high |
| c | Opus 5.6, medium | — | — | Opus 5.6, medium |
| c2 | Opus 5.6, high | — | — | Opus 5.6, high |
| d | Opus 5.6, medium | — | sonnet | Sonnet 5.6, medium |
| d2 | Opus 5.6, high | — | sonnet | Sonnet 5.6, **medium** |
| h2 | Opus 5.6, high | — | haiku | Haiku 5.5, **medium** |
| e | Opus 5.6, medium | agente geral, sem arquivo | haiku, low | Haiku 5.5, low |
| f | Opus 5.6, medium | sonnet, low | xhigh | Sonnet 5.6, **xhigh** |

Quando um agente novo passa a existir para uma sessão já aberta:

| A pasta `.claude/agents/` existia quando a sessão abriu? | No mesmo turno, até 45 s depois | Na mensagem seguinte |
|---|---|---|
| sim | não achou | achou |
| não | não achou | **não achou**: só numa sessão nova |

| # | Veredito |
|:-:|---|
| E1 | **caiu em parte:** só a partir da mensagem seguinte, e só se a pasta já existia |
| E2 | ficou de pé (a) |
| E3 | ficou de pé (b, f): cada um por si; a carga da chamada muda a carga e deixa o modelo do arquivo |
| E4 | ficou de pé (c, c2) |
| E5 | ficou de pé (d2, h2): com a sessão em `high`, os dois rodaram em `medium`. O caso d sozinho não separava |
| E6 | ficou de pé (f): `xhigh` numa sessão `medium`. **O teto é trabalho do Flow** |
| E7 | ficou de pé, e a carga também está lá: o campo `effort` de cada resposta |
| E8 | ficou de pé: a skill por `${CLAUDE_EFFORT}`, o script pela variável `CLAUDE_EFFORT`. O modelo da sessão não está no ambiente |

## O que não foi medido

- Um caso de cada, num computador, numa versão. O campo `effort` do registro não está na documentação e pode mudar.
- A pasta testada foi a do projeto; a do usuário (`~/.claude/agents`), onde o instalador vai pôr os agentes, deve seguir a mesma
  regra, e o F175 confere. Também não se testou se `/reload-skills` traz um agente novo.
- Um modelo acima do da sessão, e agentes que abrem agentes.
- As sessões das duas tabelas, fora o caso e, rodaram sem tela (`claude -p`), numa pasta descartável. A primeira resposta do mesmo
  turno foi vista também na sessão com tela.
