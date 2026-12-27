# Teoria do canon

A teoria do Flow na versão 0.5, escrita antes de construir e antes de medir. Ela diz o que o Flow é, o
que ele mede, e por que cada peça existe: a mesa, o controle, o placar, a escada e os remédios.

Como ler:

- **Canon** é o conjunto de arquivos versionados que define um sistema: o requisito, os testes e o código.
  **Operador** é quem pede e testa (o autor do projeto). **Agente** é a IA que escreve. **Volta** é um
  ciclo completo, do pedido ao teste.
- `[D]` marca o que o autor decidiu, com a data e as palavras dele. `[P]` marca uma proposta do Claude, à
  espera de um sim, um corte ou outra versão.
- Códigos como F29 ou T12 são itens do plano do Flow (`docs/ROADMAP.md`).
- A pergunta da pesquisa, o método e os achados ficam em [`README.md`](README.md); os dados, em
  [`data/`](data/). O paper sai em inglês quando a teoria e os dados estiverem prontos. As fórmulas e os
  diagramas aparecem desenhados no GitHub.

**O que ainda não se sabe.** A pergunta da pesquisa é se um canon melhor barateia a mudança. **Aqui ela ainda não foi
respondida.** O que existe até 2026-12-27: as definições, os instrumentos rodando, 13 lotes em que o tamanho da mudança
explica a maior parte da energia, e nenhuma medida em que a massa do canon tenha sido separada do tamanho. As hipóteses
H1 a H22 estão todas por testar, e quase todo dado vem de um operador só, o autor.

**O que os outros já mediram.** Cinco estudos chegam perto da pergunta, e na média apontam para o mesmo lado
([`data/2026-12-27-fontes-custo-da-mudanca.md`](data/2026-12-27-fontes-custo-da-mudanca.md)):

| Estudo | O que comparou | O que achou | O que falta para responder aqui |
|---|---|---|---|
| Trivedi e Schmitt 2026 | agentes em pares de repos iguais na arquitetura e diferentes na limpeza, 660 rodadas | 7 a 8% menos tokens no limpo, a mesma taxa de acerto. Na entrada, −10,7% nas tarefas que cruzam módulos e +1,8% nas de uma função grande já partida em ajudantes; por tarefa, de −47% a +44% | a arquitetura ficou parada: nada diz de C1; os autores são de quem vende a ferramenta |
| Gullstrand Heander et al. 2026 | agentes revisando 465 PRs | de um PR típico ruim a um típico bom do mesmo tamanho, 22% a 35% menos tokens (3,5% a 6,1% por ponto, de 1 a 10) | é associação, some quando se desconta o tamanho dos arquivos, e é revisão, não construção |
| Tornhill e Borg 2022 | pessoas, 39 bases de código | 124% mais tempo no código de baixa qualidade | não são agentes; os autores deixam a causa em aberto |
| Sturtevant 2013 | pessoas, uma empresa, com as medidas de MacCormack | a diferença de complexidade da arquitetura "could account for 50% drops in productivity" e três vezes mais defeitos | é o mais perto de C1, mas são pessoas, e é associação |
| Cai et al. 2025 | mais de 1.200 projetos de uma empresa | quanto mais propagação, maior a parte das linhas que vai para conserto | é correlação; só o resumo foi lido |

