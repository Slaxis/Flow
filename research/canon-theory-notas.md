# Notas da teoria do canon

O que saiu do texto da [teoria](canon-theory.md) quando ela foi reescrita do zero, em 2026-12-28 (T97): o histórico, os
exemplos, as contas que nada usa ainda e as fontes que o texto novo não cita. O texto antigo inteiro está no git:
`git show 58cb357:research/canon-theory.md`.

## O que mudou na reescrita

**Uma mudança de fundo.** O objetivo era "a menor energia até $S \ge s^\ast$", e $s^\ast$ nunca recebeu um número nem
existiu no código. Agora é "a menor energia até entrar na região saudável". [D] 2026-12-28. Na
conta, a região tem duas das três condições de antes: a terceira, nenhuma correção voltando de um teste para o seguinte, não
tem sensor e ficou em palavras. No mesmo dia, a revisão hostil mostrou que faltava nele o pedido, e ele ganhou a entrega: tudo
o que o release prometeu, aprovado.

**Os símbolos que diziam duas coisas**

| Antes | Agora |
|---|---|
| $t$ para volta, lote e release | $b$, $r$ e $v$ |
| $i_t$ intenção e $i$ medida | $I^\ast$ e $i$ |
| $x_i$ valor da medida e $x_t$ expansão | $m_i$ e $x$ |
| $r_i$, $g_i$ limiares e $r_t$ redundância | $m_i^-$, $m_i^+$; a redundância fica dentro de $y$ |
| $d_i$ distância do verde e $d_t$ demanda | $1 - z_i$ e $x + c$ |
| $u_i$ urgência e $u_t$ julgamento do operador | só a urgência |
| $A_t$ atenção | $A$ é a ação |
| $\lambda$ câmbio da atenção | $\lambda$ é o preço da energia |
| $\xi$ o par $(\bar S, Q)$ | $\xi$ é o estado inteiro; o par só aparece na proximidade |
| $D$, $V$ e $1 - \rho$, o mesmo número | só $\rho$ |
| $E_r$ energia do remédio | $E_{\text{rem}}$; $\bar E_r$ é a energia por feature aprovada |
| $\mu$ parte do que se escreve que entra no fecho | $\mu$ é a parte da massa que um remédio tira |
| $G$ o que a escada poupa, e o ganho de Amdahl | $G$ é a recompensa |
| $\tau$ um passo ao lado, ou um índice | $\tau_s$ são tokens gastos |
| $p_i$ as linhas de base das medidas | $p_s$ é um preço |
| $\mathcal S$ a região saudável | $\mathcal H$ |

**Onde o texto antigo e o código discordavam.** O texto novo diz o que o código faz:

| O texto dizia | O código faz |
|---|---|
| o canon e a nota são medidos por release | também a cada lote; o doctor e o quadrante leem só os releases |
| o bloco de sete linhas é da volta | é do lote |
| a massa da região tocada é medida | só a mediana e o p90 de todos os módulos |
| $\Delta Q$ é a diferença das duas notas | só com as medidas que os dois releases têm |
| um teste sem nota não entra na conta | ocupava uma vaga da janela de três; o F203 corrigiu o código em 2026-12-28 |
| a urgência desce quando a medida melhora | quando melhora no número impresso |
| "perto do verde" é urgência abaixo de 1 | abaixo do primeiro limiar do projeto, de 0,5 a 1,5 |
| a piora se conta do release anterior | do último release que tirou a medida |
| o limiar do remédio só muda por escolha do operador | sem escolha, o effort o decide |
| um amarelo de peso 2 no máximo avisa | com os limiares de "mais cedo", chama o remédio |
| com a cobertura no vermelho, testar vem sempre primeiro | só se alguma medida estiver em alerta |
| "desligado" cala só a pergunta | também solta o fechamento |
| no automático, o remédio é aplicado | não quando o alerta vem de um valor antigo |
| a energia é a soma dos tokens | pesados pelo preço, sem a conversa antes do lote |
| o tempo é o de relógio | os minutos ativos, sem os silêncios de mais de 5 |
| $n$ são as notas da triagem | sem as que tratam do que já existia |
| a correção vem das notas | e dos bugs da revisão hostil que o operador aceitou |
| o release para em $S \ge s^\ast$ | fecha com uma aprovação e nenhuma correção por construir |
| toda medida em dúvida fica sem urgência | só a cobertura e o código morto |
| código morto é o que ninguém chama | é o arquivo que nenhum outro usa |

