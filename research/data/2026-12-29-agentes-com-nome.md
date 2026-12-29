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