Dois avisos para as medidas daqui. O efeito com agentes vai de perto de zero a um terço, conforme o que se compara, e
nenhum deles variou a massa: **não dizem que tamanho esperar da H1**. Quem diz é a nossa equação, e ela prevê muito mais (a
[H1](#hipóteses)). E o que falta, que é a parte própria desta pesquisa, é a
**estrutura** (as dependências, a massa do fecho) contra os tokens de **construir**, do pedido ao teste aprovado.

## O núcleo

[D] 2026-12-15 · "A história do flow é a fusão de duas coisas." Uma mesa de trays, "a analogia da mesa de
quem cuidava de processos internos: entra ticket, faz o ticket, revisa o ticket, sai o ticket",
e, sobre ela, "a condução das trays como um processo de controle no tempo, maximizando satisfação". O
resto desta teoria é o desdobramento dessas duas lógicas.

> **O Flow é uma mesa de trays conduzida como um sistema de controle.** Cada pedido passa pelas trays:
> entra, é feito, é revisado, sai. A cada volta, o canon $C_t$ recebe a instrução $I_t$, gasta a energia
> $E_t$ e vira $C_{t+1}$; o teste do autor mede a satisfação $S_{t+1}$, que decide o que entra na próxima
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
\text{a volta:} \qquad C_t + I_t \xrightarrow{\;E_t\;} C_{t+1}, \qquad S_{t+1} = S(C_{t+1})
$$

$$
\text{o ótimo:} \qquad \min \sum_t E_t \quad \text{até} \quad S_\tau \ge s^*
$$

| Tray | No Flow | Skill | O controle mede ali |
|---|---|---|---|
| 📥 entrada | `todo` | `/roadmap`, `/test-notes` | a instrução $I_t$ e o ruído dela |
| 🔨 faço | `doing → built` | `/feature` | a energia $E_t$ e o canon $C_{t+1}$ |
| 👀 reviso | `review → dev` | `/pr`, o teste na mão | a satisfação $S_{t+1}$ |
| 📤 saída | `done` | `/release --close` | um ponto $t$ da série |

Cada volta sai no relatório como um bloco de sete linhas, impresso pelo Flow (F142):

| Linha do bloco | Símbolo |
|---|---|
| 📥 Pedido | $I_t$ |
| 🔨 Mudança | $\Delta_t$ |
| ⚡ Energia | $E_t$ |
| 🥊 Revisão, 🧪 Testes | o que segurou os erros antes do autor |
| 🔬 Projeto | $C_t \to C_{t+1}$, pela nota do canon |
| 🏄 Satisfação | $S_{t+1}$, ainda por medir; ao lado, $\bar S$ dos últimos testes |

[D] 2026-12-16 · "A principal evolução da .4 pra .5 é a incorporação do ponytail e os remédios." A mesa e
o controle continuam os mesmos. O que a 0.5 traz são três instrumentos sobre eles:

| Instrumento | O que faz | Quando age | Seção |
|---|---|---|---|
| o placar | junta o canon e a satisfação em dois números e diz em que quadrante o release caiu | a cada release | [O placar](#o-placar) |
| a escada | faz o agente perguntar, antes de escrever, se o código precisa existir | a cada feature | [A escada](#a-escada) |
| os remédios | quando uma medida do canon está ruim, propõem o conserto dela | quando o doctor chama | [Os remédios](#os-remédios) |

[D] 2026-12-21 · "Eu estava olhando pro canon como quem olha pra um átomo, ignorando próton, elétrons e nêutrons. Os
três elementos do canon pra programação são: requisito, código, testes." O canon tem partes, e entre elas há relações
com direção: a instrução escreve o requisito; o agente traduz o requisito em código e em testes; os testes conferem o
código. A mesa e o controle continuam os mesmos, vistos mais de perto: [O canon por dentro](#o-canon-por-dentro).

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

A frase é uma imagem: $S$ não passa de 1, então perto do teto $\eta$ vai a zero para qualquer passo, bom ou ruim. Ela serve
para escolher entre dois passos dados do mesmo lugar, não para comparar releases.

Um canon melhor é, por definição, o que barateia esse caminho; se as medidas do Flow acham esse canon é a pergunta em
aberto (H1). O processo converge, "cessam as features e a satisfação está
máxima", mas não é estático: "a contemplação de $C_t$ faz o operador sempre ver mais".

**O passo guloso não basta.** [P] 2026-12-16 · Quem só maximiza $\eta_t$ olha uma volta à frente. O
operador testa o que vê funcionar e aprova; o que a volta deixou no canon (código a mais, uma dependência
torta) ele não vê no teste, e isso pode encarecer todas as voltas seguintes (H1). A soma $\sum_t E_t$ só é mínima se
alguém olhar também para o estado em que o canon fica. Na 0.5 esse alguém é o placar, e quem age sobre o
que ele vê são a escada (antes) e os remédios (depois).

## Postulados

*Desdobra:* o controle: o que faz um canon ser bom.

[D] 2026-12-13 · Os princípios do canon ([`principles.md`](../skills/canon/references/principles.md)) são os
axiomas que a teoria assume, e que os dados podem derrubar.

**A ordem.** [D] 2026-12-16 · "Reordena os princípios pelo peso. C1 mais pesado, CN menos pesado. Se tiver
empate, cria um critério novo pra desempatar." Os princípios vão do mais sustentado pela literatura ao
menos: primeiro os que têm fundamento clássico e estudos que medem o efeito, por último os de prática
consagrada sem estudo conferido. A ordem não entra em conta nenhuma; o único número que pesa é a solidez
de cada medida, logo abaixo.

**O desempate é a precedência** [P]: entre dois princípios igualmente sustentados, vem antes o que é
condição para tratar o outro com segurança, ou para medi-lo. Testar vem antes de mexer; saber onde o código
muda vem antes de escolher o que mexer; a causa vem antes do efeito; o histórico vem antes de tudo que se
mede nele.

| | Princípio | O que o sustenta | Por que nessa posição | Medido no canon por |
|---|---|---|---|---|
| C1 | Hierarquia de dependências: elas apontam numa direção só | Parnas 1972 (a hierarquia "uses" deixa podar e reusar; o argumento é um exemplo, sem dados), Stevens et al. 1974 ⏳; a propagação medida em Mozilla e Linux (MacCormack et al. 2006), os ciclos em código real (Melton e Tempero 2007 ⏳) | o mais sustentado, mas pela estrutura: destas, nenhuma lida mede o custo da mudança (Sturtevant 2013 associa a estrutura a metade da produtividade; Cai et al. 2025, a linhas de conserto) | ciclos, propagação, commits cruzados |
| C2 | Rede de testes eficiente: os testes alcançam o que muda | sem rede, um conserto pode quebrar sem ninguém ver: em 7,3% das refatorações geradas por modelos, uma checagem estática achou um chamador possivelmente quebrado (nenhuma quebra foi executada) | é condição para mexer em qualquer outro | cobertura de testes |
| C3 | Evolução saudável: as mudanças se concentram onde o código aguenta | hotspots e acoplamento de mudança em repositórios reais (Tornhill 2015 ⏳; Mo et al. 2015 ⏳; Gall et al. 1998 ⏳) | diz onde olhar primeiro: um defeito num arquivo que nunca muda custa pouco | hotspots |
| C4 | Responsabilidade única: cada parte tem uma razão para mudar | McCabe 1976 (o limite de 10 é dele, "reasonable, but not magical", e abre exceção para um `case` grande); a coesão de Stevens et al. 1974 ⏳ | é causa do C5: unidades grandes e emboladas aumentam o que se lê | excesso de complexidade |
| C5 | Contexto limitado: para mudar uma parte, lê-se pouco além dela | Parnas 1972 (cada módulo esconde uma decisão) e, para agentes, o desempenho cai com a entrada (Chroma 2025; Liu et al. 2023) | é efeito do C1 e do C4 | massa (mediana, p90), arquivos grandes |
| C6 | Canon versionado: tudo o que define o sistema está no controle de versão | prática universal; a prova é a própria prática | o histórico é condição para medir o C3 e para reverter | — |
| C7 | Requisito explícito e consistente, inclusive as instruções do agente | prática consagrada; nenhum estudo conferido ainda (T11) | sem saber o que se quer, não se sabe o que sobra (C8) | — |
| C8 | Minimalidade: o necessário, com o mínimo de tokens | YAGNI e o design simples; o código morto atrapalha a leitura (Romano et al. 2020 ⏳) | o último | código morto |

⏳ ao lado de uma fonte marca que ela ainda não foi lida: só os dados da publicação foram conferidos, ou nem eles (T11). O que a
tabela diz dela é o que se espera que ela diga, e pode cair na leitura.

A numeração mudou em 2026-12-16; a tabela de antes e agora está no `principles.md`.

**A solidez é o peso.** [D] 2026-12-16 · "Da lista dos postulados, pelas referências, a gente poderia
ordenar de mais sólida (comprovado pela literatura, publicado, referenciado por muita gente) e mais soft
(talvez as nossas custom) [...] porque aí isso vai dar mais peso pra cor também." E depois: "quando eu falei
peso do princípio eu tava me referindo à solidez [...] por isso que eu falei de abrir de 1-3 pra 1-5." A
**solidez** $w_i$ de uma medida, de 1 a 5, junta numa nota só o quanto a literatura sustenta o princípio
por trás dela e o quanto o número e os seus limiares vêm dela:

| $w$ | Critério |
|:-:|---|
| ●●●●● 5 | o princípio e o limiar vêm da literatura, com estudos de mais de um grupo |
| ●●●●○ 4 | o princípio e o limiar vêm da literatura, de um estudo (hoje, nenhuma medida) |
| ●●●○○ 3 | o princípio vem da literatura; as faixas são nossas |
| ●●○○○ 2 | o princípio vem da literatura; a medida é um indício nosso, e fraco |
| ●○○○○ 1 | a medida e o limiar são do Flow |

E cada medida tem uma **zona**, pelo valor de agora: 🟢, 🟡 ou 🔴.

| $w$ | Medida | Princípio | 🟢 | 🟡 | 🔴 | O que mede |
|:-:|---|:-:|---|---|---|---|
| ●●●●● | ciclos | C1 | 0 | — | ≥ 1 | grupos de módulos que dependem uns dos outros em círculo |
| | módulos em ciclo | C1 | 0 | — | ≥ 1 | quantos módulos estão presos nesses círculos |
| ●●●○○ | propagação | C1 | ≤ 10% | 10–30% | > 30% | que parte do repo uma mudança num módulo pode alcançar |
| | commits cruzados | C1 | ≤ 20% | 20–50% | > 50% | commits que mexem em mais de um pacote ao mesmo tempo |
| | excesso de complexidade | C4 | ≤ 50 | 50–300 | > 300 | quanto as funções passam de 10 caminhos, somado: Σ(c − 10) (até 2026-12-17, a contagem das funções acima de 10) |
| ●●○○○ | cobertura de testes | C2 | ≥ 80% | 60–80% | < 60% | módulos que algum teste alcança |
| | arquivos grandes | C5 | ≤ 5k | 5k–30k | > 30k | quanto os arquivos de código passam de 4 mil tokens, somado: Σ(t − 4k) (até 2026-12-19, a contagem dos arquivos acima de 4 mil) |
| | código morto | C8 | 0 | 1–5 | > 5 | código que ninguém chama |
| ●○○○○ | massa (mediana) | C5 | ≤ 10k | 10k–25k | > 25k | o quanto se lê para mudar um arquivo típico |
| | massa (p90) | C5 | ≤ 25k | 25k–50k | > 50k | o mesmo, para os arquivos mais caros |

A tabela vai da mais sólida à mais soft, e no empate pela ordem do princípio; o bloco do canon segue a
mesma ordem.

**A solidez 5, a dos ciclos, é provisória.** Ela pede que o princípio e o limiar venham da literatura. Parnas (1972) foi
lido e sustenta o princípio; os estudos de ciclos em código real, ainda não (T11). A propagação valia 4 e desceu para 3 em
2026-12-27, quando o artigo dela foi lido: MacCormack et al. (2006) mediram 17,35% no Mozilla, 5,16% no Linux e 2,78% no
Mozilla redesenhado, e não dão nenhum corte entre bom e ruim. As faixas de 10% e 30% são nossas
([`data/2026-12-27-fontes-classicas.md`](data/2026-12-27-fontes-classicas.md)).

As referências de cada linha e a origem de cada limiar estão no `principles.md`. Um limiar nosso que os
dados contradigam muda lá, com a data e o porquê, nunca para melhorar a foto.

## Definições

*Desdobra:* as duas: os símbolos da volta e do ótimo.

O tempo $t$ conta **voltas**: cada uma vai do pedido ao teste na mão. Uma volta tem um ou mais **lotes**, o que o agente
constrói de uma vez. Um **release** fecha com uma volta ou mais: a correção que o teste pede abre outra, no mesmo release. O
canon e a nota são medidos por release; a energia, por lote. Até 2026-12-27 a teoria dizia que $t$ conta releases (T95).

| Símbolo | Nome | O que é | |
|:-:|---|---|---|
| $C_t$ | canon | os arquivos versionados que definem o sistema (requisito, testes, código), medidos pelo `canon_stats` | [D] 12-13 |
| $\mathcal R_t$, $\mathcal K_t$, $\mathcal T_t$ | requisito, código, testes | os três elementos do canon: o que o sistema deve fazer, escrito; o que ele faz; o que confere um contra o outro | [D] 12-21 |
| $i_t$ | intenção | "a informação compacta real que realmente instrui algo": o que o operador quer, escondido | [D] |
| $I_t$ | instrução | o que chega de fato: "um sinal contaminado de $i_t$" | [D] |
| $q_t$ | qualidade da instrução | a fração de $I_t$ que é $i_t$ | [P] |
| $r_t$, $v_t$ | redundância, contradição | as duas fontes do ruído, em fração da instrução | [P] |
| $M_t$ | massa | o fecho de contexto da região tocada: "a lupa no canon que eu preciso pra realizar a instrução $I_t$"; massa inercial, em tokens | [D] |
| $\Delta_t$ | deslocamento | o quanto o canon andou: arquivos e linhas mudados | [P] |
| $u_t$ | julgamento | o quanto o operador sabe avaliar um plano ou um diff antes do teste; outra coisa que pedir com clareza ($q_t$) | [P] 12-21 |
| $A_t$ | atenção | o tempo do operador num passo: responder, ler o plano, testar | [P] 12-21 |
| $\lambda$ | câmbio | quantos tokens vale um minuto de atenção do operador; em aberto | [P] 12-21 |
| $s_i$ | máquina | a versão $i$ das skills e o modelo de cada papel (quem constrói, quem verifica) | [P] / [D] |
| $j = 1..n$ | agentes | os agentes de um lote: um, vários com `--subagents`, mais o verificador com `--verify` | [D] |
| $E_t$ | energia | os tokens gastos para levar $C_t$ a $C_{t+1}$ | [D] |
| $T_t$ | tempo | o tempo de relógio desse passo | [D] |
| $S_t$ | satisfação | a resposta do operador ao teste na mão, tirada da triagem | [D] |
| $a_t$, $d_t$ | aprovação, demanda | as notas que aprovam, e as que viram trabalho | [D] |
| $c_t$, $x_t$ | correção, expansão | os dois tipos da demanda: o que está errado, e o que o teste abriu | [D] 12-19 |
| $c^{\mathcal R}_t$, $c^{\mathcal K}_t$ | correção de requisito, de código | a correção, pela tradução em que nasceu: o pedido não dizia o que se queria, ou o código não faz o que o pedido diz | [P] 12-21 |
| $\ell$ | camada de um teste | a altura em que o teste entra no software: funcionalidade, componente, integração, serviço | [D] 12-21 |
| $X_t$ | abertura | a parte do teste que moveu o alvo | [P] 12-19 |
| $\bar S_t$ | satisfação agregada | a satisfação somada dos últimos três testes | [D] 12-16 |
| $z_i$ | saúde de uma medida | onde a medida $i$ está entre o limiar vermelho (0) e o verde (1) | [P] 12-16 |
| $w_i$ | solidez | o peso da medida, de 1 a 5: o quanto a literatura sustenta o princípio e o limiar | [D] 12-16 |
| $Q_t$ | nota do canon | a média dos $z_i$ pesada pelos $w_i$ | [D] 12-16 |
| $p_i$ | puxão | o quanto a medida $i$ derruba a nota: $w_i\,(1 - z_i)$ | [P] 12-16 |
| $\xi_t$ | estado do projeto | o ponto $(\bar S_t, Q_t)$ no quadrado $[0,1]^2$; o alvo é o canto $(1, 1)$ | [P] 12-16 |
| $D_t$, $\rho_t$ | distância e proximidade do alvo | o módulo do erro, $\lVert (1,1) - \xi_t \rVert$, normalizado entre 0 e 1; a proximidade é $1 - D_t$, de 0% a 100% | [P] 12-16 |
| $\beta_t$, $\tau_t$ | avanço, troca | as duas partes do passo de um release: na direção do alvo, e de lado | [P] 12-16 |
| $\kappa$ | custo de entrada | o que custa ler um token do contexto uma vez, antes de escrever | [D] 12-27 |
| $\theta$ | custo de um teste | a energia fixa de compor e testar um release | [P] 12-21 |

Nesta tabela um símbolo nomeia uma coisa só; até 2026-12-27, $c_t$, $x_t$ e $a_t$ nomeavam duas cada um. Contadores e
índices, como $n$ e $\tau$, valem só na fórmula em que aparecem. As linhas sem data são de 2026-12-14. "faltou uma parada importante na canon theory. o uso de
--subagents" trouxe os agentes, o tempo e a potência.

**A instrução é sinal mais ruído.** O ruído tem duas fontes: a redundância $r_t$ ("dois prompts seguidos com
80% de overlap") e a contradição $v_t$ ("comandos contraditórios"). [P]

$$
I_t = i_t + \text{ruído}, \qquad q_t = 1 - r_t - v_t \in [0, 1]
$$

[D] 2026-12-20 · "um estimador dinamico do tipo q_t+1 = q_t com alguma correção": medido por repo (F21), cada
triagem é uma observação $y_t$ (a fração das notas sem ruído: já estava, fundido, conflito) e

$$
q_{t+1} = q_t + \alpha_t\,(y_t - q_t), \qquad \alpha_t = \frac{n_t}{n_t + 5}, \qquad q_0 = 0{,}3
$$

começa baixa, e uma triagem de muitas notas move mais que uma de uma nota só. [D] 2026-12-20 · "estamos medindo o q como um filtro dinamico numa
variavel latente do repo (qualidade da instrução)": $q$ não é observado; cada triagem é uma medida ruidosa dele, e
o ganho $\alpha_t$ é o de um filtro que confia mais numa medida de muitas notas.

**A satisfação sai dos destinos da triagem.** [D] Aprovação $a_t$: notas com destino *aprovou* ("tudo ok",
elogio). Demanda $d_t$: notas que viram trabalho (*entrou*, *alterado*, *adaptado*). Fora da
conta: *respondido*, *já estava*, *já existe*, *fundido*, *saiu*.

[D] 2026-12-19 · "Aprovação, correção, expansão. são 3 cores, 3 emoções." A demanda tem dois tipos, e eles não
dizem a mesma coisa: $d_t = c_t + x_t$.

- 🔴 **Correção** $c_t$: o que foi entregue está errado, quebrado ou incomoda. Na dúvida, é correção [P].
- 🔵 **Expansão** $x_t$: funciona, e o operador quer diferente ou quer mais. "é evolução que foi aberta pela
  feature (mas muda o ponto de satisfação)".

$$
S_t = \frac{a_t + x_t}{a_t + x_t + c_t} \in [0, 1], \qquad X_t = \frac{x_t}{a_t + x_t + c_t}
$$

Só a correção derruba $S_t$. $X_t$ é o quanto o teste moveu o alvo: não é bom nem ruim, diz se o projeto está
abrindo ou assentando. Até 2026-12-19 a conta era $a_t / (a_t + d_t)$, e um teste cheio de ideias dava a mesma nota
de um teste cheio de defeitos.

A satisfação não é emitida pelo canon sozinho: é a relação entre $C_t$ e a intenção acumulada, como a energia
potencial de uma posição num relevo cuja forma é a intenção.

**Eficiência e potência.** [P] / [D] Pedir `--subagents` é pedir mais potência.

$$
\eta_t = \frac{S_{t+1} - S_t}{E_t}, \qquad P_t = \frac{E_t}{T_t}
$$

**A energia até fechar.** [P] 2026-12-21 · A energia de um lote engana: um lote barato pode deixar a correção para o
lote seguinte, e ela aparece na conta de outro. O número que compara modos é a energia do release inteiro, com as
correções e o fechamento, dividida pelas features que o teste na mão aprovou ($n_{\text{ok}}$):

$$
\bar E_{\text{ok}} = \frac{1}{n_{\text{ok}}} \sum_{t \in \text{release}} E_t
$$

Nos dois releases medidos do Flow, 770k e 807k por feature
([`data/2026-12-21-energia-dos-lotes.md`](data/2026-12-21-energia-dos-lotes.md)).

**A segunda moeda.** [P] 2026-12-21 · O `manual` parece barato em tokens porque parte da conta é paga em atenção. O
custo de um passo tem as duas moedas, e sem o câmbio $\lambda$ "o modo mais rentável" não está definido:

$$
J_t = E_t + \lambda\, A_t
$$

$\lambda$ é de cada operador, e muda com o dia. Fica como parâmetro em aberto: o Flow ainda não mede $A_t$.

### O canon por dentro

[D] 2026-12-21 · "A instrução e a instrução ruidosa são sempre contribuições pro requisito. O agente e a skill traduzem
requisito em código ótimo. O código ótimo aumenta as features e movimenta a satisfação. Então o estado conjunto de
requisito, código subótimo e teste é o canon. Mas existem relações direcionais dentro do canon, e isso não pode ser
mais ignorado, porque a instrução age principalmente no requisito, e o agente na transferência do requisito pro código
subótimo e teste."

$$
C_t = (\mathcal R_t,\; \mathcal K_t,\; \mathcal T_t)
$$

```mermaid
flowchart LR
    i(["intenção<br/>escondida"]) -->|"a instrução Iₜ,<br/>com ruído"| R["📄 requisito"]
    R -->|"o agente traduz"| K["⚙️ código"]
    R -->|"o agente traduz"| T["🧪 testes"]
    T -.->|"conferem o código<br/>contra o requisito"| K
    K --> H{"teste na mão:<br/>o código contra a intenção"}
    i -.-> H
    H -->|"as notas: instrução de novo"| R
```

**Duas traduções, dois erros.** [P] 2026-12-21 · Cada seta é uma tradução, e cada tradução erra do seu jeito:

| A tradução | Quem a faz | O erro dela | Quem o vê | O que age nela |
|---|---|---|---|---|
| intenção → requisito | o operador escreve, a triagem organiza | o requisito não diz o que se quer | só o teste na mão | a Dica de instrução, o esclarecimento, o leap curto |
| requisito → código | o agente com as skills | o código não faz o que o requisito diz | os testes, o verificador, a revisão hostil; por último, o teste na mão | o effort |
| requisito → testes | o agente com as skills | o teste não cobra o que o requisito diz, ou não existe | a revisão hostil: cada bug dela vem com o teste que faltava | as camadas, abaixo |

Os testes conferindo o código não são uma tradução: são a medida, repetida a cada rodada.

**O requisito é a referência, escrita.** [P] A referência do controle é a intenção acumulada, que ninguém vê. O
requisito é a estimativa dela que o canon guarda: num projeto do Flow, o plano (cada feature com a sua prova), o
documento de decisões e as instruções do agente. Toda instrução é uma contribuição para ele, e é ali que o ruído entra.
$q_t$ mede o que chega (o fluxo); o que já está escrito (o estoque) é o princípio C7, ainda sem medida.

**O código é subótimo de dois jeitos.** [P] O código ótimo de um requisito é o que faz tudo o que ele diz com a menor
massa:

$$
\mathcal K^*(\mathcal R) = \arg\min_{\mathcal K \,\models\, \mathcal R} M(\mathcal K)
$$

O código que existe fica longe dele em duas direções. Na **função**: não faz o que o requisito diz; quem vê são os
testes. Na **estrutura**: faz, com mais massa do que precisava; quem vê são as medidas do canon, e a nota $Q_t$ é a
qualidade do código nesse sentido. A escada e os remédios agem na segunda; os testes, o verificador e a revisão hostil,
na primeira.

**Os testes são o sensor de dentro, e só enxergam o requisito.** [P] Eles conferem o código contra o requisito, nunca
contra a intenção. Disso saem duas coisas:

- testes verdes com o operador insatisfeito: o erro está no requisito, e nenhum effort o acha. É por isso que um release
  nunca fecha só com testes;
- um erro do código que chega ao teste na mão passou pelos testes: é uma **fuga**, e toda fuga é um teste que faltava.

A correção, então, tem duas origens:

$$
c_t = c^{\mathcal R}_t + c^{\mathcal K}_t
$$

É a mesma divisão das alavancas da equação, abaixo: o effort age sobre $c^{\mathcal K}$; o esclarecimento e o
tamanho do leap, sobre $c^{\mathcal R}$. E o deslocamento tem três partes, que o ledger hoje soma numa só:
$\Delta_t = \Delta^{\mathcal R}_t + \Delta^{\mathcal K}_t + \Delta^{\mathcal T}_t$.

**As camadas dos testes.** [D] 2026-12-21 · "Teste de funcionalidade, o mais baixo da árvore, que testa a funçãozinha
pequenininha da classe. O teste unitário. Daí um teste chamado de componente, que já seria a nível objeto. Daí um
chamado teste de integração, a conexão entre os objetos. E um teste de serviço, que é o alto nível lá da chamada do
cliente. Existem mil frameworks pra criar e nomear esses testes, mas pra mim o mais importante [...] era visualizar como
camadas de software, e acho que isso sim é genérico e pode ser generalizado."

| Camada $\ell$ | Onde o teste entra | O que confere | Contra o quê |
|---|---|---|---|
| serviço | a chamada de quem usa: o comando, a rota, a tela | o sistema inteiro, de fora | o requisito como foi escrito |
| integração | um módulo que depende de outros | a conversa entre as partes | o contrato entre elas |
| componente | um módulo ou objeto, sozinho | o objeto inteiro | o que ele promete a quem o usa |
| funcionalidade | uma função | uma regra pequena | o que a função promete |

[P] **A camada sai do grafo.** O canon já tira o grafo de dependências de qualquer linguagem que lê (C1). A camada de
um teste é a altura em que ele entra nesse grafo: o módulo que ele chama direto, e o quanto há abaixo dele. Não depende
do nome que cada framework dá. Funcionalidade e componente entram no mesmo módulo: separá-las pede ler o teste.

[P] **Cada camada dá uma coisa e custa outra.** Em cima, o teste confere contra o requisito como o operador o escreveu
e aguenta uma mudança de estrutura: é a rede que um remédio precisa. Mas quando falha não diz onde, e cobre poucos
caminhos. Embaixo, ele aponta a função e é barato. Mas confere contra uma promessa que o próprio agente tirou do código,
e quebra quando a estrutura se move. As duas pontas se completam: quando um teste de cima falha e nenhum de baixo falhou,
falta um teste embaixo, ou o que existe está errado (Fowler 2012).

**A qualidade dos testes.** [D] 2026-12-21 · "Isso impacta numa medida de qualidade dos testes, assim como já temos a
medida de qualidade do código subótimo, e que já de certa forma tratamos na dica de instrução, a qualidade do
requisito." [P] A cobertura de hoje conta o módulo que algum teste alcança, por qualquer caminho: um teste de serviço
que atravessa tudo dá 100% e não aponta nada. O Flow está em 100%. E cobertura alta não quer dizer suíte que
acha defeito: com o tamanho da suíte controlado, a correlação é de baixa a moderada (Inozemtseva e Holmes 2014). O mesmo
estudo diz que a cobertura serve para achar o que está pouco testado, que é o uso que o remédio "testar" faz dela, e que
um valor fixo dela como meta não garante nada. Duas medidas a mais:

1. **A entrada por camada,** da estrutura: dos módulos de cada altura do grafo, em quantos um teste entra direto.
2. **As fugas,** do resultado: os erros do código que passaram pelos testes, por feature. São as correções de código do
   teste na mão e os bugs da revisão hostil. A revisão hostil já é esse sensor, e o remédio dele: cada bug fica na suíte
   como o teste que faltava.

| Elemento | A qualidade dele | O que o Flow mede hoje |
|---|---|---|
| requisito | explícito e consistente (C7); e o que chega nele, $q_t$ | $q_t$; o estoque, sem medida |
| código | a estrutura: a nota do canon $Q_t$ | as dez medidas (uma delas, a cobertura, é dos testes) |
| testes | a entrada por camada; as fugas | a cobertura; os bugs da revisão hostil por lote. As camadas e a origem de cada correção, ainda não |

### A equação

[D] 2026-12-14 · A energia de um passo é trabalho: a força é a instrução, a massa é o fecho que ela obriga a
mover, e uma instrução ruidosa desperdiça força.

$$
E_t \approx k \, \frac{M_t \, \Delta_t}{q_t}
$$

A equação tem quatro alavancas, e cada uma tem o seu instrumento:

| Alavanca | Quem puxa | O instrumento do Flow | Efeito |
|---|---|---|---|
| $q \uparrow$ | o operador e a triagem | `/test-notes`, `/roadmap` | menos ruído |
| $\Delta \downarrow$ | a feature pequena e a escada | `/feature`; [a escada](#a-escada) | menos para mudar agora, e menos massa depois |
| $M \downarrow$ | o canon | [os remédios](#os-remédios), chamados pelo [placar](#o-placar) | menos massa para ler |
| $k$ | a máquina $s_i$ | o banco de provas (T12) | estimado por período |

**O effort não conserta a instrução.** [P] 2026-12-21 · O effort age sobre $k$: a revisão hostil e o verificador
gastam mais para achar o erro da máquina contra o que o código promete. Nenhum dos dois percebe que o pedido estava
errado. Com $q$ baixo e effort alto, constrói-se muito bem a coisa errada, e mais caro. O que age sobre $q$ são outras
duas alavancas:

- **esclarecer antes de construir:** reformular o pedido, perguntar, mostrar o plano. Custa poucos tokens e alguma
  atenção, e só rende se o operador sabe julgar o plano ($u_t$);
- **testar mais cedo:** um leap curto. O que se constrói em cima de um pedido mal entendido se perde junto.

**O tamanho do leap.** [P] 2026-12-21 · Um esboço, com três suposições: cada teste tem um custo fixo $\theta$; cada
feature custa $\bar e$ e sai errada por causa do pedido com chance $1 - q$; e um erro põe a perder uma fração $\varphi$
do que foi construído depois dele no mesmo leap, em média metade. Num leap de $n$ features, o custo a mais por feature
e o tamanho que o minimiza são

$$
\frac{\theta}{n} + (1 - q)\,\varphi\,\bar e\,\frac{n}{2} \quad\Rightarrow\quad n^* = \sqrt{\frac{2\,\theta}{(1 - q)\,\varphi\,\bar e}}
$$

Instrução mais clara, leap maior; teste mais caro, leap maior; features que dependem umas das outras ($\varphi$ alto),
leap menor. Nenhuma das constantes foi medida, e a chance $1 - q$ é uma aproximação forte: $q$ mede o ruído das notas, e
um pedido claro também pode estar errado (veja as [ameaças](#ameaças-à-validade)).

**O que os primeiros lotes dizem da equação.** 2026-12-21 · Em 13 lotes, o tamanho da mudança explica a maior parte da
energia: a correlação dos logs é 0,87. A inclinação é 0,94, com erro padrão de 0,16 (de 0,59 a 1,29, a 95%); nos 10
primeiros lotes é 0,74, e sem os tokens dos agentes, 0,66 (de 0,34 a 0,98). Os agentes são 55% da energia, quase todos da
revisão hostil, que também cresce com o lote. A equação de uma parte só prevê 1 para $\Delta$. A de
duas partes, logo abaixo, prevê menos que 1, chegando perto de 1 nos lotes grandes: a entrada se paga mesmo quando se
escreve pouco. Com tudo somado, a faixa não separa as duas; sem os agentes, que é o caso
mais perto do "um agente só" da primeira, o 1 fica de fora por pouco, a favor das duas partes. São 13 lotes, e isso prova pouco: qualquer modelo em que mais linhas custam mais prevê algo parecido. O que distinguiria a equação é $M$
ou $q$ explicarem o que o tamanho não explica, e a massa e a qualidade não foram controladas. Um efeito de $q$ só pode ser procurado no que sobra, a energia por linha, que varia 8
vezes entre os lotes ([`data/2026-12-21-energia-dos-lotes.md`](data/2026-12-21-energia-dos-lotes.md)).

**A massa pesa duas vezes.** [P] 2026-12-16 · O que o agente lê a mais custa tokens, e também aumenta o
erro: os modelos ficam menos confiáveis à medida que a entrada cresce (Chroma 2025; Liu et al. 2023; o
SWE-bench mostra a queda com o tamanho do contexto). Um erro vira demanda no teste seguinte. Então $M$
age sobre $E$ direto, pela equação, e de novo pela correção $c_{t+1}$.

**A massa é paga por agente.** [D] Cada agente lê o próprio contexto do zero. [D] 2026-12-27 · Essa leitura de
entrada é um custo à parte: paga-se uma vez por agente, antes de escrever a primeira linha, e não depende de quanto se
escreve. Com $\kappa$ por token lido na entrada, a energia de um lote com $n$ agentes é

$$
E_t \approx \underbrace{\kappa \sum_{j=1}^{n} M_j}_{\text{a entrada}} \;+\; \underbrace{\frac{k}{q_t} \sum_{j=1}^{n} M_j \, \Delta_j}_{\text{a escrita}}
$$

A equação de cima é a segunda parte, com um agente só. [P] Separe o fecho de cada agente em uma parte comum $M_c$, que
todos leem, e uma parte própria $m_j$, com $M_j = M_c + m_j$. O serial é um agente que carrega tudo,
$M_c + \sum_j m_j$, durante todo o deslocamento $\Delta = \sum_j \Delta_j$. A diferença entre os dois é

$$
E_{\text{paralelo}} - E_{\text{serial}} \;=\; \underbrace{\kappa\,(n-1)\,M_c}_{\text{relê a parte comum}} \;-\; \underbrace{\frac{k}{q_t} \sum_{j=1}^{n} m_j\,(\Delta - \Delta_j)}_{\text{não carrega a parte dos outros}}
$$

O paralelo paga por reler o que é comum, e poupa por não carregar o contexto dos outros enquanto escreve. Com partes
iguais ($m_j = m$, $\Delta_j = \Delta / n$), ele gasta menos que o serial quando

$$
\frac{M_c}{m} \;<\; \frac{k\,\Delta}{\kappa\,q_t}
$$

Num canon modular ($M_c \approx 0$) ele compensa; num emaranhado, só se a mudança for grande. Nem $\kappa$ nem $k$ foram
medidos, e falta à conta o que se gasta combinando os agentes. Quem os constrói diz o contrário do que ela sugere: vários
agentes "typically use 3-10x more tokens than single-agent approaches for equivalent tasks" (Anthropic 2026). Até 2026-12-27 a teoria dizia que o paralelo custa sempre $(n-1)\,M_c$ a mais, e essa conta não saía da
equação: ela somava só as massas e esquecia os deslocamentos. A revisão hostil da teoria achou o erro (T94).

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

**O limite do paralelo, na leitura, é a lei de Amdahl.** [P] Na entrada, todo agente lê a parte comum, e nenhum a lê pelo
outro: ela é a fração serial $f$ e põe um teto no ganho de tempo **da leitura**, por mais agentes que se ponham (com
partes iguais):

$$
G(n) = \frac{1}{f + \dfrac{1-f}{n}}, \qquad f = \frac{M_c}{M_c + \sum_j m_j}, \qquad \lim_{n \to \infty} G(n) = \frac{1}{f}
$$

O teto não vale para a escrita: ela se divide entre os agentes, e cada um ainda carrega menos contexto. O que a segura é
outra coisa, as features que esperam umas pelas outras e a junção no fim, e isso o canon não diz de antemão. Até
2026-12-27 a teoria aplicava o teto ao lote inteiro (T95).

**O ótimo é uma fronteira,** não um ponto. [D] Mínima energia, mínimo tempo, ou o equilíbrio que o operador
escolher; os subagentes trocariam um pelo outro. É uma hipótese, e a fonte lida é contra: "multi-agent systems often take
longer overall than single-agent systems because of the sheer increase in total computation" (Anthropic 2026). Um modo que
gasta mais e demora mais está fora da fronteira:

$$
\text{Pareto}\;\{(E_t,\, T_t)\} \quad \text{sobre } n \text{ e os modelos de cada papel}
$$

### O Flow como controle

[D] 2026-12-14 · "O flow é controle dinâmico": ele consolida um canon com o menor número de instruções,
maximizando a satisfação. "Se basearmos o flow no Kalman no primeiro momento faz muito sentido, é um método
já provado em muitos domínios."

Tratar o processo de software como uma planta com realimentação não é novo. Um grupo de Purdue enquadrou assim o processo
inteiro e modelou a fase de teste com variáveis de estado; a página dele credita a Abdel-Hamid e Madnick a dinâmica de
sistemas aplicada ao processo, antes disso. O que parece próprio daqui, a confirmar com a leitura dos artigos (T11): a
planta é o código, mudado por agentes, e não o processo; e a correção, que é erro, fica separada da expansão, que é a
referência andando.

```mermaid
flowchart LR
    R(["referência<br/>intenção acumulada,<br/>escrita no requisito"]) --> X(("−"))
    X -->|"erro: correção cₜ"| K["controlador<br/>agente + skills"]
    K -->|"Δₜ"| P["planta<br/>o código do canon"]
    P --> Y(["saída<br/>o release"])
    Y --> O1["observador 1<br/>teste na mão + triagem<br/>filtro de Kalman"]
    P -.-> O2["observador 2<br/>--verify: plano + diff"]
    P -.-> O0["sensor de dentro<br/>os testes"]
    O0 -.-> K
    O1 --> X
    O2 --> X
    Y -.->|"ver muda o que se quer:<br/>expansão xₜ"| R
```

| Controle | No Flow |
|---|---|
| planta | o código $\mathcal K_t$ (até 2026-12-21, o canon inteiro) |
| sensor de dentro | os testes $\mathcal T_t$: conferem o código contra o requisito a cada rodada, dentro da volta |
| controlador | o agente com as skills (`/feature`); com `--subagents`, vários, cada um numa parte da planta |
| observador | a triagem estima $i_t$ a partir de $I_t$: divide as notas, funde as redundantes, nomeia as contraditórias; o que ela estima fica escrito no requisito $\mathcal R_t$ |
| segundo observador | o `--verify` olha o mesmo estado por outro caminho; juntar sensores reduz o erro da estimativa (fusão de Kalman) |
| erro | a correção $c_t$: a distância entre o que saiu e o que se queria; volta para a próxima volta. Nasce numa das duas traduções: $c^{\mathcal R}_t$ ou $c^{\mathcal K}_t$ |
| referência | a intenção acumulada, escondida; o requisito $\mathcal R_t$ é a estimativa escrita dela. Ela se move, porque depende da saída: o sistema é acoplado. A expansão $x_t$ é esse movimento, medido, e entra no próximo plano |
| custo | $\sum_t E_t$ até $S_t \ge s^*$ (controle ótimo) |

**O que roda e o que é desenho.** 2026-12-27 · Esta seção mistura as duas coisas; a tabela as separa.

| Peça | Hoje |
|---|---|
| a triagem que separa aprovação, expansão e correção; $\bar S$ dos três últimos testes | roda |
| o filtro de $q_t$, com ganho $n/(n+5)$ | roda |
| as dez medidas, a nota $Q_t$, o quadrante | roda; é um retrato, e não decide nada |
| o doctor: a urgência $u_i$, os três limiares, o remédio | roda; é a política do segundo laço |
| a variância $\Sigma_t$ e o segundo sensor de $q$ | desenho |
| a política do primeiro laço (o leap, o modo e o effort recomendados) | desenho: hoje o operador escolhe |
| a energia mínima como critério de decisão | desenho: a energia é medida, e nada a minimiza sozinho |

**Dois laços, um dentro do outro.** [P] 2026-12-16 · O laço acima é o da satisfação: gira a cada volta, e
o sensor é o operador. A 0.5 fecha um segundo laço, mais lento, em volta dele: o da saúde do canon. Gira
a cada release; o sensor é o `canon_stats`, o estimador é o doctor, o atuador são os remédios. A escada
age antes dos dois: evita a perturbação na origem, em vez de corrigi-la depois.

```mermaid
flowchart LR
    subgraph l1["laço 1 · a satisfação (cada volta)"]
        I["📥 pedido"] --> K["🔨 agente + skills"]
        K --> C[("canon")]
        C --> T["🧪 teste na mão"]
        T -->|"o que faltou"| I
    end
    ES["a escada<br/>antes de escrever"] -.-> K
    subgraph l2["laço 2 · a saúde do canon (cada release)"]
        MD["medidas do canon"] --> PL["o placar: o retrato<br/>Q, S̄, quadrante"]
        MD --> DR["o doctor<br/>urgência uᵢ"]
        DR -->|"uᵢ ≥ 2, com o sim do operador"| RE["o remédio<br/>propõe itens"]
    end
    C -.-> MD
    T -.-> PL
    RE -->|"entram como pedidos"| I
```

| Laço | Sensor | O que estima | Atuador | Ritmo |
|---|---|---|---|---|
| 1 · a satisfação | o operador, no teste na mão | a correção $c_t$ (o erro) e a expansão $x_t$ (a referência andando) | as features | cada volta |
| 2 · a saúde do canon | o `canon_stats` | a urgência $u_i$ de cada medida (a nota e o quadrante são o retrato) | os remédios | cada release |
| antes dos dois | — | — | a escada | cada feature |

**Os três sinais do filtro.** [P] 2026-12-19 · No filtro de Kalman, o que se aprende numa medida é a inovação: o
que ela traz além do que se esperava. A aprovação é erro zero (não inovação zero: num projeto que vinha mal, ela surpreende). A correção é erro da saída, e o controlador a
desfaz. A expansão não é erro: é a referência em outro lugar, que nenhum controlador deve "corrigir". Somar as
duas fazia o filtro ler um alvo em movimento como uma planta defeituosa. O que o código roda continua mais
simples que o filtro: a soma dos três últimos testes, com peso igual.

**O filtro e a política são duas peças.** [P] 2026-12-21 · O filtro estima: quanto vale $q$ neste repo. A política
decide: o que gastar, dado o que se estima. No primeiro laço o Flow já tem o filtro e não tem a política: hoje o modo, o
effort e o leap são escolha do operador, e o que vem abaixo é desenho. No segundo laço a política existe, e é o doctor.

*O que falta no filtro.* O ganho $\alpha_t = n_t / (n_t + 5)$ é o de um filtro cuja incerteza nunca muda: ele não sabe
dizer o quanto confia em $q_t$. Com a variância $\Sigma_t$ junto da estimativa,

$$
K_t = \frac{\Sigma_t}{\Sigma_t + R / n_t}, \qquad q_{t+1} = q_t + K_t\,(y_t - q_t), \qquad \Sigma_{t+1} = (1 - K_t)\,\Sigma_t + W
$$

onde $R$ é o ruído de uma nota e $W$ o quanto $q$ anda sozinho entre dois testes. O ganho de hoje é o caso $\Sigma_t$ constante
com $R / \Sigma = 5$. Falta também um segundo sensor que não espere o release: quantas vezes o plano mudou antes do sim.

*A política: três botões, cada um com o seu sinal.*

| Botão | Compensa | O sinal que o regula |
|---|---|---|
| o tamanho do leap | $q$ baixo | $q_t$ e a incerteza dele, $\Sigma_t$ |
| o esclarecimento (o modo) | $q$ baixo, quando há julgamento $u_t$ para usar o plano | quantas vezes o plano muda antes do sim |
| a verificação (o effort) | o erro da máquina e um canon pesado | bugs achados por token de revisão |

Quatro regras para ela:

1. **O prêmio de seguro.** O erro é assimétrico: gastar de menos custa um ciclo inteiro, gastar demais custa tokens.
   Num repo novo, com $\Sigma_t$ alto, começa-se com leap curto e verificação ligada, e afrouxa-se conforme a evidência chega.
2. **A histerese.** O limiar para apertar é diferente do limiar para afrouxar. Sem isso, um teste ruim e um bom fazem o
   Flow trocar de modo a cada release.
3. **Recomendar, não trocar.** O Flow diz qual combinação usaria e por quê; o operador decide.
4. **Ensinar antes de compensar.** Se a máquina cobre todo pedido ruim, o operador nunca vê o custo dele e $q$ não
   sobe. A Dica de instrução é investimento; a verificação a mais é despesa que se repete.

**Convergência.** A candidata a função de Lyapunov do primeiro laço é a correção: ela deve cair, e nenhuma deve
voltar. A expansão não precisa cair: um projeto cheio de ideias pode estar convergindo. "Rodar em
círculos" é $V$ não cair: a mesma correção voltando. Com os dois laços, a
candidata é a distância do estado do projeto ao alvo (a seção do placar define o estado e a distância):

$$
V_t = D_t = 1 - \rho_t, \qquad \xi_t \notin \mathcal S \;\Rightarrow\; V_{t+1} < V_t
$$

O estado não converge para o canto $(1, 1)$, e sim para uma **região saudável** $\mathcal S$: a satisfação agregada alta
($\bar S \ge \sigma$, o limiar da seção do placar), nenhuma correção voltando de um teste para o seguinte e nenhum remédio
na hora (toda urgência $u_i < 2$). Fora dela, $V$ tem que cair. Dentro
dela, ficar parado é saudável, e ninguém persegue os últimos pontos da nota. Quem
escolhe não pagar a dívida (o protótipo da seção dos remédios) fica fora da região de propósito. Até 2026-12-27 a teoria
pedia que $V$ caísse sempre e que $\rho$ chegasse a 1, o que contradizia essas regras (T94).

É uma afirmação que se mede, não uma que se promete, e a leitura tem um cuidado: $V$ parado não prova nada sozinho. Uma
medida muito além do vermelho pode melhorar bastante com $z_i$ ainda em 0, e a janela de três testes pode não ter virado. É
contra o controle $V$ subir fora da região, ou ficar parado enquanto as medidas cruas também não andam. Que $V$ seja uma função de Lyapunov não está provado.

## O placar

*Desdobra:* o controle: o estimador do segundo laço, que olha o canon e a satisfação juntos.

[D] 2026-12-16 · "Dá pra fazer uma integral ponderada e ter uma nota do canon e uma média móvel da
satisfação pra dar um número agregado e de tendência da evolução do canon."

**A saúde de cada medida.** [P] Cada medida vira um número entre 0 e 1: vale 1 do limiar verde $g_i$ para
melhor, 0 do limiar vermelho $r_i$ para pior, e anda em linha reta entre os dois. A escala é contínua para
a nota não pular quando uma medida cruza uma fronteira. A mesma conta serve às medidas em que menos é
melhor e às em que mais é melhor, porque nelas o sinal de $r_i - g_i$ se inverte:

$$
z_i = \min\!\left(1,\; \max\!\left(0,\; \frac{r_i - x_i}{r_i - g_i}\right)\right)
$$

Onde os dois limiares coincidem (ciclos: zero ou não), $z_i$ é 1 no verde e 0 fora dele. Uma medida sem
amostra ("—") fica fora da conta.

**A nota do canon** é a média das saúdes, pesada pela solidez de cada medida ($w_i$, de 1 a 5, da seção
Postulados):

$$
Q_t = \frac{\sum_i w_i \, z_i}{\sum_i w_i} \in [0, 1]
$$

**A satisfação agregada.** [D] A média das razões engana: um teste com uma nota só ("tudo ok") vale 1,00 e
pesaria o mesmo que um teste com sete notas. Por isso soma-se antes de dividir, nos últimos três testes:

$$
\bar S_t = \frac{\sum_{u=t-2}^{t} (a_u + x_u)}{\sum_{u=t-2}^{t} (a_u + x_u + c_u)}
$$

**Os quadrantes.** [D] 2026-12-16 · "Quadrantes legal. Que tal os 3 últimos releases posicionados nos
quadrantes?" Separados, $Q$ e $\bar S$ dizem pouco. Juntos, por release, dizem onde o projeto está. Um
eixo é a satisfação agregada, alta a partir de $\sigma = 0{,}5$ [P]. O outro é para onde a nota foi,
$\Delta Q_t = Q_t - Q_{t-1}$, com uma faixa morta $\varepsilon = 0{,}01$ [P]: uma variação menor que isso
é ruído, e conta como parado.

| | $\bar S$ baixo | $\bar S$ alto |
|---|---|---|
| **$Q$ sobe** ($\Delta Q > \varepsilon$) | **arrumando a coisa errada:** o canon melhora, e o operador ainda corrige | ✅ **saudável:** agrada, e a nota do canon subiu |
| **$Q$ parado** | não agrada, e o canon não mudou | saudável, vigiando; com um remédio na hora, ainda fora da região |
| **$Q$ cai** ($\Delta Q < -\varepsilon$) | **tudo mal:** não agrada, e o canon piora | ⚠️ **a dívida:** o agente agrada e o canon apodrece |

O quadrante da dívida é o sinal mais útil do placar. É exatamente o que o operador não vê no teste na
mão: a feature funciona, ele aprova, e enquanto isso o canon piora. Nenhum dos dois números mostra isso
sozinho.

**O que o quadrante não diz.** 2026-12-27 · Nota mais alta não é volta mais barata: da 0.3.3 à 0.3.22 a nota do Flow subiu
0,096, e a massa (p90), um indício do que a equação cobra (ela cobra a da região tocada, que não foi medida), foi de 9,8 mil para 23,8 mil tokens. E satisfação baixa não diz de
quem é o erro: uma correção nasce no requisito ou no código, e a origem dela ainda não é medida (F128). O Flow chama as
duas casas da esquerda de "ruído" e "alinhar", o que aponta para o pedido; é um palpite, não uma medida.

**A lei de controle.** [D] 2026-12-16 · "Como a gente assegura que o Flow converge pro quadrante que
queremos?" [D] 2026-12-25 · "O flow é um controlador. Ele tem que dizer pro usuário que chegou a hora de usar um remédio,
tal qual um auxiliar de voo ajudaria o piloto. O piloto pode insistir em ir pra direção errada, e o flow vai seguir
alertando a urgência." Quem decide é o **doctor** (decisões 0022, 0023 e 0025), e ele olha cada medida, não a nota: a nota
esconde uma medida que piora enquanto outras melhoram. Com $d_{i,t} = 1 - z_{i,t}$, a distância do verde, a urgência de
uma medida é

$$
\tilde u_{i,t} = w_i \,\min\!\left(1,\; d_{i,t} + h\,\max(0,\; d_{i,t} - d_{i,t-1})\right), \qquad h = 2
$$

$$
u_{i,t} = \begin{cases} \tilde u_{i,t} & \text{se a medida melhorou, ou se parou de piorar com } w_i\, d_{i,t} < 1 \\ \max(\tilde u_{i,t},\; u_{i,t-1}) & \text{nos outros casos} \end{cases}
$$

O $h$ olha releases à frente: uma medida que piora depressa chama antes de chegar ao vermelho. A segunda linha é a memória:
a urgência só desce quando a medida melhora; parar de piorar não basta, a não ser para a que está perto do verde e só tinha
chamado pela subida. Uma medida que a régua não viu direito fica sem urgência (decisão 0028). O nível do projeto é o da medida mais
urgente:

| $\max_i u_i$ | Nível | O que o processo faz |
|:-:|---|---|
| < 1 | ✅ quieto | nada |
| de 1 a 2 | 💊 aviso | aparece só na tela do doctor |
| de 2 a 3 | ⚠️ hora do remédio | o alerta entra em todo cabeçalho, e o Flow pergunta antes de começar algo novo; no automático, aplica |
| 3 ou mais | 🛑 urgente | o mesmo, e o release só fecha com o sim explícito do operador |

O operador escolhe quando o doctor fala: mais cedo (0,5, 1,5 e 2,5), mais tarde (1,5, 2,5 e 3,5) ou desligado, que cala a
pergunta e não o alerta. Os limiares 1, 2 e 3 e o horizonte $h$ são [P], calibrados num repo só. Antes dos dois laços age a
prevenção, a escada. Até 2026-12-25 a lei era outra: um release na dívida reservava um pack do plano seguinte, e dois
seguidos freavam o fechamento. As duas regras saíram com o F167.

**O estado do projeto.** [P] 2026-12-16 · "Como a gente chama o vetor $(Q_t, S_t)$ que se posiciona no
quadrante? O que o módulo dele significa?" O par é o **estado do projeto**, o vetor de estado do controle:
um ponto no quadrado unitário, com a satisfação num eixo e a nota do canon no outro. O alvo é o canto
$(1, 1)$: o operador satisfeito com um canon são.

$$
\xi_t = (\bar S_t,\; Q_t) \in [0,1]^2, \qquad \xi^* = (1, 1)
$$

O módulo de $\xi_t$, medido da origem, diz pouco: $(1, 0)$ e $(0, 1)$ têm o mesmo módulo, e um é o operador
satisfeito com um canon podre, o outro um canon limpo que ninguém quer. O módulo que significa alguma coisa
é o do **erro**, medido do alvo: a **distância do alvo**, dividida por $\sqrt 2$ para ficar entre 0 (no
alvo) e 1 (na origem). É ela a candidata a função de Lyapunov do controle: tem que cair até o projeto entrar na
[região saudável](#o-flow-como-controle). Para ler, vira o contrário: a **proximidade do alvo** $\rho_t = 1 - D_t$, que vai de 0% na origem a 100% no
alvo, e tem que subir até lá. [D] 2026-12-16 · "Então é 1 − distância pro alvo, né, porque aí mais perto → 100%."

$$
D_t = \frac{\lVert \xi^* - \xi_t \rVert}{\sqrt 2} = \sqrt{\frac{(1 - \bar S_t)^2 + (1 - Q_t)^2}{2}} \in [0, 1], \qquad \rho_t = 1 - D_t
$$

A distância euclidiana pesa mais o desequilíbrio que a soma das duas faltas: com a mesma falta somada, um
projeto que tem toda ela num eixo só está mais longe que um que a divide. É o que se quer, porque o
desequilíbrio é a dívida (só o operador satisfeito) ou a coisa errada (só o canon são).

Entre dois releases, o estado dá um **passo** $\Delta \xi_t = \xi_t - \xi_{t-1}$. O módulo do passo é o quanto o
release mexeu no projeto. Ele se divide em duas partes: o **avanço**, na direção do alvo visto de onde o projeto estava, e
a **troca**, de lado. Com $\hat n = (n_S, n_Q)$ o vetor unitário de $\xi_{t-1}$ ao alvo:

$$
\hat n = \frac{\xi^* - \xi_{t-1}}{\lVert \xi^* - \xi_{t-1} \rVert}, \qquad \beta_t = \Delta \bar S_t\, n_S + \Delta Q_t\, n_Q, \qquad \tau_t = \Delta \bar S_t\, n_Q - \Delta Q_t\, n_S, \qquad \lVert \Delta \xi_t \rVert^2 = \beta_t^2 + \tau_t^2
$$

Uma troca positiva com a nota caindo mais que a faixa morta ($\Delta Q_t < -\varepsilon$) é satisfação comprada com canon:
a dívida, vista no passo. Dentro da faixa morta, a troca é só a satisfação andando. Até 2026-12-27 o avanço era medido numa
diagonal fixa, que só aponta para o alvo quando faltam partes iguais nos dois eixos (T95). O passo é uma leitura desta
teoria: o Flow não o imprime.

| Release | $\xi_t = (\bar S, Q)$ | $\rho_t$ | O passo | $\lVert \Delta \xi \rVert$ | Avanço | Troca |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| 0.3.22 | (0,67; 0,728) | 70% | — | — | — | — |
| 0.4.0 | (0,80; 0,723) | 76% | (+0,133; −0,005) | 0,133 | +0,100 | +0,088 |

De um release ao outro, a proximidade foi de 70% a 76%. Todo o passo veio da janela da satisfação, e a nota ficou
parada, dentro da faixa morta. O teste da própria 0.4.0 ainda não tinha vindo: o passo diz que um teste com
correções ($S = 0{,}60$) saiu da janela dos três últimos e um só com aprovação entrou, não que a 0.4.0 agradou.

**O cuidado com a nota.** [D] O `principles.md` já diz "métrica não é meta". Um número só convida a
otimizar o número. Por isso a nota nunca entra no pedido que o agente recebe, e sempre aparece junto das
medidas de onde vem, para que se veja a origem.

**O Flow no próprio placar.** Os três últimos releases até 2026-12-16, refeitos em 2026-12-27 com as contas de hoje: a
satisfação que separa correção de expansão, os ciclos contados uma vez só e a propagação com peso 3. Os três canons
foram medidos de novo em 2026-12-16, com a régua daquele dia, e o da linha 0.3.22 é o da 0.3.19 ([`data/2026-12-27-placar-peso-3.json`](data/2026-12-27-placar-peso-3.json)):

| Release | $Q$ | $\Delta Q$ | $\bar S$ | Onde cai |
|---|:-:|:-:|:-:|---|
| 0.3.3 Base | 0,632 | — | — | a linha de base |
| 0.3.22 O canon em todos os repos | 0,728 | +0,096 | 0,67 | saudável |
| 0.4.0 Flow .4 Release | 0,723 | −0,005 | 0,80 | saudável, vigiando (o teste da 0.4.0 ainda não veio) |

```
              S̄ baixo             S̄ alto
 Q sobe   │ coisa errada       │ ● 0.3.22
──────────┼────────────────────┼───│────────────
 Q parado │ instrução          │   ▼ ● 0.4.0      (faixa morta: |ΔQ| < 0,01)
──────────┼────────────────────┼────────────────
 Q cai    │ tudo mal           │ ⚠️ a dívida
```

A leitura: na 0.3.22 o canon melhorou (os testes passaram a alcançar o código) e o operador, embora com correções,
sobretudo pediu mais. Na 0.4.0 o canon ficou parado. Pela contagem da época, a
medida que mais puxa a nota é a complexidade, com 22 funções acima de 10 caminhos, puxão 3 (o próximo, arquivos grandes,
puxa 2). O doctor de hoje não lê essas duas contagens, lê o excesso somado, que não foi medido na 0.4.0; na 0.7.2, com 21
funções, ele era 232, urgência 2,2: hora do remédio, e portanto fora da região saudável.

**O que o exemplo ensina sobre a conta.** Com a satisfação antiga, $a/(a+d)$, a 0.3.22 tinha $\bar S = 0{,}22$ e caía em
"arrumando a coisa errada". Nenhum fato mudou, só a fórmula: um pedido de mais contava como defeito. O quadrante depende
da conta que o produz, e por isso os números crus vão sempre ao lado.

**O atestado.** [D] 2026-12-16 · "Será que o movimento nos quadrantes deveria ser a propaganda / atestado
de qualidade do Flow?" Sim, com três condições: a trajetória de vários projetos e testadores, nunca o
Flow medindo só a si mesmo; os limiares congelados antes de medir; e os números crus ao lado (T23).

## A escada

*Desdobra:* o controle: a ação que vem antes do erro, sobre a alavanca do deslocamento.

[D] 2026-12-14 · "Estamos refinando o $s_i$ = feature com ideias do ponytail?" O Ponytail é uma skill
pública (licença MIT) que põe no agente o hábito de um programador experiente e preguiçoso: antes de
escrever, descer uma escada de perguntas e parar no primeiro degrau que resolve.

| | O degrau | Se sim |
|:-:|---|---|
| 1 | Isto precisa existir? | se não precisa, não se escreve |
| 2 | Já existe neste código? | reusa, não reescreve |
| 3 | A biblioteca padrão da linguagem faz? | usa |
| 4 | A plataforma faz (o navegador, o motor do jogo, o sistema)? | usa |
| 5 | Uma dependência já instalada faz? | usa |
| 6 | Cabe numa linha? | uma linha |
| 7 | Só então | o mínimo que funciona |

Três regras cercam a escada:

- **Preguiçoso na solução, nunca na leitura.** A escada vem depois de ler o código que a mudança toca. No
  Flow, é o passo de implementar do `/feature`, depois do plano.
- **O que nunca se corta.** A regra do Ponytail: "write only what the task needs, and never cut
  validation, error handling, security, or accessibility". [D] No Flow, além disso, a escada só vale
  sobre o que a máquina preenche: o que o autor pediu nunca é cortado.
- **A ideia é copiada, não instalada.** [D] O Ponytail fica ligado em toda sessão por um hook, e isso
  mexeria na máquina $s_i$ sem aparecer no ledger. No Flow a escada é um trecho do `/feature`, versionado
  com ele.

**Por que funciona: o código a mais vira massa.** [P] O que um lote escreve tem uma parte necessária e uma
parte a mais (o que não precisava existir, o que já existia, o que a plataforma faria):

$$
\Delta_t = \Delta_t^{\text{nec}} + \Delta_t^{\text{mais}}
$$

A parte a mais custa agora, pela equação. E custa depois: uma fração $\mu$ do que se escreve entra no
fecho de quem passar por ali. O que a escada poupa é a soma dos dois:

$$
G_t = \underbrace{\frac{k}{q_t}\, M_t\, \Delta_t^{\text{mais}}}_{\text{agora}} \;+\; \underbrace{\sum_{\tau > t} \frac{k}{q_\tau}\; \mu\, \Delta_t^{\text{mais}}\; \Delta_\tau}_{\text{depois, em cada lote que passa por ali}}
$$

O segundo termo é o que faz da escada mais que uma economia de tokens: um $\Delta$ menor hoje barateia
todos os lotes seguintes.

**A escada tem um preço.** [P] Ela é um trecho de instrução, de tamanho $|L|$, lido em toda chamada. Em
$n$ chamadas custa $c_L = k_L\,|L|\,n$, e só fica se poupar mais que isso:

$$
\sum_{t=1}^{n} G_t \;>\; k_L\,|L|\,n
$$

**Cada degrau tem que ganhar da frase mais curta.** [D] 2026-12-14 · "O $s_i$ quem anda somos nós." Uma
crítica pública refez a medição de um tiro só da própria skill e escreveu menos código que ela sem skill nenhuma, com
três instruções curtas somadas: um exemplo só e sem comentários, "Follow YAGNI principles" e "one-liner solutions".
Na medição seguinte, em
sessões reais, a frase curta poupou quase o mesmo custo, mas perdeu em segurança (95% contra 100%). As
duas coisas valem para o Flow: cada degrau corre no banco de provas (T12) contra a frase mais curta que
diz o mesmo, e a medição conta também o que não pode ser cortado. Boa parte da queda, de 108 para 16, veio de pedir um
exemplo só: a comparação justa dá essa instrução aos dois braços.

O que as fontes dizem, com o que foi lido em cada uma
([`data/2026-12-16-fontes-remedios-e-escada.md`](data/2026-12-16-fontes-remedios-e-escada.md)):

| Fonte | O número |
|---|---|
| Ponytail, medição própria em sessões reais (12 tarefas, 4 repetições) | −54% de linhas, −20% de custo, −27% de tempo, 100% seguro |
| a frase curta, na mesma medição | −33% de linhas, −21% de custo, 95% seguro |
| Scott Logic, refazendo a medição de um tiro só | sem nada 108 linhas; pedindo um exemplo só, 16; com YAGNI também, 10,4; com uma linha também, 6,9; a skill, 8,25 |
| GitClear, 211 milhões de linhas de 2020 a 2024 | de 2021 a 2024, as linhas copiadas subiram de 8,3% para 12,3%, e as movidas caíram de 25% para menos de 10% |

O último número é o pano de fundo: com assistentes, o padrão é acrescentar e copiar, não reusar. O degrau
2 da escada ataca isso na hora de escrever; os remédios, depois.

## Os remédios

*Desdobra:* o controle: o atuador do segundo laço, sobre a alavanca da massa. Hoje, só por tabela: as duas medidas de massa pesam 1, a
urgência delas nunca passa de 1, e um remédio só é chamado a partir de 2. Quem chama são os vizinhos dela (ciclos, propagação,
arquivos grandes). Um canon com a massa no vermelho e o resto verde conta como saudável.

[D] 2026-12-16 · "Temos as skills que guiam os processos. Mas vamos dizer que propagação está alto, ou
seja, tem que modularizar. [...] Além do Flow ter as skills pra girar a roda, o Flow tem que ter skills
dedicadas (e agnósticas a linguagem) que são rodadas nos postulados mais pesados se eles estiverem com
indicadores baixos. [...] Como a gente pensa a ferramenta que surge em cada vermelho ou amarelo, do
postulado de maior peso pro menor?"

A escada evita que a massa entre. O remédio tira a massa que já está lá.

**Para cada medida, o remédio.** [P] Da que mais pesa para a que menos pesa:

| | Medida | O que a zona ruim diz | O remédio |
|:-:|---|---|---|
| ●●●●● | ciclos, módulos em ciclo | duas partes não sabem qual vem antes | **modularizar:** quebrar o ciclo |
| ●●●○○ | propagação | uma mudança vaza para o repo todo | **modularizar** |
| | commits cruzados | o que muda junto mora separado | **modularizar** pelo que muda junto |
| | excesso de complexidade | uma função decide demais | **simplificar** |
| ●●○○○ | cobertura de testes | partes que nenhum teste alcança | **testar o que existe** |
| | arquivos grandes | um arquivo com mais de uma razão para mudar | **modularizar**, ou partir o arquivo |
| | código morto | código que ninguém chama | **apagar** |
| ●○○○○ | massa | lê-se demais para mexer | **modularizar** |

São quatro remédios para dez medidas:

| Remédio | O que faz | De onde vem | Solidez do remédio |
|---|---|---|:-:|
| **testar o que existe** | escreve testes que travam o que o código faz hoje, antes de qualquer mudança | os testes de caracterização (Feathers) | ●●●○○ |
| **apagar** | remove o que ninguém chama, com os testes verdes | — | ●●●○○ |
| **simplificar** | extrai funções; troca cadeias de `if` por tabelas de dados | o catálogo de refatorações (Fowler); "dados, não desvios" | ●●●○○ |
| **modularizar** | acha as fronteiras do domínio, desenha as costuras, move aos poucos | o critério de Parnas; o desenho guiado pelo domínio (Evans); a figueira estranguladora (Fowler) | ●●●○○ |

A solidez do remédio é a força da prova de que ele funciona. Nenhum passa de ●●●○○: a revisão da literatura
sobre o desenho guiado pelo domínio achou 36 estudos, benefícios relatados, e pede mais avaliação
empírica.

**Modularizar é o misto.** [D] "Modularizar é rodar a skill modelo de domínio, ou rodar a skill encontrar
melhores design patterns, ou melhor ainda um misto das duas coisas." A ordem dentro do remédio:

1. **O domínio primeiro.** Quais são as partes do problema e onde passam as fronteiras. O grafo de
   dependências e os commits cruzados mostram onde as fronteiras de hoje estão erradas; o vocabulário
   (contexto delimitado, linguagem comum) vem do desenho guiado pelo domínio. As fronteiras são decisão
   do autor: o remédio propõe, o autor decide.
2. **As costuras depois.** Como cada fronteira vira código: uma fachada, uma interface entre as partes, a
   dependência invertida para quebrar um ciclo. É aqui que entram os padrões de projeto.
3. **Mover aos poucos.** Um item pequeno por vez, o velho e o novo convivendo, os testes verdes a cada
   passo.

Padrões sem domínio só arrumam o lugar errado.

**Agnóstico à linguagem.** [D] O remédio não parte do código: parte do grafo e do histórico que o
`canon_stats` já tira igual de qualquer linguagem que ele lê, e só abre os arquivos que o grafo apontar.

**Qual remédio, e quando.** [P] Quem diz é o doctor, pela urgência $u_i$ da [lei de controle](#o-placar): o tratamento é a
menor sequência de remédios que tira as medidas do alerta, a mais urgente primeiro, um por release. O **puxão**
$p_i = w_i\,(1 - z_i)$, o quanto uma medida derruba $Q$, é a urgência sem a parte da subida: numa medida que nunca piorou
os dois são o mesmo número. Por isso um amarelo que não vem de uma piora só chega à hora do remédio quando pesa 3 ou mais e
está longe do verde; o de peso 1 ou 2, no máximo avisa.

```mermaid
flowchart TD
    A["o canon do release"] --> B{"o doctor:<br/>alguma urgência ≥ 2?"}
    B -->|"não"| Z["nada a tratar"]
    B -->|"sim"| C["a mais urgente:<br/>peso × distância do verde, com a subida"]
    C --> D{"o diagnóstico se confirma<br/>no código?"}
    D -->|"não: é erro da régua"| R["conserta-se a régua,<br/>não o código"]
    D -->|"sim"| E{"a região tem<br/>rede de testes?"}
    E -->|"não"| T["remédio: testar o que existe"]
    E -->|"sim"| F["o remédio da medida<br/>propõe itens pequenos"]
    T --> G["o autor aprova · /feature constrói,<br/>um item por vez"]
    F --> G
    G --> H{"no canon seguinte,<br/>a medida mexeu?"}
    H -->|"sim"| OK["o remédio contou"]
    H -->|"não"| NO["não contou:<br/>volta ao diagnóstico"]
```

**As cinco regras do remédio.** [P] Cada uma responde a um achado
([`data/2026-12-16-fontes-remedios-e-escada.md`](data/2026-12-16-fontes-remedios-e-escada.md)):

| A regra | O achado que a sustenta |
|---|---|
| **1. Confirmar o diagnóstico antes de tratar.** O remédio abre o código e diz se a medida aponta um problema de verdade. | Num estudo de 2026 com agentes consertando arquitetura, 63,1% dos defeitos apontados pelo detector eram falsos (41 de 65, num projeto só). No próprio Flow, duas das três medidas vermelhas da 0.4.0 eram erro da régua (F40, F41). |
| **2. A rede vem antes da cirurgia.** Com a cobertura no vermelho, o primeiro remédio é testar o que existe, qualquer que seja a urgência das outras. | De 1.455 refatorações geradas por modelos, uma checagem estática achou em 7,3% um chamador possivelmente quebrado; nada foi executado. A régua de triagem do estudo marcou 93,8% como de risco alto, o que descreve a régua, não os defeitos; e o estudo não compara com e sem testes. A regra é prudência, não achado. |
| **3. O remédio propõe, não constrói.** Ele devolve itens pequenos para o plano; quem constrói é o `/feature`, um por vez. | Em refatorações grandes de vários arquivos, agentes resolvem 22% das tarefas e uma pessoa 87%; as falhas são perder o fio e inundar o contexto. O plano é a memória. |
| **4. Conservador.** Passos pequenos, os testes verdes a cada um; nada de "já que estou aqui". | No mesmo estudo de 2026, o agente mais agressivo criou 140 defeitos novos: quanto mais agressivo o conserto, pior o saldo. |
| **5. Só conta se a medida mexer.** O canon seguinte mostra a medida que chamou o remédio; se ela não mexeu, o remédio não contou. | Nas refatorações feitas por agentes, as duas operações mais frequentes são de detalhe (renomear uma variável, trocar um tipo), embora a maior categoria somada seja a de alto nível; e mesmo nos commits em que refatorar era a intenção declarada o ganho nas medidas de estrutura foi pequeno. O estudo não mostra que um remédio dirigido por uma medida ganha mais; a regra existe porque não se pode supor o ganho (H13). |

**O remédio é um investimento.** [P] Um pack de remédio gasta a energia $E_r$ e não muda nada que o
operador veja: $\Delta S \approx 0$. Ele se paga depois, porque tira massa da região tratada, de $M$ para
$M - \Delta M$, e cada lote seguinte que passar por ali gasta menos. Pela equação, um lote médio custa
$\bar E = k\,M\,\bar\Delta / \bar q$, e passa a poupar $\bar E \cdot \Delta M / M$. O remédio se paga em
$N^*$ lotes:

$$
N^* = \frac{E_r}{\bar E} \cdot \frac{M}{\Delta M}
$$

Um remédio que custa três lotes médios e corta 30% da massa se paga em dez lotes, se a equação estiver certa. Se a massa
pesar menos do que ela diz e o corte poupar só 7,5%, são quarenta. É a metáfora da dívida
com a conta feita: o principal é $E_r$, o juro por lote é $\bar E \cdot \Delta M / M$. E diz quando não
tratar: num protótipo com menos de $N^*$ lotes pela frente, não pagar a dívida é a escolha prudente.

**O que já existe, e o que o Flow faz de próprio.** [P] Há mais de quinze skills públicas de desenho
guiado pelo domínio para agentes. As duas que foram abertas ensinam o vocabulário, e partem do zero ou da
conversa; nenhuma parte de uma medida, nem fecha com ela. O próprio do Flow é o começo e o fim: o grafo e
o histórico dizem onde tratar, e a medida diz se o tratamento contou. O miolo vem da literatura.

**O primeiro remédio de cada projeto.** Na linha de base de nove projetos, cinco pedem modularizar, todos
por ciclos, e dois pedem simplificar. Os outros dois não pedem nada: a medida que mais os puxa está no amarelo, e um
amarelo parado não se tratava pela regra da época ([`data/2026-12-16-placar-e-remedios.md`](data/2026-12-16-placar-e-remedios.md)). A cobertura
ficou fora dessa conta, porque a régua da época errava nela (F41); a regra 2, da rede de testes, não foi conferida aqui e
pode vir antes em alguns deles. Faz sentido construir
modularizar primeiro. No Flow de hoje, o remédio da vez é simplificar (T25).

## Hipóteses

*Desdobra:* o controle: o que precisa ser verdade para ele funcionar.

H1 a H8 são [P] de 2026-12-14; H9 a H14, [P] de 2026-12-16; H15 a H22, [P] de 2026-12-21 (H19 a H22 escritas antes de qualquer medida delas). Todas à espera do sim do autor. O mapa de
quem afeta quem:

```mermaid
flowchart LR
    M["massa Mₜ"] -->|"H1 ↑"| ES["energia por feature<br/>aprovada, Ē"]
    R["cobertura de testes"] -->|"H2 ↓"| d["correção cₜ₊₁"]
    Ho["hotspot"] -->|"H3 ↑"| D["deslocamento Δₜ"]
    t["releases"] -->|"H4"| S["Sₜ → 1"]
    t -->|"H5 ↑"| q["qualidade qₜ"]
    s["tamanho de sᵢ"] -->|"H6 ótimo"| eta["eficiência η"]
    Mo["modularidade"] -->|"H7 ↓"| Ov["paralelo − serial"]
    V["--verify"] -->|"H8 ↓"| d
    W["peso × zona ruim"] -->|"H9 ↑"| d
    L["a escada"] -->|"H10 ↓"| D
    L -->|"H11 se paga"| eta
    Re["o remédio"] -->|"H12, H13 ↓"| M
    Co["o doctor"] -->|"H14 ↑"| Vt["ρₜ"]
    q -->|"H15 ↓"| EL["energia por linha"]
    q -->|"H16 ↑"| N["leap ótimo n*"]
    q -.-|"H17: sem efeito"| Hb["bugs por token<br/>da revisão hostil"]
    Pl["o plano muda<br/>antes do sim"] -->|"H18 ↑"| d
    Te["teste que entra<br/>direto no módulo"] -->|"H19, H20 ↓"| Fu["fugas"]
    Te -.-|"H19: sem efeito"| cR["correção<br/>de requisito"]
    Sv["teste de serviço"] -->|"H21 ↓"| Tm["testes refeitos<br/>num remédio"]
    cR -->|"H22 ↑"| EF["energia até fechar"]
```

- **H1** A energia por feature aprovada cresce com a massa: $\partial \bar E_{\text{ok}} / \partial M > 0$, com o tamanho da
  mudança e a época do projeto descontados. *Mede:* $\bar E_{\text{ok}}$ (F3), $M_t$ (F11), $\Delta_t$; e, para "a mesma
  ideia", a mesma tarefa em dois canons (T12), que é o único jeito de segurar o tamanho dela. *Tamanho
  esperado:* a equação prevê elasticidade 1, ou seja, 30% menos massa, 30% menos energia, com $\Delta$ e $q$ parados. É essa a
  previsão que se testa, e ela é forte: com o dobro da massa e a energia igual, a **equação cai**. A rival é um efeito de
  poucos por cento, como o da limpeza (Trivedi e Schmitt 2026); separar esse de zero pede dezenas de rodadas por lado. (Até 2026-12-27 a H1
  dividia $E_t$ por $\Delta S_t$, que vai a zero quando a satisfação satura: ela se confirmaria sozinha com o tempo.)
- **H2** Menos cobertura de testes, mais correção do que acabou de ser feito. *Mede:*
  `reached_by_tests_ratio` (canon) contra $c_t$ (F49).
- **H3** Num hotspot (muda muito e é grande), $\Delta$ é maior para uma ideia do mesmo tamanho. *Mede:*
  `history.hotspots` (canon) contra as linhas do ledger por id.
- **H4** A satisfação converge: $c_t \downarrow$ (não $d_t$: a expansão pode continuar) e $S_t$ sobe e satura, como uma curva de crescimento de
  confiabilidade. Rodar em círculos é a mesma área voltando nas notas de releases seguidos. *Mede:* $S_t$ e
  $d_t$ por release (F20), as áreas das notas.
- **H5** As instruções de um repo melhoram com o uso: $y_t \uparrow$, e $I_t - i_t \to 0$. *Mede:* a fração crua $y_t$ de
  cada triagem (F21), por período, por repo; nunca $q_t$, que começa em 0,3 e sobe sozinho até o valor de sempre. [D] 2026-12-20 · "é a linguagem do repo que o operador pode ser mais ou menos familiar": nunca
  por operador; uma variável do operador dentro de um repo fica para depois.
- **H6** A máquina se comprime: dá para encurtar $s_i$ sem perder $\eta$, até o comprimento mínimo de
  descrição. [D] "O $s_i$ quem anda somos nós (que publicamos o flow)": $s_i \to s_{i+1}$ é decisão de quem
  mantém o Flow, medida no banco de provas com o canon e a instrução parados. *Mede:* o tamanho das skills
  (F3) e o banco de provas (T12).
- **H7** A diferença de energia entre o paralelo e o serial cai com a modularidade: num canon modular ($M_c$ pequeno),
  `--subagents` gasta o mesmo que o serial ou menos; num emaranhado, com mudanças pequenas, gasta mais. A literatura lida é contra a primeira metade: de 3 a 10 vezes mais
  tokens com vários agentes (Anthropic 2026). *Mede:* agentes, tokens por agente e
  flags (F3), contra a massa e a propagação (F11).
- **H8** O segundo observador se paga: a energia do verificador é menor que a que a queda da correção
  $c_{t+1}$ poupa, ou seja, $\bar E_{\text{ok}}$ cai. *Mede:* as flags e os tokens do verificador (F3) contra
  $c_{t+1}$ (F49); a expansão fica de fora, porque não é falha de ninguém.
- **H9** Os pesos da solidez predizem a correção: uma medida ●●●●● em zona ruim antecipa $c_{t+1}$ melhor
  que uma ●○○○○. Se for o contrário, o dado corrige a solidez, e a ordem da tabela deixa de ser opinião. *Mede:*
  o $z_i$ de cada medida por release (F34) contra $c_{t+1}$ (F49), em vários projetos.
- **H10** A escada baixa o deslocamento sem baixar a satisfação: com ela, uma ideia do mesmo tamanho custa
  menos linhas, $M_{t+1}$ cresce menos, e $S$ não cai. *Mede:* as linhas do ledger por id e o canon de cada
  lote (F32), antes e depois do F29; $S_t$ (F20).
- **H11** A escada se paga, degrau por degrau: o que ela poupa passa do que custa lê-la em toda chamada, e
  cada degrau ganha da frase mais curta que diz o mesmo. *Mede:* o banco de provas (T12), com o braço da
  frase curta; os tokens por lote (F3).
- **H12** O remédio se paga dentro do horizonte: a energia dos lotes seguintes na região tratada cai o
  bastante para devolver $E_r$ em $N^*$ lotes. *Mede:* a energia do pack do remédio e dos lotes seguintes
  (F3); a massa da região antes e depois (canon).
- **H13** O remédio escolhido pela urgência acerta o alvo sem custar satisfação: no canon seguinte a medida
  que o chamou melhora, $Q$ sobe, e $\bar S$ não cai. *Mede:* o canon do release (F11, F34), $\bar S$
  (F35), por remédio aplicado (F42, F43).
- **H14** O doctor funciona como controle: um remédio aceito tira a medida do alerta em menos releases do que um recusado,
  e a proximidade do alvo $\rho_t$ sobe até a região saudável e o projeto fica nela. *Mede:* os episódios de alerta e a
  resposta a cada um (F166, F167), em vários projetos (T23). É contra ela o alerta que passa sozinho no mesmo tempo. Quem
  aceita o remédio não é sorteado: a comparação mostra associação, não causa. (Até 2026-12-27 a H14 testava a reserva e o
  freio, que já não rodam.)
- **H15** Descontado o tamanho, a instrução clara barateia: a energia por linha mudada cai quando $q$ sobe. *Mede:* o
  resto da reta de $\log E_t$ contra $\log \Delta_t$ (F3) contra $q_t$ (F21), separado por modo e effort, e pela
  parte de cada elemento nas linhas (requisito, código, testes). É contra ela um resto que não anda com $q$.
- **H16** O leap ótimo cresce com $q$: com instrução clara, um leap longo gasta menos até fechar; com instrução ruidosa,
  um curto. *Mede:* a energia até fechar por feature aprovada (F3), por tamanho do leap (F105) e faixa de $q_t$.
- **H17** O retorno da revisão hostil não depende de $q$: ela acha erro da máquina, não do pedido. *Mede:* bugs do lote
  por token de revisão (a linha do lote) contra $q_t$ (F21), descontados o tamanho e o arquivo já atacado.
- **H18** O plano que muda antes do sim antecipa a correção no teste: é um sinal de $q$ que chega antes do release.
  *Mede:* quantas vezes o plano de um lote mudou antes do sim (ainda sem medida) contra $c_{t+1}$ (F49).
- **H19** Os testes só evitam um dos dois erros: com mais módulos em que um teste entra direto, caem as fugas (as
  correções de código e os bugs da revisão hostil); as correções de requisito não mudam. Afina a H2. *Mede:* a origem
  de cada correção (F128) e os bugs por lote (o ledger) contra a entrada por camada (F129).
- **H20** A camada importa: um módulo em que um teste entra direto tem menos fugas que um só atravessado por testes de
  cima. *Mede:* por arquivo, os bugs da revisão hostil (o registro de `.flow/hostile/`) contra ter ou não um teste que
  entra nele (F129). É contra ela a mesma taxa nos dois grupos.
- **H21** Os testes de cima aguentam o remédio: num pack de remédio, os testes que entram pelo serviço mudam menos, por
  linha de código movida, que os de funcionalidade. *Mede:* as linhas de teste mudadas em cada lote de remédio (F127),
  pela camada do teste (F129).
- **H22** O erro no requisito é o mais caro: uma correção de requisito gasta mais energia até fechar que uma de código,
  porque leva junto o código e os testes escritos sobre ele. *Mede:* a energia (F3) dos lotes de correção, pela origem
  (F128). A literatura não é unânime: Menzies et al. (2016) não acharam, em 171 projetos, que resolver mais tarde custe
  mais.

## Medidas

*Desdobra:* as duas: cada medida é gravada quando um pedido muda de tray.

| Variável | De onde sai | Item | Hoje |
|---|---|---|---|
| $C_t$, $M_t$ | `canon_stats.py`: massa, grafo, testes, hotspots | F11 | ✅ `flow.py --canon`, linha `kind: canon` do ledger |
| as dez medidas, com zona e tendência | o bloco do canon, ao fim de cada lote e de cada release | F32, F33 | ✅ `flow.py --ledger` e `--canon` |
| $\Delta_t$ | o ledger: commits, arquivos, linhas por lote | — | ✅ em cada projeto |
| $s_i$ | a versão do Flow e o modelo, em cada linha do ledger | — | ✅ a versão; ⏳ o modelo de cada papel |
| $E_t$ | as sessões do agente nesta máquina: os contadores de tokens, pesados pelo preço | F3 | ✅ em cada lote; `flow.py --energy` por modo e effort |
| $\bar E_{\text{ok}}$ | os lotes de um release e o fechamento, sobre as features aprovadas | — | ⏳ no Flow; feita à mão em `data/2026-12-21-energia-dos-lotes.md` |
| $A_t$, $\lambda$, $u_t$ | a atenção, o câmbio e o julgamento do operador | — | ⏳ sem medida |
| o plano que mudou antes do sim | quantas voltas entre o plano e o sim, por lote | — | ⏳ sem medida |
| $\mathcal R_t$, $\mathcal K_t$, $\mathcal T_t$ | o `canon_stats` separa os arquivos em documentos, código e testes | F11, F127 | ✅ o tamanho de cada um, por release; ⏳ as linhas de cada lote por elemento |
| $c^{\mathcal R}_t$, $c^{\mathcal K}_t$ | a origem de cada correção, dita na triagem | F128 | ⏳ |
| a camada $\ell$ de cada teste, a entrada por camada | o grafo: o módulo em que o teste entra e o que há abaixo dele | F129 | ⏳ |
| as fugas | os bugs da revisão hostil, por lote e por arquivo; as correções de código | F51, F128 | ✅ os bugs, no ledger e em `.flow/hostile/`; ⏳ as correções de código |
| $T_t$, $P_t$ | os minutos ativos do lote | F3 | ✅ os minutos; a potência é a divisão |
| agentes, flags | a energia dos agentes somada, por modelo, e as flags do lote | F3 | ✅ a soma; ⏳ cada agente em separado |
| $S_t$, $a_t$, $x_t$, $c_t$ | os destinos da triagem do `/test-notes`, e o tipo de cada nota que virou trabalho | F20, F49 | ✅ `flow.py --notes`, linha `kind: notes` do ledger |
| $q_t$ | a fração das notas de cada triagem sem ruído, filtrada | F21 | ✅ `flow.py --notes`; ⏳ a incerteza $\Sigma_t$ |
| $z_i$, $Q_t$, $p_i$ | a conta sobre as medidas do bloco | F34 | ✅ a nota, no bloco do canon |
| $\bar S_t$ | as linhas `kind: notes` dos últimos três testes | F35 | ✅ `flow.py --notes` |
| o quadrante | $\bar S_t$ contra $\Delta Q_t$, por release | F36 | ✅ `flow.py --quadrant` |
| $u_i$, o nível, a resposta do operador | as medidas dos releases e as linhas `kind: remedy` do ledger | F166, F167, F168 | ✅ `flow.py --doctor` |
| a escada | as linhas por id e o canon de cada lote, antes e depois | F29 | a escada roda desde a 0.6.1; ⏳ a comparação |
| o remédio: $E_r$, $\Delta M$, $N^*$ | o lote do pack do remédio e o canon da região, antes e depois | F42, F43 | os remédios rodam desde a 0.6.0; ⏳ a comparação |

Os cruzamentos são do F4. A linha de base $C_0$ de cada repo (T8) está em
[`data/2026-12-14-canon-baseline.md`](data/2026-12-14-canon-baseline.md), refeita por `baseline.py`.

## Ameaças à validade

*Desdobra:* as duas: onde a mesa ou o controle podem enganar a medida.

- **Um operador só,** que também é o testador e conhece a teoria.
- **A máquina muda:** modelos e versões do Flow variam no tempo; por isso $s_i$ é variável, não constante.
- **Poucos pontos:** um por release; dezenas por projeto, não milhares. Nenhuma hipótese tem ainda o tamanho de amostra nem
  a regra de parada escritos; o T96 os escreve antes de medir.
- **$S$ não mede o valor entregue.** É uma razão de notas: um release que quase nada faz e recebe um "ok" vale 1,00. E $s^*$
  nunca recebeu um número; $\sigma = 0{,}5$, o piso da região saudável, aceita metade das notas como correção. Um teste sem
  nota nenhuma não tem $S$ nem $y$, e não entra na conta.
- **A triagem é julgamento,** e o mesmo agente que constrói também classifica.
- **Tokens estimados:** o canon usa caracteres / 4.
- **A casa cara fica com o momento ruim.** Se a verificação sobe quando $q$ cai, os efforts altos acumulam os pedidos
  difíceis, e a tabela modo × effort compara situações, não modos. Só a mesma tarefa em duas casas (T12) separa.
- **O sensor é o próprio Flow.** O agente que julga o ruído das notas é o mesmo que gastaria mais quando $q$ cai. Não
  há medida externa de $q$.
- **O sinal chega tarde e pouco.** $q$ só é observado no teste na mão: poucos pontos por repo não bastam para aprender a
  resposta de cada uma das nove casas.
- **A origem de uma correção é julgamento,** e de quem errou: para o agente, "o pedido não dizia isso" é a saída
  cômoda. Na dúvida, a correção é de código, e o autor lê a origem no relatório e pode trocá-la.
- **A camada pelo grafo é aproximada.** Um teste que roda o programa por fora entra pelo serviço mesmo quando confere
  uma regra pequena (é o caso de boa parte da suíte do Flow), e funcionalidade e componente não se separam sem ler o
  teste.
- **A revisão hostil só conta fuga onde atacou.** Um arquivo nunca atacado parece sem fugas.
- **$q$ mede a clareza, e a teoria a usa como acerto.** $y_t$ conta notas repetidas ou em conflito; o tamanho do leap, a
  H15, a H16 e a H17 usam $1 - q$ como a chance de o pedido estar errado. Um pedido claro e errado tem $q = 1$. Só a
  origem de cada correção (F128) diz se as duas coisas andam juntas.
- **O requisito não tem medida própria.** $q_t$ mede o que chega nele; um requisito velho, contraditório ou sem dono
  conta hoje como bom.
- **H15 a H17 nasceram dos dados.** Vieram de olhar os 13 primeiros lotes; só lotes novos as testam.
- **Subagentes invisíveis:** se a telemetria não separar os tokens de cada um, a H7 só se mede pelo total.
- **A régua erra.** Duas das três medidas vermelhas do Flow na 0.4.0 eram erro de medição, e a literatura
  acha o mesmo em detectores de arquitetura. Um placar sobre uma régua errada manda tratar o que está são.
  Por isso a regra 1 dos remédios.
- **A nota vira meta.** Um número agregado convida a otimizar o número (Goodhart). A nota fica fora do
  pedido do agente, e os limiares são congelados e datados antes de medir.
- **Os pesos e os limiares são nossos.** A solidez é a leitura do autor da literatura; $\sigma$,
  $\varepsilon$, os limiares do doctor e as solidezes de 1 a 3 são escolhas. A H9 existe para que os dados as corrijam.
- **Medidas que contam o mesmo fato.** "Ciclos" e "módulos em ciclo" pesam 5 cada e medem a mesma coisa: um ciclo
  derrubava a nota duas vezes, e a falta de ciclos a inflava. Desde o F34 contam uma vez só. Massa (mediana), massa
  (p90) e propagação também medem alcance, e ainda contam separadas.
- **A complexidade conta o que McCabe perdoa.** Ele abre exceção para um `case` grande, de casos independentes; a conta do
  Flow não separa esse caso de uma função emaranhada.
- **O remédio não aparece no teste na mão.** O operador não vê $\Delta S$ num pack de remédio; a prova de
  que ele contou é só a medida, que é a mesma régua que o chamou.
- **Fontes de segunda mão.** Os números da escada vêm da medição do próprio autor da skill e de uma
  crítica num blog; nenhum é um estudo revisado. Parte da literatura clássica está conferida só pelos
  dados da publicação, sem a leitura do texto.

## Analogias

*Desdobra:* o controle, emprestado da física, dos materiais e da medicina.

[D] 2026-12-14 · "Uma engenharia de materiais na qual o canon é um objeto físico. Óbvio, isso só pra apoiar
a modelagem matemática." A matemática está acima; aqui fica a intuição.

| Materiais | Canon |
|---|---|
| carbono → diamante | o canon enxuto é carbono ordenado: não se forma sozinho, pede pressão e energia |
| entropia | sem trabalho contra, a complexidade cresce (Lehman) |
| recozimento | refatorar: aquecer e esfriar devagar para tirar os defeitos da rede |
| defeitos e impurezas | bugs são defeitos; ruído na instrução é impureza |
| o átomo | o canon visto de fora; por dentro, requisito, código e testes, como prótons, nêutrons e elétrons |
| Landauer | apagar informação custa energia mínima: a ponte rigorosa entre informação e energia |

| Medicina e finanças | Canon |
|---|---|
| o exame | as medidas do canon; um exame também dá falso positivo, e por isso se confirma antes de tratar |
| o diagnóstico | a medida mais urgente, confirmada no código |
| o tratamento | o remédio, em doses pequenas, uma por release |
| o retorno | o canon seguinte: a medida mexeu? |
| a prevenção | a escada: mais barata que qualquer tratamento |
| a dívida | o principal é o custo do remédio; o juro é o que cada lote paga a mais enquanto ele não vem |

## Trabalhos relacionados

*Desdobra:* as duas: quem estuda o processo, quem estuda o custo e a satisfação.

Cada referência entra com o link conferido; até lá, marcada "a conferir (T11)". Nenhuma é citada de memória
no paper. "Lida" quer dizer que a página foi aberta em 2026-12-16; "só os dados da publicação" quer dizer
que o título, os autores e o veículo foram conferidos no registro do DOI, e o texto ainda não foi lido. O
que cada fonte lida diz está em
[`data/2026-12-16-fontes-remedios-e-escada.md`](data/2026-12-16-fontes-remedios-e-escada.md).

- Lehman, M. M. (1980). Programs, life cycles, and laws of software evolution. *Proceedings of the IEEE*.
  As leis da evolução de software. · a conferir (T11)
- Goel, A. L.; Okumoto, K. (1979). Um modelo de taxa de detecção de erros dependente do tempo, para
  confiabilidade de software. *IEEE Transactions on Reliability*. Crescimento de confiabilidade (H4). ·
  a conferir (T11)
- Kano, N. et al. (1984). Attractive quality and must-be quality. Satisfação e atributos de qualidade. ·
  a conferir (T11)
- ISO/IEC 25010. Modelos de qualidade de sistemas e software; satisfação como qualidade em uso. ·
  a conferir (T11)
- Trivedi, P.; Schmitt, O. (2026). Does code cleanliness affect coding agents? A controlled minimal-pair study. O estudo mais
  próximo da H1. · <https://arxiv.org/abs/2605.20049> · lidos o resumo e trechos em 2026-12-27
- Gullstrand Heander, L.; Borg, M.; Söderberg, E.; Rydenfält, C. (2026). CodeHealth predicts the token cost of agentic code
  review. · <https://arxiv.org/abs/2610.21914> · lidos o resumo e trechos em 2026-12-27
- Tornhill, A.; Borg, M. (2022). Code Red: the business impact of code quality. O custo de mudar, com pessoas. ·
  <https://arxiv.org/abs/2203.04374> · lidos o resumo e trechos em 2026-12-27
- Sturtevant, D. J. (2013). System design and the cost of architectural complexity. Tese, MIT. O custo da estrutura, com
  pessoas (C1). · <https://dsmsuite.github.io/external/CostOfComplexityReport.pdf> · lidos o resumo e trechos em 2026-12-27
- Cai, Y. et al. (2025). Understanding architectural complexity, maintenance burden, and developer sentiment: a large-scale
  study. A propagação contra o esforço de manutenção. ·
  <https://research.google/pubs/understanding-architectural-complexity-maintenance-burden-and-developer-sentiment-a-large-scale-study/>
  · lido o resumo em 2026-12-27
- Anthropic (2026). Building multi-agent systems: when and how to use them. O custo de vários agentes (H7). ·
  <https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them> · lida em 2026-12-25
- MacCormack, A.; Rusnak, J.; Baldwin, C. (2006). Exploring the structure of complex software designs: an
  empirical study of open source and proprietary code. *Management Science* 52(7). A propagação (C1). ·
  <https://doi.org/10.1287/mnsc.1060.0552> · lida em 2026-12-27, na versão de trabalho (HBS 05-016)
- Parnas, D. L. (1972). On the criteria to be used in decomposing systems into modules. *Communications
  of the ACM* 15(12). Onde cortar um módulo (modularizar). · <https://doi.org/10.1145/361598.361623> ·
  lida em 2026-12-27
- Stevens, W. P.; Myers, G. J.; Constantine, L. L. (1974). Structured design. *IBM Systems Journal*
  13(2). Acoplamento e coesão. · <https://doi.org/10.1147/sj.132.0115> · só os dados da publicação
- McCabe, T. J. (1976). A complexity measure. *IEEE Transactions on Software Engineering* SE-2(4). A
  complexidade (C4). · <https://doi.org/10.1109/TSE.1976.233837> · lida em 2026-12-27
- Gall, H.; Hajek, K.; Jazayeri, M. (1998). Detection of logical coupling based on product release
  history. *ICSM*. Os commits cruzados (C1). · <https://doi.org/10.1109/ICSM.1998.738508> · só os dados
  da publicação
- Zimmermann, T.; Zeller, A.; Weissgerber, P.; Diehl, S. (2005). Mining version histories to guide
  software changes. *IEEE Transactions on Software Engineering* 31(6). O que muda junto. ·
  <https://doi.org/10.1109/TSE.2005.72> · só os dados da publicação
- Melton, H.; Tempero, E. (2007). An empirical study of cycles among classes in Java. *Empirical Software
  Engineering* 12(4). Os ciclos. · <https://doi.org/10.1007/s10664-006-9033-1> · só os dados da
  publicação
- Romano, S.; Vendome, C.; Scanniello, G.; Poshyvanyk, D. (2020). A multi-study investigation into dead
  code. *IEEE Transactions on Software Engineering* 46(1). O código morto (C8). ·
  <https://doi.org/10.1109/TSE.2018.2842781> · só os dados da publicação
- Inozemtseva, L.; Holmes, R. (2014). Coverage is not strongly correlated with test suite effectiveness.
  *ICSE*. A cobertura (C2). · <https://doi.org/10.1145/2568225.2568271> · lida em 2026-12-27
- Mo, R.; Cai, Y.; Kazman, R.; Xiao, L. (2015). Hotspot patterns: the formal definition and automatic
  detection of architecture smells. *WICSA*. Defeitos de arquitetura. ·
  <https://doi.org/10.1109/WICSA.2015.12> · só os dados da publicação
- Garcia, J.; Popescu, D.; Edwards, G.; Medvidovic, N. (2009). Identifying architectural bad smells.
  *CSMR*. · <https://doi.org/10.1109/CSMR.2009.59> · só os dados da publicação
- Fontana, F. A. et al. (2017). Arcan: a tool for architectural smells detection. *ICSA Workshops*. Uma
  ferramenta que detecta ciclos e dependências instáveis. · <https://doi.org/10.1109/ICSAW.2017.16> · só
  os dados da publicação
- Kim, M.; Zimmermann, T.; Nagappan, N. (2014). An empirical study of refactoring challenges and benefits
  at Microsoft. *IEEE Transactions on Software Engineering* 40(7). O que a refatoração rende (H12). ·
  <https://doi.org/10.1109/TSE.2014.2318734> · só os dados da publicação
- Bavota, G. et al. (2015). An experimental investigation on the innate relationship between quality and
  refactoring. *Journal of Systems and Software* 107. · <https://doi.org/10.1016/j.jss.2015.05.024> · só
  os dados da publicação
- Tornhill, A. (2015). *Your Code as a Crime Scene*. Hotspots (C3, H3). · a conferir (T11)
- Evans, E. (2004). *Domain-Driven Design: Tackling Complexity in the Heart of Software*. O passo "o
  domínio" de modularizar. O resumo dos padrões: <https://www.domainlanguage.com/ddd/reference/> · lida a
  página de entrada
- Özkan, O.; Babur, Ö.; van den Brand, M. (2023). Domain-Driven Design in software development: a
  systematic literature review on implementation, challenges, and effectiveness. A prova do desenho
  guiado pelo domínio. · <https://arxiv.org/abs/2310.01905> · lido o resumo
- Conway, M. E. (1968). How do committees invent? *Datamation*. A estrutura do sistema copia a de quem o
  faz. · <https://www.melconway.com/Home/Committees_Paper.html> · lida
- Feathers, M. (2004). *Working Effectively with Legacy Code*. Os testes de caracterização (testar o que
  existe). O termo: <https://en.wikipedia.org/wiki/Characterization_test> · lida a página; o livro, a
  conferir (T11)
- Fowler, M. (1999). *Refactoring: Improving the Design of Existing Code*. O catálogo de simplificar. ·
  a conferir (T11)
- Fowler, M. (2024). Strangler Fig. Mover aos poucos. ·
  <https://martinfowler.com/bliki/StranglerFigApplication.html> · lida
- Cunningham, W. (1992). The WyCash portfolio management system. *OOPSLA '92*. A metáfora da dívida. ·
  <https://doi.org/10.1145/157709.157715> · só os dados da publicação
- Fowler, M. (2009). Technical Debt Quadrant. Dívida prudente e imprudente. ·
  <https://martinfowler.com/bliki/TechnicalDebtQuadrant.html> · lida
- Letouzey, J.-L. (2012). The SQALE method for evaluating technical debt. *MTD*. Um custo de conserto por
  regra. · <https://doi.org/10.1109/MTD.2012.6225997> · só os dados da publicação
- Fowler, M. (2015). Yagni. O primeiro degrau da escada. · <https://martinfowler.com/bliki/Yagni.html> ·
  lida
- Fowler, M. (2015). Beck Design Rules. O design simples. ·
  <https://martinfowler.com/bliki/BeckDesignRules.html> · lida
- Fowler, M. (2012). Test Pyramid. As camadas dos testes; a falha de um teste de cima aponta um teste que falta
  embaixo. · <https://martinfowler.com/bliki/TestPyramid.html> · lida em 2026-12-21
- Cohn, M. (2009). *Succeeding with Agile*. A pirâmide de automação de testes, que a página acima credita a ele. ·
  a conferir (T11)
- ISTQB. Os níveis de teste (componente, integração, sistema, aceitação). · a conferir (T11)
- Boehm, B. W. (1981). *Software Engineering Economics*. O erro de requisito custa mais quanto mais tarde é achado
  (H22). · a conferir (T11)
- Menzies, T. et al. (2016). Are delayed issues harder to resolve? Em 171 projetos, "no evidence for the delayed issue
  effect": contra a H22. · <https://arxiv.org/abs/1609.04886> · lido o resumo em 2026-12-27
- Cangussu, J.; DeCarlo, R.; Mathur, A.; Miller, S. *Feedback Control of Software Processes*, Purdue. O processo de
  software como uma planta com controle por realimentação, com um modelo de variáveis de estado da fase de teste: o
  parente mais próximo do Flow como controle. Os artigos ainda não foram lidos (T11). ·
  <https://www.cs.purdue.edu/homes/apm/publications/feedback-control/feedback-control.html> · lida a página em 2026-12-27
- Ponytail (2026), versão 4.10.2, licença MIT. A escada. ·
  <https://cdn.jsdelivr.net/npm/@dietrichgebert/ponytail@4.10.2/README.md> · lida
- Eberhardt, C. (2026). Ponytail? YAGNI! Scott Logic. A frase curta contra a skill. ·
  <https://blog.scottlogic.com/2026/06/16/ponytail-yagni-and-the-problem-with-prompt-benchmarks.html> ·
  lida
- JetBrains (2026). O teste do Ponytail com o Claude. ·
  <https://blog.jetbrains.com/ai/2026/07/ponytail-skill-claude-tested/> · a página recusou a leitura;
  a conferir (T11)
- GitClear (2025). AI Copilot Code Quality: 2025 look back at 12 months of data. Copiar sobe, mover cai. ·
  <https://www.gitclear.com/ai_assistant_code_quality_2025_research> · lida
- Dinu, I. G.; Mihăescu, M. C.; Rebedea, T. (2026). SmellBench: evaluating LLM agents on architectural
  code smell repair. Agentes consertando arquitetura (as regras 1 e 4). ·
  <https://arxiv.org/abs/2605.07001> · lidos o resumo e a primeira metade
- Gautam, D. et al. (2025). RefactorBench: evaluating stateful reasoning in language agents through code.
  *ICLR*. Refatorações grandes (a regra 3). · <https://arxiv.org/abs/2503.07832> · lida
- Horikawa, K. et al. (2025). Agentic refactoring: an empirical study of AI coding agents. *ACM TOSEM*.
  O que os agentes refatoram, nos commits com essa intenção declarada (a regra 5). · <https://arxiv.org/abs/2511.04824> · lido o resumo
- Waseem, M.; Ahmad, A.; Abrahamsson, P. (2026). When LLM-generated refactorings ripple. O risco de
  quebrar quem chama (a regra 2). · <https://arxiv.org/abs/2610.24790> · lidos o resumo e trechos
- Cordeiro, J.; Noei, S.; Zou, Y. (2024). An empirical study on the code refactoring capability of large
  language models. Onde o modelo ganha da pessoa, e onde perde. · <https://arxiv.org/abs/2411.02320> ·
  lido o resumo
- Jimenez, C. E. et al. (2024). SWE-bench: can language models resolve real-world GitHub issues? *ICLR*.
  O desempenho cai com o contexto. · <https://arxiv.org/abs/2310.06770> · lida em parte
- Liu, N. F. et al. (2023). Lost in the middle: how language models use long contexts. *TACL*. ·
  <https://arxiv.org/abs/2307.03172> · lido o resumo
- Chroma (2025). Context rot: how increasing input tokens impacts LLM performance. ·
  <https://www.trychroma.com/research/context-rot> · lida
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
  descrição (H6, H11). · a conferir (T11)
- Cilibrasi, R.; Vitányi, P. (2005). Clustering by compression. A distância de compressão ($q_t$, F21). ·
  a conferir (T11)
- Goodhart, C. (1975). A medida que vira meta deixa de medir. O cuidado com a nota. · a conferir (T11)
