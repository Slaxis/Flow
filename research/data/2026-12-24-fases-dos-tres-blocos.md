# Fontes lidas: os três blocos do canon ao longo das fases de um projeto

Coletado em 2026-12-24. É a base do item T86 do plano (a proporção dos três blocos por fase e por tipo de
projeto). A pergunta veio antes da leitura, nas palavras do autor:

> **"tipo e fase do projeto. é um bebê ou um adulto? vai na literatura. o que a literatura nos ensina sobre a
> evolução de requisito, código e teste ao longo das fases?"** E, antes dela: **"do ponto de vista básico de
> proporções de tokens, qual é o canon ótimo? quanto de token em cada bloco tem que ter?"**

Cada linha diz como a fonte foi conferida:

- **lida:** o PDF foi baixado, o texto extraído, e o que está entre aspas é texto dele;
- **só o resumo da busca:** o título e o que se diz dela vieram do resultado de uma busca na web; o texto não
  foi lido, então o que está na coluna "O que diz" é o que o resumo afirma, e não entra na teoria antes de ser
  lido.

Nenhuma fonte mede os três blocos juntos, nem dá uma proporção ótima entre eles.

## As fases

| Fonte | Como foi conferida | O que diz | O que muda no desenho |
|---|---|---|---|
| Rajlich, V. e Bennett, K. (2000). *A staged model for the software life cycle*. IEEE Computer · resumo em <https://learn.microsoft.com/en-us/archive/blogs/karchworld_identity/lehmans-laws-of-software-evolution-and-the-staged-model> | só o resumo da busca | Cinco estágios: desenvolvimento inicial, evolução, manutenção, retirada e desligamento. Na evolução ainda cabem mudanças de arquitetura; na manutenção, só as pequenas. | A fase de um projeto tem nome e ordem. O que a define é quanto custa mudar, que é o que o canon mede. |
| Xie, G., Chen, J. e Neamtiu, I. (2009). Estudo das leis de Lehman em código aberto, ICSM · <https://www.cs.ucr.edu/~neamtiu/pubs/icsm09xie.pdf> | só o resumo da busca | Das leis de Lehman, a mudança contínua e o crescimento contínuo se confirmam em todos os programas; as outras dependem de como são medidas. | O código cresce sempre. A complexidade crescente não é lei: depende de alguém cuidar. |
| *Research trends in structural software complexity* · <https://arxiv.org/pdf/1608.01533> | só o resumo da busca | Em 108 projetos, 53 mantiveram a complexidade estrutural; em 38 ela cresceu. | O mesmo: a complexidade é uma escolha, e um remédio faz sentido. |

## O teste

| Fonte | Como foi conferida | O que diz | O que muda no desenho |
|---|---|---|---|
| Gonzalez, D., Santos, J., Popovich, A., Mirakhorli, M. e Nagappan, M. (2017). *A Large-Scale Study on the Usage of Testing Patterns that Address Maintainability Attributes* · <https://arxiv.org/pdf/1704.08412> | lida | 82.447 projetos abertos: "only 17% of projects had test cases". Tabela IV, razão média entre linhas de teste e de código: 0,06 no total; 0,05 nos muito pequenos (menos de 1 mil linhas), 0,06 nos pequenos, 0,08 nos médios e 0,08 nos grandes (100 mil linhas ou mais). | O projeto novo quase não tem teste. Uma régua única para o alcance pune o bebê por ser bebê. |
| Zaidman, A., Van Rompaey, B., Demeyer, S. e van Deursen, A. (2008). *Mining Software Repositories to Study Co-Evolution of Production & Test Code*, ICST · <https://azaidman.github.io/publications/azaidmanICST2008.pdf> | lida | Dois projetos, commit a commit. No ArgoUML (7.477 commits), "around commit 600 the first tests appear", e os testes entram em fases separadas do código; no Checkstyle, teste e código entram juntos. "We saw no evidence of a testing phase preceding a release." A cobertura cresce com a fração de código de teste. Os autores dizem que dois casos não bastam para generalizar. | A sincronia entre código e teste se lê no git, commit a commit: é uma medida de relação entre blocos. |
| Bailey, T. e Cadar, C. (2025). *Code, Test, and Coverage Evolution in Mature Software Systems: Changes over the Past Decade*, ICST · <https://srg.doc.ic.ac.uk/files/papers/testing-evol-icst-25.pdf> | lida | Nove projetos maduros em C e C++, "13,610 revisions spanning a combined period of 78 years": "a continuous increase in both ELOC and TLOC, with test code often exceeding the amount of executable code added". Três deles (APR, Curl, Git) têm mais linhas de teste que de código. Ainda assim, "many patches are still poorly tested", e a fração de testes instáveis cresceu. | No adulto o teste passa do código. Tamanho de teste não é qualidade de teste: a medida que falta é a do teste por mudança. |
| Klotins, E. e outros. Dívida técnica em 86 startups · <https://arxiv.org/pdf/2309.12434v1> | só o resumo da busca | A maior parte da dívida técnica de uma startup se acumula nos testes. | No começo, a dívida esperada é de teste. |
| Giardino, C. e outros. *Software Development in Startup Companies: The Greenfield Startup Model* · <https://ar5iv.labs.arxiv.org/html/2308.09438> | só o resumo da busca | 13 casos: desenvolvimento rápido, pouco foco em qualidade, dívida técnica. | O mesmo. |

