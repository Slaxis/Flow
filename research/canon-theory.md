# Teoria do canon

O Flow visto como um controlador: o que ele tenta fazer, o que ele enxerga, como decide e o que ainda falta provar.
É o documento de trabalho do autor. A versão simples é a [folha](canon-theory-folha.html).

Como ler:

- Cada equação aparece uma vez e traz uma marca. **Roda:** o Flow faz essa conta, e o nome da função vem ao lado.
  **Desenho:** está decidida ou proposta, e nada a executa. **Hipótese:** precisa de dado.
- `[D]` é decisão do autor, com a data e as palavras dele. `[P]` é proposta do Claude. Códigos como F127 são itens do
  [plano](../docs/ROADMAP.md).
- ⏳ marca uma fonte que ainda não foi lida: o que se diz dela pode cair na leitura.
- O que saiu na reescrita de 2026-12-28 (contas, exemplos, analogias, correções) está nas [notas](canon-theory-notas.md).

## A ideia

> [D] 2026-12-14 · **Desenvolver software com um agente é um processo de controle: a partir de instruções ruidosas do
> operador, levar o canon a um estado que satisfaz, gastando o mínimo de energia.**

As cinco palavras principais:

| Palavra | O que é |
|---|---|
| **operador** | quem pede e testa |
| **canon** | os arquivos versionados que definem o sistema: o requisito, o código e os testes |
| **energia** | os tokens gastos para mudar o canon |
| **satisfação** | o que o operador diz quando testa na mão |
| **remédio** | a ação que conserta a estrutura do canon, sem mudar o que o operador vê |

E quatro do dia a dia: um **pack** é um grupo de features; um **lote** é o que se constrói de uma vez, uma ou mais features; a
**trilha** é a ordem em que elas serão feitas, e um **leap** é construir várias em seguida; o **effort** (baixo, médio, alto) é
quanta conferência cada lote recebe.

Existem dois jeitos de errar. O primeiro o operador vê: a feature não faz o que ele queria. O segundo ele não vê: a feature
funciona e o código fica mais difícil de mudar. Quem só olha para a satisfação aprova o segundo erro sem saber, e ele pode
encarecer tudo o que vem depois. Por isso o Flow tem dois laços, um para cada erro.

**A pergunta.** [D] 2026-12-13 · Um canon melhor barateia a mudança? **Aqui ela ainda não foi respondida.** Os instrumentos
rodam, e em 13 lotes o tamanho da mudança explica a maior parte da energia (a correlação dos logs é 0,87; foi uma leitura
exploratória, feita antes de haver hipótese). Em nenhum deles a massa do canon foi separada
do tamanho, e quase todo dado vem de um operador só.

