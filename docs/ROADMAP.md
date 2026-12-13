# Flow: roadmap

## Releases

| Release | Packs | O que o autor vê |
|---|---|---|
| 0.3.3 Base | — | as skills, o contrato, o flow.py, os presets, o workspace, os instaladores |

## Packs

| Id | Pack | Features | Release |
|---|---|---|---|
| P1 | Pronto para os testadores | T2, T3, T4, T5, T6 | |
| P2 | O que o uso pede | F1, F2, F9 | |
| P4 | Quando houver um par | F6, F7, F8 | |
| P5 | O laboratório | T7, F3, F10, F11, F4 | |
| P6 | Canon calibrado | F12, T8, F13 | |
| P7 | Canon no ciclo | F14, F15, F16, F5 | |
| P8 | Para quem não é dev | F17, F18, T9 | |

## Backlog

`[P]` marca proposta do Claude; `[D]` decisão do autor.

| Id | Item | Release |
|---|---|---|
| T1 | o teste na mão: usar a versão de `dev` numa sessão de verdade | |
| T2 | [P] 2026-12-12 · README e TESTING.md dizem 0.2.0; passar a ler a versão de `skills/flow/VERSION` ou a ser atualizados no build | |
| T3 | [P] 2026-12-12 · "atualize o flow" no `CLAUDE.md`: o agente baixa a versão nova (zip ou `git pull`), reinstala e diz o que mudou | |
| T4 | [P] 2026-12-12 · o build num comando: suíte, varredura de procedência (termos lidos de um arquivo local fora do git) e o zip em `dist/` | |
| T5 | [P] 2026-12-12 · CI no GitHub: a suíte roda a cada push, em Windows, macOS e Linux | |
| T6 | [P] 2026-12-12 · `install.sh` com links simbólicos provado num Mac ou Linux de verdade (DESIGN, aberto 3) | |
| F1 | [P] 2026-12-12 · o `flow.py` avisa quando o `flow.json` destoa do preset que declara (um `indie` com `size`, decisão 0003) | |
| F2 | [P] 2026-12-12 · um projeto fora de qualquer workspace pede algo ao próprio Flow (`flow:R1`) (DESIGN, aberto 7) | |
| F3 | [P] 2026-12-12 · o ledger ganha tokens e tempo ativo, lidos da telemetria do agente (DESIGN, aberto 2) | |
| F4 | [P] 2026-12-12 · `/retro`: o que o ledger diz depois de uns 10 lotes (DESIGN, "Later"). [D] 2026-12-13 · vira a visão da pesquisa: o custo da mudança (ledger) contra o estado do canon, por projeto e entre projetos | |
| F5 | [P] 2026-12-12 · proteção dos testes por hook: o agente não afrouxa um teste para passar (DESIGN, "Later") | |
| F6 | [P] 2026-12-12 · revisar o PR de um par: ler, comentar em rascunho, nunca votar em nome do autor (DESIGN, "Later") | |
| F7 | [P] 2026-12-12 · limpar os branches já mergeados, com um sim por branch (DESIGN, "Later") | |
| F8 | [P] 2026-12-12 · outros providers além do GitHub, como adaptadores (DESIGN, aberto 4) | |
| T7 | [D] 2026-12-13 · a pesquisa mora em `research/` neste repo: a pergunta (um canon melhor barateia a mudança?), as hipóteses, o método e os achados; coberta pela varredura de procedência | |
| F10 | [D] 2026-12-13 · o ledger lido através de todos os projetos do workspace, num só lugar, para comparar | |
| F11 | [D] 2026-12-13 · uma revisão de canon gravada a cada release fechado (`/release --close` roda o `canon_stats` e guarda no histórico do projeto) | |
| F12 | [D] 2026-12-13 · o `/canon` enxerga GDScript: grafo, fecho de contexto e ciclos. Hoje só Python e JS/TS, então C4 e C5 não se aplicam aos jogos nem à Engine | |
| T8 | [D] 2026-12-13 · a linha de base: o `/canon` nos 6 repos (Flow, Engine, os jogos, as libs) gravado em `research/` | |
| F13 | [D] 2026-12-13 · limiares do canon por tipo de aplicação (jogo Godot, lib, CLI, projeto de cliente), tirados dos dados, começando por jogo e lib | |
| F14 | [D] 2026-12-13 · o perfil de canon do projeto no `flow.md`: quais princípios valem e com quais limiares; o `/flow init` propõe pelo tipo | |
| F15 | [D] 2026-12-13 · os achados do `/canon` viram itens do backlog pelo `/roadmap`, com o princípio e o número de antes | |
| F16 | [D] 2026-12-13 · o plano do `/feature` diz que princípio do canon a mudança toca e mede antes e depois | |
| F17 | [D] 2026-12-13 · para quem não é dev, as mesmas skills com um nível de explicação no `flow.json`: cada parada diz em uma linha por que existe | |
| F18 | [D] 2026-12-13 · o primeiro projeto guiado do zero: da ideia ao primeiro release, ensinando o ciclo pelo uso | |
| T9 | [D] 2026-12-13 · um glossário curto em português: release, pack, feature, branch, PR, teste na mão, canon | |
| F9 | [D] 2026-12-12 · "cadê?" o aviso do F1 não chegou na tela de Arcade. A tabela do `--workspace` passa a contar os avisos de cada projeto (🔴, ⚪) e lista os 🔴 embaixo; o `/flow` cola as linhas `- ` como saem, sem resumir. Hoje a sessão de Arcade resumiu os 📬 e perdeu a linha ⚪ do game-a, e o 🔴 do `names` só aparece no cabeçalho dele (S4, do F1) | |
