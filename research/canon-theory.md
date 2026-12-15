# Teoria do canon

O manifesto da pesquisa: a teoria escrita antes de medir. `[D]` é do autor; `[P]` é proposta do Claude, à
espera de um sim. A pergunta, o método e os achados ficam em [`README.md`](README.md); o paper sai em
inglês quando a teoria e os dados estiverem prontos. As fórmulas e os diagramas aparecem desenhados no
GitHub.

## O núcleo

[D] 2026-12-15 · "A história do flow é a fusão de duas coisas." Uma mesa de trays, "a analogia da mesa de
quem cuidava de processos internos: entra ticket, faz o ticket, revisa o ticket, sai o ticket",
e, sobre ela, "a condução das trays como um processo de controle no tempo, maximizando satisfação". O
resto desta teoria é o desdobramento dessas duas lógicas.

> **O Flow é uma mesa de trays conduzida como um sistema de controle.** Cada pedido passa pelas trays:
> entra, é feito, é revisado, sai. A cada volta, o canon $C_t$ recebe a instrução $I_t$, gasta a energia
> $e_t$ e vira $C_{t+1}$; o teste do autor mede a satisfação $S_{t+1}$, que decide o que entra na próxima
> volta. O ótimo é chegar à satisfação com a menor energia somada.

```mermaid
flowchart LR
    subgraph mesa["1 · a mesa de trays (o processo)"]
        E["📥 entrada<br/>todo"] --> F["🔨 faço<br/>doing → built"]
        F --> R["👀 reviso<br/>review → dev"]
        R --> S["📤 saída<br/>done"]
    end
    C0[("canon Cₜ")] --> F
    F -->|"energia eₜ"| C1[("canon Cₜ₊₁")]
    R -->|"teste na mão"| M(("satisfação Sₜ₊₁"))
    M -.->|"2 · o controle: o que falta entra de volta"| E
```

$$
\text{a volta:} \qquad C_t + I_t \xrightarrow{\;e_t\;} C_{t+1}, \qquad S_{t+1} = S(C_{t+1})
$$

$$
\text{o ótimo:} \qquad \min \sum_t e_t \quad \text{até} \quad S_\tau \ge s^*
$$

| Tray | No Flow | Skill | O controle mede ali |
|---|---|---|---|
| 📥 entrada | `todo` | `/roadmap`, `/test-notes` | a instrução $I_t$ e o ruído dela |
| 🔨 faço | `doing → built` | `/feature` | a energia $e_t$ e o canon $C_{t+1}$ |
| 👀 reviso | `review → dev` | `/pr`, o teste na mão | a satisfação $S_{t+1}$ |
| 📤 saída | `done` | `/release --close` | um ponto $t$ da série |

## Tese

*Desdobra:* o controle, em uma frase.

> [D] 2026-12-14 · **Desenvolver software com um agente é um processo de controle: a partir de instruções
> ruidosas do operador, levar o canon a um estado que satisfaz, gastando o mínimo de energia.**
> "Com o mínimo de energia eu maximizo a satisfação."

```mermaid
flowchart LR
    i["intenção iₜ<br/>o que o operador quer"] -->|"+ ruído"| I["instrução Iₜ<br/>prompts, notas"]
    I --> T["triagem<br/>/test-notes · /roadmap"]
    T --> A["agente + máquina sᵢ<br/>/feature"]
    A -->|"energia Eₜ (tokens)"| C["canon Cₜ₊₁"]
    C --> H["teste na mão"]
    H -->|"satisfação Sₜ₊₁"| i
```

O objetivo, em uma linha: chegar à satisfação com a menor energia somada.

$$
\min \sum_{t=0}^{\tau} E_t \quad \text{tal que} \quad S_\tau \ge s^*
$$

A cada passo, o melhor é o que mais satisfaz por token ("$e_t \to 0$ e $S_{t+1} - S_t \to \infty$"):

$$
\max \; \eta_t = \frac{S_{t+1} - S_t}{E_t}
$$

Um canon melhor é o que barateia esse caminho. O processo converge, "cessam as features e a satisfação está
máxima", mas não é estático: "a contemplação de $C_t$ faz o operador sempre ver mais".

## Postulados

*Desdobra:* o controle: o que faz um canon ser bom.