**Um erro de conta.** O texto dizia que o ganho de hoje, $n/(n+5)$, é o caso de variância constante do filtro completo. Não é:
com $n$ variável, a recursão proposta não deixa a variância parada.

## As correções até 2026-12-27

| Data | O que a teoria dizia | O que passou a dizer |
|---|---|---|
| 12-16 | os princípios em outra numeração | a de hoje; a tabela está no `principles.md` |
| 12-17 | a complexidade contava as funções acima de 10 caminhos | o quanto passam, somado |
| 12-19 | os arquivos grandes contavam os acima de 4 mil tokens | o quanto passam, somado |
| 12-19 | $S = a / (a + d)$: um teste cheio de ideias dava a nota de um cheio de defeitos | só a correção derruba |
| 12-21 | a planta era o canon inteiro | o código; o requisito é a referência escrita |
| 12-25 | um release na dívida reservava um pack, e dois freavam o fechamento | o doctor (decisões 0022 e 0023) |
| 12-27 | $t$ contava releases | voltas; em 12-28, três contadores |
| 12-27 | a propagação tinha solidez 4 | 3: o artigo não dá corte entre bom e ruim |
| 12-27 | o paralelo custava sempre $(n-1) M_c$ a mais | a conta esquecia o que cada agente deixa de carregar |
| 12-27 | o teto de Amdahl valia para o lote inteiro | só para a leitura |
| 12-27 | a distância do alvo devia cair sempre | só fora da região saudável |
| 12-27 | a H1 dividia a energia por $\Delta S$, e se confirmaria sozinha | por feature aprovada |
| 12-27 | a H14 testava a reserva e o freio | testa o doctor |

# Os trechos que saíram

Como estavam em 2026-12-27, **com os símbolos daquela data**: a tabela acima diz o que cada um virou. Valem como registro e como
ideia guardada, não como a teoria de hoje.

## Os cinco estudos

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
H1). E o que falta, que é a parte própria desta pesquisa, é a
**estrutura** (as dependências, a massa do fecho) contra os tokens de **construir**, do pedido ao teste aprovado.

## A mesa de trays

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

## O passo guloso e a eficiência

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

**Eficiência e potência.** [P] / [D] Pedir `--subagents` é pedir mais potência.

$$
\eta_t = \frac{S_{t+1} - S_t}{E_t}, \qquad P_t = \frac{E_t}{T_t}
$$

## A ordem dos princípios

**A ordem.** [D] 2026-12-16 · "Reordena os princípios pelo peso. C1 mais pesado, CN menos pesado. Se tiver
empate, cria um critério novo pra desempatar." Os princípios vão do mais sustentado pela literatura ao
menos: primeiro os que têm fundamento clássico e estudos que medem o efeito, por último os de prática
consagrada sem estudo conferido. A ordem não entra em conta nenhuma; o único número que pesa é a solidez
de cada medida, logo abaixo.

**O desempate é a precedência** [P]: entre dois princípios igualmente sustentados, vem antes o que é
condição para tratar o outro com segurança, ou para medi-lo. Testar vem antes de mexer; saber onde o código
muda vem antes de escolher o que mexer; a causa vem antes do efeito; o histórico vem antes de tudo que se
mede nele.

| $w$ | Critério |
|:-:|---|
| ●●●●● 5 | o princípio e o limiar vêm da literatura, com estudos de mais de um grupo |
| ●●●●○ 4 | o princípio e o limiar vêm da literatura, de um estudo (hoje, nenhuma medida) |
| ●●●○○ 3 | o princípio vem da literatura; as faixas são nossas |
| ●●○○○ 2 | o princípio vem da literatura; a medida é um indício nosso, e fraco |
| ●○○○○ 1 | a medida e o limiar são do Flow |

**A solidez 5, a dos ciclos, é provisória.** Ela pede que o princípio e o limiar venham da literatura. Parnas (1972) foi
lido e sustenta o princípio; os estudos de ciclos em código real, ainda não (T11). A propagação valia 4 e desceu para 3 em
2026-12-27, quando o artigo dela foi lido: MacCormack et al. (2006) mediram 17,35% no Mozilla, 5,16% no Linux e 2,78% no
Mozilla redesenhado, e não dão nenhum corte entre bom e ruim. As faixas de 10% e 30% são nossas
([`data/2026-12-27-fontes-classicas.md`](data/2026-12-27-fontes-classicas.md)).

