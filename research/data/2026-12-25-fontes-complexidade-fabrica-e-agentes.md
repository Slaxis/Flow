# Fontes lidas: o perfil da complexidade, a fábrica escura e o grafo de agentes

Coletado em 2026-12-25. A pergunta veio antes da leitura, nas palavras do autor:

> **"a complexidade tem subcategorias (if, for, except, etc) que estão sendo agregadas e não diferenciadas. estar
> complexo por uma cadência de if é diferente de estar complexo por um monte de for e podem ser remédios
> diferentes."**

> **"quais são os remédios pra cada problema (gravidade em cada coluna?) eles são documentados pela eng de
> software? [...] o flow é um análogo ao que estão chamando de 'dark factory', que são vários agentes trabalhando
> em conjunto. [...] é uma skill + um agente num effort sem contexto, que atua numa tarefa especializada. Então o
> próprio flow controlador de fora é o 'chefe' da coisa. o trabalho dele é girar a roda e chamar o agente
> especializado. mas o agente especializado também pode decidir chamar agentes especializados. [...] a
> modularização do flow são os isolamentos agente (modelo + effort) + skill que é evocado numa situação
> direcionada pelo agente de cima. Então é um grafo de chamadas."**

## O que se esperava antes de ler

Escrito antes de as buscas da literatura voltarem (só a leitura da documentação do Claude Code tinha voltado):

| | Hipótese | O que a derruba |
|---|---|---|
| Ha | Os tipos de decisão não pesam igual para quem lê: aninhamento e laços pesam mais que uma cadeia plana de `if`. | Um experimento em que as formas custam o mesmo, ou em que só o tamanho explica. |
| Hb | Cada forma tem um remédio com nome nos catálogos clássicos de refatoração. | Uma forma sem remédio documentado. |
| Hc | As fábricas escuras trocam a leitura humana do código por validação de comportamento, com uma medida parecida com a satisfação, e têm algum mecanismo contra a decadência do código. | Uma fábrica sem medida de comportamento, ou que não cuida da decadência e vai bem. |
| Hd | Dividir o trabalho entre agentes de contexto isolado paga em tarefas independentes e custa em tarefas acopladas; erro e custo crescem com a profundidade. | Ganho igual nos dois tipos de tarefa, ou sem perda com a profundidade. |
| He | O que liga agentes sem contexto comum é um artefato durável fora deles (arquivos, git, o plano). | Sistemas que funcionam só por mensagens entre agentes. |
| Hf | A saúde do código muda o resultado do agente que mexe nele. | Estudos em que o agente vai igual em código saudável e doente. |

## Como foi lido

Quatro agentes de busca em paralelo, um por frente (os tipos de decisão, a fábrica escura, agentes que chamam
agentes, a documentação do Claude Code), e depois duas conferências separadas, que buscaram de novo 24 páginas e
procuraram nelas as frases que sustentam o desenho. Cada linha diz como a fonte foi conferida:

- **conferida:** a frase entre aspas foi achada de novo na fonte, numa leitura separada da busca: a página buscada
  outra vez, ou a frase procurada no texto que o agente extraiu do PDF;
- **lida pelo agente:** o agente de busca abriu a fonte e leu o trecho; ninguém conferiu depois;
- **só o resumo da busca:** veio do resultado de uma busca na web; o texto não foi lido, e não entra na teoria antes
  de ser.

As medidas deste repo (o perfil, as skills como módulos, o razão) foram feitas antes de as hipóteses serem escritas:
são descrição, não teste de hipótese. Este arquivo ainda não é a base de nenhum item do plano.

## Os tipos de decisão pesam diferente?

