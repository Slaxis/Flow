# Princípios do canon (v1)

**Canon** é o conjunto de arquivos versionados de um repositório: requisito (README, specs, instruções de
agente, ADRs), testes e código. **Um canon é bom na medida em que barateia as mudanças futuras**, para o
humano que especifica e para o agente que implementa. As métricas abaixo são indícios desse custo, não notas.
Os limiares são convenções iniciais do Flow, a calibrar com dados; os que vêm da literatura estão citados.

Cada princípio tem uma **condição de aplicação**. Um princípio que não se aplica ao repo não gera achado:
reporte "não se aplica" e o motivo.

**A ordem.** [D] 2026-12-16 · "Reordena os princípios pelo peso. C1 mais pesado, CN menos pesado. Se tiver
empate, cria um critério novo pra desempatar." Os princípios vão do mais sustentado pela literatura ao menos:
primeiro os que têm fundamento clássico e estudos que medem o efeito, por último os de prática consagrada sem
estudo conferido. Cada um diz, em **Por que aqui**, o que o põe nessa posição. A ordem não entra em conta
nenhuma: o único número que pesa é a **solidez** de cada medida (abaixo).

**O desempate é a precedência:** entre dois princípios igualmente sustentados, vem antes o que é condição para
tratar o outro com segurança ou para medi-lo. Testar vem antes de mexer; saber onde muda vem antes de escolher
o que mexer; a causa vem antes do efeito; o histórico vem antes de tudo que se mede nele.

A ordem é a leitura do autor da literatura, a verificar referência por referência; ela muda aqui, com a data
e o porquê. A numeração mudou em 2026-12-16; os documentos datados antes disso usam a de antes:

| Agora | Antes | | Agora | Antes |
|:-:|:-:|---|:-:|:-:|
| C1 | C4 | | C5 | C5 |
| C2 | C7 | | C6 | C1 |
| C3 | C8 | | C7 | C2 |
| C4 | C6 | | C8 | C3 |

---

## C1. Hierarquia de dependências
As dependências apontam numa só direção, e as camadas, se existirem, estão declaradas.
- **Por que aqui:** Fundamento clássico (Parnas 1972; Stevens, Myers e Constantine 1974) e estudos que medem o
  efeito: a propagação (MacCormack, Rusnak e Baldwin 2006), os ciclos em código real (Melton e Tempero 2007),
  o acoplamento que o histórico mostra (Gall et al. 1998; Zimmermann et al. 2005).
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

## C2. Rede de testes eficiente
Os testes descrevem comportamento e alcançam o que muda.
- **Por que aqui:** Sem rede, toda outra correção é arriscada: das refatorações geradas por modelos num estudo de
  2026, 93,8% tinham risco alto de quebrar quem as chama (Waseem et al.). A cobertura é medida fraca da
  eficácia (Inozemtseva e Holmes 2014), mas o princípio não depende dela.
- **Aplica-se:** quando há código executável. Em repo só de documentação ou dados, não se aplica.
- **Indícios:** `reached_by_tests_ratio` (< 0,6: partes inteiras sem rede); `coverage_line_rate` se houver
  `coverage.xml` (cobertura sozinha prediz mal a eficácia da suíte: Inozemtseva & Holmes, 2014);
  `asserts_per_test_py` (< 1: testes que executam sem verificar); `test_to_source_tokens` (0,5–1,5 comum);
  testes que verificam estrutura interna em vez de comportamento (quebram em refatoração); ausência de CI.

## C3. Evolução saudável
As mudanças se concentram onde o código aguenta.
- **Por que aqui:** Estudos de repositórios reais: os hotspots (Tornhill 2015), os padrões de hotspot da arquitetura
  (Mo et al. 2015), o acoplamento de mudança (Gall et al. 1998).
- **Aplica-se:** com histórico de pelo menos ~20 commits.
- **Indícios:** `history.hotspots` = mudanças × tokens (Tornhill, 2015); acoplamento lógico entre pacotes.
  **Use os hotspots para priorizar todos os achados**: um defeito num arquivo que nunca muda custa pouco.

## C4. Responsabilidade única
Cada módulo, classe e função tem uma razão para mudar.
- **Por que aqui:** McCabe 1976 e a coesão de Stevens et al. 1974; a ligação entre complexidade e defeito é muito
  estudada, e em parte se explica pelo tamanho.
