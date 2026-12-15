# Flow: roadmap

## Releases

| Release | Packs | O que o autor vê |
|---|---|---|
| 0.3.3 Base | — | as skills, o contrato, o flow.py, os presets, o workspace, os instaladores |
| 0.3.22 O canon em todos os repos | P9, P10, P11, P12, P13, P14 | planned · [D] 2026-12-14 · "um milestone de quando eu posso rodar um canon em todos os meus repos, já na teoria nova (e mandar pro testador o release)": o canon roda em todos os repos (GDScript incluído) e a linha de base de cada um fica na pesquisa; cada release mede o próprio canon (`C_t`) e a satisfação do teste (`S_t`); a teoria está escrita; o testador recebe um zip em que basta digitar `/flow` |

## Packs

| Id | Pack | Features | Release |
|---|---|---|---|
| P1 | Pronto para os testadores | T5, T6 | |
| P2 | O que o uso pede | F2 | |
| P4 | Quando houver um par | F6, F7, F8 | |
| P5 | O laboratório | F3, F10, F21, T11, T12, F4, F28, T15, T16, T17 | |
| P6 | Canon calibrado | F13 | |
| P7 | Canon no ciclo | F14, F15, F16, F5, F29 | |
| P8 | Para quem não é dev | F17, F18, T18 | |
| P9 | O Flow automático | F22, F23 | O canon em todos os repos |
| P10 | Pronto para testar | T2, T3, T4 | O canon em todos os repos |
| P11 | O que o uso pediu | F1, F9, F19 | O canon em todos os repos |
| P12 | A teoria e o canon por release | T7, T10, T13, T14, F11, F20 | O canon em todos os repos |
| P13 | O canon em todos os repos | F12, T8 | O canon em todos os repos |
| P14 | O Flow semi-automático | F24, F25, F26, F27 | O canon em todos os repos |

## Backlog

`[P]` marca proposta do Claude; `[D]` decisão do autor.

