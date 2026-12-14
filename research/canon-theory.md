# Teoria do canon

O manifesto da pesquisa: a teoria escrita antes de medir. Cada termo é definido uma vez; cada hipótese
diz de onde sai o número que a testa; cada afirmação diz de quem é. `[D]` é do autor; `[P]` é proposta
do Claude, à espera de um sim, um corte ou outra versão. A pergunta, o método e os achados ficam em
`README.md`; o paper sai em inglês quando a teoria e os dados estiverem prontos.

## Tese

[D] 2026-12-14 · **Desenvolver software com um agente é um processo de controle: a partir de instruções
ruidosas do operador, levar o canon a um estado que satisfaz, gastando o mínimo de energia.** "Com o
mínimo de energia eu maximizo a satisfação." Um canon melhor é o que barateia esse caminho: a mesma
satisfação por menos tokens.

O processo converge: "cessam as features e a satisfação está máxima". Ele não é estático, porque olhar o
canon muda o que o operador quer: "a contemplação de `C_t` faz o operador sempre ver mais".

## Postulados

[D] 2026-12-13 · Os princípios do canon (`skills/canon/references/principles.md`) são os axiomas que a
teoria assume, e que os dados podem derrubar:

- **C1** Fonte única de verdade: o que define o sistema está versionado, num lugar só.
- **C2** Rastreabilidade: requisito, teste e código se apontam.
- **C3** Material operativo separado do arquivo morto.
- **C4** Hierarquia de dependências: elas apontam numa direção só.
- **C5** Contexto limitado: para mudar uma parte, lê-se pouco além dela.
- **C6** Responsabilidade única.
- **C7** Rede de testes eficiente: os testes alcançam o que muda.
- **C8** Evolução saudável: as mudanças se concentram onde o código aguenta.

## Definições

O tempo `t` conta releases: cada release fechado é um ponto, com um teste na mão.

- **Canon `C_t`** [D] 2026-12-13 · os arquivos versionados que definem o sistema no release `t`
  (requisito, testes, código), medidos pelo `canon_stats`.
- **Intenção `i_t`** [D] 2026-12-14 · "a informação compacta real que realmente instrui algo": o que o
  operador quer, escondido.
- **Instrução `I_t`** [D] 2026-12-14 · o que chega de fato (prompts, notas do teste): "um sinal
  contaminado de `i_t`", com redundância ("dois prompts seguidos com 80% de overlap") e contradição
  ("comandos contraditórios").
- **Qualidade da instrução `q_t`** [P] 2026-12-14 · a fração de `I_t` que é `i_t`, entre 0 e 1:
  `q_t = 1 − redundância − contradição` (medida: F21).
- **Massa `M_t`** [D] 2026-12-14 · o fecho de contexto da região que a instrução toca: "a lupa no canon
  que eu preciso pra realizar a instrução `I_t`". É massa inercial, o quanto o canon resiste a mudar ali,
  medida em tokens (o módulo e as suas dependências internas transitivas).
- **Deslocamento `Δ_t`** [P] 2026-12-14 · o quanto o canon andou de `C_t` para `C_{t+1}`: arquivos e
  linhas mudados.
- **Máquina `s_i`** [P] 2026-12-14 · a versão `i` das skills do Flow e o modelo: o mesmo para todas as
  instruções de um período. [D] 2026-12-14 · com o modelo de cada papel (quem constrói, quem verifica).
- **Agentes `j = 1..n`** [D] 2026-12-14 · os agentes que trabalham num lote: um só, ou vários com
  `--subagents`, mais o verificador com `--verify`. "faltou uma parada importante na canon theory. o uso de --subagents".
- **Tempo `T_t`** [D] 2026-12-14 · o tempo de relógio do passo de `C_t` a `C_{t+1}`.
- **Energia `E_t`** [D] 2026-12-14 · os tokens que o agente gasta para levar `C_t` a `C_{t+1}`.
- **Satisfação `S_t`** [D] 2026-12-14 · a resposta do operador ao teste na mão do release `t`, tirada da
  triagem: `S_t = a_t / (a_t + d_t)`, entre 0 e 1.
  - aprovação `a_t`: notas com destino *decisão* que aprovam ("tudo ok", elogio);
  - demanda `d_t`: notas que viram trabalho (*entrou*, *alterado*, *adaptado*);
  - fora da conta: *respondido*, *já estava*, *já existe*, *fundido*, *saiu*.

  A satisfação não é emitida pelo canon sozinho: é a relação entre `C_t` e a intenção acumulada do
  operador, como a energia potencial de uma posição num relevo cuja forma é a intenção.
