# Fontes lidas: os remédios do canon e a escada

Coletado em 2026-12-16. É a leitura que sustenta as seções "A escada" e "Os remédios" da teoria da 0.5
([`canon-theory.md`](../canon-theory.md)). A pergunta veio antes da leitura:

> **Quando uma medida do canon está no vermelho ou no amarelo, que ferramenta o Flow deve oferecer, e em
> que ordem?** E, para a escada: **vale ensinar o agente a escrever menos antes de escrever?**

Cada linha diz como a fonte foi conferida:

- **lida:** a página foi aberta e o que está entre aspas é texto dela;
- **só os dados da publicação:** o título, os autores, o ano e o veículo foram conferidos no registro do
  DOI (Crossref), mas o texto não foi lido, então nada do conteúdo é afirmado aqui;
- **não lida:** a página recusou a leitura.

O que está entre aspas em inglês é citação literal. Os números sem aspas foram lidos na mesma página.

> **Correção, 2026-12-27 (T94).** Relidas pela revisão hostil: os 6,9 da Scott Logic somam três instruções, e a primeira
> ("Provide just one example for any given task, and no commentary or usage examples.") sozinha leva de 108 a 16; e
> Horikawa et al. mediram os commits "with explicit refactoring intent", com ganhos "small but statistically significant".
> A teoria também citava o conteúdo de alguns textos da lista dos não lidos: agora leva a marca ⏳.

## A escada (escrever menos)

| Fonte | Como foi conferida | O que diz | O que muda no desenho |
|---|---|---|---|
| Ponytail, README da versão 4.10.2, licença MIT · <https://cdn.jsdelivr.net/npm/@dietrichgebert/ponytail@4.10.2/README.md> | lida | A regra: "write only what the task needs, and never cut validation, error handling, security, or accessibility". Os sete degraus, na ordem, e o agente para no primeiro que serve: precisa existir? já está no código? a biblioteca padrão faz? a plataforma faz? uma dependência instalada faz? cabe numa linha? só então o mínimo que funciona. "Lazy about the solution, never about reading." Medição própria em sessões reais (12 tarefas, 4 repetições, Haiku 4.5, num projeto FastAPI + React): −54% de linhas, −22% de tokens, −20% de custo, −27% de tempo, 100% seguro. O braço "YAGNI + one-liners": −33% de linhas, −21% de custo, 95% seguro. Fica ligado em toda sessão por dois hooks. | Os degraus são os do F29. A escada vem depois de ler o código, nunca no lugar. O que ela não corta fica escrito junto. O Flow copia a ideia e não instala: um hook sempre ligado mudaria a máquina sem aparecer no ledger. |
| Eberhardt, C. (2026-06-16). *Ponytail? YAGNI!* Scott Logic · <https://blog.scottlogic.com/2026/06/16/ponytail-yagni-and-the-problem-with-prompt-benchmarks.html> | lida | Refez a medição de um tiro só do Ponytail, só com o Haiku. Linhas em média: sem nada 108; "Follow YAGNI principles." 10,4; Ponytail 8,25; "Follow YAGNI principles, and one-liner solutions." 6,9. A comparação original "is not a fair comparison": a base devolve várias opções e todas contam como linhas; não há o prompt de sistema de um agente; as tarefas são triviais. E: a eficácia de uma skill depende da skill, do modelo e do ambiente juntos. | Cada degrau só fica se ganhar da frase mais curta que diz o mesmo (o banco de provas, T12). A medição tem que ser em tarefas de verdade, dentro do ambiente de verdade. |
| JetBrains (2026-07). Teste do Ponytail com o Claude · <https://blog.jetbrains.com/ai/2026/07/ponytail-skill-claude-tested/> | não lida (a página recusou) | — | Nenhum número dela entra na teoria. |
| GitClear (2025). *AI Copilot Code Quality: 2025 Look Back at 12 Months of Data* · <https://www.gitclear.com/ai_assistant_code_quality_2025_research> | lida | 211 milhões de linhas mudadas, de 2020 a 2024. As linhas movidas (o sinal de refatoração) caíram "from 25% of changed lines in 2021, to less than 10% in 2024"; as copiadas e coladas subiram "from 8.3% to 12.3%". | Com assistentes, o padrão é acrescentar e copiar, não reusar nem mover. A escada (reusar antes de escrever) e os remédios (mover o que está no lugar errado) atacam exatamente essas duas quedas. |
| Fowler, M. (2015). *Yagni* · <https://martinfowler.com/bliki/Yagni.html> | lida | O princípio: não construir uma capacidade antes de ela ser necessária ("you shouldn't build it until it's necessary"). | O primeiro degrau. |
| Fowler, M. (2015). *Beck Design Rules* · <https://martinfowler.com/bliki/BeckDesignRules.html> | lida | As quatro regras do design simples, de Kent Beck, do fim dos anos 1990. | O último degrau ("o mínimo que funciona") tem essa origem. |

## Os remédios (consertar a estrutura)