## O requisito

| Fonte | Como foi conferida | O que diz | O que muda no desenho |
|---|---|---|---|
| Jones, C. *Estimating Software Costs*, cap. 13 · <https://www.oreilly.com/library/view/estimating-software-costs/9780071483001/ch13.html> | só o resumo da busca | O requisito muda de 1% a mais de 3% por mês depois de definido. São médias de clientes do autor, não uma lei. | O requisito do começo é o que mais se move. |
| Wnuk, K. e outros. Requisitos obsoletos, levantamento com 219 pessoas · <https://fileadmin.cs.lth.se/cs/Personal/Krzysztof_Wnuk/phd/Obsolete.pdf> | só o resumo da busca | A pressão de prazo torna a especificação inicial inadequada quase logo depois de escrita. | O mesmo. |
| Lethbridge, T., Singer, J. e Forward, A. (2003). *How Software Engineers Use Documentation: The State of the Practice* · <https://courses.cs.duke.edu//cps196.1/fall11/classwork/Lethbridge-Singer-Forward-2003.pdf> | só o resumo da busca | Os engenheiros muitas vezes não mantêm a documentação; mesmo desatualizada, ela ainda serve em muitos casos. | A medida do requisito é o frescor, não o tamanho. |
| Tan, W. S., Wagner, M. e Treude, C. (2023). *Detecting Outdated Code Element References in Software Repository Documentation* · <https://arxiv.org/pdf/2212.01479> | só o resumo da busca | Em mais de 3.000 projetos, a maioria teve em algum momento um documento citando um elemento do código que não existe mais. | Uma medida possível para o bloco de requisito: as citações que apontam para código que sumiu. |
| Hill. Teste empírico de desenvolvimento guiado por especificação, ESEM 2026 · <https://drops.dagstuhl.de/storage/00lipics/lipics-vol394-esem2026/LIPIcs.ESEM.2026.84/LIPIcs.ESEM.2026.84.pdf> | só o resumo da busca | 88.052 pull requests de 119 repositórios: ligar o pull request a uma especificação não reduziu os defeitos. | A evidência sobre requisito escrito para agente é pouca e mista. |
| *Spec-Driven Development as Prescribed and as Practiced* · <https://arxiv.org/pdf/2608.25202> | só o resumo da busca | A especificação que fica para trás do código é citada como modo de falha. | O mesmo que Tan e outros: frescor. |

## O que este repo mostra

Do ledger do Flow, uma linha por release (`.claude/flow-ledger.jsonl`, linhas `kind: canon`), em tokens:

| Versão | Requisito | Código | Teste | Teste ÷ código | Nota do canon |
|---|:-:|:-:|:-:|:-:|:-:|
| 0.11.3 | 56% | 22% | 21% | 0,96 | 80% |
| 0.11.8 | 56% | 22% | 22% | 1,01 | 80% |
| 0.12.4 | 53% | 22% | 25% | 1,13 | 81% |
| 0.13.2 | 50% | 22% | 28% | 1,27 | 81% |
| 0.14.17 | 51% | 20% | 28% | 1,40 | 82% |
| 0.15.0 | 51% | 20% | 28% | 1,40 | 82% |
| 0.16.1 | 51% | 19% | 29% | 1,51 | 80% |

"Requisito" aqui é tudo que o `canon_stats` chama de documento ou especificação, o que inclui o changelog, a
pesquisa e o README: o número só vale depois de o item F159 dizer quais arquivos são o requisito.

## Limites

- Só três fontes foram lidas no texto; as outras, pelo resumo de uma busca.
- Quase tudo é código aberto e conta linhas, não tokens.
- O requisito quase nunca é medido, porque costuma morar fora do repositório.
- Um repo só, o do Flow, em doze dias: não sustenta proporção nenhuma.