[D] 2026-12-13 · Os princípios do canon ([`principles.md`](../skills/canon/references/principles.md)) são os
axiomas que a teoria assume, e que os dados podem derrubar.

| | Princípio | Medido no canon por |
|---|---|---|
| C1 | Fonte única de verdade: o que define o sistema está versionado, num lugar só | — |
| C2 | Rastreabilidade: requisito, teste e código se apontam | — |
| C3 | Material operativo separado do arquivo morto | candidatos a código morto |
| C4 | Hierarquia de dependências: elas apontam numa direção só | ciclos, custo de propagação, commits entre pacotes |
| C5 | Contexto limitado: para mudar uma parte, lê-se pouco além dela | fecho (mediana, p90), arquivos acima de 4k tokens |
| C6 | Responsabilidade única | funções com complexidade acima de 10 |
| C7 | Rede de testes eficiente: os testes alcançam o que muda | alcance dos testes |
| C8 | Evolução saudável: as mudanças se concentram onde o código aguenta | hotspots |

## Definições

*Desdobra:* as duas: os símbolos da volta e do ótimo.

O tempo $t$ conta releases: cada release fechado é um ponto, com um teste na mão.

| Símbolo | Nome | O que é | |
|:-:|---|---|---|
| $C_t$ | canon | os arquivos versionados que definem o sistema (requisito, testes, código), medidos pelo `canon_stats` | [D] 12-13 |
| $i_t$ | intenção | "a informação compacta real que realmente instrui algo": o que o operador quer, escondido | [D] |
| $I_t$ | instrução | o que chega de fato: "um sinal contaminado de $i_t$" | [D] |
| $q_t$ | qualidade da instrução | a fração de $I_t$ que é $i_t$ | [P] |
| $M_t$ | massa | o fecho de contexto da região tocada: "a lupa no canon que eu preciso pra realizar a instrução $I_t$"; massa inercial, em tokens | [D] |
| $\Delta_t$ | deslocamento | o quanto o canon andou: arquivos e linhas mudados | [P] |
| $s_i$ | máquina | a versão $i$ das skills e o modelo de cada papel (quem constrói, quem verifica) | [P] / [D] |
| $j = 1..n$ | agentes | os agentes de um lote: um, vários com `--subagents`, mais o verificador com `--verify` | [D] |
| $E_t$ | energia | os tokens gastos para levar $C_t$ a $C_{t+1}$ | [D] |
| $T_t$ | tempo | o tempo de relógio desse passo | [D] |
| $S_t$ | satisfação | a resposta do operador ao teste na mão, tirada da triagem | [D] |

Todas de 2026-12-14, salvo a data na linha. "faltou uma parada importante na canon theory. o uso de
--subagents" trouxe os agentes, o tempo e a potência.

