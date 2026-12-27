# Quem já mediu se um código melhor barateia a mudança

2026-12-27 · T95, pela revisão hostil da teoria (ângulo `claims`), que achou os quatro primeiros; o quinto veio na segunda rodada. A teoria dizia que nenhuma fonte
lida media o custo da mudança: era verdade só porque estas não tinham sido lidas.

| Fonte | O desenho | O que achou, nas palavras dela | O limite |
|---|---|---|---|
| Trivedi e Schmitt (2026), <https://arxiv.org/abs/2605.20049> | experimento: seis pares de repos "that match on architecture, dependencies, and external behaviour, but differ on static-analysis rule violations and cognitive complexity"; 33 tarefas, 660 rodadas com o Claude Code | "agents working on cleaner code use 7 to 8% fewer tokens and reduce file revisitations by 34%"; a taxa de acerto não muda. Nas tarefas que cruzam módulos, −10,7% na entrada; nas de função grande partida em ajudantes, +1,8%: "the two non-calibration tracks pull in opposite directions". "Per-task input-token deltas span -47% to +44% with a median of -4.5%"; no mesmo lado, a rodada mais cara custa cerca de 2,5 vezes a mais barata | a arquitetura é igual nos dois lados; os autores são da SonarSource, e a limpeza é medida pela ferramenta dela |
| Gullstrand Heander et al. (2026), <https://arxiv.org/abs/2610.21914> | observação pré-registrada: 465 PRs de 246 repos, três modelos | "each CodeHealth point was associated with 3.5% to 6.1% lower token cost"; de um PR ruim típico a um bom, "35.0% for deepseek-v4-flash, 28.9% for qwen3-6, and 21.8% for sonnet-5"; "adjusting for the size of the scored files absorbed the association, which we interpret as mediation by file size"; "the estimate is associational, not causal" | mede revisar e consertar, não construir; um autor é da CodeScene, dona da métrica |
| Tornhill e Borg (2022), <https://arxiv.org/abs/2203.04374> | observação: 39 bases de código, 30.737 arquivos, tempo pelo Jira | "resolving issues in low quality code takes on average 124% more time in development" | pessoas, não agentes; os autores perguntam se a qualidade não é baixa por causa dos defeitos; a métrica é da empresa deles |
| Cai et al. (2025), Google | observação: mais de 1.200 projetos em C++ e Java | "the more complex the architecture is (higher propagation cost, more instances of anti-patterns), the more LOC is spent on bug-fixing, rather than adding new features" | correlação; só o resumo foi lido. Usa a medida de C1 |
| Sturtevant (2013), tese do MIT, <https://dsmsuite.github.io/external/CostOfComplexityReport.pdf> | observação: uma empresa, com as medidas de MacCormack | "differences in architectural complexity could account for 50% drops in productivity, three-fold increases in defect density" | pessoas, uma empresa, associação; lidos o resumo e trechos |

**O que isso muda no experimento (T96).** Nenhuma destas variou a massa do canon, então nenhuma diz que tamanho esperar da H1. A
equação da teoria prevê elasticidade 1; um efeito como o da limpeza seria de poucos por cento. A variação entre rodadas
iguais passa de duas vezes: lotes soltos não separam as duas previsões. A mesma tarefa, repetida, em dois canons (T12) é o desenho que
mostra. E o tamanho dos arquivos tem que entrar na conta, porque pode ser ele o efeito.