| Fonte | Como foi conferida | O que diz | O que muda no desenho |
|---|---|---|---|
| Dinu, Mihăescu, Rebedea (2026). *SmellBench: Evaluating LLM Agents on Architectural Code Smell Repair*. arXiv:2605.07001 · <https://arxiv.org/abs/2605.07001> | lida (o resumo e a primeira metade) | 11 configurações de agente, 65 defeitos de arquitetura apontados por um detector no scikit-learn. "Expert validation reveals that 63.1% of detected smells are false positives". "the best agent achieves a 47.7% resolution rate". "the most aggressive agent introduces 140 new smells"; "repair aggressiveness and net codebase quality are inversely related". | **Confirmar o diagnóstico antes de tratar:** a maioria do que o detector aponta pode ser erro da régua. **Remédio em passos pequenos e conservadores.** **Medir depois:** um conserto pode criar defeitos novos. |
| Gautam et al. (2025). *RefactorBench: Evaluating Stateful Reasoning in Language Agents Through Code*. ICLR 2025. arXiv:2503.07832 · <https://arxiv.org/abs/2503.07832> | lida | 100 tarefas de refatoração em vários arquivos. Os agentes resolvem "only 22% of tasks with base instructions"; uma pessoa, com pouco tempo, 87%. Falhas: não achar todos os lugares; estados intermediários quebrados; "context flooding and losing sight of objectives". | Uma refatoração grande numa tacada só falha. O remédio vira itens pequenos no plano, cada um construído e testado sozinho; o plano é a memória. |
| Horikawa et al. (2025). *Agentic Refactoring: An Empirical Study of AI Coding Agents*. Aceito na ACM TOSEM. arXiv:2511.04824 · <https://arxiv.org/abs/2511.04824> | lida (o resumo) | 51.412 refatorações em 12.256 pull requests de agentes. As mais comuns são renomear variável (7,6%) e trocar o tipo de uma variável (6,8%). "agentic refactoring yields small but statistically significant improvements in structural metrics". | Por conta própria, o agente mexe muito no detalhe, e a estrutura melhora pouco. O remédio estrutural precisa ser pedido, com a medida na mão. |
| Waseem, Ahmad, Abrahamsson (2026). *When LLM-Generated Refactorings Ripple*. arXiv:2610.24790 · <https://arxiv.org/abs/2610.24790> | lida (o resumo) | 1.455 refatorações geradas em 15 repositórios Java: "1,365 candidates (93.8%) are classified as High Contract/Dependency Risk"; "106 (7.3%) have at least one detected broken downstream caller". Tratar como "candidates requiring staged repository-level verification". | **A rede vem antes da cirurgia:** com a cobertura no vermelho, o primeiro remédio é testar o que existe, qualquer que seja o peso das outras medidas. |
| Cordeiro, Noei, Zou (2024). *An Empirical Study on the Code Refactoring Capability of Large Language Models*. arXiv:2411.02320 · <https://arxiv.org/abs/2411.02320> | lida (o resumo) | Um modelo "reduces code smells by 20.1% more than developers" em defeitos sistemáticos; "developers handle complex, context-dependent issues better". | Simplificar (local) é o remédio em que o agente é mais forte. Modularizar (depende do contexto) pede a decisão do autor nas fronteiras. |
| Özkan, Babur, van den Brand (2023, v4 2025). *Domain-Driven Design in Software Development: A Systematic Literature Review*. arXiv:2310.01905 · <https://arxiv.org/abs/2310.01905> | lida (o resumo) | 36 estudos. "Adopting DDD benefits software development"; "More empirical evaluations and open discussions on challenges are needed". | O desenho guiado pelo domínio é prática larga com prova fina: como remédio, vale ●●○, não ●●●. |
| Evans, E. *DDD Reference* · <https://www.domainlanguage.com/ddd/reference/> | lida (a página de entrada) | O resumo dos padrões do livro de 2004 (*Domain-Driven Design: Tackling Complexity in the Heart of Software*). | A fonte dos termos do passo "o domínio": contexto delimitado, linguagem ubíqua, mapa de contextos. |
| Parnas, D. L. (1972). *On the criteria to be used in decomposing systems into modules*. CACM 15(12) · <https://doi.org/10.1145/361598.361623> | só os dados da publicação | — | O critério clássico de onde cortar um módulo; o texto entra depois de lido (T11). |
| Fowler, M. (2024). *Strangler Fig* · <https://martinfowler.com/bliki/StranglerFigApplication.html> | lida | "The alternative that my colleagues and I prefer, is to do a gradual process of modernization." | Mover aos poucos, com o velho e o novo convivendo, em vez de reescrever. |
| *Characterization test*, Wikipédia · <https://en.wikipedia.org/wiki/Characterization_test> | lida | "a means to describe (characterize) the actual behavior of an existing piece of software"; "This term was coined by Michael Feathers." | O remédio "testar o que existe": travar o que o código faz hoje antes de mexer. |
| Fowler, M. (2009). *Technical Debt Quadrant* · <https://martinfowler.com/bliki/TechnicalDebtQuadrant.html> | lida | "the useful distinction isn't between debt or non-debt, but between prudent and reckless debt." | Nem toda dívida pede remédio: num protótipo de vida curta, não pagar é prudente. A conta do retorno diz quando. |
| Letouzey, J.-L. (2012). *The SQALE method for evaluating Technical Debt*. MTD 2012 · <https://doi.org/10.1109/MTD.2012.6225997>; e *SQALE*, Wikipédia · <https://en.wikipedia.org/wiki/SQALE> | só os dados da publicação; a Wikipédia, lida | A Wikipédia: cada regra tem um custo de conserto, "the necessary remediation cost for bringing the source code to conformity". | Já existe um método que liga cada medida a um custo de conserto. A ordem de prioridade dele não estava na página lida; entra depois (T11). |
| Chroma (2025). *Context Rot: How Increasing Input Tokens Impacts LLM Performance* · <https://www.trychroma.com/research/context-rot> | lida | 18 modelos: "their performance grows increasingly unreliable as input length grows." | O que se lê a mais não custa só tokens: aumenta o erro. A massa pesa duas vezes. |
| Liu et al. (2023). *Lost in the Middle: How Language Models Use Long Contexts*. TACL. arXiv:2307.03172 · <https://arxiv.org/abs/2307.03172> | lida (o resumo) | O desempenho "significantly degrades when models must access relevant information in the middle of long contexts". | Idem. |
| Jimenez et al. (2024). *SWE-bench*. ICLR 2024. arXiv:2310.06770 · <https://arxiv.org/abs/2310.06770> | lida (parte) | "as total context length increases, Claude 2's performance drops considerably; behavior that is also observed in other models." | Idem. |