| Fonte | Como foi conferida | O que diz | O que muda no desenho |
|---|---|---|---|
| Ajami, S., Woodbridge, Y. e Feitelson, D. G. (2019). *Syntax, predicates, idioms: what really affects code complexity?* Empirical Software Engineering 24, 287–328 (antes, ICPC 2017) · doi 10.1007/s10664-018-9628-3 | conferida (no texto extraído) | 220 programadores profissionais leem trechos com a mesma função e estruturas diferentes; mede tempo e erro. "The snippets using for took more than twice as long to interpret, and led to more errors." "Snippets with 3 ranges took 16.5% more time than snippets with 2 on average". Condição composta contra `if` aninhado: "practically all the comparisons were not statistically significant, and effect sizes were small"; o aninhado "is not significantly harder, even though these code snippets are much longer when counting LOC and have deeper nesting. This contradicts common wisdom regarding LOC and nesting as indicators of complexity." | O laço pesa mais que o `if`, mais de duas vezes. O aninhamento de `if`, sozinho, não pesou. O tamanho da condição pesa. |
| Peitek, N. e outros (2021). *Program Comprehension and Code Complexity Metrics: An fMRI Study*, ICSE · <https://se.cs.uni-saarland.de/publications/docs/PAP+21.pdf> | conferida (no texto extraído) | 19 participantes, 16 trechos, no aparelho de ressonância. "McCabe has no correlation to neither response time nor correctness." "some simple control-flow metrics, such as the number of branching statements or the maximum loop depth, correlate more strongly than McCabe." A complexidade cognitiva "shows an improvement over McCabe, but only a small correlation, at best". Em vez de uma métrica que abrace tudo, "it may instead be worthwhile to use a basket of" medidas simples e dirigidas. | É o perfil: uma cesta de medidas simples no lugar da soma. A fundura dos laços e a contagem de desvios são as duas que o estudo nomeia. |
| Scalabrino, S. e outros (2017, 2019). *Automatically Assessing Code Understandability*, ASE e TSE · <https://www.cs.wm.edu/~denys/pubs/TSE'19-Understandability.pdf> | conferida (no texto extraído) | 121 métricas, 63 desenvolvedores, 444 avaliações: "none of the considered metrics exhibit a significant correlation with either the perceived or the actual understandability." | Nenhum número sozinho mede o entendimento: o perfil encaminha o remédio, não mede o custo. |
| Campbell, G. A. (v1.7, 29 ago 2023). *Cognitive Complexity: a new way of measuring understandability*, SonarSource · <https://www.sonarsource.com/docs/CognitiveComplexity.pdf> | conferida (as listas de regras, no texto extraído) | Soma 1 para cada `if`, `else if`, `else`, ternário, `switch`, laço, `catch`, salto com rótulo, sequência de operadores lógicos e método num ciclo de recursão. O aninhamento soma mais 1 por nível a `if`, ternário, `switch`, laços e `catch`. "A switch and all its cases combined incurs a single structural increment." Segundo o agente, as regras vêm da intuição da autora, não de dado. | A régua que pesa o aninhamento existe, com regras publicadas, e é a de uma ferramenta de mercado. |
| Muñoz Barón, M., Wyrich, M. e Wagner, S. (2020). *An Empirical Validation of Cognitive Complexity as a Measure of Source Code Understandability*, ESEM · <https://arxiv.org/abs/2007.12520> | conferida (o primeiro número, no texto extraído); o resto, lido pelo agente | Meta-análise de 10 estudos e 427 trechos. Com o tempo de leitura: "a large positive correlation of 0.54", intervalo [0,24; 0,75]. Com a nota de quem leu, −0,29; com o acerto, −0,13 [−0,45; 0,21]; com medidas fisiológicas, 0,00. | A régua pesada acompanha o tempo de leitura e não acompanha o acerto. |
| Wiese, Rafferty e Moseke · <https://par.nsf.gov/servlets/purl/10223173> | conferida (os números, no texto extraído) | 125 estudantes: "74% of students correctly identified whether the code would accomplish the task with separate conditions, compared to 62% when conditions were conjoined". | A condição composta custa mais ao iniciante que os `if` separados. |
| Hao e outros (2023), Frontiers in Neuroscience · doi 10.3389/fnins.2022.1065366 | lida pelo agente | EEG, 27 programadores. Um `switch` fácil conta na complexidade ciclomática como laços intrincados; "do not assume that nesting always increase the code complexity". | A cadeia regular infla o número sem custar. |
| Jbara, A., Matan, A. e Feitelson, D. G. (2012, 2014), ICPC e EMSE 19(5); Jbara e Feitelson (2014), ICPC | só o resumo da busca | No Linux, mais de 800 funções com complexidade acima de 50, muitas bem estruturadas; a complexidade percebida não acompanha o número. Versões regulares "lead to better comprehension, while taking similar time, despite being longer and having higher MCC". | O mesmo. |
| Lavazza e outros (2023), JSS 197; Esposito e outros · <https://arxiv.org/abs/2303.07722> | só o resumo da busca; o segundo, o resumo do artigo lido pelo agente | A complexidade cognitiva não é melhora significativa sobre as medidas antigas; com 216 desenvolvedores em começo de carreira, as duas são "modest predictors". | Contra trocar a régua do alarme. |
| Landman, D. e outros (2016), JSEP 28(7) · <https://homepages.cwi.nl/~jurgenv/papers/JSEP-2015.pdf> | lida pelo agente | 17,6 milhões de métodos Java e 6,3 milhões de funções C: a complexidade ciclomática e as linhas têm R² de 0,40 e 0,44; "we do not conclude that CC is redundant with SLOC". | A complexidade não é só tamanho. |
| Nejmeh, B. (1988), CACM 31(2), a medida NPATH | a fórmula, lida pelo agente na documentação de uma ferramenta | Multiplica os comandos em sequência e soma dentro de um `if`: N `if` planos dão 2^N caminhos, e N aninhados, cerca de N+1. É a ordem oposta à da complexidade cognitiva. | Não há ordem assentada entre o plano e o aninhado. |
| Gil, Y. e Lalouche, G. (2017), EMSE 22; Feitelson, D. G. (2023), CACM; Shepperd, M. (1988), Software Engineering Journal 3(2) | só o resumo da busca | A validade de uma métrica é previsível pela correlação dela com o tamanho. A complexidade é "only one of many factors". A ciclomática é "questionable on both theoretical and empirical grounds". | Contra dar peso demais a qualquer régua de complexidade. |

## Os limites que as ferramentas usam

São convenção, não medida. Lidos pelo agente no código ou na documentação de cada ferramenta; só a frase do NIST foi
conferida.

| Coluna | Limite | Onde |
|---|---|---|
| Decisões no total (McCabe) | 10 | NIST SP 500-235 (Watson e McCabe, 1996): "The original limit of 10 as proposed by McCabe has significant supporting evidence, but limits as high as 15 have been used successfully as well." Sonar S1541 (Java) e PMD: 10. Sonar em Python: 15. ESLint `complexity`: 20. No Ruff e no flake8 a regra vem desligada. |
| Complexidade cognitiva | 15 | Sonar S3776; PMD |
| Níveis de aninhamento | 3, 4 ou 5 | 3: Sonar S134 em Java, PMD, e o estilo do kernel do Linux ("if you need more than 3 levels of indentation, you're screwed anyway, and should fix your program"). 4: Sonar em Python, ESLint `max-depth`. 5: Pylint R1702 |
| Desvios por função | 12 | Pylint R0912 |
| Operadores numa condição | 3 ou 5 | Sonar S1067: 3. Pylint R0916: 5 |
| Braços de um `switch` | 30, ou isento | Sonar S1479: 30. O NIST isenta do limite o módulo que é uma só decisão múltipla; o ESLint tem a variante que conta o `switch` inteiro como 1 |
| Ternário aninhado | proibido, sem número | Sonar S3358; ESLint `no-nested-ternary` |
| Caminhos (NPATH) | 200 | PMD |
| Retornos e comandos | 6 e 50 | Pylint R0911 e R0915 |

## A forma e o remédio