| Id | Item | Release |
|---|---|---|
| T1 | o teste na mão: usar a versão de `dev` numa sessão de verdade | |
| T2 | [P] 2026-12-12 · README e TESTING.md dizem 0.2.0; passar a ler a versão de `skills/flow/VERSION` ou a ser atualizados no build | 0.3.22 |
| T3 | [P] 2026-12-12 · "atualize o flow" no `CLAUDE.md`: o agente baixa a versão nova (zip ou `git pull`), reinstala e diz o que mudou | 0.3.22 |
| T4 | [P] 2026-12-12 · o build num comando: suíte, varredura de procedência (termos lidos de um arquivo local fora do git) e o zip em `dist/` | 0.3.22 |
| T5 | [P] 2026-12-12 · CI no GitHub: a suíte roda a cada push, em Windows, macOS e Linux | |
| T6 | [P] 2026-12-12 · `install.sh` com links simbólicos provado num Mac ou Linux de verdade (DESIGN, aberto 3) | |
| F1 | [P] 2026-12-12 · o `flow.py` avisa quando o `flow.json` destoa do preset que declara (um `indie` com `size`, decisão 0003) | 0.3.22 |
| F2 | [P] 2026-12-12 · um projeto fora de qualquer workspace pede algo ao próprio Flow (`flow:R1`) (DESIGN, aberto 7) | |
| F3 | [P] 2026-12-12 · o ledger ganha tokens e tempo ativo, lidos da telemetria do agente (DESIGN, aberto 2). [D] 2026-12-14 · e o tamanho das skills em tokens, o sinal barato de `s_i`. [D] 2026-12-14 · e as flags do lote, o número de agentes, os tokens e o modelo de cada um, e o tempo de relógio (H7, H8) | |
| F4 | [P] 2026-12-12 · `/retro`: o que o ledger diz depois de uns 10 lotes (DESIGN, "Later"). [D] 2026-12-13 · vira a visão da pesquisa: o custo da mudança (ledger) contra o estado do canon, por projeto e entre projetos | |
| F5 | [P] 2026-12-12 · proteção dos testes por hook: o agente não afrouxa um teste para passar (DESIGN, "Later") | |
| F6 | [P] 2026-12-12 · revisar o PR de um par: ler, comentar em rascunho, nunca votar em nome do autor (DESIGN, "Later") | |
| F7 | [P] 2026-12-12 · limpar os branches já mergeados, com um sim por branch (DESIGN, "Later") | |
| F8 | [P] 2026-12-12 · outros providers além do GitHub, como adaptadores (DESIGN, aberto 4) | |
| T7 | [D] 2026-12-13 · a pesquisa mora em `research/` neste repo: a pergunta (um canon melhor barateia a mudança?), as hipóteses, o método e os achados; coberta pela varredura de procedência | 0.3.22 |
| F10 | [D] 2026-12-13 · o ledger lido através de todos os projetos do workspace, num só lugar, para comparar | |
| F11 | [D] 2026-12-13 · uma revisão de canon gravada a cada release fechado (`/release --close` roda o `canon_stats` e guarda no histórico do projeto). [D] 2026-12-14 · "quando rodar o canon? rodar a toda feature acho pesado... junto com o test-notes é bom porque vão vir inputs da versão de fora e inputs do canon, sobre oq evoluiu no sprint": o canon roda quando um release fecha (`/feature ... --release` ou `/release --close`), e o delta dele contra o release anterior entra no `/test-notes` como segunda fonte de notas, ao lado das do testador | 0.3.22 |
| F12 | [D] 2026-12-13 · o `/canon` enxerga GDScript: grafo, fecho de contexto e ciclos. Hoje só Python e JS/TS, então C4 e C5 não se aplicam aos jogos nem à Engine | 0.3.22 |
| T8 | [D] 2026-12-13 · a linha de base: o `/canon` nos 6 repos (Flow, Engine, os jogos, as libs) gravado em `research/` | 0.3.22 |
| F13 | [D] 2026-12-13 · limiares do canon por tipo de aplicação (jogo Godot, lib, CLI, projeto de cliente), tirados dos dados, começando por jogo e lib | |
| F14 | [D] 2026-12-13 · o perfil de canon do projeto no `flow.md`: quais princípios valem e com quais limiares; o `/flow init` propõe pelo tipo | |
| F15 | [D] 2026-12-13 · os achados do `/canon` viram itens do backlog pelo `/roadmap`, com o princípio e o número de antes | |
| F16 | [D] 2026-12-13 · o plano do `/feature` diz que princípio do canon a mudança toca e mede antes e depois | |
| F17 | [D] 2026-12-13 · para quem não é dev, as mesmas skills com um nível de explicação no `flow.json`: cada parada diz em uma linha por que existe | |
| F18 | [D] 2026-12-13 · o primeiro projeto guiado do zero: da ideia ao primeiro release, ensinando o ciclo pelo uso | |
| F19 | [D] 2026-12-14 · "se eu to feature a feature vai acumulando até eu decidir testar... /feature [X,..,Z] --release monta o release e pede o test-notes": sem flag o `/feature` constrói, junta em `dev` e termina com `/feature`; `--release` fecha o release com o que está em `dev`, roda o canon (F11), grava o ledger e termina com `/test-notes <versão>`; o `--no-test` sai, porque vira o padrão | 0.3.22 |
| F20 | [D] 2026-12-14 · "cada test-notes tem um indício verbal de satisfação vs um input de bugs e melhorias": a satisfação `S_t` de cada teste na mão, tirada dos destinos da triagem (aprovação contra demanda), gravada no ledger a cada `/test-notes` | 0.3.22 |
| F21 | [D] 2026-12-14 · a qualidade da instrução `q_t`: "se o operador manda dois prompts seguidos com 80% de overlap é um prompt ruidoso. Se ele envia comandos contraditórios..."; `I_t` é um sinal contaminado de `i_t`. Medida pela redundância entre instruções seguidas (distância de compressão) e pelos conflitos que a triagem nomeia, gravada no ledger | |
| F22 | [D] 2026-12-14 · o Flow automático, do pedido de um testador: "eu quero o modo autopilot que ele vai decidindo por mim, muito trabalho ficar falando: ok". "O /flow puro deveria ser o automático e o que eu estou fazendo agora ser o /flow --manual": o `/flow` lê onde o projeto está e faz o próximo passo (init, roadmap, construir e montar o release, pedir o teste, triar as notas), chamando as mesmas skills; `--manual` é o de hoje; o modo fica no `flow.json` (`mode`), e o `/flow init` pergunta. "Tem que ter ações que o flow automático não toma sem autorização dentro do processo. Ficam inclusive anotadas na documentação do flow (diagrama)": publicar (push, PR, merge, tag, tracker) e fechar release sem o teste; para em teste vermelho, conflito e decisão sem resposta segura (decisão 0009) | 0.3.22 |
| F23 | [D] 2026-12-14 · "quero entrar no autoflow em todos os meus repos"; "na verdade então eu queria, por repo, fazer um prepare to autoflow e só aí ligar": antes de `mode: auto`, uma verificação do repo diz o que impede (🔴), o que vai pesar (⚠️) e o que está pronto (✅); o automático só liga depois dela e do sim do autor. Hoje, medido em Arcade: o `root` do game-b e do game-c cai no git de Arcade, o `origin: new` do names, o `ship: pr` do hexes para a cada pack, o game-c tem 7 packs num release | 0.3.22 |
| F24 | [D] 2026-12-14 · "eu tô sentindo falta de um passo intermediário"; "sinto falta de um briefing do release, tipo um plan do release": antes de construir um release, o `/flow` mostra o plano dele (os packs, as features, o que o autor vai ver, o roteiro do teste na mão) e para para o sim. Hoje o automático constrói pack por pack e só mostra o release depois de montado (`--release` no último pack) | 0.3.22 |
| F25 | [D] 2026-12-14 · "meu modo seria o semi-auto, alternar test notes, com ciclos de planning (alta iteração) com ciclos de developing (aí vai o Claude em --subagents)": um terceiro modo, `semi`. O ciclo de planejamento é o `/roadmap` e o briefing (F24), com as perguntas, quantas voltas o autor quiser; com o sim, o ciclo de construção faz o release inteiro sem parar; depois vêm o teste na mão e o `/test-notes`, que reabrem o planejamento. O `auto` de hoje fica para quem quer tudo automático (o pedido do testador). [D] 2026-12-14 · os três níveis: "full auto é apenas 1 iteração: test notes / implementação. O semi-auto é test-notes / planning do release + iterações curtas de ajuste / implementação. O manual é planning feature a feature"; "dependendo do momento do projeto, faz sentido alternar entre eles": `/flow semi` liga este nível, como `/flow auto` e `/flow manual` ligam os outros | 0.3.22 |
| F26 | [D] 2026-12-14 · "se eu liberar um /flow --subagents (que eu nem sei como tá o modo automático quanto a isso)": uma flag digitada com `/flow` (`--subagents`, `--verify`) vale para todo `/feature` que o laço rodar naquela chamada. Hoje a skill só diz que o automático nunca põe `--subagents` sozinho, e não diz o que fazer quando o autor digita | 0.3.22 |
| F27 | [D] 2026-12-14 · "são já impressões das primeiras iterações do auto flow": o automático fecha um release só quando o teste o aprova. Hoje `tested()` do `flow.py` aceita qualquer linha `kind: notes` da versão, ou a versão na prova do T1, então notas sem nenhuma aprovação (`S = 0`) já levariam o próximo `/flow` ao `/release --close` | 0.3.22 |
| F28 | [D] 2026-12-14 · "podia ter uma gradação de 5 emojis pra representar as carinhas do 0 a 1 (sorrindo no 0.00 foi inverossímil)": a linha do `Sₜ` com uma carinha por faixa de 0,2 (😞 🙁 😐 🙂 😄), e nenhuma quando nenhuma nota conta. Hoje `notes_line` do `flow.py` imprime 😊 sempre | |
| T13 | [D] 2026-12-14 · "faltou uma parada importante na canon theory. o uso de --subagents": a máquina paralela na teoria. A energia soma por agente (`Σ_j M_j·Δ_j/q`), e paralelizar só compensa num canon modular; o tempo `T` e a potência `P = E/T`, com o ótimo como fronteira entre energia e tempo; o `--verify` como segundo observador; o modelo de cada papel dentro de `s_i`; H7 (o custo do paralelo cai com a modularidade) e H8 (o `--verify` reduz a demanda do teste seguinte mais do que custa) | 0.3.22 |
| T14 | [D] 2026-12-14 · "eu preciso do canon theory usando mais fórmulas e diagramas pra ficar mais claro, tá muito textão blocado notepad": a teoria em fórmulas (LaTeX) e diagramas (Mermaid), o conteúdo e as falas mantidos | 0.3.22 |
| T12 | [D] 2026-12-14 · o banco de provas das skills: tarefas gravadas com o canon congelado, `s_i` contra `s_{i+1}` (energia, desvios, retrabalho) e ablação de seções. [D] 2026-12-14 · do Ponytail (a crítica da Scott Logic: sete palavras, "Follow YAGNI principles, and one-liner solutions", escreveram menos código que a skill no benchmark dela): cada mudança de `s_i` corre também contra o braço da frase mais curta que diz o mesmo; a mudança só entra se ganhar dela. "O `s_i` quem anda somos nós (que publicamos o flow). Então a decisão `s_i → s_{i+1}` tem que ser nossa": é ferramenta de quem mantém o Flow, fica neste repo, fora do pacote | |
| F29 | [D] 2026-12-14 · "estamos refinando o s_i = feature com ideias do ponytail?": a escada antes de escrever, no passo de implementar do `/feature`: precisa existir? já existe no código? a biblioteca padrão faz? a plataforma faz? uma dependência instalada faz? cabe numa linha? só então o mínimo. Só sobre o que a máquina preenche: o que o autor pediu nunca é cortado; validação, segurança e dados nunca. Mede as linhas e o canon de antes e depois (alavanca de `Δ_t` agora e de `M_{t+1}` depois). Ref.: Ponytail, MIT, github.com/DietrichGebert/ponytail; ideia copiada, sem instalar (sempre ligado por hook, mexeria no `s_i` sem aparecer) | |
| T15 | [D] 2026-12-14 · a escada na teoria: o ganho acumulado (`Σ_{τ>t} E_τ ∝ Σ M_τ`, um `Δ` menor hoje barateia todos os lotes seguintes), a conta de pagar de `s_i → s_{i+1}` (`k·|escada|` por chamada contra a energia poupada) e uma hipótese nova (a escada baixa `M_{t+1}` sem baixar `S`). As referências conferidas, no T11: o README do Ponytail, a Scott Logic (2026-06-16) e o teste da JetBrains (2026-07, −15% de código, −10,3% de custo, ainda sem leitura direta) | |
| T16 | [D] 2026-12-15 · "a história do flow é a fusão de duas coisas. tray de entrada → tray de saída → tray de revisão, a analogia da mesa de quem cuidava de processos internos. entra ticket, faz o ticket, revisa o ticket, sai o ticket. Essa é a base do flow"; "a condução das trays como um processo de controle no tempo maximizando satisfação entra sobre o processo das trays"; "um parágrafo / um diagrama / uma fórmula que mostre essas duas coisas muito rápido, pq isso é o core. O resto do canon theory é o desdobramento dessas duas lógicas": o núcleo no topo da teoria, cada seção dizendo de qual das duas lógicas desdobra, e uma folha de uma tela em HTML para mandar por mensagem | |
| T17 | [D] 2026-12-15 · "por enquanto vamos manter o flow software development" (uma pessoa de fora da área leu a folha: "de repente ela cria o assistente dela usando o flow"); "vamos tentar juniorizar a explicação ainda que sendo pra software development. O que estamos tentando criar é complexo e facilitar a linguagem ajuda eu ter mais testadores": a folha em palavras do dia a dia, um exemplo de uma volta, as fórmulas só no fim e cada símbolo dito em palavras, e como começar | |
| T18 | [D] 2026-12-15 · "o exemplo ficou legal, mas ele foi um exemplo de meio de ciclo. Faz isso aí num formato cheat sheet (tudo numa única página) e põe um exemplo 'iniciando um novo projeto' e um exemplo 'dentro de um projeto existente', que foi meio o que você fez com o exemplo do app e e-mail": a cola do Flow, uma página no pacote, com os comandos, os modos, os dois exemplos e o glossário. Funde o T9 ([D] 2026-12-13 · um glossário curto em português: release, pack, feature, branch, PR, teste na mão, canon) | |
| T10 | [D] 2026-12-14 · `research/canon-theory.md`, o manifesto: "ir construindo essa teoria". Os postulados (C1–C8), as definições (canon `C_t`, satisfação `S_t`, massa `I_t + s_i`, energia em tokens `E_t`) e a otimalidade do autor: "com o mínimo de energia eu maximizo a satisfação". O `README.md` da pesquisa aponta para ele; o paper sai em inglês quando a teoria e os dados estiverem prontos | 0.3.22 |
| T11 | [D] 2026-12-14 · "pesquisar outros cientistas no mundo que estão fazendo isso e ir mantendo referências": a busca de trabalhos relacionados (custo de agentes de código, satisfação, evolução de software), cada referência conferida com o link, nunca citada de memória | |
| F9 | [D] 2026-12-12 · "cadê?" o aviso do F1 não chegou na tela de Arcade. A tabela do `--workspace` passa a contar os avisos de cada projeto (🔴, ⚪) e lista os 🔴 embaixo; o `/flow` cola as linhas `- ` como saem, sem resumir. Hoje a sessão de Arcade resumiu os 📬 e perdeu a linha ⚪ do game-a, e o 🔴 do `names` só aparece no cabeçalho dele (S4, do F1) | 0.3.22 |
