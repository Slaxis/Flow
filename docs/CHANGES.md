# O que mudou

Uma linha por versão, a mais nova em cima: os ids e o que quem usa vê. "atualize o flow" mostra as linhas
entre a versão que você tinha e a nova.

| Versão | Ids | O que você vê |
|---|---|---|
| 0.10.2 | F61 | your hand test counts however you write its version ("testei a 0.2.0. Tudo ok", `v0.2.0`); notes that name no version are refused, and nothing is written. In `manual`, `/flow` no longer asks again for a test you already did: it closes the release you approved, or builds the correction you asked. A first test with only questions no longer prints `None` |
| 0.10.1 | F60 | `/hostile` with nothing after it sweeps the project and offers 5 attacks: the file, the angle, why there and what it costs. You answer with the numbers (`/hostile 1 4`), and only then the agents run. It remembers what was already attacked, and does not offer it again while the file is the same |
| 0.10.0 | F51, F52, F53, F49, T49, F59 | before a feature reaches `dev`, an agent that did not write it tries to break it: it gets the files and one angle, never the plan, and a bug counts only with a test that fails; `/hostile <files>` does the same on any code and changes nothing. It is on by default: `/flow config --no-hostile` turns it off in a project, and `/flow config` shows the flags it keeps on (`--subagents`, `--verify`, `--hostile`; `--dont-ask` in `manual`). The satisfaction knows three kinds of note: 🟢 approval, 🔵 expansion (a new idea) and 🔴 correction; only a correction lowers it and holds a release. The score line of the canon shows the two numbers it compares. `/hostile` is a new skill: run the installer again |
| 0.9.7 | T47 | nothing changes in what you see: what a project is (its folder, its workspace, its plan) moved from `flow.py` to `plan.py` |
| 0.9.6 | F55 | in the canon block, "fecho" is now called "massa": how much is read to change a file, the name the theory already gives it; the numbers and the limits are the same |
| 0.9.5 | T46 | nothing changes in what you see: each command of `flow.py` is a function of its own, called by a table |
| 0.9.4 | F54 | "arquivos grandes" in the canon block is now how far the source files go past 4k tokens, summed, in k (🟢 up to 5k, 🟡 up to 30k, 🔴 above), no longer how many files pass it: splitting a big file now reads as better. Until your next release is measured, the score says "sem comparar: arquivos grandes" |
| 0.9.3 | T45 | nothing changes in what you see: the ledger, the canon block, the satisfaction, the quadrant and the remedy moved from `flow.py` to `scoreboard.py` |
| 0.9.2 | T44 | nothing changes in what you see: what `--sync` reads from git and GitHub moved from `flow.py` to a file of its own, `gitwatch.py` |
| 0.9.1 | T43 | nothing changes in what you see: `flow.py` runs the canon's script and reads its JSON instead of importing its code; when the canon cannot be measured, the block says the error and its type |
| 0.9.0 | F46, F15 | o `/canon` não liga mais um arquivo a uma classe pelo membro de outra coisa com o mesmo nome (`Variant.Type` não é a classe `Type`): no engine, módulos em ciclo 19 → 17 e propagação 11,9% → 9,8%; a revisão do `/canon` termina com o `/roadmap /canon: [1] ...` que leva as recomendações ao plano, cada uma com o princípio e o número de agora → o alvo |
| 0.8.4 | F44 | a coluna "Próximo" do `/flow` numa workspace diz o mesmo que o `/flow` diria dentro de cada projeto: em `auto` e `semi`, o passo automático ("`/flow` · vai rodar `/feature [...]`", "o plano antes de construir"); em `manual`, a skill, como antes |
| 0.8.3 | F45 | um pedido 🔴 diz por que o projeto pedido não responde: "a pasta de `x` não existe" ou "`x` ainda não tem Flow: `/flow init` lá"; "não é um projeto do workspace" fica só para quem a workspace não nomeia |
| 0.8.2 | T37 | o zip não traz mais as pastas vazias `.claude/`, `research/`, `scripts/` e `tests/`; fora isso, nada muda no que você vê: cada comando do `flow.py` roda num exemplo inventado (a Vila, um app e a biblioteca que ele usa) e a saída fica gravada, a rede de toda mudança do `flow.py` |
| 0.8.1 | T36 | a nota do canon compara só as medidas que o release anterior também tinha: a C4 nova aparece como "sem comparar: excesso de complexidade", e não como queda da nota |
| 0.8.0 | T36 | o bloco do canon troca "complexidade > 10" por **excesso de complexidade**: a soma de quanto cada função passa de 10 (🟢 ≤ 50, 🟡 até 300, 🔴 acima), que vê quando uma função grande é partida; no Flow, 232 🟡. O primeiro bloco depois desta versão mostra "—" no antes |
| 0.7.2 | T30 | nada muda no que você vê: a saída inteira do `/canon` sobre um repo de exemplo fica gravada num teste, a rede para partir o `analyze` (T35) |
| 0.7.1 | T38 | o `/canon` não suja mais o `git status`: os relatórios e o histórico em `.flow/` ficam fora do git (no `.git/info/exclude` do clone, sem mexer no `.gitignore`); o `.flow/layers.toml` continua no git |
| 0.7.0 | T31, T33, T25, T32, T34 | nada muda no que você vê: quatro das funções mais complexas do `flow.py` (`plan`, `observe`, `_auto_step`, `suggest`) partidas em funções pequenas, com a mesma saída; o `--sync` de um projeto no GitHub agora tem teste; complexidade > 10 de 25 para 21 |
| 0.6.1 | F29 | a escada no `/feature`: antes de escrever cada pedaço, sete perguntas (precisa existir? já existe aqui? a biblioteca padrão faz? a plataforma? uma dependência instalada? uma linha? só então o mínimo), sem nunca cortar o que você pediu, validação, erros, segurança ou acessibilidade; o relatório diz o degrau que segurou cada pedaço |
| 0.6.0 | F42, F43 | os remédios do canon: `/canon modularizar`, `/canon simplificar`, `/canon testar` e `/canon apagar` confirmam o diagnóstico no código, põem a rede antes, e propõem itens pequenos com a medida de agora e o alvo, para o `/roadmap`; `flow.py --remedy` diz qual remédio cabe depois do canon de um release (a medida 🔴, ou 🟡 piorando, que mais puxa a nota; testar primeiro quando a cobertura está 🔴), e é ele que enche o pack que a dívida reserva |
| 0.5.1 | F36 | `flow.py --quadrant` põe os últimos releases no quadrante (a satisfação × para onde a nota foi) com a proximidade do alvo, e o `/test-notes` mostra a tabela; um release na dívida faz o próximo `/release --plan` reservar um pack para o remédio, e dois seguidos só fecham com o seu sim |
| 0.5.0 | F34, F35 | o bloco do canon abre com a nota do canon, de 0% a 100%: a saúde das medidas pesada pela solidez, e se ela subiu, caiu ou ficou (menos de 1 ponto é `=`); o cabeçalho do `/flow` e o `/test-notes` mostram a satisfação dos últimos 3 testes, `S̄`, as aprovações e demandas somadas |
| 0.4.0 | T19, F17, F18, T5, T6, F30, F31, T20, T21, F32, F33, F37, F38, F39, F40, F41, T24 | Flow .4 Release: `/f` é o atalho do `/flow`, e `/f` sozinho é "segue" (`/flow yes`), ao lado de cada passo da cheat sheet; os argumentos do `/flow` em inglês (`/flow help` liga a explicação simples, `/flow yes` aprova o plano); o build deixa em `dist/` o pacote para mandar: o zip, a cheat sheet, a folha da teoria e uma imagem da cheat sheet; o TESTING em palavras simples e a cheat sheet primeiro; `"explain": "plain"` faz cada parada dizer por que existe e cada passo dizer onde está no ciclo; numa pasta vazia o `/flow init` guia o primeiro projeto; a suíte roda no GitHub em Windows, macOS e Linux, e o `install.sh` está provado lá; o canon chega sempre num bloco só, com a mesma forma, ao fim de cada lote e do release, logo acima da linha 🔒; o bloco vai da medida mais sólida à mais soft, com a zona de cada uma (🟢 🟡 🔴) e a tendência, os pesos agrupados, e cada medida honesta num repo pequeno (commits cruzados só com amostra, a cobertura que vê os scripts rodados pelo caminho), em k e %; o canon roda no Python 3.10 |
| 0.3.27 | T18 | na cheat sheet, o Começando é um bloco só: `/flow init`, auto, semi e manual, quatro faixas iguais |
| 0.3.26 | T18 | dentro de cada caixa da cheat sheet as linhas se espalham pela altura, cada uma uma faixa, sem sobra embaixo |
| 0.3.25 | T18 | as caixas da cheat sheet crescem até se tocarem: duas fileiras de três, sem buraco embaixo do Começando e do Fluxo |
| 0.3.24 | T18 | a cola vira `flow-cheat-sheet.html`, deitada para o monitor (três colunas, imprime em paisagem): "Começando" com o `/flow init` e os três modos, "Fluxo" com os comandos na ordem em que se digita |
| 0.3.23 | T18 | `COLA.html`: o Flow numa página, com um exemplo de projeto novo e um de projeto existente, e as palavras (feature, pack, release, branch, PR, canon) |
| 0.3.22 | T17 | a folha do Flow em palavras do dia a dia: as bandejas, uma volta de verdade, três palavras e como começar; as fórmulas ficam no fim |
| 0.3.21 | T16 | a teoria do canon abre com o núcleo: a mesa de trays e o controle, num parágrafo, um diagrama e duas fórmulas; a folha de uma tela para mandar a quem não leu |
| 0.3.20 | F24, F25, F26, F27, F28 | os três níveis: `/flow semi` mostra o plano de cada release e espera o seu `/flow sim`; o automático só fecha um release quando o teste aprova; `/flow --subagents` vale para as construções; a carinha do `Sₜ` acompanha a nota |
| 0.3.19 | T8 | a linha de base do canon de 9 projetos na pesquisa; nada muda nas skills. Monta o release "O canon em todos os repos" |
| 0.3.18 | F23 | `/flow auto` verifica o repo (🔴 bloqueia, ⚠️ pesa, ✅ pronto) e só então liga o automático; `/flow manual` desliga |
| 0.3.17 | F22 | o `/flow` automático: com `mode: auto` ele constrói, monta a versão e tria as suas notas sozinho, até uma parada 🔒 (testar, publicar, dar ideias); `/flow --manual` é o de antes; projeto sem `mode` continua manual |
| 0.3.16 | F20 | cada `/test-notes` grava a satisfação `Sₜ` do teste e mostra quanto ela andou; a triagem ganha o destino *aprovou* |
| 0.3.15 | T14 | a teoria do canon em fórmulas e diagramas; nada muda nas skills |
| 0.3.14 | T13 | a teoria do canon ganha a máquina paralela (subagentes, verificador, tempo e potência); nada muda nas skills |
| 0.3.13 | F11 | cada release montado mede o canon (`flow.py --canon`) e mostra o que melhorou 🟢 e piorou 🔴 desde o anterior; o que piorou entra no `/test-notes` como notas do canon (C1, C2...), ao lado das suas |
| 0.3.12 | T10 | a teoria do canon escrita em `research/canon-theory.md` (fica no repo, fora do pacote); nada muda nas skills |
| 0.3.11 | F19 | você testa releases, não lotes: sem flag o `/feature` junta o lote em `dev` e segue; `/feature [ids] --release` (ou só `/feature --release`) monta o release com o que está em `dev` e pede o `/test-notes`; o `--no-test` saiu, porque virou o padrão |
| 0.3.10 | F12 | o `/canon` enxerga GDScript: grafo, fecho de contexto, ciclos, funções e alcance dos testes; cada linguagem é um arquivo de dados em `skills/canon/languages/`, e um projeto pode trazer a sua; o que muda junto no histórico vale para qualquer linguagem |
| 0.3.9 | T7 | o zip leva só o que instala e usa o Flow: as skills, os instaladores, o README, o TESTING e esta lista |
| 0.3.8 | T3 | "atualize o flow": num clone, `git pull` e o instalador; com um zip novo, a pasta nova e o instalador; e esta lista do que mudou |
| 0.3.7 | F9 | no workspace, a coluna ⚠️ conta os avisos de cada projeto e os 🔴 aparecem embaixo da tabela |
| 0.3.6 | F1 | o cabeçalho mostra o que o `flow.json` mudou do preset (⚪) e um valor que o Flow não lê (🔴) |
| 0.3.5 | T4 | o pacote sai de `python scripts/build.py`, ou ele diz por que parou |
| 0.3.4 | T2 | o README e o TESTING não carregam mais número de versão: ela está em `skills/flow/VERSION` |
| 0.3.3 | | o ledger fica fora do git; um `root` que cai no repo de cima é apontado |
| 0.3.2 | | um build esperando o teste na mão não trava mais o trabalho: o `/flow` sugere seguir construindo |
| 0.3.1 | | `/feature --no-test`, um lote sem teste na mão |
| 0.3.0 | | o tamanho de uma feature é campo do preset; `indie` não tem limite |
| 0.2.0 | | os presets (`indie`, `client`, `team`, `corporate`), o workspace e os pedidos entre projetos |