Com só os dados da publicação conferidos, e por isso sem nenhuma afirmação de conteúdo na teoria:
MacCormack, Rusnak e Baldwin 2006 (<https://doi.org/10.1287/mnsc.1060.0552>); McCabe 1976
(<https://doi.org/10.1109/TSE.1976.233837>); Gall, Hajek e Jazayeri 1998
(<https://doi.org/10.1109/ICSM.1998.738508>); Zimmermann et al. 2005
(<https://doi.org/10.1109/TSE.2005.72>); Inozemtseva e Holmes 2014
(<https://doi.org/10.1145/2568225.2568271>); Romano et al. 2020
(<https://doi.org/10.1109/TSE.2018.2842781>; o `principles.md` cita 2016, a conferir); Mo, Cai, Kazman e
Xiao 2015 (<https://doi.org/10.1109/WICSA.2015.12>); Garcia et al. 2009
(<https://doi.org/10.1109/CSMR.2009.59>); Kim, Zimmermann e Nagappan 2014
(<https://doi.org/10.1109/TSE.2014.2318734>); Melton e Tempero 2007
(<https://doi.org/10.1007/s10664-006-9033-1>); Stevens, Myers e Constantine 1974
(<https://doi.org/10.1147/sj.132.0115>); Bavota et al. 2015
(<https://doi.org/10.1016/j.jss.2015.05.024>); Fontana et al. 2017
(<https://doi.org/10.1109/ICSAW.2017.16>); Cunningham 1992 (<https://doi.org/10.1145/157709.157715>).

## As skills de desenho guiado pelo domínio que já existem

Uma busca achou mais de quinze skills públicas com esse nome para agentes de código. Duas foram abertas:

| Skill | Como foi conferida | O que é | O que falta, para o que o Flow precisa |
|---|---|---|---|
| `domain-driven-design`, da coleção `antigravity-awesome-skills` · <https://raw.githubusercontent.com/sickn33/antigravity-awesome-skills/main/skills/domain-driven-design/SKILL.md> | lida inteira (cerca de 85 linhas) | A parte estratégica: pede subdomínios, contextos delimitados e um glossário, e encaminha a parte tática para outra skill. Não declara licença. | Não lê a estrutura do código nem o grafo de dependências antes de propor. Não mede nada antes nem depois. |
| `tactical-ddd`, de `claude-skillz` · <https://skills.sh/ntcoding/claude-skillz/tactical-ddd> | lida só a página de entrada | A parte tática: uma lista de princípios (isolar a lógica do domínio, agregados em volta de invariantes, objetos de valor imutáveis, repositórios). | Na parte lida, não se vê leitura do grafo nem medição. A licença não aparece. |

**A leitura:** essas skills ensinam o vocabulário do domínio, e partem do zero ou da conversa. Nenhuma
das duas parte de uma medida, nem fecha com ela. O que o Flow tem de próprio é o começo (o grafo e o
histórico do `canon_stats` dizem onde a fronteira de hoje está errada) e o fim (a medida que chamou o
remédio tem que mexer). O miolo, o vocabulário do domínio, vem do Evans.

## O que ficou sem conferir

- O teste da JetBrains com o Ponytail (a página recusou a leitura).
- O texto dos artigos clássicos listados acima: só os dados da publicação.
- A ordem de prioridade do método SQALE.
- A segunda metade do SmellBench (o gargalo e a recomendação de prática vieram de um resumo automático, e
  por isso não entram na teoria).