Os nomes de Fowler foram lidos pelo agente no catálogo (<https://refactoring.com/catalog/>, *Refactoring*, 2ª ed.,
2018); os de Kerievsky, no catálogo de *Refactoring to Patterns* (2004); de McConnell (*Code Complete*, 2ª ed., 2004),
só os títulos de capítulo e de seção, pelo resumo da busca. As páginas do catálogo trazem só o antes e o depois: a
ligação entre a forma e o remédio é leitura nossa.

| Forma | Remédio com nome | Fonte |
|---|---|---|
| Cadeia longa de `if`/`elif`, ou `switch` | Um só `switch` grande: cada braço vira uma chamada (Extract Function). O mesmo `switch` repetido em vários lugares (o mau cheiro "Repeated Switches"): Replace Conditional with Polymorphism. Introduce Special Case. Replace Conditional Dispatcher with Command; Replace Conditional Logic with Strategy. Métodos guiados por tabela. | Fowler; Kerievsky; McConnell, cap. 18 |
| Aninhamento fundo | Replace Nested Conditional with Guard Clauses (o retorno cedo); Decompose Conditional; Extract Function; Compose Method. | Fowler; Kerievsky; McConnell, §19.4 "Taming Dangerously Deep Nesting" |
| Um laço que faz vários trabalhos | Split Loop, e depois cada laço vira uma função; Replace Loop with Pipeline (o mau cheiro "Loops"); Split Phase. Em Fowler, laços em sequência são o resultado do Split Loop, não um mau cheiro. | Fowler |
| Condição composta | Decompose Conditional (a condição ganha nome); Consolidate Conditional Expression; Extract Variable. | Fowler; McConnell, §19.1 |
| Ternário aninhado | Nenhuma entrada de catálogo; as ferramentas só proíbem. O mais próximo: Extract Variable e cláusulas de guarda. | — |
| Muitos tratadores de exceção | Replace Exception with Precheck. Nenhuma entrada para "tratadores demais". | Fowler |

## O remédio se paga?

| Fonte | Como foi conferida | O que diz | O que muda no desenho |
|---|---|---|---|
| Bavota, G. e outros (2012). *When does a refactoring induce bugs? An empirical study*, SCAM · <https://people.lu.usi.ch/bavotg/papers/scam2012.pdf> | conferida (no texto extraído) | "the percentage of bugs fixes likely induced by refactorings is relatively low (i.e., 15%), there are some specific kinds of refactorings that are very likely to induce fixes." Os dois que o texto nomeia mexem em hierarquia de classes (Pull Up Method, Extract Subclass); segundo o agente, 40% neles. | O remédio tem risco, e o risco depende do movimento. Os movimentos do `simplify.md` não estão entre os mais arriscados. |
| Kim, M., Zimmermann, T. e Nagappan, N. (2012, 2014), FSE e TSE 40(7) | lida pelo agente (os slides e o resumo) | 328 engenheiros da Microsoft: 75% veem risco de regressão ao refatorar; 86% das refatorações são feitas à mão. Os módulos mais refatorados do Windows 7 cortaram mais dependências, mas cresceram mais. | O mesmo. |
| Kaur e Singh (2019), JSS · <https://arxiv.org/abs/1908.05399> | o resumo do artigo, lido pelo agente | 142 estudos: "refactoring does not always improve all quality attributes"; os estudos acadêmicos são mais positivos que os da indústria. | A regra 5 dos remédios (só conta se a medida mexer) tem motivo. |
| Dristi e Dwyer (2026) · <https://arxiv.org/abs/2602.15761>; Liu e outros (2024) · <https://arxiv.org/abs/2411.04444> | os resumos, lidos pelo agente | Em seis LLMs, de 19% a 35% das refatorações não são equivalentes ao código de antes, e cerca de 21% dessas passam nos testes que existem. Refatorações inseguras: 13 de 176 num modelo, 9 de 137 em outro. | A regra 2 (a rede antes da cirurgia) não basta sozinha: um quinto dos erros passa pela rede. A revisão hostil depois do remédio é a segunda rede. |
| Gautam e outros (2025). *RefactorBench*, ICLR · <https://arxiv.org/abs/2503.07832> | o resumo, lido pelo agente | Agentes resolvem 22% de 100 refatorações de vários arquivos; uma pessoa, 87%. | A regra 4 (cada item move uma coisa só) tem motivo. |

## A fábrica escura