**O que os outros mediram.** Cinco estudos chegam perto e, na média, apontam para o mesmo lado: código mais limpo custa
menos. Com agentes, o efeito vai de perto de zero a um terço, conforme a comparação. Num estudo de pares iguais na
arquitetura e diferentes na limpeza, foram 7 a 8% menos tokens (Trivedi e Schmitt 2026, que são de quem vende a ferramenta de limpeza). O um terço é de revisar,
não de construir, e some quando se desconta o tamanho dos arquivos, que é parte da massa; três dos cinco são com pessoas, não com agentes. Nenhum
variou a massa, tudo o que se lê para mexer, como fator controlado. A
parte própria desta pesquisa é essa: a **massa** contra os tokens de **construir**, do pedido ao teste aprovado pelo operador
([os cinco estudos](canon-theory-notas.md#os-cinco-estudos)).

## O estado

O estado do sistema tem três partes: a **intenção** do operador, que ninguém vê; o **canon**; e o **plano**, com o que falta,
o que está em andamento e o que espera o teste. O canon e o plano estão em arquivos. A intenção só se conhece pelo que
o operador pede e pelo que diz quando testa.

### O canon por dentro

[D] 2026-12-21 · "Eu estava olhando pro canon como quem olha pra um átomo, ignorando próton, elétrons e nêutrons. Os três
elementos do canon pra programação são: requisito, código, testes. [...] Existem relações direcionais dentro do canon, e
isso não pode ser mais ignorado."

![O canon por dentro: a intenção vira requisito, o agente traduz o requisito em código e em testes, os testes conferem o código, e o teste na mão compara o código com a intenção.](img/canon-dentro.svg)

Cada seta cheia é uma tradução, e cada tradução erra do seu jeito:

| A tradução | Quem faz | O erro | Quem o vê | O que age nele |
|---|---|---|---|---|
| intenção → requisito | o operador escreve, a triagem organiza | o requisito não diz o que se quer | só o teste na mão | esclarecer antes de construir; testar mais cedo |
| requisito → código | o agente | o código não faz o que o requisito diz | os testes, a revisão hostil e o verificador; por último, o teste na mão | mais verificação (o effort) |
| requisito → testes | o agente | o teste não cobra o que o requisito diz | a revisão hostil: cada bug dela traz o teste que faltava | testar o que existe |

Disso saem três consequências:

1. **Testes verdes com o operador insatisfeito: o erro está no requisito, ou num teste que faltava.** Os testes conferem o código contra o requisito,
   nunca contra a intenção. Por isso um release não fecha só com testes.
2. **Mais effort não conserta um pedido errado.** Constrói muito bem a coisa errada, e mais caro.
3. **Um erro de código que chega ao operador é uma fuga,** e toda fuga é um teste que faltava.

O código pode ser ruim de dois jeitos. Na **função**, não faz o que o requisito diz, e quem vê são os testes. Na
**estrutura**, faz, com mais massa do que precisava, e quem vê são as medidas do canon.

**As camadas dos testes.** [D] 2026-12-21 · "O mais importante [...] era visualizar como camadas de software, e acho que isso
sim é genérico." São quatro, de baixo para cima: **funcionalidade** (uma função), **componente** (um objeto),
**integração** (a conversa entre partes) e **serviço** (a chamada de quem usa). Em cima, o teste confere o requisito e
aguenta uma mudança de estrutura, mas não diz onde quebrou. Embaixo, aponta o lugar, mas quebra quando a estrutura se move.
A cobertura de hoje não distingue as camadas: um teste de serviço que atravessa tudo dá 100%. Medir por camada é o F129.

### O que faz um canon ser bom

Oito princípios, do mais sustentado pela literatura ao menos. São os axiomas da teoria, e os dados podem derrubá-los. A
versão completa, com a origem de cada limiar, é o [`principles.md`](../skills/canon/references/principles.md).

| | Princípio | O que o sustenta |
|---|---|---|
| C1 | as dependências apontam numa direção só | Parnas 1972 (o argumento é um exemplo, sem dados); a propagação medida em Mozilla e Linux (MacCormack et al. 2006); os ciclos em código real (Melton e Tempero 2007 ⏳) |
| C2 | os testes alcançam o que muda | prudência: em 7,3% das refatorações feitas por modelos, uma checagem estática achou um chamador possivelmente quebrado (Waseem et al. 2026) |
| C3 | as mudanças se concentram onde o código aguenta | Tornhill 2015 ⏳; Mo et al. 2015 ⏳; Gall et al. 1998 ⏳ |
| C4 | cada parte tem uma razão para mudar | McCabe 1976: o limite de 10 é dele, "reasonable, but not magical" |
| C5 | para mudar uma parte, lê-se pouco além dela | Parnas 1972; e o desempenho dos modelos cai com a entrada (Chroma 2025; Liu et al. 2023) |
| C6 | tudo o que define o sistema está versionado | prática universal |
| C7 | o requisito é explícito e consistente | prática consagrada, sem estudo conferido |
| C8 | o necessário, com o mínimo de tokens | Fowler 2015 (YAGNI); o código morto atrapalha a leitura (Romano et al. 2020 ⏳) |

Nenhuma fonte lida do C1 mede o custo de mudar com agentes. C3, C6 e C7 não têm medida que pese na nota.

**As dez medidas.** Cada uma tem uma zona e uma **solidez** $w$, de 1 a 5: o quanto a literatura sustenta o princípio e o
limiar dela. É o único peso da teoria. [D] 2026-12-16 · "Ordenar de mais sólida (comprovado pela literatura) e mais soft
(talvez as nossas custom)."

| $w$ | Medida | Princípio | 🟢 | 🔴 | O que mede |
|:-:|---|:-:|---|---|---|
| ●●●●● | ciclos | C1 | 0 | ≥ 1 | grupos de módulos que dependem uns dos outros em círculo |
| | módulos em ciclo | C1 | 0 | ≥ 1 | quantos módulos estão nesses círculos; aparece na tela e não entra na nota, porque é o mesmo fato |
| ●●●○○ | propagação | C1 | ≤ 10% | > 30% | que parte do repo uma mudança num módulo pode alcançar |
| | commits cruzados | C1 | ≤ 20% | > 50% | commits que mexem em mais de um pacote |
| | excesso de complexidade | C4 | ≤ 50 | > 300 | quanto as funções passam de 10 caminhos, somado |
| ●●○○○ | cobertura de testes | C2 | ≥ 80% | < 60% | módulos que algum teste alcança |
| | arquivos grandes | C5 | ≤ 5k | > 30k | quanto os arquivos passam de 4 mil tokens, somado |
| | código morto | C8 | 0 | > 5 | arquivos que nenhum outro usa |
| ●○○○○ | massa (mediana) | C5 | ≤ 10k | > 25k | o que se lê para mudar um arquivo típico |
| | massa (p90) | C5 | ≤ 25k | > 50k | o mesmo, para os arquivos mais caros |

A solidez 5 dos ciclos é provisória: Parnas foi lido, os estudos de ciclos em código real ainda não. As outras faixas são
nossas. Um limiar que os dados contradigam muda com a data e o porquê, nunca para melhorar a foto.

## Os laços

![Os dois laços: o do lote, dentro do laço do release. O teste na mão devolve a correção e move a intenção; o doctor lê as medidas e propõe remédios, que entram no plano.](img/dois-lacos.svg)

| | Laço da satisfação | Laço da saúde |
|---|---|---|
| Pergunta | é o que o operador queria? | o canon continua fácil de mudar? |
| Sensor | o operador, no teste na mão | as medidas do canon |
| Erro | a correção | a distância do verde |
| Quem estima | a triagem | o doctor |
| Quem age | as features | os remédios |
| Ritmo | cada teste | cada release |

**O laço de dentro é o do lote:** o plano diz o que falta, a política escolhe a ação, os agentes constroem, o canon muda.
Vários lotes compõem um release, e só então o operador testa e o doctor decide. O canon também é medido a cada lote, para a tela.

**A expansão não é erro.** [D] 2026-12-19 · "Aprovação, correção, expansão. São 3 cores, 3 emoções." Quando o operador vê o
que pediu e quer mais, foi a **referência** que andou. A correção volta como erro; a expansão entra no plano como um pedido
novo. Somar as duas faria o controle ler um alvo em movimento como um sistema defeituoso.

**O retrato fica fora dos laços.** A nota do canon, a satisfação e a proximidade do alvo mostram onde o projeto está, e não
decidem nada. Um número agregado convida a otimizar o número. Por isso a nota nunca entra no pedido que o agente recebe.

### Dentro de uma volta

Uma **volta** vai do pedido ao teste na mão. Tem um ou mais lotes, e um release fecha com uma ou mais voltas.

![Dentro de uma volta: pedido, triagem, plano, o sim do operador, construir, testes, revisão hostil e o teste na mão.](img/uma-volta.svg)

O operador aparece três vezes: no pedido, no sim ao plano e no teste. O modo decide quantas dessas paradas acontecem. No
`auto`, o sim é dado pelo Flow; o teste na mão continua sendo de uma pessoa: o operador, ou quem prova uma biblioteca.

**O parentesco.** Tratar o processo de software como um sistema com realimentação não é novo: um grupo de Purdue modelou
assim a fase de teste (Cangussu et al. ⏳). O que parece próprio daqui, a confirmar com a leitura: a planta é o código,
mudado por agentes, e não o processo; e a correção, que é erro, fica separada da expansão, que é a referência andando.

## A matemática

São três contadores, e nenhuma equação troca um pelo outro sem dizer: o **lote** $b$, o **release** $r$ e o **teste na mão**
$v$. Um release tem vários lotes e pode ter mais de um teste.

### Os símbolos

| Símbolo | O que é | Como se obtém |
|:-:|---|---|
| $b$, $r$, $v$ | lote, release, teste na mão | contados |
| $i$, $j$, $s$ | medida do canon, agente de um lote, tipo de token de um modelo | índices |
| $C$ | canon | os arquivos |
| $\mathcal R$, $\mathcal K$, $\mathcal T$ | requisito, código, testes | os arquivos, por tipo |
| $M$ | massa: o que se lê para mudar uma região $X$ | tokens, estimados por letras ÷ 4 |
| $g$ | um arquivo; $\lvert g\rvert$, o tamanho dele em tokens | idem |
| $\Delta$ | mudança: linhas postas e tiradas. Antes de $Q$, a diferença entre dois releases | o git |
| $m_i$, $m_i^+$, $m_i^-$ | valor da medida, limiar verde, limiar vermelho | medido; escolhidos |
| $w_i$ | solidez | escolhida, de 1 a 5 |
| $z_i$ | saúde da medida, de 0 a 1 | calculada |
| $Q$ | nota do canon | calculada |
| $\tilde u_i$, $u_i$ | urgência sem memória, urgência | calculadas |
| $a$, $x$, $c$ | notas do teste que aprovam, expandem, corrigem | a triagem |
| $S$, $\bar S$ | satisfação de um teste, satisfação dos três últimos | calculadas |
| $n$, $y$ | notas da triagem, fração delas sem ruído | a triagem |
| $q$ | qualidade da instrução neste repo | estimada |
| $\rho$ | proximidade do alvo | calculada |
| $E$ | energia de um lote | medida |
| $\tau_s$, $p_s$ | tokens gastos de um tipo, peso dele: o preço sobre o do token novo de entrada do mesmo modelo | medidos; tabela de preços |
| $F$, $L$ | features aprovadas do release, features que ele prometeu | à mão, por enquanto; o plano |
| $\bar E$ | energia por feature aprovada | à mão, por enquanto |
| $\kappa$, $k$ | custo de ler um token, custo de escrever uma linha carregando um token | a estimar |
| $\mu$, $N^\ast$ | parte da massa que um remédio tira, features na região tratada até ele se pagar | a estimar |
| $I^\ast$, $I$ | intenção, instrução | escondida; o pedido |
| $\mathcal B$ | as pilhas do plano | o plano |
| $\xi$, $A$ | estado, ação | em parte escondido; escolhida |
| $\hat\xi$ | a estimativa do estado | o ledger e o plano |
| $\mathcal H$ | região saudável | escolhida |
| $\Phi$, $\lambda$, $G$ | valor do estado, preço da energia, recompensa | desenho |

### O canon

**(1) As três partes** · roda · `reading.py:sizes`

$$
C = (\mathcal R,\ \mathcal K,\ \mathcal T)
$$

O que roda é a conta do tamanho por tipo de arquivo. Ela separa os documentos de requisito dos outros documentos; $\mathcal R$ é
aqui a soma dos dois.

**(2) A massa** · roda, por módulo · `code.py:module_measures`

$$
M(X) = \sum_{g \in \text{fecho}(X)} \lvert g\rvert
$$

O fecho de $X$ é ele mais tudo de que depende, direta ou indiretamente. O Flow calcula a massa de cada módulo e guarda a
mediana e o p90. A massa da região que um lote tocou, que é a que a equação (16) pede, ainda é desenho.

**(3) A mudança** · desenho, F127

$$
\Delta_b = \Delta_b^{\mathcal R} + \Delta_b^{\mathcal K} + \Delta_b^{\mathcal T}
$$

Hoje o ledger guarda só a soma.

**(4) A saúde de uma medida** · roda · `scoreboard.py:health`

$$
z_{i,r} = \min\left(1,\ \max\left(0,\ \frac{m_i^- - m_{i,r}}{m_i^- - m_i^+}\right)\right)
$$

Vale 1 do limiar verde para melhor, 0 do vermelho para pior, e anda em linha reta no meio. Quando os dois limiares são o
mesmo (ciclos), vale 1 no verde e 0 fora dele.

**(5) A nota do canon** · roda · `scoreboard.py:canon_score`

$$
Q_r = \frac{\sum_i w_i\, z_{i,r}}{\sum_i w_i}
$$

Uma medida sem valor fica fora da soma.

**(6) O rumo da nota** · roda · `scoreboard.py:quadrants`

$$
\Delta Q_r = Q_r - Q_{r-1}
$$

As duas notas são refeitas só com as medidas que os dois releases têm: uma medida nova não conta como piora. Uma variação
menor que 0,01 conta como parada.

### O doctor

**(7) A urgência, sem memória** · roda · `doctor.py:chart`

$$
\tilde u_{i,r} = w_i\,\min\left(1,\ 1 - z_{i,r} + 2\,\max(0,\ z_{i,r-1} - z_{i,r})\right)
$$

É o peso vezes a distância do verde que a medida teria dois releases à frente, se continuasse piorando no mesmo passo. Um
remédio leva um release para ser aplicado e outro para se confirmar. Aqui $r-1$ é o último release em que ela foi medida.

**(8) A urgência** · roda · `doctor.py:chart`

$$
u_{i,r} = \begin{cases} \tilde u_{i,r} & \text{se melhorou, ou se parou de piorar já perto do verde} \\ \max(\tilde u_{i,r},\ u_{i,r-1}) & \text{senão} \end{cases}
$$

É a memória: parar de piorar não basta, a medida precisa melhorar no número como a tela o mostra, já
arredondado. No primeiro release medido não há anterior, e a piora conta como zero. "Perto do verde" quer dizer
$w_i(1 - z_{i,r})$ abaixo do primeiro limiar da tabela. Quando a régua avisa que não
viu uma ligação, a cobertura e o código morto ficam sem urgência, porque só podem parecer piores do que são; as outras
mantêm o alerta.

O projeto está no nível da medida mais urgente:

| $\max_i u_i$ | Nível | O que o Flow faz |
|:-:|---|---|
| < 1 | ✅ quieto | nada |
| de 1 a 2 | 💊 aviso | mostra na tela do doctor |
| de 2 a 3 | ⚠️ hora do remédio | alerta em todo cabeçalho e pergunta antes de começar algo novo |
| 3 ou mais | 🛑 urgente | o mesmo, e o release só fecha com o sim explícito do operador |

Os limiares são escolha do projeto: mais cedo (0,5; 1,5; 2,5), padrão (1; 2; 3), mais tarde (1,5; 2,5; 3,5) ou desligado, que
deixa só o alerta. Sem uma escolha, quem decide é o effort. No `auto`, o Flow aplica o remédio sem perguntar, menos quando
o alerta vem de um valor antigo. Os limiares e o horizonte foram calibrados num repo só.

### O teste na mão

**(9) A satisfação** · roda · `satisfaction.py:score`

$$
S_v = \frac{a_v + x_v}{a_v + x_v + c_v}
$$

Só a correção derruba: o que veio errado, quebrado ou incomoda. Na dúvida entre as duas, a nota é correção. Os bugs que a revisão hostil achou e o operador aceitou como nota também contam em $c_v$. O que não
aprova, não expande e não corrige (uma pergunta, um item que já estava no plano) fica fora.

**(10) A satisfação agregada** · roda · `satisfaction.py:pooled`

$$
\bar S_r = \frac{\sum_v (a_v + x_v)}{\sum_v (a_v + x_v + c_v)}
$$

A soma é sobre os três últimos testes até o release $r$. Somar antes de dividir impede que um teste de uma nota pese como um
de sete. Um teste sem nenhuma nota que conte, só com perguntas, não ocupa vaga.

**(11) De onde vem a correção** · desenho, F128

$$
c_v = c_v^{\mathcal R} + c_v^{\mathcal K}
$$

Ela nasce no pedido ou na construção. As duas pedem consertos diferentes: esclarecer, ou verificar mais.

**(12) A qualidade da instrução** · roda · `satisfaction.py:instruction_quality`

$$
q_v = q_{v-1} + \frac{n_v}{n_v + 5}\,(y_v - q_{v-1}), \qquad q_0 = 0{,}3
$$

[D] 2026-12-20 · "Estamos medindo o q como um filtro dinâmico numa variável latente do repo." O ruído é a nota repetida, a
que se funde com outra e a que entra em conflito. Quanto mais notas na triagem, mais a estimativa anda. A nota sobre algo
que já existia e o operador não viu fica fora: a falha é do Flow. O $q$ é do repo, nunca da pessoa, e mede clareza: um
pedido claro também pode estar errado.

**(13) A proximidade do alvo** · roda · `scoreboard.py:quadrants`

$$
\rho_r = 1 - \sqrt{\frac{(1 - \bar S_r)^2 + (1 - Q_r)^2}{2}}
$$

Vai de 0 a 1, onde 1 é o operador satisfeito com um canon são. Com a mesma falta somada, um projeto desequilibrado fica mais
longe que um equilibrado. O **quadrante** cruza $\bar S_r$ (alta a partir de 0,5) com o rumo da nota:

| | a nota sobe | a nota parada | a nota cai |
|---|---|---|---|
| **satisfação alta** | ✅ saudável | 🟢 estável | ⚠️ dívida |
| **satisfação baixa** | 🔵 ruído | 💬 alinhar | 🔴 crítico |

O mais útil é a **dívida:** o operador aprova enquanto o canon piora, e ele não tem como ver isso no teste. Os nomes da linha
de baixo apontam para o pedido, e isso é um palpite: a origem de cada correção ainda não é medida.

### A energia

**(14) A energia medida** · roda · `energy.py:energy`

$$
E_b = \sum_s p_s\, \tau_s
$$

A unidade é um token novo de entrada do mesmo modelo. Nos pesos comuns, a saída vale 5, o cache escrito vale 1,25 ou 2 e o
cache lido vale 0,1 ou menos. Os agentes do lote entram na soma. A conversa antes do lote é guardada à parte.
**Um limite:** cada modelo entra na sua própria unidade, sem câmbio. Um milhão de tokens novos conta igual num modelo caro e
num barato, então $E$ só compara lotes feitos com o mesmo modelo. O F204 corrige.

**(15) A energia por feature aprovada** · desenho

$$
\bar E_r = \frac{1}{F_r} \sum_{b \in r} E_b
$$

O fechamento do release conta como um dos lotes. É o número que compara modos: um lote barato pode deixar a correção para o lote seguinte. Feita à mão em dois releases, deu
770 mil e 807 mil.

**(16) De onde vem a energia** · hipótese, H1 e H15

$$
E_b \approx \kappa \sum_j M_{b,j} + \frac{k}{q_v} \sum_j M_{b,j}\, \Delta_{b,j}
$$

Cada agente paga para ler a sua massa e paga de novo, a cada linha, para escrever carregando-a. Uma instrução ruidosa
encarece a escrita. Aqui $q_v$ é o do último teste antes do lote. A equação tem quatro alavancas:

| Alavanca | O que age nela |
|---|---|
| mais $q$ | a triagem, o esclarecimento, a dica de instrução |
| menos $\Delta$ | a feature pequena, a escada |
| menos $M$ | os remédios |
| menos $\kappa$ e $k$ | o modelo e as skills |

Dela sai uma previsão sobre agentes em paralelo: eles relêem o que é comum e deixam de carregar o que é dos outros, então só
compensam num canon modular ou numa mudança grande (H7). A fonte lida é contra: vários agentes gastam de 3 a 10 vezes mais
tokens (Anthropic 2026).

**(17) Quando o remédio se paga** · hipótese, H12

$$
N^\ast = \frac{E_{\text{rem}}}{\mu\, \bar E_r}
$$

$E_{\text{rem}}$ é a energia do pack do remédio, e só contam as features que passam pela região tratada. Se a energia for
proporcional à massa, um remédio que custa três features e corta 30% da massa se paga em dez. Se a massa pesar menos e o corte
poupar 7,5%, são quarenta. Num protótipo com menos que isso pela frente, não tratar é a escolha prudente.

### O controle

**(18) O estado** · desenho

$$
\xi_b = (I^\ast,\ C_b,\ \mathcal B_b)
$$

O Flow não conhece $\xi_b$ inteiro. Age pela **estimativa** $\hat\xi_r$, o que sabe dele a cada release: as medidas $m_i$, a
urgência $u_i$, a satisfação $\bar S$, a estimativa $q$ e as pilhas. Ela tem memória que o canon não tem: dois repos iguais podem
ter urgências diferentes, conforme o caminho.

**(19) A transição** · desenho

$$
C_{b+1} \sim \Pr(\,\cdot \mid C_b,\ I_b,\ A_b)
$$

A ação leva o canon ao seguinte, com acaso: o mesmo pedido, duas vezes, não dá o mesmo código. A lei não é conhecida.

**(20) A região saudável** · desenho

$$
\mathcal H = \left\lbrace\, \hat\xi_r :\ \bar S_r \ge 0{,}5 \ \text{ e } \ \max_i u_{i,r} \lt 2 \,\right\rbrace
$$

O operador está satisfeito e nenhum remédio está na hora. É uma região, e não um ponto: dentro dela, ficar parado é bom, e
ninguém persegue os últimos pontos da nota. O 2 acompanha o limiar que o projeto escolheu. O 0,5 é um piso baixo: aceita
metade das notas como correção. E falta uma condição que o Flow ainda não mede: nenhuma correção voltando de um teste para o
seguinte.

**(21) O objetivo** · desenho

$$
\min \sum_{b \in r} E_b \quad \text{até} \quad F_r = L_r \ \text{ e } \ \hat\xi_r \in \mathcal H
$$

[D] 2026-12-28 · Entregar o que está no release, terminar na região saudável e gastar o mínimo. As duas condições são
necessárias: só com a região, num projeto que já está nela, o melhor seria não construir nada; só com a entrega, valeria
entregar deixando o canon pior. Uma feature que o operador corta do release sai de $L_r$.

Fechar um release é outra regra, mais simples, e essa roda (`proof.py:approved`): o último teste da versão tem ao menos
uma aprovação e nenhuma correção ficou por construir. Numa biblioteca que nomeia quem a prova, vale também o ok de todos os
projetos que a usam, e um pedido deles segura o fechamento.

**(22) A recompensa** · desenho

$$
G_r = \frac{F_r}{L_r} + \Phi_r - \Phi_{r-1} - \lambda \sum_{b \in r} E_b, \qquad \Phi_r = \begin{cases} 1 & \text{dentro de } \mathcal H \\ \rho_r & \text{fora} \end{cases}
$$

É a parte do prometido que foi aprovada, mais o quanto o estado se aproximou, menos o que custou. Dentro da região ela para de crescer, para o Flow não gastar energia
atrás de nota. Somados os releases, os $\Phi$ do meio se cancelam: entre dois caminhos que saem do mesmo lugar, entregam os
mesmos releases e terminam na região, ganha o de menor energia, que é o objetivo (21). Construir só vale a pena se a energia do
release, vezes $\lambda$, custar menos que a entrega: é um limite para $\lambda$, quando ele for escolhido. A forma de $\Phi$ é [P], e $\lambda$ fica sem valor até o
experimento (T96); até lá as parcelas se guardam separadas. Falta nela a atenção do operador, que não é medida: do jeito que está, a recompensa favorece o modo que gasta o tempo dele.

## As ações

[D] 2026-12-27 · "O genérico é: ação (especializada). Então nos dois fluxos do Flow, a gente tem ações do operador e ações do
Flow." E: "estado, ação, recompensa. Um framework de reforço, integrado ao fluxo de controle."

**Do operador:** dizer o que quer, responder a um plano, testar na mão, calibrar (o modo, o effort, os limiares) e publicar.
Só a resposta ao plano pode ser delegada, no `auto`.

**Do Flow,** por setor. O **construtor**, o **revisor hostil** (tenta quebrar o que foi feito), o **verificador** (confere contra o
plano), o **batedor** (só lê e diz onde olhar) e o **laboratório** (examina o canon) são papéis que um agente pode assumir:

| Setor | As ações | Onde roda | Quem trabalha |
|---|---|---|---|
| Recepção | colher, triar, desdobrar, ordenar | `/roadmap`, `/test-notes` | o Flow; o batedor lê |
| Construção | planejar, construir, testar | `/feature`, `/leap` | o construtor; o batedor lê |
| Revisão | atacar o código, atacar uma pesquisa, conferir o plano contra o que saiu | `/hostile`, `--verify` | o revisor hostil, o verificador |
| Remédios | medir, diagnosticar, propor o tratamento | `/canon`, `/flow doctor` | o laboratório |
| Entrega | compor, abrir o PR, fechar, contar o que mudou | `/release`, `/pr` | o Flow |
| Comando | estimar o estado, escolher a próxima ação, recomendar | `/flow`, `/checklist` | só o Flow |

O Comando não é um setor como os outros: é a **política**, quem escolhe entre as ações deles. Hoje o Flow faz quase tudo
numa conversa só. A revisão hostil e o verificador já são agentes à parte; os outros papéis são desenho
([decisão 0024](../docs/decisions/0024-the-team-of-flow.md)).

### A política de hoje

São regras fixas, na ordem; a primeira que vale decide (`steps.py:_auto_step`):

1. Um PR está pronto → publicar, que é do operador.
2. Um release está pronto → pedir o teste, corrigir o que ele achou, ou fechar.
3. Uma feature está em andamento → terminar.
4. Um release tem um pack ainda sem features → parar, para o operador desdobrar.
5. Um remédio está na hora e o operador ainda não respondeu → chamar o doctor. Se só resta compor o que está pronto, compor
   vem antes.
6. Há um pedido de outro projeto → recebê-lo.
7. Há features no plano → construir o próximo pack. Não há → compor o release com o que está pronto.

Com uma trilha apontada (`/leap`), ela passa à frente do release pronto, mas não do remédio. No `auto` o Flow executa a regra;
no `semi`, espera o sim; no `manual`, só diz qual é.

O modo, o effort e o tamanho do leap são escolha do operador, e nada os recomenda ainda. Uma política para eles teria quatro
regras [P]: começar com leap curto e verificação ligada num repo novo; apertar e afrouxar em limiares diferentes, para não
trocar a cada teste; recomendar, nunca trocar sozinho; e ensinar antes de compensar, porque se a máquina cobre todo pedido
ruim, o operador nunca vê o custo dele.

### Prevenir: a escada

Antes de escrever, o agente desce sete perguntas e para na primeira que resolve. A ideia é do Ponytail, uma skill pública,
copiada, não instalada: assim ela muda junto com o Flow, e fica no registro.

| | O degrau | Se sim |
|:-:|---|---|
| 1 | Isto precisa existir? | se não precisa, não se escreve |
| 2 | Já existe neste código? | reusa |
| 3 | A biblioteca padrão faz? | usa |
| 4 | A plataforma faz? | usa |
| 5 | Uma dependência já instalada faz? | usa |
| 6 | Cabe numa linha? | uma linha |
| 7 | Só então | o mínimo que funciona |

Ela age sobre $\Delta$ agora e sobre $M$ depois: o que não se escreve ninguém precisa ler. Vem depois de ler o código, nunca
antes. O que o autor pediu nunca é cortado, nem validação, tratamento de erro, segurança ou acessibilidade. Se ela se paga é
a H11: numa medição do próprio autor da skill, uma frase curta poupou quase o mesmo custo, com menos segurança.

### Tratar: os remédios

[D] 2026-12-25 · "O flow é um controlador. Ele tem que dizer pro usuário que chegou a hora de usar um remédio, tal qual um
auxiliar de voo ajudaria o piloto. O piloto pode insistir em ir pra direção errada, e o flow vai seguir alertando."

São quatro remédios:

| | Medida | O que a zona ruim diz | O remédio |
|:-:|---|---|---|
| ●●●●● | ciclos, módulos em ciclo | duas partes não sabem qual vem antes | **modularizar** |
| ●●●○○ | propagação | uma mudança vaza para o repo todo | **modularizar** |
| | commits cruzados | o que muda junto mora separado | **modularizar** |
| | excesso de complexidade | uma função decide demais | **simplificar** |
| ●●○○○ | cobertura de testes | partes que nenhum teste alcança | **testar o que existe** |
| | arquivos grandes | um arquivo com mais de uma razão para mudar | **modularizar** |
| | código morto | arquivos que ninguém usa | **apagar** |
| ●○○○○ | massa | lê-se demais para mexer | **modularizar** |

O tratamento é a menor sequência que tira as medidas do alerta, a mais urgente primeiro, um remédio por release. As duas
medidas de massa pesam 1 e, no padrão, nunca chegam sozinhas à hora do remédio: um canon com a massa no vermelho e o resto
verde conta como saudável. É uma falha conhecida desta régua, porque a massa é o que a equação (16) cobra. Já aconteceu no
próprio Flow: da 0.3.3 à 0.3.22 a nota subiu 0,096, e a massa (p90) foi de 9,8 mil para 23,8 mil tokens.

**Modularizar é o domínio e depois a costura.** [D] "Um misto das duas coisas." Primeiro, quais são as partes do problema, que
é decisão do autor. Depois, como cada fronteira vira código. Por fim, mover aos poucos, com os testes verdes. Padrões sem
domínio só arrumam o lugar errado. [D] O remédio não depende da linguagem: parte do grafo e do histórico, não do código.

Cinco regras valem para todos:

| A regra | O que a sustenta |
|---|---|
| **1. Confirmar o diagnóstico no código antes de tratar.** | num estudo, 41 de 65 defeitos apontados por um detector de arquitetura, num projeto só, eram falsos (Dinu et al. 2026); no Flow, duas de três medidas vermelhas eram erro da régua |
| **2. A rede vem antes da cirurgia.** Com algum alerta e a cobertura no vermelho, testar o que existe é o primeiro remédio. | prudência, não achado |
| **3. O remédio propõe, não constrói.** Os itens entram no plano, e `/feature` constrói um por vez. | em refatorações de vários arquivos, agentes resolvem 22% das tarefas e uma pessoa, 87% (Gautam et al. 2025) |
| **4. Conservador.** Passos pequenos; nada de "já que estou aqui". | no estudo da regra 1, o agente mais agressivo criou 140 defeitos novos |
| **5. Só conta se a medida mexer.** Se não mexeu, volta ao diagnóstico. | mesmo quando refatorar era a intenção, o ganho nas medidas foi pequeno (Horikawa et al. 2025) |

### Aprender

O reforço pede guardar cada volta como estado, ação e recompensa, comparar e escolher melhor. O que está no caminho:

- **A recompensa chega tarde.** A energia se sabe no lote; a satisfação, só no teste do release. Não há regra para reparti-la
  entre os lotes.
- **Os dados são poucos:** 41 lotes com energia medida até 2026-12-28, um operador, um repo.
- **Experimentar custa um ciclo do operador.** Tentar de propósito uma ação pior não é de graça.
- **A recompensa usa as medidas que as ações movem,** e isso convida a ganhar o número em vez do projeto.

Por isso a ordem [P]: guardar cada volta (F192); recomendar por regras, como o doctor já faz; comparar o recomendado com o
escolhido, no experimento (T96); e só então aprender, pelas escolhas pequenas que se repetem muito. A política ótima seria
a de maior recompensa esperada. **O Flow não afirma tê-la:** o que se pode dizer é "a melhor vista até aqui".

## Hipóteses

Todas são [P], por testar e à espera do sim do autor: H1 a H8 de 2026-12-14, H9 a H14 de 12-16 a 12-19, H15 a H22 de 12-21. H15 a H17 nasceram dos 13 primeiros lotes, então só lotes novos as testam. Os números não mudam: uma
hipótese que cai fica, marcada.

**Sobre a energia**

- **H1** Mais massa, mais energia por feature aprovada, descontados o tamanho da mudança e a época do projeto. A equação (16)
  prevê que 30% menos massa dá 30% menos energia, com o resto parado. É uma previsão forte: com o dobro da massa e a energia
  igual, ela cai. A rival é um efeito de poucos por cento, e separar esse de zero pede dezenas de rodadas por
  lado. *Mede:* $\bar E_r$ contra $M$ e $\Delta$; e a mesma tarefa em dois
  canons (T12), o único jeito de segurar o tamanho dela.
- **H3** Num arquivo que muda muito e é grande, a mesma ideia pede mais linhas. *Mede:* os hotspots do canon contra as linhas
  do ledger por item.
- **H7** A diferença de energia entre construir em paralelo e em série cai quanto mais modular o canon. *Mede:* a energia da
  mesma tarefa dos dois jeitos (T12), contra a massa e a propagação. O ledger guarda a soma dos agentes, não a de cada um.
- **H15** Descontado o tamanho, a instrução clara barateia. *Mede:* o que sobra da reta de $\log E_b$ contra $\log \Delta_b$,
  contra $q_v$, separado por modo e effort. É contra ela um resto que não anda com $q$.
- **H16** O melhor tamanho do leap cresce com $q$: com pedido claro, um leap longo gasta menos até fechar; com pedido
  ruidoso, um curto. *Mede:* $\bar E_r$ por tamanho do leap e faixa de $q_v$.
- **H22** O erro no requisito é o mais caro, porque leva junto o código e os testes escritos sobre ele. A literatura não é
  unânime: Menzies et al. (2016) não acharam, em 171 projetos, que resolver mais tarde custe mais. *Mede:* a energia dos lotes
  de correção, pela origem (F128).

**Sobre a satisfação**

- **H2** Menos cobertura de testes, mais correção. *Mede:* a cobertura do canon contra $c_v$. A massa pode fazer o mesmo, porque
  um modelo erra mais com mais contexto: a (16) não conta esse segundo caminho, e nenhuma hipótese o testa ainda.
- **H4** A satisfação converge: a correção cai e $S_v$ sobe e satura; a expansão pode continuar. Rodar em círculos é a mesma
  área voltando em testes seguidos. *Mede:* $S_v$, $c_v$ e as áreas das notas.
- **H5** As instruções de um repo melhoram com o uso. *Mede:* a fração crua $y_v$ por período, nunca $q_v$, que começa baixa e
  sobe sozinha.
- **H9** A solidez prediz: uma medida de peso 5 em zona ruim antecipa a correção melhor que uma de peso 1. Se for o contrário,
  o dado corrige o peso. *Mede:* $z_{i,r}$ contra a correção seguinte, em vários projetos.
- **H18** O plano que muda antes do sim antecipa a correção. *Mede:* quantas vezes o plano mudou (ainda sem medida) contra
  $c_v$.

**Sobre os instrumentos**

- **H6** As skills podem encolher sem perder eficiência, até um tamanho mínimo. *Mede:* o tamanho delas e a mesma tarefa com
  cada versão (T12).
- **H8** O verificador se paga: gasta menos do que a queda da correção poupa. *Mede:* a energia dele contra $c_v$ e $\bar E_r$.
- **H10** A escada baixa as linhas sem baixar a satisfação, e a massa cresce menos. *Mede:* as linhas por item antes e depois dela; $S_v$.
- **H11** Cada degrau se paga e ganha da frase mais curta que diz o mesmo. *Mede:* a mesma tarefa com a escada, com a frase
  curta e sem nada (T12).
- **H12** O remédio se paga em $N^\ast$ features. *Mede:* a energia do pack e a das features seguintes na região tratada; a
  massa dela antes e depois.
- **H13** O remédio escolhido pela urgência acerta: a medida melhora no release seguinte e $\bar S_r$ não cai. *Mede:* o canon
  dos releases, por remédio aplicado.
- **H14** O doctor funciona como controle: o remédio aceito tira a medida do alerta em menos releases que o recusado, e fora
  da região $\rho_r$ sobe até entrar. É contra ela o alerta que passa sozinho no mesmo tempo. Quem aceita não é sorteado, então
  isso mostra associação, não causa. *Mede:* os episódios de alerta e a resposta a cada um.
- **H17** Descontados o tamanho e o arquivo já atacado, o retorno da revisão hostil não depende de $q$: ela acha erro da máquina, não do pedido. *Mede:* os bugs por token
  de revisão contra $q_v$.

**Sobre os testes**

- **H19** Mais módulos em que um teste entra direto, menos fugas; a correção de requisito não muda. *Mede:* a origem de cada
  correção (F128) e os bugs por lote contra a entrada por camada (F129).
- **H20** Um módulo em que um teste entra direto tem menos fugas que um só atravessado por testes de cima. É contra ela a
  mesma taxa nos dois grupos. *Mede:* os bugs da
  revisão hostil por arquivo contra ter um teste direto.
- **H21** Os testes de serviço aguentam um remédio melhor que os de funcionalidade. *Mede:* as linhas de teste
  refeitas por linha de código movida, por camada.

### Ameaças à validade

| A ameaça | O que se faz com ela |
|---|---|
| **Um operador só,** que também testa e conhece a teoria | outros testadores; o T96 é nos repos do autor, e diz isso |
| **Poucos pontos:** um por release | nenhuma hipótese tem ainda tamanho de amostra nem regra de parada; o T96 os escreve antes de medir |
| **A satisfação não é o valor entregue:** um release pequeno com um "ok" vale 1 | as contagens cruas vão ao lado |
| **O Flow julga a si mesmo:** o agente que constrói é o que separa as notas e diz o que é ruído | o autor lê cada tipo no relatório e pode trocar |
| **A origem de uma correção é cômoda:** "o pedido não dizia isso" | na dúvida, é de código |
| **$q$ mede clareza, e a (16) a usa como acerto** | só a origem de cada correção diz se as duas andam juntas |
| **O requisito não tem medida própria** | um requisito velho ou contraditório conta como bom |
| **O modo caro fica com o momento ruim:** se a verificação sobe quando $q$ cai, comparar modos engana | a mesma tarefa em dois modos (T12) |
| **A régua erra,** e o placar sobre ela manda tratar o que está são | a regra 1 dos remédios; o aviso do que a régua não viu |
| **A nota vira meta** (Goodhart 1975 ⏳) | ela não entra no pedido, e os limiares são congelados antes de medir |
| **Pesos e limiares são nossos** | a H9 |
| **Medidas que contam quase o mesmo:** as duas massas e a propagação medem alcance | "ciclos" e "módulos em ciclo" já contam uma vez só; estas ainda não |
| **O remédio se prova com a régua que o chamou** | a energia das features seguintes (H12) |
| **A complexidade conta o que McCabe perdoa,** um `case` grande de casos independentes | ler a função antes de tratar |
| **A revisão hostil só acha onde ataca** | um arquivo nunca atacado parece sem fugas; o registro diz quais foram |
| **A camada pelo grafo é aproximada:** um teste que roda o programa por fora entra pelo serviço mesmo quando confere uma regra pequena, e é o caso de boa parte da suíte do Flow | H19 a H21 só valem depois de conferir a camada lendo os testes |
| **A máquina muda:** modelo e versão do Flow variam | os dois ficam em cada linha do ledger |
| **Tokens do canon são estimados,** letras ÷ 4 | serve para comparar o repo com ele mesmo |

## As fontes

As que este texto cita. "Lida" quer dizer que a página foi aberta; "só os dados da publicação", que o título, os autores e o
veículo foram conferidos e o texto não. As outras estão nas [notas](canon-theory-notas.md#as-outras-fontes).

- Trivedi, P.; Schmitt, O. (2026). Does code cleanliness affect coding agents? A controlled minimal-pair study. O estudo mais
  próximo da H1. · <https://arxiv.org/abs/2605.20049> · lidos o resumo e trechos em 2026-12-27
- Anthropic (2026). Building multi-agent systems: when and how to use them. O custo de vários agentes (H7). ·
  <https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them> · lida em 2026-12-25
- MacCormack, A.; Rusnak, J.; Baldwin, C. (2006). Exploring the structure of complex software designs: an
  empirical study of open source and proprietary code. *Management Science* 52(7). A propagação (C1). ·
  <https://doi.org/10.1287/mnsc.1060.0552> · lida em 2026-12-27, na versão de trabalho (HBS 05-016)
- Parnas, D. L. (1972). On the criteria to be used in decomposing systems into modules. *Communications
  of the ACM* 15(12). Onde cortar um módulo (modularizar). · <https://doi.org/10.1145/361598.361623> ·
  lida em 2026-12-27
- McCabe, T. J. (1976). A complexity measure. *IEEE Transactions on Software Engineering* SE-2(4). A
  complexidade (C4). · <https://doi.org/10.1109/TSE.1976.233837> · lida em 2026-12-27
- Gall, H.; Hajek, K.; Jazayeri, M. (1998). Detection of logical coupling based on product release
  history. *ICSM*. Os commits cruzados (C1). · <https://doi.org/10.1109/ICSM.1998.738508> · só os dados
  da publicação
- Melton, H.; Tempero, E. (2007). An empirical study of cycles among classes in Java. *Empirical Software
  Engineering* 12(4). Os ciclos. · <https://doi.org/10.1007/s10664-006-9033-1> · só os dados da
  publicação
- Romano, S.; Vendome, C.; Scanniello, G.; Poshyvanyk, D. (2020). A multi-study investigation into dead
  code. *IEEE Transactions on Software Engineering* 46(1). O código morto (C8). ·
  <https://doi.org/10.1109/TSE.2018.2842781> · só os dados da publicação
- Mo, R.; Cai, Y.; Kazman, R.; Xiao, L. (2015). Hotspot patterns: the formal definition and automatic
  detection of architecture smells. *WICSA*. Defeitos de arquitetura. ·
  <https://doi.org/10.1109/WICSA.2015.12> · só os dados da publicação
- Tornhill, A. (2015). *Your Code as a Crime Scene*. Hotspots (C3, H3). · a conferir (T11)
- Fowler, M. (2015). Yagni. O primeiro degrau da escada. · <https://martinfowler.com/bliki/Yagni.html> ·
  lida
- Menzies, T. et al. (2016). Are delayed issues harder to resolve? Em 171 projetos, "no evidence for the delayed issue
  effect": contra a H22. · <https://arxiv.org/abs/1609.04886> · lido o resumo em 2026-12-27
- Cangussu, J.; DeCarlo, R.; Mathur, A.; Miller, S. *Feedback Control of Software Processes*, Purdue. O processo de
  software como uma planta com controle por realimentação, com um modelo de variáveis de estado da fase de teste: o
  parente mais próximo do Flow como controle. Os artigos ainda não foram lidos (T11). ·
  <https://www.cs.purdue.edu/homes/apm/publications/feedback-control/feedback-control.html> · lida a página em 2026-12-27
- Ponytail (2026), versão 4.10.2, licença MIT. A escada. ·
  <https://cdn.jsdelivr.net/npm/@dietrichgebert/ponytail@4.10.2/README.md> · lida
- Dinu, I. G.; Mihăescu, M. C.; Rebedea, T. (2026). SmellBench: evaluating LLM agents on architectural
  code smell repair. Agentes consertando arquitetura (as regras 1 e 4). ·
  <https://arxiv.org/abs/2605.07001> · lidos o resumo e a primeira metade
- Gautam, D. et al. (2025). RefactorBench: evaluating stateful reasoning in language agents through code.
  *ICLR*. Refatorações grandes (a regra 3). · <https://arxiv.org/abs/2503.07832> · lida
- Horikawa, K. et al. (2025). Agentic refactoring: an empirical study of AI coding agents. *ACM TOSEM*.
  O que os agentes refatoram, nos commits com essa intenção declarada (a regra 5). · <https://arxiv.org/abs/2511.04824> · lido o resumo
- Waseem, M.; Ahmad, A.; Abrahamsson, P. (2026). When LLM-generated refactorings ripple. O risco de
  quebrar quem chama (a regra 2). · <https://arxiv.org/abs/2610.24790> · lidos o resumo e trechos
- Liu, N. F. et al. (2023). Lost in the middle: how language models use long contexts. *TACL*. ·
  <https://arxiv.org/abs/2307.03172> · lido o resumo
- Chroma (2025). Context rot: how increasing input tokens impacts LLM performance. ·
  <https://www.trychroma.com/research/context-rot> · lida
- Goodhart, C. (1975). A medida que vira meta deixa de medir. O cuidado com a nota. · a conferir (T11)
