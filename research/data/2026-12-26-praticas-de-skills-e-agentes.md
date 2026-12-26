# Práticas de skills e agentes: onde o Flow está

Coletado em 2026-12-26, na versão 0.18.3. A pergunta, nas palavras do autor:

> **"deep research de práticas: quais estamos aderentes e quais não estamos. quais deveríamos estar, quais são
> opcionais, quais são descartáveis."**

Fontes, baixadas neste dia; lidas nas seções que tocam o que o Flow faz, não de ponta a ponta:

- [A] <https://agentskills.io/skill-creation/evaluating-skills>
- [B] <https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices>
- [S] <https://code.claude.com/docs/en/skills>
- [G] <https://code.claude.com/docs/en/sub-agents>
- [C] <https://code.claude.com/docs/en/commands>

Nenhuma hipótese foi escrita antes: é uma comparação, não um experimento. Os vereditos são proposta do Claude; valem
depois que o autor os aceitar. Tokens estimados (caracteres ÷ 4). Nada aqui foi testado numa sessão nova.

## Aderente

| Prática | Fonte | No Flow |
|---|---|---|
| `SKILL.md` com menos de 500 linhas | B, S | o maior, `/flow`, tem 338 |
| descrição com o que faz e quando usar, até 1.024 caracteres | B | a maior tem 951 |
| script para o que é determinístico | B | `flow.py`, `canon_stats.py`, `targets.py` |
| plano, validação, execução | B | o plano com um sim; `--since` avisa do plano quebrado |
| modelo de saída | B | os blocos que o script imprime, colados como saem |
| explicar o porquê em vez de gritar | A | nenhum NEVER, MUST ou ALWAYS nos textos |
| subagente para trabalho isolado que devolve um resumo | G | a revisão hostil e o verificador |
| caminhos com barra normal | B | sim |

## Deveríamos

| Prática | Fonte | No Flow | Item |
|---|---|---|---|
| avaliar cada skill com frases reais, contra uma base | A, B, S | a suíte testa scripts e textos; nenhum teste roda uma skill | T90 |
| skill que o modelo precisa chamar não leva `disable-model-invocation` | S | `/canon` leva, e o automático manda chamá-la | F189 |
| o mais importante nos primeiros 5.000 tokens (o que volta depois da compactação) | S | `/flow` tem uns 7.400 | F182 |
| sumário em arquivo de referência com mais de 100 linhas | B | `contract.md` (361) e `principles.md` (165) não têm | F182 |
| referências a um nível do `SKILL.md` | B | `/feature` leva a `/hostile`, que leva a `angles.md` | T92 |
| só o que o modelo não sabe; sem história | B, S | ids do plano nos textos das skills e do contrato | F182 |
| `[ ]` no lugar de `<` `>` na descrição | S | cinco descrições | F182 |
| agente com arquivo próprio, ferramentas, modelo e carga | G | os agentes são genéricos | F175, F176 |

## Opcional

| Prática | Fonte | Por que opcional | Item |
|---|---|---|---|
| dados injetados no texto da skill | S | poupa uma chamada, mas um comando que falha derruba a skill | F183 |
| `allowed-tools` | S | menos pedidos de permissão; o de `/canon` libera qualquer `python` e `git` | F183 |
| testar com todos os modelos que vão usar | B | só pesa quando o time tiver modelos menores | F190 |
| comparação às cegas entre duas versões | A | é o que o setor usa para comparar os dois planos | F190 |
| agente que chama agente (até três níveis) | G | nenhum caso medido no Flow que peça | - |
| memória persistente do agente | G | o razão e o plano já guardam; mais um estado para conferir | - |

## Descartável

| Prática | Fonte | Por quê |
|---|---|---|
| nome no gerúndio | B | a fonte aceita outras formas; os nomes já são conhecidos de quem usa |
| `context: fork` nas skills do Flow | S | elas dependem da conversa, e o subagente não a vê |
| `model` e `effort` no cabeçalho da skill | S | brigaria com o time de cada projeto (decisão 0024) |
| trocar a revisão hostil por `/code-review` | C | o contrato é outro: aqui um bug precisa de um teste vermelho |
| `paths` | S | o Flow é chamado por comando, não por tipo de arquivo |

## Os setores e a documentação

- Sem carga definida, um subagente usa a da sessão só quando roda no mesmo modelo; em outro modelo ela não se aplica
  [G]. O júnior e o pleno "com o mesmo effort" precisam da carga dita na chamada.
- O modelo dito na chamada vence o do arquivo do agente [G]: o arquivo guarda a persona, a chamada guarda o lugar na
  régua.
- As fontes comparam duas versões de uma skill, com e sem, e não dois modelos na mesma tarefa: a calibração do setor
  é desenho do autor, sem número publicado nestas páginas que a sustente ou derrube.