| Fonte | Como foi conferida | O que diz | O que muda no desenho |
|---|---|---|---|
| Shapiro, D. (23 jan 2026). *The Five Levels: from Spicy Autocomplete to the Dark Factory* · <https://www.danshapiro.com/blog/2026/01/the-five-levels-from-spicy-autocomplete-to-the-software-factory/> | lida pelo agente | Níveis 0 a 5, como os da direção autônoma. O nível 5: "It's a black box that turns specs into software." | De onde vem o nome. O Flow em `auto` fica abaixo do nível 5 de propósito: o teste na mão é do autor. |
| StrongDM (McCarthy, J.) (6 fev 2026). *Software Factory* · <https://factory.strongdm.ai/> | conferida | "Code must not be written by humans"; "Code must not be reviewed by humans"; "If you haven't spent at least $1,000 on tokens today per human engineer, your software factory has room for improvement". Os cenários ficam "often stored outside the codebase (similar to a "holdout" set in model training)". A satisfação: "of all the observed trajectories through all the scenarios, what fraction of them likely satisfy the user?" Segundo o agente, a página não publica limiar nem dado de defeito. | A satisfação deles é medida por máquina sobre cenários; a do Flow (Sₜ) vem das notas do autor. Cenários guardados fora do repo, que quem constrói não vê, é a ideia que o Flow não tem. |
| StrongDM. *attractor-spec.md* · <https://github.com/strongdm/attractor/blob/main/attractor-spec.md> | conferida em parte (a página veio cortada) | "A DOT-based pipeline runner that uses directed graphs (defined in Graphviz DOT syntax)". Modelo por nó: "CSS-like stylesheet for per-node LLM model/provider defaults". Esforço como atributo do nó: "LLM reasoning effort: `low`, `medium`, `high`." Um nó que cuida de um grafo filho: "Supervisor loop. Orchestrates observe/steer/wait cycles over a child pipeline." | É o grafo de chamadas do autor escrito num arquivo: cada nó com modelo e esforço, e um nó que comanda outro grafo. |
| StrongDM. *Weather Report* (28 set 2026) · <https://factory.strongdm.ai/weather-report> | lida pelo agente | Uma tabela de modelo e esforço por tarefa: a crítica de arquitetura e a revisão de segurança no modelo mais forte com esforço alto ou máximo; o trabalho em massa no modelo barato. | Modelo e esforço por nó já é prática publicada. Medida do efeito, nenhuma. |
| OpenAI (Lopopolo, R.) (11 fev 2026). *Harness engineering: leveraging Codex in an agent-first world* · <https://openai.com/index/harness-engineering/> | conferida (as duas primeiras frases); o resto, lido pelo agente | "Our team used to spend every Friday (20% of the week) cleaning up “AI slop.”" Hoje agentes de fundo abrem PRs de refatoração: "This functions like garbage collection." As camadas são "enforced mechanically via custom linters". "What we don't yet know is how architectural coherence evolves over years". | O canon, o doctor e os remédios cumprem no Flow a mesma função: medir e limpar por máquina. |
| Anthropic (Young, J.) (26 nov 2025). *Effective harnesses for long-running agents* · <https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents> | lida pelo agente | Dois agentes que só diferem no prompt. O estado é uma lista de features em JSON, um arquivo de progresso, um `init.sh` e o git. | He: o estado mora em arquivo. |
| Anthropic (Carlini, N.) (5 fev 2026). *Building a C compiler with a team of parallel Claudes* · <https://www.anthropic.com/engineering/building-c-compiler> | lida pelo agente | 16 agentes, quase 2.000 sessões, "just under $20,000", 100 mil linhas. "I don't use an orchestration agent." A trava de uma tarefa é um arquivo de texto, sincronizado pelo git. Papéis fixos: duplicação, desempenho, crítica de desenho, documentação. | Um chefe não é obrigatório: arquivos e git coordenam. |
| Anthropic (Rajasekaran, P.) (24 mar 2026). *Harness design for long-running application development* · <https://www.anthropic.com/engineering/harness-design-long-running-apps> | lida pelo agente | Planejador, gerador e avaliador, que se falam por arquivos. "agents reliably skew positive when grading their own work". Um agente só: 20 minutos e 9 dólares; o arranjo completo: 6 horas e 200 dólares. "every component in a harness encodes an assumption about what the model can't do". | Quem avalia não é quem constrói. E cada nó do arranjo envelhece quando o modelo melhora. |
| Factory (Luan, T.) (10 abr 2026). *How Missions Work* · <https://factory.com/news/missions-architecture> | lida pelo agente | "model choice becomes local to each role: broad planning and judgment for the orchestrator, reliable execution and cost efficiency for workers, thoroughness and skepticism for validators." | Modelo por papel. |
| Yegge, S. (ago 2026). *The Shape of Things to Come* · <https://yegge.ai/essays/the-shape-of-things-to-come/> | lida pelo agente | "Every implementation bead goes through this lifecycle: Fable design, Opus implementation, Fable review." "crons watch, models act." "Gas Town fell apart at the seams with Opus 4.7." | Modelo por etapa. Quem vigia é um relógio, não um modelo. |
| Stripe (Gray, A.) (19 fev 2026). *Minions: Stripe's one-shot, end-to-end coding agents, part 2* · <https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents-part-2> | lida pelo agente | Os roteiros misturam nós determinísticos, que "don't invoke an LLM at all", com nós de agente. | O `flow.py` é o nó determinístico do Flow. |
| Anthropic (Sarkis, D.) (22 out 2026). *Building agents: when to fold subagents into your main agent loop* · <https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop> | conferida | "using fewer subagents in favor of progressively disclosed context and tools can improve quality while reducing cost and latency". Subagente quando: "A single agent loop hits measurable performance degradation from context bloat"; ou há tarefas em paralelo "with fresh context windows that can be discarded once the task is done"; ou "there are conflicting instructions in the system prompt". | Contra isolar tudo: cada agente isolado tem de se pagar por um desses três motivos. |
| Orosz, G., com Dex Horthy (15 jul 2026). *Context engineering with Dex Horthy* · <https://newsletter.pragmaticengineer.com/p/context-engineering-with-dex-horthy> | conferida | "Dex experimented with having the model write the code and humans not reviewing anything in July 2025." "Four months later, they shut things down and threw the whole system out." "Production broke, and no matter how much the team prompted Opus 4.1, the model could not find the root cause." "Once fixed, it took three weeks to re-onboard to a codebase no human had ever read." | O único caso público de longo prazo sem leitura humana fracassou. |
| Osmani, A. (20 jul 2026). *Software Factories, Light and Dark* · <https://addyosmani.com/blog/software-factories/> | lida pelo agente | A fábrica: "many harnessed loops running at once, fed by a queue of work". A escura: "code ships that no human has read, verified only by other machines". Luz acesa onde "a wrong call is expensive". | O Flow é uma fábrica de luz acesa. |
| Mollick, E. (31 ago 2026). *Agency and Agents* · <https://www.oneusefulthing.org/p/agency-and-agents> | lida pelo agente | A "Twilight Factory": os agentes fazem quase tudo, "but they proactively reach out to humans". | O Flow para no teste na mão: é esse desenho. |
| Duncan, J. (11 nov 2026). *Six agentic development rules that survived 2026* · <https://jduncan.io/blog/2026-11-11-six-agentic-development-rules-that-survived-2026/> | conferida | "The only real substitute for human review is adversarial validation." Um portão de complexidade cognitiva fechou 1.814 reduções, "shrinking my flagship monorepo by 18% (105K lines)". O aviso: "Gate cleanup on raw line counts, and agents will golf five readable lines into one ugly nested ternary." | A revisão hostil é a validação adversária. O aviso vale para o perfil: o que a régua deixa de contar, o agente passa a usar. |
| Gandhi, S., Agarwal, S., Kotalwar, N. e Naik, A. (1 dez 2026). *Evaluating Code Slop in Long-Horizon Coding Agents* · <https://arxiv.org/abs/2612.01914> | conferida (o resumo) | "A single final cleanup pass barely reduces slop." "a monitor-triggered policy gives the largest reduction on all three slop metrics", custando cerca de 25% menos que a melhor limpeza periódica. | É o desenho do doctor: a limpeza disparada por uma medida ganha da limpeza no fim e da limpeza de calendário. |
| Orlanski, G. e outros (25 mar 2026). *SlopCodeBench: Benchmarking How Coding Agents Degrade Over Long-Horizon Iterative Tasks* · <https://arxiv.org/abs/2603.24755> | conferida (o resumo) | "Quality degrades across checkpoints, with structural erosion rising in 77% of trajectories and verbosity in 75.5%." | Sem remédio, o código escrito por agente piora. |
| GitClear (2026). *The Maintainability Gap* · <https://www.gitclear.com/the_ai_code_quality_maintainability_gap> | lida pelo agente | Em 623 milhões de mudanças: duplicação +81%, e "Refactoring line moves are down 70%". | O mesmo. |
| Borg, M., Hagatulah, N., Tornhill, A. e Söderberg, E. (5 jan 2026). *Code for Machines, Not Just Humans: Quantifying AI-Friendliness with Code Health Metrics* · <https://arxiv.org/abs/2601.02200> | conferida (o resumo); os números, lidos no artigo por um segundo agente | O resumo fala em "a meaningful association between CodeHealth" e o resultado da refatoração por IA. Em 5.000 arquivos Python, a taxa de quebra em código saudável contra código doente: 19,3% contra 27,8% e 44,3% contra 59,4% nos dois modelos abertos; 13,2% contra 16,0% e 3,8% contra 5,2% nos dois arranjos mais fortes, sem diferença significativa. Dois autores trabalham no fornecedor da métrica. | Nos modelos fortes a saúde do código quase não muda o acerto. Se muda o custo, ninguém mediu. |
| Chen e Stratton (Harvard) (16 dez 2026) · <https://fion.ac/jellyfish.pdf> | lida pelo agente | 655 empresas. Com agentes: linhas +44,0%, PRs +35,7%, tempo até o merge +56,1%. "Code review becomes the bottleneck." | O gargalo passa a ser a leitura humana. No Flow ele é o teste na mão. |
| Pan e outros (10 out 2026) · <https://arxiv.org/abs/2610.14768> | lida pelo agente | Um histórico escrito por agente "reduces later-task resolution by 5.6 percentage points"; a causa são testes que já falhavam. | A suíte verde antes de cada lote é pré-condição, não cerimônia. |

