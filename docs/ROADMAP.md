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
| P3 | Medir o processo | F3, F4, F5 | |
| P4 | Quando houver um par | F6, F7, F8 | |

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
| F4 | [P] 2026-12-12 · `/retro`: o que o ledger diz depois de uns 10 lotes (DESIGN, "Later") | |
| F5 | [P] 2026-12-12 · proteção dos testes por hook: o agente não afrouxa um teste para passar (DESIGN, "Later") | |
| F6 | [P] 2026-12-12 · revisar o PR de um par: ler, comentar em rascunho, nunca votar em nome do autor (DESIGN, "Later") | |
| F7 | [P] 2026-12-12 · limpar os branches já mergeados, com um sim por branch (DESIGN, "Later") | |
| F8 | [P] 2026-12-12 · outros providers além do GitHub, como adaptadores (DESIGN, aberto 4) | |
| F9 | [D] 2026-12-12 · "cadê?" o aviso do F1 não chegou na tela de Arcade. A tabela do `--workspace` passa a contar os avisos de cada projeto (🔴, ⚪) e lista os 🔴 embaixo; o `/flow` cola as linhas `- ` como saem, sem resumir. Hoje a sessão de Arcade resumiu os 📬 e perdeu a linha ⚪ do game-a, e o 🔴 do `names` só aparece no cabeçalho dele (S4, do F1) | |
