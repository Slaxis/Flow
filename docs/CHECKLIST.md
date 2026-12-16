# Flow: checklist

| Id | Feature | Depende de | Estado | Prova |
|---|---|---|---|---|
| T1 | o teste na mão | | todo | 2026-12-13 · 0.3.9 · T2, T3, T4, T7, F1, F9 · "tudo ok" ; 2026-12-14 · 0.3.19 · o `/flow` automático (F22, F23) neste repo, primeiras iterações · "acho que o full auto flow pra mim tá incomodando. Eu tô sentindo falta de um passo intermediário"; "sinto falta de um briefing do release"; sem aprovação, o testador ainda vai mandar as dele ; 2026-12-14 · 0.3.19, continuação · os três níveis do automático · "rápida prototipagem [no full auto] é legal, pq vc só dá feedback de teste sem se preocupar muito" ; 2026-12-15 · 0.3.22 · o release "O canon em todos os repos", com a folha e o núcleo da teoria (T16, T17) · "tudo certo, documento tá perfeito, segue o baile" ; 2026-12-15 · 0.3.27 · a cheat sheet deitada (T18) · "diagrama tá bom demais, muito claro" |
| T2 | a versão nos docs |  | done | README, TESTING, CLAUDE e DESIGN não carregam número de versão (`test_the_docs_a_reader_opens_carry_no_version_number`) |
| T3 | "atualize o flow" | | done | num clone velho, "atualize o flow" deixa as skills na versão nova e mostra as linhas do `docs/CHANGES.md` (`test_the_changes_name_the_current_version`, `test_installing_from_a_new_folder_moves_the_links_there`) |
| T4 | o build num comando | T2 | done | `python scripts/build.py` dá o zip, ou para na árvore suja, na suíte ou na varredura (`tests/test_build.py`) |
| T5 | CI no GitHub | | dev | `.github/workflows/tests.yml`: a suíte a cada push e PR, em Windows, macOS e Linux, Python 3.10 e 3.13 (`test_the_ci_runs_the_suite_on_the_three_systems`); falta o primeiro push mostrar verde |
| T6 | install.sh provado | T5 | dev | a CI verde de 2026-12-16 (push `a445852`) roda o `install.sh` num macOS e num Ubuntu, com Python 3.10 e 3.13: `test_install_sh_links_backs_up_a_real_folder_follows_a_new_folder_and_uninstalls`; um testador num Mac ainda pode confirmar |
| T24 | o canon no Python 3.10 | T5 | dev | o `canon_stats` importa o `tomllib` só ao ler um `layers.toml`, e sem ele lê o formato pequeno das camadas; a suíte inteira passa num Python 3.10.19 (`test_the_layers_file_reads_the_same_with_or_without_tomllib`, `test_the_canon_imports_nothing_newer_than_python_3_10_at_the_top`) |
| T25 | as funções mais complexas partidas | | todo | |
| T26 | a tabela medida → remédio | T8 | dev | a pergunta antes da leitura e as fontes lidas, com o que cada uma diz e como foi conferida, em `research/data/2026-12-16-fontes-remedios-e-escada.md`; a tabela e as cinco regras na seção "Os remédios" da teoria (`test_the_theory_of_0_5_holds_its_three_instruments_to_the_measures_of_the_block`); espera a leitura do autor |
| T27 | a teoria da .5 para um leitor do zero, a folha e a cheat sheet | T26, T15, T22 | dev | `research/canon-theory.md` reescrito inteiro (o placar, a escada, os remédios, H1 a H14), a folha e a cheat sheet com as três ferramentas em palavras simples, o que não está construído marcado 0.5 (`test_the_theory_defines_before_it_hypothesizes`, `test_the_sheets_of_0_5_name_the_scoreboard_the_ladder_and_the_remedies_in_plain_words`); espera a leitura do autor |
| T28 | os princípios pelo peso, e o estado do projeto | T27 | dev | o `principles.md` v1: C1 hierarquia de dependências (5), C2 testes, C3 evolução, C4 responsabilidade, C5 contexto (4), C6 versionado, C7 requisito, C8 minimalidade (3), a tabela de antes e agora, o peso de cada medida P × F; o `flow.py` e o bloco na mesma ordem (commits cruzados sobe para antes da complexidade); na teoria, o estado $x_t$, a distância do alvo $D_t$ como função de Lyapunov, o avanço e a troca do passo (`test_the_block_reads_the_measures_of_principles_from_the_most_solid_to_the_softest`); espera a leitura do autor |
| F42 | os remédios do canon, começando por modularizar | T26 | todo | |
| F43 | quando um remédio roda | F42, F34, F36 | todo | |
| F1 | aviso de preset destoante | | done | um `indie` com `size` aparece no cabeçalho (⚪); um valor que o Flow não lê, em 🔴 (`test_a_field_that_differs_from_the_preset_is_shown_as_a_choice` e mais 3) |
| F2 | pedido ao Flow de fora | | todo | |
| F3 | tokens e tempo no ledger | | todo | |
| F4 | /retro | F3, F10, F11 | todo | |
| F5 | proteção dos testes | | todo | |
| F6 | revisão de PR de um par | | todo | |
| F7 | limpeza de branches | | todo | |
| F8 | outros providers | | todo | |
| F19 | `--release` fecha o release | | done | sem flag o lote espera em `dev` e o `--next` aponta `/feature --release`; `--release` monta o release e pede `/test-notes` (`test_with_nothing_left_to_build_the_next_step_is_to_compose_the_release` e mais 2) |
| F20 | a satisfação de cada teste | | done | `flow.py --notes`: `S = a/(a+d)` pelos destinos, o destino *aprovou*, os conflitos (S12); 5 testes |
| F21 | a qualidade da instrução | | todo | |
| F22 | o Flow automático | | done | `flow.py --auto` (um pack por chamada, `--release` no último, paradas 🔒), `mode` manual quando ausente; 9 testes; medido nos 8 projetos de Arcade |
| F23 | preparar o repo para o automático | F22 | done | `flow.py --prepare-auto` + `/flow auto`, `/flow manual`; 5 testes; medido em Arcade: só o names tem 🔴 |
| F24 | o briefing do release | | done | `flow.py --brief` (release ou packs) e `brief` no `--auto`; o `auto` mostra e segue (2 testes) |
| F25 | o modo semi-automático | F24 | done | `mode: semi` para no plano, `/flow sim` (`--go`) constrói; não para num release já começado; `/flow semi` (3 testes) |
| F26 | as flags do `/flow` valem para o laço | | done | `--flags subagents,verify` vão para todo `/feature` do laço; `--act` fica de fora (1 teste) |
| F27 | o automático fecha só com aprovação | | done | fecha só quando as últimas notas da versão aprovam e não pedem nada; senão constrói as mudanças (3 testes); aqui o `--auto` deixou de fechar a 0.3.19 |
| F28 | a carinha do `Sₜ` em cinco faixas | | dev | 😞 🙁 😐 🙂 😄 por quinto de `Sₜ` (1 teste) |
| T13 | a máquina paralela na teoria | | done | `E ≈ k·Σ_j M_j·Δ_j/q`, tempo e potência, o `--verify` como segundo observador, Amdahl, H7 e H8 (`test_every_hypothesis_names_its_measure`) |
| T14 | a teoria em fórmulas e diagramas | | done | 22 blocos de fórmula, 4 diagramas Mermaid, as falas mantidas (`test_the_theory_writes_its_equations_as_math_and_its_loops_as_diagrams`) |
| T12 | banco de provas das skills | F3 | todo | |
| T10 | o manifesto da teoria do canon | | done | `research/canon-theory.md`: tese, postulados, definições, a equação `E ≈ k·M·Δ/q`, o Flow como controle, H1–H5 (`test_the_theory_defines_before_it_hypothesizes`, `test_every_reference_has_a_link_or_waits_for_t11`) |
| T11 | trabalhos relacionados | T10 | todo | |
| T15 | a escada na teoria | T10 | dev | a seção "A escada": o ganho agora e depois (o código a mais vira massa), o preço da escada por chamada, cada degrau contra a frase mais curta, e as hipóteses H10 e H11; o Ponytail e a crítica da Scott Logic lidos, a JetBrains recusou a leitura; espera a leitura do autor |
| T16 | o núcleo da teoria | T10 | dev | a teoria abre com a mesa de trays e o controle num parágrafo, um diagrama e duas fórmulas; cada seção diz o que desdobra (`test_the_theory_opens_with_its_core_and_every_section_says_what_it_unfolds`); a folha de uma tela em `research/canon-theory-folha.html` |
| T17 | a folha juniorizada | T16 | dev | a folha fala em bandejas, voltas e "tá bom", com uma volta de verdade e como começar; as fórmulas só no fim, cada símbolo dito em palavras (`test_the_sheet_speaks_plainly_before_any_formula_and_says_how_to_start`) |
| F9 | avisos na visão do workspace | F1 | done | o `--workspace` em Arcade mostra o 🔴 do `names`, do `game-b` e do `game-c` sem abrir o projeto (`test_the_workspace_counts_the_warnings_of_each_project` e mais 2) |
| T7 | a pasta da pesquisa | | done | `research/` com a pergunta, as hipóteses e o método antes de qualquer achado; o pacote leva só as skills, os instaladores e o que se lê para usar (`test_the_research_states_its_question_before_any_finding`, `test_the_package_carries_only_what_installs_and_uses_flow`) |
| F10 | ledger entre projetos | | todo | |
| F11 | canon a cada release | F19 | done | `flow.py --canon <release>` grava `kind: canon` no ledger e compara com o anterior; o 🔴 vira nota C no `/test-notes` (`test_canon_compares_with_the_previous_canon_line_by_the_direction_of_each_principle` e mais 3) |
| F12 | canon em GDScript | | done | |
| T8 | linha de base do canon | F12 | done | `research/data/2026-12-14-canon-baseline.md`: 9 projetos, só lendo; `baseline.py` refaz |
| F13 | limiares por tipo | T8 | todo | |
| F32 | o canon num bloco só, na feature e no release | F11 | dev | o `flow.py` imprime o bloco do canon com uma forma só (as 10 medidas, antes e agora, 🟢 🔴 ⚪, desde o último release): o `--ledger` de cada lote o mede e imprime, o `--canon` do release também; o contrato o põe logo acima da linha 🔒, colado como sai, com uma linha por 🔴 depois (`test_the_canon_block_has_one_shape_first_changed_or_the_same`, `test_a_batch_prints_its_canon_block_against_the_last_release`, `test_the_canon_reaches_the_author_in_one_block_in_one_place`) |
| F33 | o bloco do canon em k e %, por solidez e zona | F32 | dev | a tabela "Solidez e zonas das medidas" do `principles.md` (solidez ●●● a ●○○, zonas 🟢 🟡 🔴, as referências); o bloco segue a mesma ordem, compacto: solidez, medida, antes → agora com a zona, tendência (▲ pior, ▼ melhor, =); tokens em k, razões em % (`test_the_block_reads_the_measures_of_principles_from_the_most_solid_to_the_softest`, `test_the_canon_block_reads_its_numbers_as_people_write_them`) |
| F37 | os pesos do bloco do canon agrupados | F33 | dev | a solidez sai só na primeira linha do seu grupo (●●●, ●●○, ●○○), as outras com a célula vazia, numa tabela só (`test_the_canon_block_names_each_weight_once_on_the_first_row_of_its_group`) |
| F38 | o canon do release contra o release antes | F32 | dev | um release medido de novo se compara com o release antes dele, nunca consigo (`test_a_release_measured_again_compares_with_the_release_before_it`) |
| F39 | a tendência como o bloco mostra | F33 | dev | dois números iguais no bloco (18.4k → 18.4k) são `=` (`test_two_numbers_the_block_shows_the_same_are_the_same`) |
| F40 | commits cruzados só com amostra | F33 | dev | menos de 10 commits com 2+ arquivos de código → "—"; no Flow era 1 em 134 (`test_the_cross_package_ratio_needs_ten_commits_to_say_anything`) |
| F41 | a cobertura que vê os scripts e não a pesquisa | F33 | dev | um script que o teste roda pelo caminho é alcançado; `research/` não é produto; no Flow, 50% → 100% (`test_a_script_a_test_runs_by_its_path_is_reached_and_research_is_no_product`) |
| F34 | a nota do canon Qₜ | F33 | todo | |
| F35 | a satisfação dos últimos 3 testes | F20 | todo | |
| T22 | Qₜ e S̄ₜ na teoria | F34, F35 | dev | a seção "O placar": `z`, `Q`, `S̄`, os quadrantes com a faixa morta, a reserva e o freio, `V = (1−S̄)+(1−Q)`, e a H9 (os pesos predizem a demanda); os três últimos releases do Flow calculados em `research/data/2026-12-16-placar-e-remedios.md`; escrita antes do F34 e do F35, que a seguem; espera a leitura do autor |
| F36 | o quadrante e o controle da dívida | F34, F35 | todo | |
| T23 | o atestado: a trajetória de vários projetos | F36 | todo | |
| F14 | perfil de canon do projeto | F13 | todo | |
| F15 | achados viram itens | | todo | |
| F16 | o plano mede o canon | F14 | todo | |
| F29 | a escada antes de escrever | | todo | |
| F17 | nível de explicação | | dev | `"explain": "plain"` no `flow.json`: cada parada do `/flow` automático diz numa linha de palavras do dia a dia por que existe (`explain` no `--auto`, `EXPLAIN` do `flow.py`), e cada palavra da cheat sheet é explicada na primeira vez; o `/flow init` pergunta se o autor é dev (`test_with_plain_explaining_every_stop_says_why_it_exists_in_everyday_words`, `test_every_stop_of_the_automatic_flow_has_its_plain_reason`) |
| F18 | primeiro projeto guiado | F17 | dev | numa pasta sem código, o `/flow init` oferece o início guiado (`indie`, `auto`, `explain: plain`, `git init`) e uma pergunta só, "o que você quer construir?", que vira o primeiro `/flow`; com `explain: plain`, cada passo diz onde está no ciclo (📍 `where` do `--auto`); o primeiro release fecha com "O que você acabou de fazer" (`test_with_plain_explaining_every_step_says_where_it_is_in_the_cycle`, `test_a_first_project_starts_guided_in_auto_with_plain_words`) |
| T18 | a cola do Flow, com o glossário | | dev | `flow-cheat-sheet.html` no pacote, deitada (três colunas, as caixas de cada fileira se tocam e as linhas de cada caixa se espalham por ela; imprime em paisagem): o ciclo, "Começando" (`/flow init` e os três modos), "Fluxo" (os comandos na ordem), um projeto novo e um existente, as palavras e o que é só seu (`test_the_cheat_sheet_starts_a_project_works_in_one_and_names_the_words`, `test_the_cheat_sheet_starts_then_flows_in_order_on_a_landscape_page`); o README e a instalação apontam para ela |
| T19 | o README e o TESTING em linguagem simples | T18 | dev | o TESTING abre dizendo o que o Flow faz e manda abrir a cheat sheet antes de qualquer jargão; instalar, o teste de 20 minutos e o que mandar de volta em palavras simples; o README aponta para a cheat sheet antes das skills (`test_a_tester_meets_the_cheat_sheet_before_any_jargon`) |
| F30 | o atalho `/f` | | dev | `skills/f/SKILL.md`, a menor skill: `/f <texto>` é `/flow <texto>`, `/f` sozinho é `/flow sim`; só o autor a chama (`disable-model-invocation`); na cheat sheet ao lado de cada passo do Fluxo e nos exemplos, que mostram o início guiado e o `/flow explica`; no TESTING e no README (`test_f_is_flow_and_bare_f_is_flow_sim`) |
| F31 | os argumentos em inglês | F30 | dev | `/flow help` e `/flow help off` (a explicação simples), `/flow yes` (o sim do semi; um "sim" em qualquer língua segue valendo), `/f` sozinho é `/flow yes`; a cheat sheet só cita argumentos que o `/flow` conhece (`test_the_cheat_sheet_starts_then_flows_in_order_on_a_landscape_page`) |
| T20 | o pacote do zap em `dist/` | T18 | dev | o `build.py` deixa ao lado do zip `flow-cheat-sheet.html`, `flow-canon-theory.html` (do último commit) e `flow-cheat-sheet.png`, tirada por um Chrome ou Edge sem janela (`test_the_build_leaves_the_pages_to_send_beside_the_zip`) |
| T21 | o README sempre em dia | F31 | dev | o README diz os três modos, os argumentos em inglês, o `/f`, o `/flow help`, o início guiado, o pacote do zap e a teoria; o CLAUDE.md pede o README no mesmo commit de toda mudança que o usuário nota (`test_the_readme_names_every_skill_every_word_of_flow_and_only_files_that_exist`) |