## Agentes que chamam agentes

| Fonte | Como foi conferida | O que diz | O que muda no desenho |
|---|---|---|---|
| Anthropic (13 jun 2025). *How we built our multi-agent research system* · <https://www.anthropic.com/engineering/multi-agent-research-system> | lida pelo agente | "about 15× more tokens than chats"; o uso de tokens "explains 80% of the variance" numa avaliação de busca; ruim quando os agentes precisam "share the same context"; "most coding tasks involve fewer truly parallelizable tasks". A saída do subagente vai para um arquivo, "to minimize the 'game of telephone'". | A favor para ler em largura; contra para programar. A aresta leva um arquivo. |
| Phillips, C. e outros (Anthropic) (23 jan 2026). *Building multi-agent systems: when and how to use them* · <https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them> | conferida | "multi-agent implementations typically use 3-10x more tokens than single-agent approaches for equivalent tasks." Vários agentes ganham em três situações: "when context pollution degrades performance, when tasks can run in parallel, and when specialization improves tool selection or task focus." "Context-centric decomposition means dividing work between agents by the context each piece needs, not by the type of work." | O corte entre agentes é pelo contexto de que cada pedaço precisa, não pela especialidade. |
| Kim, Y. e outros (Google Research, DeepMind, MIT) (v3, 8 abr 2026). *Towards a Science of Scaling Agent Systems* · <https://arxiv.org/abs/2512.08296> | conferida; os números do SWE-bench e a frase do modelo por nó vieram do resumo automático da página | "Across 260 configurations spanning six agentic benchmarks"; de "+80.8% on decomposable financial reasoning to -70.0% on sequential planning"; "tasks where single-agent performance already exceeds 45% accuracy experience negative returns from additional agents". No SWE-bench Verified, todo arranjo de vários agentes fica abaixo de um só (de −2,1% a −14,9%). "configurations with high-capability sub-agents outperform those with high-capability orchestrators across all model families". | Hd confirmada. E o modelo forte rende mais no nó que trabalha do que no chefe. |
| Yan, W. (Cognition) (12 jun 2025). *Don't Build Multi-Agents*; (22 abr 2026). *Multi-agents: what's actually working* · <https://cognition.com/blog/multi-agents-working> | conferida (a de 2026) | "multi-agent systems work best today when writes stay single-threaded and the additional agents contribute intelligence rather than actions." A revisão vai melhor "when the coding and review agents do not share any context beforehand". "Devin Review catches an average of 2 bugs per PR, of which roughly 58% are severe". "Agents assume they share state with their children when they don't." | Um só escritor. O revisor sem contexto é o caso que paga. |
| Li, Yuze (dez 2026). *The Second Agent: Controlled Experiments on Recursive Delegation in Coding Agents*, workshop do NeurIPS · <https://neurips.cc/virtual/2026/169850> | conferida (o resumo) | "recursive trees used roughly six times the tokens at seven nodes and twelve times at fifteen nodes", "while no primary verified-correctness contrast resolved a gain over one agent." | Contra a árvore funda para programar. |
| Yuan, Y. e outros (v3, 21 nov 2026). *When to Use Subagents* · <https://arxiv.org/abs/2609.19759> | conferida (o resumo) | "subagents tend to benefit sparse bridge-edge structures, whereas tightly coupled trajectories are often better handled by a single agent." "scaling the agent pool or recursion depth does not reliably help". | O que decide é quão separável é a tarefa. |
| Pan, M. e outros (3 dez 2026). *HarnessTax: How Much Does the Harness Matter for Coding Agents?* · <https://arxiv.org/abs/2612.05657> | conferida (o resumo) | Ligar os subagentes no Codex aumenta o custo 3,0 vezes no Terminal-Bench 2.0, "without improving the success rate". | Contra, nesse caso. |
| Stojanovska, T. e outros (12 nov 2026). *Lost in Delegation* · <https://arxiv.org/abs/2611.16526> | conferida (o resumo) | "delegation provides no consistent accuracy improvement over non-delegated setups" (em busca generativa). | Contra. |
| Tran e Kiela (2 abr 2026) · <https://arxiv.org/abs/2604.02460> | lida pelo agente (o resumo) | Com o mesmo orçamento de raciocínio, um agente só iguala ou ganha de vários. Vários ganham quando o contexto do agente único está degradado. | O ganho do isolamento é proteger o contexto. |
| Mao, Y. e outros (v3, 4 out 2026). *Decentralized Multi-Agent Systems with Shared Context* · <https://arxiv.org/abs/2606.10662> | conferida (o resumo) | "replacing the main agent with a shared context and a task queue"; "improving accuracy by up to 17.5 points over the strongest baseline" e "running up to 2.49x faster than the harness it builds on". | Contra o grafo puro: um quadro comum com uma fila ganha do chefe. |
| Salemi e outros · <https://arxiv.org/abs/2510.01285> | lida pelo agente (o resumo) | Um quadro-negro com LLMs: "13%-57% relative improvements". | O mesmo. |
| Liu, Y. (v2, 21 dez 2026). *Agents Cannot Hand Over What They Have Not Yet Understood* · <https://arxiv.org/abs/2611.18642> | conferida (o resumo) | Oito agentes que passam adiante uma nota de 300 caracteres ficam atrás de um agente só, nos seis modelos testados. "letting the writer see the original record recovers 44-83% of the gap with the same 300 characters" (nos dois modelos mais fortes). | A aresta aponta para o registro original, não para o resumo do resumo. |
| Garg, R. (16 jul 2026). *The Orchestrator's Tax* · <https://martinfowler.com/articles/orchestrator-tax.html> | conferida | "A subagent doesn't inherit skills active in the parent session unless the orchestrator passes them along explicitly." "Prefer two to four agents in one wave." | O custo do isolamento; leque pequeno. |
| Cemri e outros (v3, 26 out 2025). *Why Do Multi-Agent LLM Systems Fail?* · <https://arxiv.org/abs/2503.13657> | lida pelo agente | 14 modos de falha em 3 categorias, mais de 1.600 execuções em 7 arcabouços: desenho do sistema ≈44%, desalinhamento entre agentes ≈32%, verificação ≈24%. | As falhas são de desenho antes de serem do modelo. |
| Zhang, Kraska e Khattab (v3, 11 mai 2026). *Recursive Language Models* · <https://arxiv.org/abs/2512.24601> | lida pelo agente | Profundidade padrão 1. Na profundidade 3, ganho em algumas tarefas e perda em alguns modelos; o custo médio sobe "due to outlier trajectories". | Profundidade: resultado misto. |
| Anthropic (9 abr 2026). *The advisor strategy* · <https://claude.com/blog/the-advisor-strategy> | conferida | "Sonnet with Opus as an advisor showed a 2.7 percentage point increase on SWE-bench Multilingual over Sonnet alone, while reducing cost per agentic task by 11.9%." | Modelo por nó funciona nos dois sentidos: um executor mais barato com um conselheiro forte. |
| Li, X. e outros (v4, 14 jun 2026). *SkillsBench* · <https://arxiv.org/abs/2602.12670> | conferida | "Curated Skills raise the average pass rate from 33.9% to 50.5% (+16.6 percentage points; 25.5% normalized gain)". As skills que o próprio agente escreve ficam abaixo de não ter skill, nas três configurações (do resumo automático da página). | A skill escrita e lida por gente é a parte da tese com mais evidência. |
| Li, Z. e outros (v3, 26 nov 2026). *Harness as a Language: A Minimalist Agent Framework With Maximal Expressivity* · <https://arxiv.org/abs/2609.26891> | conferida (o resumo) | "a single LLM-based primitive `invoke`", "a function whose implementation is provided at runtime by an LLM every time it is called", que "can include recursive calls to `invoke`". | O grafo de chamadas como linguagem já tem forma acadêmica. |
| Karpathy, A. (jun 2025). *Software 3.0*, palestra | lida pelo agente, de uma transcrição de terceiros | "your prompts are now programs that program the LLM"; e também "keep the AI on the leash". | A favor, com a ressalva dele mesmo. |
| Dijkstra, E. W. *On the foolishness of "natural language programming"*, EWD 667 · <https://www.cs.utexas.edu/~EWD/transcriptions/EWD06xx/EWD667.html> | lida pelo agente | "The virtue of formal texts is that their manipulations, in order to be legitimate, need to satisfy only a few simple rules". | Contra: o que tem de valer sempre fica em código (os testes, o `flow.py`), não em prosa. |
| Fussell, M. (7 dez 2026). *What multi-agent AI can learn from decades of fault-tolerant systems*, InfoWorld · <https://www.infoworld.com/article/4255910> | conferida | "Let the models do the work and keep the recovery policy in ordinary `if` statements." | O chefe é um script. |
| Agent Skills, a especificação · <https://agentskills.io/specification> | lida pelo agente | Metadados "~100 tokens"; corpo "< 5000 tokens recommended"; "Keep your main `SKILL.md` under 500 lines." Não há campo para modelo, esforço ou agente. | O par skill mais agente é de cada fornecedor, não do padrão aberto. |
| Teoria clássica: Parnas (1972); Stevens, Myers e Constantine (1974); Simon (1962); Conway; Beer | só o resumo da busca | Nenhum estudo controlado achado que aplique a agentes o leque de controle, o "escopo do efeito dentro do escopo do controle", a lei de Conway ou o modelo de Beer. Só textos de opinião. | A ponte com a teoria clássica é hipótese nossa. |