- **Aplica-se:** quando há código.
- **Indícios:** `functions.worst` (complexidade ciclomática > 10, McCabe 1976); `largest_classes`;
  módulos `utils/helpers/common` que viram depósito; `history.cochange_code` (arquivos de código que sempre
  mudam juntos; com `same_package: false`, fronteira no lugar errado). Julgamento a partir da leitura.

## C5. Contexto limitado
Para mudar uma parte, o agente precisa ler pouco além dela.
- **Por que aqui:** O ocultamento de informação (Parnas 1972) e, para agentes, estudos recentes: o desempenho dos
  modelos cai quando a entrada cresce (Chroma 2025; Liu et al. 2023; Jimenez et al. 2024).
- **Aplica-se:** quando há grafo.
- **Indícios:** `closure_tokens_*` = tokens do módulo mais suas dependências internas transitivas
  (métrica do Flow). Mediana < 10k confortável; p90 > 50k pesado; perto de 100k compete com a janela
  de contexto útil. Instruções de agente que mandam ler documentos enormes também contam.

## C6. Canon versionado
Tudo o que define o sistema está no controle de versão, com histórico útil.
- **Por que aqui:** Prática universal da área; a prova é a própria prática, não um estudo.
- **Aplica-se:** sempre.
- **Indícios:** `history.commits`; arquivos fora do git; mensagens de commit vazias ou genéricas
  (conferir com `git log --oneline -20`); segredos ou artefatos gerados versionados.
- **Achado típico:** repo sem commits ou com commits gigantes que misturam assuntos (histórico não serve para
  medir nem para reverter).

## C7. Requisito explícito e consistente
Existe uma descrição do que o sistema deve fazer, e ela não contradiz a árvore nem a si mesma.
Inclui instruções de agente (`CLAUDE.md`, `AGENTS.md`, `.cursorrules`), que entram em toda sessão.
- **Por que aqui:** Prática consagrada da engenharia de requisitos; nenhum estudo conferido aqui ainda (T11).
- **Aplica-se:** sempre.
- **Indícios:** README ausente ou genérico; caminhos citados nos docs que não existem (ou que existem e são
  dados como "planejados"); instruções de agente desatualizadas; termos centrais sem definição; specs
  executáveis (`.feature`, testes de aceitação) ou ausência delas.
- **Achado típico:** `CLAUDE.md` descreve uma arquitetura que o código já abandonou.

## C8. Minimalidade
O canon diz o necessário com o mínimo de tokens.
- **Por que aqui:** YAGNI (Fowler 2015) e o design simples de Beck; o código morto atrapalha a leitura (Romano et
  al.); as medições da escada são de blog e do autor da skill, não revisadas.
- **Aplica-se:** sempre ao código; aos documentos, quando eles forem parte do contexto operativo.
- **Indícios:** `file_excess_over_4k_tokens` e `files_over_4k_tokens` (arquivo > ~4k tokens costuma ter mais de uma razão para mudar);
  `funcs_over_50_lines`; `duplication_ratio` (> 5% investigar, < 2% saudável); `dead_code_candidates`
  (confirmar com Grep: plugins, entry points e imports dinâmicos não aparecem no grafo); material de arquivo
  (pesquisa, rascunhos, versões antigas) misturado ao canon operativo.

---

## Solidez e zonas das medidas

As medidas que o Flow acompanha a cada lote e a cada release (o bloco do canon, F33), da mais sólida para
a mais soft. [D] 2026-12-16 · "Quando eu falei peso do princípio eu tava me referindo à solidez [...] por
isso que eu falei de abrir de 1-3 pra 1-5." A **solidez**, de 1 a 5, é o único peso: quanto a literatura
sustenta o princípio por trás da medida, e quanto o número e os seus limiares vêm dela.

| Solidez | Critério |
|:-:|---|
| ●●●●● 5 | o princípio e o limiar vêm da literatura, com estudos de mais de um grupo |
| ●●●●○ 4 | o princípio e o limiar vêm da literatura, de um estudo |
| ●●●○○ 3 | o princípio vem da literatura; as faixas são nossas |
| ●●○○○ 2 | o princípio vem da literatura; a medida é um indício nosso, e fraco |
| ●○○○○ 1 | a medida e o limiar são do Flow |

