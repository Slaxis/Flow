# Princípios do canon (v0)

**Canon** é o conjunto de arquivos versionados de um repositório: requisito (README, specs, instruções de
agente, ADRs), testes e código. **Um canon é bom na medida em que barateia as mudanças futuras**, para o
humano que especifica e para o agente que implementa. As métricas abaixo são indícios desse custo, não notas.
Os limiares são convenções iniciais do Flow, a calibrar com dados; os que vêm da literatura estão citados.

Cada princípio tem uma **condição de aplicação**. Um princípio que não se aplica ao repo não gera achado:
reporte "não se aplica" e o motivo.

---

## C1. Canon versionado
Tudo o que define o sistema está no controle de versão, com histórico útil.
- **Aplica-se:** sempre.
- **Indícios:** `history.commits`; arquivos fora do git; mensagens de commit vazias ou genéricas
  (conferir com `git log --oneline -20`); segredos ou artefatos gerados versionados.
- **Achado típico:** repo sem commits ou com commits gigantes que misturam assuntos (histórico não serve para
  medir nem para reverter).

## C2. Requisito explícito e consistente
Existe uma descrição do que o sistema deve fazer, e ela não contradiz a árvore nem a si mesma.
Inclui instruções de agente (`CLAUDE.md`, `AGENTS.md`, `.cursorrules`), que entram em toda sessão.
- **Aplica-se:** sempre.
- **Indícios:** README ausente ou genérico; caminhos citados nos docs que não existem (ou que existem e são
  dados como "planejados"); instruções de agente desatualizadas; termos centrais sem definição; specs
  executáveis (`.feature`, testes de aceitação) ou ausência delas.
- **Achado típico:** `CLAUDE.md` descreve uma arquitetura que o código já abandonou.

## C3. Minimalidade
O canon diz o necessário com o mínimo de tokens.
- **Aplica-se:** sempre ao código; aos documentos, quando eles forem parte do contexto operativo.
- **Indícios:** `files_over_4k_tokens` (arquivo > ~4k tokens costuma ter mais de uma razão para mudar);
  `funcs_over_50_lines`; `duplication_ratio` (> 5% investigar, < 2% saudável); `dead_code_candidates`
  (confirmar com Grep: plugins, entry points e imports dinâmicos não aparecem no grafo); material de arquivo
  (pesquisa, rascunhos, versões antigas) misturado ao canon operativo.

## C4. Hierarquia de dependências
As dependências apontam numa só direção, e as camadas, se existirem, estão declaradas.
- **Aplica-se:** quando há grafo (`graph.languages_analyzed`: Python, ou uma linguagem com arquivo em
  `languages/`) com pelo menos 2 pacotes que dependem um do outro.
  Com módulos independentes entre si, não se aplica ainda.
- **Indícios:** `module_cycles`, `package_cycles` (ideal 0: princípio das dependências acíclicas, Martin;
  hierarquia "usa" de Parnas, 1979); `layer_violations` contra `.flow/layers.toml` (reflexion models,
  Murphy et al., 1995); `sdp_violations` (pacote estável dependendo de instável; I = Ce/(Ca+Ce), Martin);
  `propagation_cost` (MacCormack et al., 2006: até ~0,10 modular, acima de ~0,30 as mudanças se espalham);
  domínio importando I/O ou framework (conferir com Grep); `cross_package_commit_ratio` (fração dos
  commits de código com mais de um arquivo que cruzam pacotes: o acoplamento que o histórico mostra, em
  qualquer linguagem, mesmo sem grafo).
- Sem `layers.toml`, use `layers.inferred_package_levels` (levelização de Lakos) para propor um.

## C5. Contexto limitado
Para mudar uma parte, o agente precisa ler pouco além dela.
- **Aplica-se:** quando há grafo.
- **Indícios:** `closure_tokens_*` = tokens do módulo mais suas dependências internas transitivas
  (métrica do Flow). Mediana < 10k confortável; p90 > 50k pesado; perto de 100k compete com a janela
  de contexto útil. Instruções de agente que mandam ler documentos enormes também contam.

## C6. Responsabilidade única
Cada módulo, classe e função tem uma razão para mudar.
- **Aplica-se:** quando há código.
- **Indícios:** `functions.worst` (complexidade ciclomática > 10, McCabe 1976); `largest_classes`;
  módulos `utils/helpers/common` que viram depósito; `history.cochange_code` (arquivos de código que sempre
  mudam juntos; com `same_package: false`, fronteira no lugar errado). Julgamento a partir da leitura.