## O que o Claude Code permite hoje

Lido da documentação oficial em 2026-12-25, por um agente de documentação. Uma segunda conferência achou o campo `effort` do subagente no texto da página; as outras frases ela só viu no resumo automático de páginas que vieram cortadas.

| Peça | O que a documentação diz | Onde |
|---|---|---|
| Skill num agente novo | `context: fork`: "Claude Code starts a new subagent of the type set in the `agent` field and gives it the skill content as its prompt." "The subagent doesn't see your conversation history, so the skill's instructions have to stand on their own." "The subagent summarizes its results and returns them to your main conversation when it finishes." | <https://code.claude.com/docs/en/skills> |
| Modelo e esforço da skill | Os campos `model` e `effort` do cabeçalho; com `context: fork`, valem para o agente aberto. | o mesmo |
| Modelo e esforço do subagente | Campos `model` e `effort` em `.claude/agents/*.md`. Esforço: "Options: `low`, `medium`, `high`, `xhigh`, `max`; available levels depend on the model." | <https://code.claude.com/docs/en/sub-agents> |
| Agente que abre agente | "By default, a subagent can spawn subagents of its own, up to three layers below the main conversation." | o mesmo |
| O que o agente novo não vê | "It doesn't see your conversation history, the skills you've already invoked, or the files Claude has already read." | o mesmo |
| O cache | "Its first request doesn't read the parent's cache, because the two prefixes differ, and it warms a cache of its own across its turns." | <https://code.claude.com/docs/en/prompt-caching> |
| Times de agentes | Experimentais. "No nested teams: teammates cannot spawn their own teammates." "Agent teams use approximately 7x more tokens than standard sessions when teammates run in plan mode." | <https://code.claude.com/docs/en/agent-teams>, <https://code.claude.com/docs/en/costs> |