As referências de cada linha e a origem de cada limiar estão no `principles.md`. Um limiar nosso que os
dados contradigam muda lá, com a data e o porquê, nunca para melhorar a foto.

## A instrução como sinal mais ruído

**A instrução é sinal mais ruído.** O ruído tem duas fontes: a redundância $r_t$ ("dois prompts seguidos com
80% de overlap") e a contradição $v_t$ ("comandos contraditórios"). [P]

$$
I_t = i_t + \text{ruído}, \qquad q_t = 1 - r_t - v_t \in [0, 1]
$$

## A segunda moeda: a atenção do operador

**A segunda moeda.** [P] 2026-12-21 · O `manual` parece barato em tokens porque parte da conta é paga em atenção. O
custo de um passo tem as duas moedas, e sem o câmbio $\lambda$ "o modo mais rentável" não está definido:

$$
J_t = E_t + \lambda\, A_t
$$

$\lambda$ é de cada operador, e muda com o dia. Fica como parâmetro em aberto: o Flow ainda não mede $A_t$.

## O código ótimo e a qualidade dos testes

**O código é subótimo de dois jeitos.** [P] O código ótimo de um requisito é o que faz tudo o que ele diz com a menor
massa:

$$
\mathcal K^*(\mathcal R) = \arg\min_{\mathcal K \,\models\, \mathcal R} M(\mathcal K)
$$

O código que existe fica longe dele em duas direções. Na **função**: não faz o que o requisito diz; quem vê são os
testes. Na **estrutura**: faz, com mais massa do que precisava; quem vê são as medidas do canon, e a nota $Q_t$ é a
qualidade do código nesse sentido. A escada e os remédios agem na segunda; os testes, o verificador e a revisão hostil,
na primeira.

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

## A equação de uma parte só, e o Kalman

A primeira forma da energia, que hoje é a segunda parcela da (16):

[D] 2026-12-14 · A energia de um passo é trabalho: a força é a instrução, a massa é o fecho que ela obriga a
mover, e uma instrução ruidosa desperdiça força.

$$
E_t \approx k \, \frac{M_t \, \Delta_t}{q_t}
$$

[D] 2026-12-14 · "O flow é controle dinâmico": ele consolida um canon com o menor número de instruções,
maximizando a satisfação. "Se basearmos o flow no Kalman no primeiro momento faz muito sentido, é um método
já provado em muitos domínios."

## O tamanho do leap

**O tamanho do leap.** [P] 2026-12-21 · Um esboço, com três suposições: cada teste tem um custo fixo $\theta$; cada
feature custa $\bar e$ e sai errada por causa do pedido com chance $1 - q$; e um erro põe a perder uma fração $\varphi$
do que foi construído depois dele no mesmo leap, em média metade. Num leap de $n$ features, o custo a mais por feature
e o tamanho que o minimiza são

$$
\frac{\theta}{n} + (1 - q)\,\varphi\,\bar e\,\frac{n}{2} \quad\Rightarrow\quad n^* = \sqrt{\frac{2\,\theta}{(1 - q)\,\varphi\,\bar e}}
$$

Instrução mais clara, leap maior; teste mais caro, leap maior; features que dependem umas das outras ($\varphi$ alto),
leap menor. Nenhuma das constantes foi medida, e a chance $1 - q$ é uma aproximação forte: $q$ mede o ruído das notas, e
um pedido claro também pode estar errado (veja as ameaças).

## Os 13 primeiros lotes

**O que os primeiros lotes dizem da equação.** 2026-12-21 · Em 13 lotes, o tamanho da mudança explica a maior parte da
energia: a correlação dos logs é 0,87. A inclinação é 0,94, com erro padrão de 0,16 (de 0,59 a 1,29, a 95%); nos 10
primeiros lotes é 0,74, e sem os tokens dos agentes, 0,66 (de 0,34 a 0,98). Os agentes são 55% da energia, quase todos da
revisão hostil, que também cresce com o lote. A equação de uma parte só prevê 1 para $\Delta$. A de
duas partes, logo abaixo, prevê menos que 1, chegando perto de 1 nos lotes grandes: a entrada se paga mesmo quando se
escreve pouco. Com tudo somado, a faixa não separa as duas; sem os agentes, que é o caso
mais perto do "um agente só" da primeira, o 1 fica de fora por pouco, a favor das duas partes. São 13 lotes, e isso prova pouco: qualquer modelo em que mais linhas custam mais prevê algo parecido. O que distinguiria a equação é $M$
ou $q$ explicarem o que o tamanho não explica, e a massa e a qualidade não foram controladas. Um efeito de $q$ só pode ser procurado no que sobra, a energia por linha, que varia 8
vezes entre os lotes ([`data/2026-12-21-energia-dos-lotes.md`](data/2026-12-21-energia-dos-lotes.md)).

## O paralelo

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

## A variância do filtro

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

## A política dos três botões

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

## A convergência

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

## O passo do estado e o exemplo do placar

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
região saudável. Para ler, vira o contrário: a **proximidade do alvo** $\rho_t = 1 - D_t$, que vai de 0% na origem a 100% no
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

## A escada: a conta e as medições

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

## Os remédios: origem, retorno e o primeiro de cada projeto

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

## De onde sai cada medida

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

## As analogias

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

## As outras fontes

No estado de leitura de 2026-12-27; as que a teoria cita estão lá.

- Lehman, M. M. (1980). Programs, life cycles, and laws of software evolution. *Proceedings of the IEEE*.
  As leis da evolução de software. · a conferir (T11)
- Goel, A. L.; Okumoto, K. (1979). Um modelo de taxa de detecção de erros dependente do tempo, para
  confiabilidade de software. *IEEE Transactions on Reliability*. Crescimento de confiabilidade (H4). ·
  a conferir (T11)
- Kano, N. et al. (1984). Attractive quality and must-be quality. Satisfação e atributos de qualidade. ·
  a conferir (T11)
- ISO/IEC 25010. Modelos de qualidade de sistemas e software; satisfação como qualidade em uso. ·
  a conferir (T11)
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
- Stevens, W. P.; Myers, G. J.; Constantine, L. L. (1974). Structured design. *IBM Systems Journal*
  13(2). Acoplamento e coesão. · <https://doi.org/10.1147/sj.132.0115> · só os dados da publicação
- Zimmermann, T.; Zeller, A.; Weissgerber, P.; Diehl, S. (2005). Mining version histories to guide
  software changes. *IEEE Transactions on Software Engineering* 31(6). O que muda junto. ·
  <https://doi.org/10.1109/TSE.2005.72> · só os dados da publicação
- Inozemtseva, L.; Holmes, R. (2014). Coverage is not strongly correlated with test suite effectiveness.
  *ICSE*. A cobertura (C2). · <https://doi.org/10.1145/2568225.2568271> · lida em 2026-12-27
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
- Fowler, M. (2015). Beck Design Rules. O design simples. ·
  <https://martinfowler.com/bliki/BeckDesignRules.html> · lida
- Fowler, M. (2012). Test Pyramid. As camadas dos testes; a falha de um teste de cima aponta um teste que falta
  embaixo. · <https://martinfowler.com/bliki/TestPyramid.html> · lida em 2026-12-21
- Cohn, M. (2009). *Succeeding with Agile*. A pirâmide de automação de testes, que a página acima credita a ele. ·
  a conferir (T11)
- ISTQB. Os níveis de teste (componente, integração, sistema, aceitação). · a conferir (T11)
- Boehm, B. W. (1981). *Software Engineering Economics*. O erro de requisito custa mais quanto mais tarde é achado
  (H22). · a conferir (T11)
- Eberhardt, C. (2026). Ponytail? YAGNI! Scott Logic. A frase curta contra a skill. ·
  <https://blog.scottlogic.com/2026/06/16/ponytail-yagni-and-the-problem-with-prompt-benchmarks.html> ·
  lida
- JetBrains (2026). O teste do Ponytail com o Claude. ·
  <https://blog.jetbrains.com/ai/2026/07/ponytail-skill-claude-tested/> · a página recusou a leitura;
  a conferir (T11)
- GitClear (2025). AI Copilot Code Quality: 2025 look back at 12 months of data. Copiar sobe, mover cai. ·
  <https://www.gitclear.com/ai_assistant_code_quality_2025_research> · lida
- Cordeiro, J.; Noei, S.; Zou, Y. (2024). An empirical study on the code refactoring capability of large
  language models. Onde o modelo ganha da pessoa, e onde perde. · <https://arxiv.org/abs/2411.02320> ·
  lido o resumo
- Jimenez, C. E. et al. (2024). SWE-bench: can language models resolve real-world GitHub issues? *ICLR*.
  O desempenho cai com o contexto. · <https://arxiv.org/abs/2310.06770> · lida em parte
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