## C7. Rede de testes eficiente
Os testes descrevem comportamento e alcançam o que muda.
- **Aplica-se:** quando há código executável. Em repo só de documentação ou dados, não se aplica.
- **Indícios:** `reached_by_tests_ratio` (< 0,6: partes inteiras sem rede); `coverage_line_rate` se houver
  `coverage.xml` (cobertura sozinha prediz mal a eficácia da suíte: Inozemtseva & Holmes, 2014);
  `asserts_per_test_py` (< 1: testes que executam sem verificar); `test_to_source_tokens` (0,5–1,5 comum);
  testes que verificam estrutura interna em vez de comportamento (quebram em refatoração); ausência de CI.

## C8. Evolução saudável
As mudanças se concentram onde o código aguenta.
- **Aplica-se:** com histórico de pelo menos ~20 commits.
- **Indícios:** `history.hotspots` = mudanças × tokens (Tornhill, 2015); acoplamento lógico entre pacotes.
  **Use os hotspots para priorizar todos os achados**: um defeito num arquivo que nunca muda custa pouco.

---

## Solidez e zonas das medidas

As medidas que o Flow acompanha a cada lote e a cada release (o bloco do canon, F33), da mais sólida para
a mais soft. A **solidez** tem duas partes: o princípio (a literatura sustenta que importa) e o limiar (o
número que separa as cores vem de um estudo, ou é nosso). A cor pesa o que pesa a sua solidez:
●●● princípio e limiar da literatura; ●●○ princípio da literatura, faixas nossas; ●○○ medida ou limiar
nossos. A **zona** diz onde a medida está agora (🟢 / 🟡 / 🔴); a **tendência**, para onde foi desde o
release anterior (▲ pior, ▼ melhor, = igual). `flow.py` lê as mesmas medidas, nesta ordem.

| # | Solidez | Medida | Campo | Princípio | 🟢 | 🟡 | 🔴 | O princípio | O limiar |
|:-:|:-:|---|---|:-:|---|---|---|---|---|
| 1 | ●●● | ciclos | `module_cycles` | C4 | 0 | — | ≥ 1 | Parnas 1979; Lakos 1996; Martin, dependências acíclicas | o próprio princípio: zero |
| 2 | ●●● | módulos em ciclo | `modules_in_cycles` | C4 | 0 | — | ≥ 1 | idem | idem |
| 3 | ●●● | propagação | `propagation_cost` | C4 | ≤ 10% | 10–30% | > 30% | MacCormack, Rusnak e Baldwin 2006, replicado depois | as faixas, dos dados do estudo |
| 4 | ●●○ | complexidade > 10 | `funcs_complexity_over_10` | C6 | 0 | 1–5 | > 5 | McCabe 1976, a métrica mais citada da área | o 10 de McCabe e do NIST; a contagem de funções, nossa |
| 5 | ●●○ | commits cruzados | `cross_package_commit_ratio` | C4 | ≤ 20% | 20–50% | > 50% | acoplamento lógico: Gall et al. 1998; Zimmermann et al. 2005 | nossas; com menos de 10 commits que mexem em 2+ arquivos de código, "—" |
| 6 | ●●○ | código morto | `dead_candidates` | C3 | 0 | 1–5 | > 5 | Romano et al. 2016: o código morto atrapalha a leitura | nossas; a detecção é heurística |
| 7 | ●○○ | cobertura de testes | `reached_by_tests_ratio` | C7 | ≥ 80% | 60–80% | < 60% | a cobertura prediz mal a eficácia (Inozemtseva e Holmes 2014) | nosso; conta arquivos alcançados, não linhas: pelos imports, ou pelo caminho que o teste roda; `research/`, `experiments/`, `notebooks/` e `scratch/` não são produto |
| 8 | ●○○ | arquivos grandes | `files_over_4k_tokens` | C5 | 0 | 1–2 | ≥ 3 | "god class": Lanza e Marinescu 2006 | os 4k tokens, nossos |
| 9 | ●○○ | fecho (mediana) | `closure_tokens_median` | C5 | ≤ 10k | 10k–25k | > 25k | medida do Flow (a teoria do canon) | nosso |
| 10 | ●○○ | fecho (p90) | `closure_tokens_p90` | C5 | ≤ 25k | 25k–50k | > 50k | idem | nosso |

A solidez é a leitura do autor da literatura, a verificar referência por referência; um limiar nosso que
os dados contradigam muda aqui, com a data e o porquê.

## Severidade de um achado
| Severidade | Critério |
|---|---|
| Alta | Encarece quase toda mudança, ou torna a mudança insegura (sem rede, sem histórico, requisito contraditório) |
| Média | Encarece as mudanças numa região que muda com frequência |
| Baixa | Desvio localizado, ou numa região que quase não muda |

Prioridade = severidade × frequência de mudança da região × alcance (fecho, Ca).

## Métrica não é meta
Uma recomendação corrige uma causa; o número só confirma. Ex.: "separar cálculo, persistência e e-mail em
`billing.py`", confirmado por "`files_over_4k_tokens` 3 → 2, sem ciclo novo". Nunca recomende "baixar o número".