## O que este repo mostra

Medido no commit `89df761` (0.18.2), em 401 funções Python fora dos testes, por três protótipos que não estão no
repo. Os limiares das formas e das cores são um primeiro palpite, encostado nos limites das ferramentas.

### O excesso de complexidade, por tipo de decisão

A régua de hoje soma tudo: 39 funções acima de 10 decisões, excesso de 193. O mesmo excesso, repartido:

| Desvios (`if`, `elif`) | Condições (`and`, `or`) | Em linha (ternário, filtro de compreensão) | Laços | Erros (`except`) |
|:-:|:-:|:-:|:-:|:-:|
| 64 | 53 | 45 | 29 | 2 |

### As doze funções com mais decisões, coluna por coluna

🟢 dentro do limite mais apertado das ferramentas; 🟡 entre o mais apertado e o mais frouxo; 🔴 acima do mais frouxo.
A fundura dos laços não tem limite de ferramenta: 🟡 em 2 e 🔴 em 3 é palpite nosso.

| Função | Decisões | Laços | Fundura dos laços | Aninhamento | `if` | Operadores na maior condição | Maior cadeia |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| `git_history` | 35 | 11 | 3 🔴 | 4 🟡 | 13 🔴 | 1 🟢 | 2 |
| `lang_analyze` | 30 | 11 | 3 🔴 | 5 🔴 | 7 🟢 | 2 🟢 | 1 |
| `_auto_step` | 21 | 0 | 0 🟢 | 1 🟢 | 8 🟢 | 2 🟢 | 1 |
| `auto_step` | 20 | 0 | 0 🟢 | 2 🟢 | 6 🟢 | 3 🟢 | 1 |
| `py_analyze` | 19 | 1 | 1 🟢 | 3 🟢 | 9 🟢 | 2 🟢 | 7 |
| `preset_drift` | 17 | 2 | 1 🟢 | 2 🟢 | 6 🟢 | 3 🟢 | 1 |
| `request_status` | 17 | 0 | 0 🟢 | 2 🟢 | 5 🟢 | 1 🟢 | 1 |
| `details` | 17 | 1 | 1 🟢 | 3 🟢 | 6 🟢 | 2 🟢 | 1 |
| `dashed` | 17 | 2 | 1 🟢 | 2 🟢 | 4 🟢 | 2 🟢 | 3 |
| `scan` | 15 | 5 | 2 🟡 | 3 🟢 | 5 🟢 | 1 🟢 | 1 |
| `duplication` | 15 | 7 | 3 🔴 | 3 🟢 | 4 🟢 | 2 🟢 | 1 |
| `classify` | 15 | 0 | 0 🟢 | 2 🟢 | 6 🟢 | 2 🟢 | 1 |

Nas 401 funções: laços com fundura 2 em 26, e 3 ou mais em 4 (`git_history`, `lang_analyze`, `duplication`,
`python_graph`); aninhamento 4 em 7, e 5 ou mais em 2 (`lang_analyze`, `autoloads`); mais de 12 `if` em 1; uma
condição com 4 ou 5 operadores em 2, e com mais de 5 em nenhuma; ternário aninhado em 11.

- **Das doze, só três têm uma coluna vermelha,** e as três por laços. `_auto_step` e `auto_step`, que a soma põe em
  3º e 4º, têm todas as colunas verdes: são muitas condições curtas, sem laço e sem aninhamento.