**A instrução é sinal mais ruído.** O ruído tem duas fontes: a redundância $r_t$ ("dois prompts seguidos com
80% de overlap") e a contradição $c_t$ ("comandos contraditórios"). [P]

$$
I_t = i_t + \text{ruído}, \qquad q_t = 1 - r_t - c_t \in [0, 1]
$$

**A satisfação sai dos destinos da triagem.** [D] Aprovação $a_t$: notas com destino *aprovou* ("tudo ok",
elogio). Demanda $d_t$: notas que viram trabalho (*entrou*, *alterado*, *adaptado*). Fora da
conta: *respondido*, *já estava*, *já existe*, *fundido*, *saiu*.

$$
S_t = \frac{a_t}{a_t + d_t} \in [0, 1]
$$

A satisfação não é emitida pelo canon sozinho: é a relação entre $C_t$ e a intenção acumulada, como a energia
potencial de uma posição num relevo cuja forma é a intenção.

**Eficiência e potência.** [P] / [D] Pedir `--subagents` é pedir mais potência.

$$
\eta_t = \frac{S_{t+1} - S_t}{E_t}, \qquad P_t = \frac{E_t}{T_t}
$$

### A equação

[D] 2026-12-14 · A energia de um passo é trabalho: a força é a instrução, a massa é o fecho que ela obriga a
mover, e uma instrução ruidosa desperdiça força.

$$
E_t \approx k \, \frac{M_t \, \Delta_t}{q_t}
$$

| Alavanca | Quem puxa | Efeito |
|---|---|---|
| $M \downarrow$ | o canon | menos fecho para ler |
| $\Delta \downarrow$ | a feature pequena | menos para mudar |
| $q \uparrow$ | o operador e a triagem | menos ruído |
| $k$ | a máquina $s_i$ | estimado por período |

**A massa é paga por agente.** [D] Cada agente lê o próprio contexto do zero:

$$
E_t \approx \frac{k}{q_t} \sum_{j=1}^{n} M_j \, \Delta_j
$$

[P] Separe o fecho de cada agente em uma parte comum $M_c$, que todos leem, e uma parte própria $m_j$:

$$
M_j = M_c + m_j \quad\Rightarrow\quad \underbrace{n\,M_c + \sum_j m_j}_{\text{paralelo}} \;-\; \underbrace{M_c + \sum_j m_j}_{\text{serial}} \;=\; (n-1)\,M_c
$$

O custo extra do paralelo é $(n-1)\,M_c$: zero num canon modular ($M_c \approx 0$), grande num canon
emaranhado.

```mermaid
flowchart TB
    subgraph modular["canon modular: M_c ≈ 0"]
        a1["agente 1"] --> m1["m₁"]
        a2["agente 2"] --> m2["m₂"]
        a3["agente 3"] --> m3["m₃"]
    end
    subgraph emaranhado["canon emaranhado: M_c grande"]
        b1["agente 1"] --> Mc["M_c<br/>lido 3 vezes"]
        b2["agente 2"] --> Mc
        b3["agente 3"] --> Mc
    end
```

**O limite do paralelo é a lei de Amdahl.** [P] A parte comum é a fração serial $f$, e ela põe um teto no
ganho de tempo, por mais agentes que se ponham. O canon diz de antemão quanto o paralelo pode render:

$$
G(n) = \frac{1}{f + \dfrac{1-f}{n}}, \qquad f = \frac{M_c}{M_c + \sum_j m_j}, \qquad \lim_{n \to \infty} G(n) = \frac{1}{f}
$$

**O ótimo é uma fronteira,** não um ponto. [D] Mínima energia, mínimo tempo, ou o equilíbrio que o operador
escolher; os subagentes trocam um pelo outro:

$$
\text{Pareto}\;\{(E_t,\, T_t)\} \quad \text{sobre } n \text{ e os modelos de cada papel}
$$

### O Flow como controle

[D] 2026-12-14 · "O flow é controle dinâmico": ele consolida um canon com o menor número de instruções,
maximizando a satisfação. "Se basearmos o flow no Kalman no primeiro momento faz muito sentido, é um método
já provado em muitos domínios."

```mermaid
flowchart LR
    R(["referência<br/>intenção acumulada"]) --> X(("−"))
    X -->|"erro: demanda dₜ"| K["controlador<br/>agente + skills"]
    K -->|"Δₜ"| P["planta<br/>canon Cₜ"]
    P --> Y(["saída<br/>o release"])
    Y --> O1["observador 1<br/>teste na mão + triagem<br/>filtro de Kalman"]
    P -.-> O2["observador 2<br/>--verify: plano + diff"]
    O1 --> X
    O2 --> X
    Y -.->|"ver muda o que se quer"| R
```

| Controle | No Flow |
|---|---|
| planta | o canon $C_t$ |
| controlador | o agente com as skills (`/feature`); com `--subagents`, vários, cada um numa parte da planta |
| observador | a triagem estima $i_t$ a partir de $I_t$: divide as notas, funde as redundantes, nomeia as contraditórias |
| segundo observador | o `--verify` olha o mesmo estado por outro caminho; juntar sensores reduz o erro da estimativa (fusão de Kalman) |
| referência | a intenção acumulada; ela se move, porque depende da saída: o sistema é acoplado |
| custo | $\sum_t E_t$ até $S_t \ge s^*$ (controle ótimo) |

**Convergência.** A candidata a função de Lyapunov é a demanda: ela deve cair até o ponto fixo, o canon que já
não provoca pedidos. "Rodar em círculos" é $V$ não cair.

$$
V_t = d_t \;\;(\text{ou } 1 - S_t), \qquad V_{t+1} < V_t, \qquad \lim_{t \to \infty} S_t = 1
$$

## Hipóteses

*Desdobra:* o controle: o que precisa ser verdade para ele funcionar.

Todas [P] 2026-12-14, à espera do sim do autor. O mapa de quem afeta quem:

```mermaid
flowchart LR
    M["massa Mₜ"] -->|"H1 ↑"| ES["Eₜ / ΔS"]
    R["alcance dos testes"] -->|"H2 ↓"| d["demanda dₜ"]
    Ho["hotspot"] -->|"H3 ↑"| D["deslocamento Δₜ"]
    t["releases"] -->|"H4"| S["Sₜ → 1"]
    t -->|"H5 ↑"| q["qualidade qₜ"]
    s["tamanho de sᵢ"] -->|"H6 ótimo"| eta["eficiência η"]
    Mo["modularidade"] -->|"H7 ↓"| Ov["(n−1)·M_c"]
    V["--verify"] -->|"H8 ↓"| d1["dₜ₊₁"]
```

- **H1** A energia por satisfação cresce com a massa: $\partial (E_t / \Delta S_t) / \partial M_t > 0$.
  *Mede:* $E_t$ (F3), $M_t$ (F11), $S_t$ (F20).
- **H2** Menos alcance dos testes, mais demanda sobre o que acabou de ser feito. *Mede:*
  `reached_by_tests_ratio` (canon) contra $d_t$ (F20).
- **H3** Num hotspot (muda muito e é grande), $\Delta$ é maior para uma ideia do mesmo tamanho. *Mede:*
  `history.hotspots` (canon) contra as linhas do ledger por id.
- **H4** A satisfação converge: $d_t \downarrow$ e $S_t$ sobe e satura, como uma curva de crescimento de
  confiabilidade. Rodar em círculos é a mesma área voltando nas notas de releases seguidos. *Mede:* $S_t$ e
  $d_t$ por release (F20), as áreas das notas.
- **H5** O operador aprende: $q_t \uparrow$ com o uso, e $I_t - i_t \to 0$. *Mede:* $q_t$ (F21) por
  período, por operador.
- **H6** A máquina se comprime: dá para encurtar $s_i$ sem perder $\eta$, até o comprimento mínimo de
  descrição. [D] "O $s_i$ quem anda somos nós (que publicamos o flow)": $s_i \to s_{i+1}$ é decisão de quem
  mantém o Flow, medida no banco de provas com o canon e a instrução parados. *Mede:* o tamanho das skills
  (F3) e o banco de provas (T12).
- **H7** O custo extra do paralelo, $(n-1)\,M_c$, cai com a modularidade: num canon modular, `--subagents`
  gasta perto do serial por $\Delta S$; num emaranhado, passa dele. *Mede:* agentes, tokens por agente e
  flags (F3), contra o fecho e o custo de propagação (F11).
- **H8** O segundo observador se paga: a energia do verificador é menor que a que a queda de $d_{t+1}$
  poupa, ou seja, $\eta$ sobe somando os dois releases. *Mede:* as flags e os tokens do verificador (F3) contra
  $d_{t+1}$ (F20).

## Medidas

*Desdobra:* as duas: cada medida é gravada quando um pedido muda de tray.

| Variável | De onde sai | Item | Hoje |
|---|---|---|---|
| $C_t$, $M_t$ | `canon_stats.py`: fecho, grafo, testes, hotspots | F11 | ✅ `flow.py --canon`, linha `kind: canon` do ledger |
| $\Delta_t$ | o ledger: commits, arquivos, linhas por lote | — | ✅ em cada projeto |
| $s_i$ | a versão do Flow e o modelo, em cada linha do ledger | — | ✅ a versão; ⏳ o modelo de cada papel |
| $E_t$ | a telemetria do agente: tokens | F3 | ⏳ |
| $T_t$, $P_t$ | o tempo de relógio do lote | F3 | ⏳ |
| agentes, flags | quantos agentes, tokens e modelo de cada um, as flags | F3 | ⏳ |
| $S_t$, $a_t$, $d_t$ | os destinos da triagem do `/test-notes` (*aprovou* contra *entrou*, *alterado*, *adaptado*) | F20 | ✅ `flow.py --notes`, linha `kind: notes` do ledger |
| $q_t$ | redundância entre instruções seguidas e conflitos nomeados | F21 | ⏳ a redundância; ✅ os conflitos, na linha `kind: notes` |

Os cruzamentos são do F4. A linha de base $C_0$ de cada repo (T8) está em [`data/2026-12-14-canon-baseline.md`](data/2026-12-14-canon-baseline.md), refeita por `baseline.py`.

## Ameaças à validade

*Desdobra:* as duas: onde a mesa ou o controle podem enganar a medida.

- **Um operador só,** que também é o testador e conhece a teoria.
- **A máquina muda:** modelos e versões do Flow variam no tempo; por isso $s_i$ é variável, não constante.
- **Poucos pontos:** um por release; dezenas por projeto, não milhares.
- **A triagem é julgamento,** e o mesmo agente que constrói também classifica.
- **Tokens estimados:** o canon usa caracteres / 4.
- **Subagentes invisíveis:** se a telemetria não separar os tokens de cada um, a H7 só se mede pelo total.

## Analogias

*Desdobra:* o controle, emprestado da física e dos materiais.

[D] 2026-12-14 · "Uma engenharia de materiais na qual o canon é um objeto físico. Óbvio, isso só pra apoiar
a modelagem matemática." A matemática está acima; aqui fica a intuição.

| Materiais | Canon |
|---|---|
| carbono → diamante | o canon enxuto é carbono ordenado: não se forma sozinho, pede pressão e energia |
| entropia | sem trabalho contra, a complexidade cresce (Lehman) |
| recozimento | refatorar: aquecer e esfriar devagar para tirar os defeitos da rede |
| defeitos e impurezas | bugs são defeitos; ruído na instrução é impureza |
| Landauer | apagar informação custa energia mínima: a ponte rigorosa entre informação e energia |

## Trabalhos relacionados

*Desdobra:* as duas: quem estuda o processo, quem estuda o custo e a satisfação.

Cada referência entra com o link conferido; até lá, marcada "a conferir (T11)". Nenhuma é citada de memória
no paper.

- Lehman, M. M. (1980). Programs, life cycles, and laws of software evolution. *Proceedings of the IEEE*.
  As leis da evolução de software. · a conferir (T11)
- Goel, A. L.; Okumoto, K. (1979). Um modelo de taxa de detecção de erros dependente do tempo, para
  confiabilidade de software. *IEEE Transactions on Reliability*. Crescimento de confiabilidade (H4). ·
  a conferir (T11)
- Kano, N. et al. (1984). Attractive quality and must-be quality. Satisfação e atributos de qualidade. ·
  a conferir (T11)
- ISO/IEC 25010. Modelos de qualidade de sistemas e software; satisfação como qualidade em uso. ·
  a conferir (T11)
- MacCormack, A.; Rusnak, J.; Baldwin, C. (2006). Exploring the structure of complex software designs.
  *Management Science*. Custo de propagação (C4). · a conferir (T11)
- Tornhill, A. (2015). *Your Code as a Crime Scene*. Hotspots (C8, H3). · a conferir (T11)
- Shannon, C. E. (1948). A mathematical theory of communication. Sinal e ruído ($I_t$, $i_t$). ·
  a conferir (T11)
- Kalman, R. E. (1960). A new approach to linear filtering and prediction problems. O observador. ·
  a conferir (T11)
- Lyapunov, A. M. (1892). O problema geral da estabilidade do movimento. A convergência. ·
  a conferir (T11)
- Landauer, R. (1961). Irreversibility and heat generation in the computing process. Informação e
  energia. · a conferir (T11)
- Amdahl, G. M. (1967). Validity of the single processor approach to achieving large scale computing
  capabilities. O limite do paralelo (H7). · a conferir (T11)
- Kirkpatrick, S.; Gelatt, C. D.; Vecchi, M. P. (1983). Optimization by simulated annealing. *Science*.
  O recozimento. · a conferir (T11)
- Rissanen, J. (1978). Modeling by shortest data description. *Automatica*. O comprimento mínimo de
  descrição (H6). · a conferir (T11)
- Cilibrasi, R.; Vitányi, P. (2005). Clustering by compression. A distância de compressão ($q_t$, F21). ·
  a conferir (T11)
- Trabalhos atuais sobre custo e eficiência de agentes de código: a buscar (T11).