- **Eficiência `η_t`** [P] 2026-12-14 · `η_t = (S_{t+1} − S_t) / E_t`: satisfação ganha por token.
- **Potência `P_t`** [D] 2026-12-14 · `P_t = E_t / T_t`: energia por tempo de relógio. Pedir
  `--subagents` é pedir mais potência.

### A equação

[D] 2026-12-14 · A energia de um passo é trabalho: a força é a instrução, a massa é o fecho que ela obriga
a mover, e uma instrução ruidosa desperdiça força.

```
E_t ≈ k · M_t · Δ_t / q_t
```

Cada fator é uma alavanca: o canon reduz `M`; a feature pequena reduz `Δ`; o operador e a triagem
aumentam `q`. `k` absorve a máquina `s_i` e é estimado por período.

[D] 2026-12-14 · **A massa é paga por agente.** Cada agente lê o próprio contexto do zero, então, com `n`
agentes:

```
E_t ≈ k · Σ_j M_j · Δ_j / q_t
```

`M_j` é o fecho que o agente `j` precisa ler para a sua parte; `Δ_j`, o quanto ele muda. Paralelizar só
compensa num canon modular: com fechos separados, cada `M_j` é pequeno e a soma fica perto da de um
agente só; num canon emaranhado, cada agente arrasta o mesmo fecho grande, e a energia cresce com `n`.

[P] 2026-12-14 · **O limite do paralelo** é a lei de Amdahl: a parte do fecho que todos os agentes
precisam ler é a fração serial, e ela limita o ganho de tempo, por mais agentes que se ponham. O canon
diz de antemão quanto o paralelo pode render.

[D] 2026-12-14 · **O ótimo é uma fronteira,** não um ponto: mínima energia, mínimo tempo, ou o equilíbrio
que o operador escolher. Os subagentes trocam energia por tempo.

### O Flow como controle

[D] 2026-12-14 · "O flow é controle dinâmico": ele consolida um canon com o menor número de instruções,
maximizando a satisfação. Na linguagem de controle:

- **Planta:** o canon `C_t`.
- **Observador:** a triagem (`/test-notes`, `/roadmap`) estima `i_t` a partir de `I_t`: divide as notas,
  funde as redundantes, nomeia as contraditórias. É um filtro, no sentido de Kalman: "se basearmos o flow
  no Kalman no primeiro momento faz muito sentido, é um método já provado em muitos domínios".
- **Controlador:** o agente com as skills, que transforma o plano em mudança do canon (`/feature`).
  Com `--subagents`, vários controladores em paralelo, cada um numa parte da planta.
- **Segundo observador:** o verificador (`--verify`) olha o mesmo estado por outro caminho (o plano e o
  diff, não o relato de quem construiu). Juntar dois sensores reduz o erro da estimativa, como na fusão
  de sensores do filtro de Kalman: gasta energia agora para pegar o desvio antes do operador.
- **Referência:** a intenção acumulada do operador. Ela se move, porque depende da saída: cada release
  mostrado muda o que se quer. O sistema é acoplado.
- **Custo:** a energia total `Σ E_t` até a satisfação passar de um limiar `s*` (controle ótimo).
- **Convergência:** um ponto fixo, o canon que já não provoca pedidos. A candidata a função de Lyapunov
  é a demanda `d_t` (ou `1 − S_t`): ela deve cair; "rodar em círculos" é ela não cair.

## Hipóteses

Todas [P] 2026-12-14, à espera do sim do autor; cada uma diz o número que a testa.

- **H1** A energia por unidade de satisfação cresce com a massa: lotes que tocam fechos maiores gastam
  mais tokens por `ΔS` e por linha. *Mede:* `E_t` (F3), `M_t` (canon do release, F11), `S_t` (F20).
- **H2** Quanto menos do código os testes alcançam, maior a demanda nas notas sobre o que acabou de ser
  feito. *Mede:* `reached_by_tests_ratio` (canon) contra `d_t` (F20).
- **H3** Num hotspot (muda muito e é grande), o deslocamento `Δ` é maior para uma ideia do mesmo tamanho.
  *Mede:* `history.hotspots` (canon) contra as linhas do ledger por id.
- **H4** A satisfação converge: ao longo dos releases, `d_t` cai e `S_t` sobe e satura, como uma curva de
  crescimento de confiabilidade. Rodar em círculos é a mesma área do código voltando nas notas de
  releases seguidos. *Mede:* `S_t` e `d_t` por release (F20), as áreas das notas.