- **A soma não vê `python_graph`:** 8 decisões, abaixo do alarme, com laços de fundura 3 e aninhamento 4.
- **A cadeia de 7 braços de `py_analyze`** é o despacho por tipo de nó da árvore: a forma que o NIST isenta.

### A mesma lista, pela régua que pesa o aninhamento

Uma aproximação da complexidade cognitiva, escrita das regras do artigo; as compreensões e a recursão ficaram de
fora. Acima de 15: 18 funções, excesso de 147.

| Função | McCabe | Posição | Pesada | Posição |
|---|:-:|:-:|:-:|:-:|
| `git_history` | 35 | 1 | 59 | 1 |
| `lang_analyze` | 30 | 2 | 51 | 2 |
| `quadrants` | 14 | fora das 12 | 28 | 3 |
| `duplication` | 15 | 11 | 24 | 4 |
| `scan` | 15 | 10 | 22 | 6 |
| `_auto_step` | 21 | 3 | 17 | 13 |
| `auto_step` | 20 | 4 | 17 | 14 |
| `details` | 17 | 8 | 12 | 31 |
| `classify` | 15 | 12 | 11 | 39 |

### As skills, lidas como módulos

Tokens estimados (caracteres ÷ 4). O `contract.md` é lido primeiro por 10 das 11 skills.

| Arquivo | Tokens | Nomeia | É nomeada por |
|---|:-:|:-:|:-:|
| `flow/contract.md` | 7.346 | | 10 |
| `flow/SKILL.md` | 7.108 | 10 | 6 |
| `feature/SKILL.md` | 3.639 | 8 | 8 |
| `roadmap/SKILL.md` | 2.649 | 6 | 8 |
| `canon/SKILL.md` (mais 4.807 de referências e remédios) | 2.600 | 3 | 3 |
| `hostile/SKILL.md` (mais 353 dos ângulos) | 2.520 | 3 | 2 |
| `test-notes/SKILL.md` | 2.406 | 3 | 5 |
| `release/SKILL.md` | 1.731 | 4 | 5 |
| `pr/SKILL.md` | 1.223 | 1 | 3 |
| `leap/SKILL.md` | 905 | 7 | 3 |
| `checklist/SKILL.md` | 559 | 2 | 3 |
| `f/SKILL.md` | 151 | 1 | 2 |

O que cada comando põe na conversa principal antes de fazer qualquer coisa: `/flow` 14.454, `/leap` 14.410,
`/feature` 13.505 (o contrato, a própria skill e a da revisão hostil), `/test-notes` 12.401, `/roadmap` 9.995,
`/canon` 9.946, `/release` 9.077. O total é 37.997.

As 11 skills declaram no cabeçalho só nome, descrição e argumento (duas também `disable-model-invocation`, uma
`allowed-tools`). Nenhuma usa `context: fork`, `model`, `effort` ou `agent`, e o repo não tem `.claude/agents`. Agente
isolado, hoje, só na revisão hostil, no verificador e no `--subagents`, sempre no modelo da sessão.

### O que o isolamento custou e rendeu, pelo razão

31 lotes de feature com energia medida, da 0.12.4 à 0.18.2.

| | Lotes | Energia mediana | Parte dos agentes |
|---|:-:|:-:|:-:|
| Com revisão hostil | 14 | 2,27M | 50% |
| Sem revisão | 17 | 0,59M | |
| Todos | 31 | total de 47,3M | 47% (22,3M) |

As 14 revisões confirmaram 73 bugs da própria feature e 43 antigos; nenhuma voltou sem bug. Pelos tokens que os
agentes relataram (5,69M), são cerca de 78 mil por bug da feature e 49 mil por bug de qualquer tipo. A comparação
entre os dois grupos é torta: os lotes sem revisão são quase todos de texto.

## As hipóteses, depois de ler

| | Como ficou | Por quê |
|---|---|---|
| Ha | Vale em parte | O laço pesa mais que o `if` (Ajami; Peitek). O aninhamento de `if`, sozinho, não pesou (Ajami; Hao). O tamanho da condição pesa. Nenhum peso por tipo está validado. |
| Hb | Vale para quatro das seis formas | Cadeia, aninhamento, laço e condição composta têm remédio com nome. O ternário aninhado e os tratadores demais não têm entrada de catálogo. |
| Hc | Vale em parte | A validação por comportamento e a medida de satisfação existem (StrongDM). O mecanismo contra a decadência só está descrito por uma das fábricas (OpenAI). A única experiência longa sem leitura humana que foi publicada acabou jogada fora. |
| Hd | Vale na direção | Ganho em tarefa separável, perda em tarefa acoplada (Kim; Yuan). O custo cresce com a árvore (Li). O erro por profundidade, a custo igual, ninguém mediu. |
| He | Vale, e mais forte que o esperado | Um quadro comum com uma fila ganha de um chefe (Mao); notas passadas de agente a agente perdem para o registro original (Liu). |
| Hf | Vale em parte | A saúde do código muda a taxa de quebra nos modelos médios; nos mais fortes a diferença não é significativa (Borg, com dois autores que trabalham no fornecedor da métrica). |

## Limites

- A evidência sobre os tipos de decisão é toda de pessoas lendo trechos pequenos. Nenhuma é de agentes lendo código,
  e nenhuma liga um tipo de decisão a defeitos.
- Os limites das ferramentas são convenção: nenhum foi calibrado por dado.
- Vários artigos de 2026 são pré-publicações, lidas só no resumo.
- As fontes de fornecedor (Anthropic, OpenAI, StrongDM, Cognition, Factory) relatam os próprios produtos.
- A ponte com a teoria clássica de modularização (o leque de controle, Conway) não tem estudo controlado com agentes.
- O efeito de escolher o esforço por nó não foi medido por ninguém.
- O perfil e a régua pesada são protótipos, e os limiares das formas são palpite.
- Um repo só, o do Flow.