É o peso w da nota do canon (a teoria, "O placar"). No empate, vem antes a medida do princípio que vem antes.
A **zona** diz onde a medida está agora (🟢 / 🟡 / 🔴); a **tendência**, para onde foi desde o release
anterior (▲ pior, ▼ melhor, = igual). `flow.py` lê as mesmas medidas, nesta ordem.

| # | Solidez | Medida | Campo | Princípio | Peso | 🟢 | 🟡 | 🔴 | O princípio | O limiar |
|:-:|:-:|---|---|:-:|:-:|---|---|---|---|---|
| 1 | ●●●●● | ciclos | `module_cycles` | C1 | 5 | 0 | — | ≥ 1 | Parnas 1979; Lakos 1996; Martin, dependências acíclicas; ciclos em código real, Melton e Tempero 2007 | o próprio princípio: zero |
| 2 | ●●●●● | módulos em ciclo | `modules_in_cycles` | C1 | 5 | 0 | — | ≥ 1 | idem | idem |
| 3 | ●●●●○ | propagação | `propagation_cost` | C1 | 4 | ≤ 10% | 10–30% | > 30% | MacCormack, Rusnak e Baldwin 2006 | as faixas, dos dados de um estudo |
| 4 | ●●●○○ | commits cruzados | `cross_package_commit_ratio` | C1 | 3 | ≤ 20% | 20–50% | > 50% | acoplamento lógico: Gall et al. 1998; Zimmermann et al. 2005 | nossas; com menos de 10 commits que mexem em 2+ arquivos de código, "—" |
| 5 | ●●●○○ | excesso de complexidade | `complexity_excess_over_10` | C4 | 3 | ≤ 50 | 50–300 | > 300 | McCabe 1976, a métrica mais citada da área | o 10 de McCabe e do NIST; a soma de quanto cada função passa de 10, Σ(c − 10), e as faixas, nossas, dos 9 projetos do autor em 2026-12-17 (`research/data/2026-12-17-complexidade-excesso.json`) |
| 6 | ●●○○○ | cobertura de testes | `reached_by_tests_ratio` | C2 | 2 | ≥ 80% | 60–80% | < 60% | a cobertura prediz mal a eficácia (Inozemtseva e Holmes 2014) | nosso; conta arquivos alcançados, não linhas: pelos imports, ou pelo caminho que o teste roda; `research/`, `experiments/`, `notebooks/` e `scratch/` não são produto |
| 7 | ●●○○○ | arquivos grandes | `file_excess_over_4k_tokens` | C5 | 2 | ≤ 5k | 5k–30k | > 30k | "god class": Lanza e Marinescu 2006 | os 4k tokens, a soma de quanto cada arquivo de código passa deles, Σ(t − 4k), e as faixas, nossos, de 12 projetos do autor em 2026-12-19 (`research/data/2026-12-19-arquivos-excesso.json`); antes, a contagem dos arquivos, que chamava de piora a divisão de um deles |
| 8 | ●●○○○ | código morto | `dead_candidates` | C8 | 2 | 0 | 1–5 | > 5 | Romano et al.: o código morto atrapalha a leitura | nossas; a detecção é heurística |
| 9 | ●○○○○ | massa (mediana) | `closure_tokens_median` | C5 | 1 | ≤ 10k | 10k–25k | > 25k | medida do Flow (a teoria do canon) | nosso |
| 10 | ●○○○○ | massa (p90) | `closure_tokens_p90` | C5 | 1 | ≤ 25k | 25k–50k | > 50k | idem | nosso |

A solidez é a leitura do autor da literatura, a verificar referência por referência; um limiar nosso que
os dados contradigam muda aqui, com a data e o porquê.

## Severidade de um achado
| Severidade | Critério |
|---|---|
| Alta | Encarece quase toda mudança, ou torna a mudança insegura (sem rede, sem histórico, requisito contraditório) |
| Média | Encarece as mudanças numa região que muda com frequência |
| Baixa | Desvio localizado, ou numa região que quase não muda |

Prioridade = severidade × frequência de mudança da região × alcance (massa, Ca).

## Métrica não é meta
Uma recomendação corrige uma causa; o número só confirma. Ex.: "separar cálculo, persistência e e-mail em
`billing.py`", confirmado por "`file_excess_over_4k_tokens` 18k → 12k, sem ciclo novo". Nunca recomende "baixar o número".