- **H5** O operador aprende: `q_t` cresce com o tempo de uso, e `I_t − i_t → 0`. *Mede:* `q_t` (F21) por
  período, por operador.
- **H6** A máquina se comprime: dá para encurtar `s_i` sem perder `η`, até um limite, que é o ótimo da
  máquina (o comprimento mínimo de descrição). [D] 2026-12-14 · "o `s_i` quem anda somos nós (que
  publicamos o flow)": a passagem `s_i → s_{i+1}` é decisão de quem mantém o Flow, medida no banco de
  provas, com o canon e a instrução parados. *Mede:* o tamanho das skills (F3) e o banco de provas (T12).
- **H7** O custo extra do paralelo cai com a modularidade: com `--subagents`, a energia por `ΔS` fica
  perto da do serial quando o custo de propagação é baixo e os fechos das partes são separados, e passa
  dela num canon emaranhado. *Mede:* agentes, tokens por agente e flags (F3), contra o fecho e o custo de
  propagação do canon (F11).
- **H8** O segundo observador se paga: o `--verify` reduz a demanda do teste seguinte (`d_{t+1}`) mais do
  que a energia que custa, ou seja, aumenta `η` somando os dois releases. *Mede:* as flags e os tokens do
  verificador (F3) contra `d_{t+1}` (F20).

## Medidas

| Variável | De onde sai | Item que grava | Hoje |
|---|---|---|---|
| `C_t`, `M_t` | `skills/canon/scripts/canon_stats.py` (fecho, grafo, testes, hotspots) | F11 (a cada release) | gravado: `flow.py --canon`, linha `kind: canon` do ledger |
| `Δ_t` | o ledger: commits, arquivos, linhas `+/-` por lote | já existe | gravado em cada projeto |
| `E_t` | a telemetria do agente: tokens e tempo ativo | F3 | não existe |
| `S_t`, `a_t`, `d_t` | os destinos da triagem do `/test-notes` | F20 | a triagem classifica; ninguém grava |
| `q_t` | redundância entre instruções seguidas e conflitos nomeados | F21 | não existe |
| `s_i` | a versão do Flow e o modelo, em cada linha do ledger | já existe | gravado; o modelo de cada papel, não |
| `T_t`, `P_t` | o tempo de relógio do lote | F3 | não existe |
| agentes, flags | quantos agentes, os tokens e o modelo de cada um, e as flags do lote | F3 | não existe |

Os cruzamentos (a visão da pesquisa) são do F4; a linha de base `C_0` de cada repo, do T8.

## Ameaças à validade

- **Um operador só,** que também é o testador: a satisfação é a dele, e ele conhece a teoria.
- **A máquina muda:** modelos diferentes e versões do Flow ao longo do tempo (já há lotes de dois modelos
  na Engine). Por isso `s_i` é variável, não constante.
- **Poucos pontos:** um ponto por release; os projetos têm dezenas, não milhares.
- **A medida da satisfação é a triagem,** feita pelo agente: o destino de cada nota é um julgamento, e o
  mesmo agente que constrói também classifica.
- **Tokens estimados:** o canon estima tokens por caracteres / 4.
- **Subagentes invisíveis:** a telemetria pode não separar os tokens de cada subagente; sem isso, a H7
  só se mede pelo total do lote.

## Analogias

[D] 2026-12-14 · "Uma engenharia de materiais na qual o canon é um objeto físico. Óbvio, isso só pra
apoiar a modelagem matemática." A matemática está acima, em controle e informação; aqui fica a intuição:

- **Do carbono ao diamante:** o canon enxuto é carbono ordenado; ele não se forma sozinho, pede pressão e
  energia.
- **Entropia:** sem trabalho contra, a complexidade cresce (Lehman); é a segunda lei vista no software.
- **Recozimento:** refatorar é recozer, aquecer e esfriar devagar para tirar os defeitos da rede.
- **Defeitos e impurezas:** bugs são defeitos da rede; ruído na instrução é impureza no material.
- **Landauer:** apagar informação custa energia mínima; é a ponte rigorosa entre informação e energia.

## Trabalhos relacionados

Cada referência entra com o link conferido; até lá, marcada "a conferir (T11)". Nenhuma é citada de
memória no paper.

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
- Shannon, C. E. (1948). A mathematical theory of communication. Sinal e ruído (`I_t`, `i_t`). ·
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
- Cilibrasi, R.; Vitányi, P. (2005). Clustering by compression. A distância de compressão (`q_t`, F21). ·
  a conferir (T11)
- Trabalhos atuais sobre custo e eficiência de agentes de código: a buscar (T11).
