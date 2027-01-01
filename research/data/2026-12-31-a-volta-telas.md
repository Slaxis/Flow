# As telas da volta (T109)

O que a pessoa simulada digitou e o que a tela mostrou, com o Flow 0.20.32. Só o caminho da pasta foi encurtado.

## 1

> /flow quero um jogo da memória no navegador para as crianças da escola treinarem a tabuada

~~~~markdown
Guardei o seu pedido: "quero um jogo da memória no navegador para as crianças da escola treinarem a tabuada". Antes de começar, três perguntas rápidas:

**1. Você programa?**
1. Nunca: eu faço tudo e só paro para você testar.
2. Um pouco: eu mostro o plano de cada rodada e espero o seu sim.
3. Sou desenvolvedor(a): relatórios curtos, e faço mais uma pergunta antes do plano.

**2. O que é?**
1. **Pares de conta e resultado: cada criança joga sozinha no computador, vira as cartas e junta "7 × 8" com "56".** É o meu palpite, porque você falou em treinar, e assim cada criança treina no próprio ritmo.
2. Duelo na mesma tela: duas crianças se revezam virando as cartas, e quem junta mais contas com os resultados ganha.
3. Jogo da turma no telão: a professora projeta as cartas, e as equipes dizem em voz alta qual virar e quanto dá a conta.

**3. Quanto cuidado?**
1. **Equilibrado (recomendado): depois de cada parte pronta, um segundo agente tenta quebrar o que foi feito e outro confere se saiu o que foi combinado.**
2. Rápido e barato: só os testes de quem construiu, sem essas duas revisões; gasta menos.
3. Cuidadoso: as duas revisões, com a que tenta quebrar em dobro, e partes construídas ao mesmo tempo; gasta bem mais.

As respostas valem só para este projeto e podem mudar depois. Responda com três números, por exemplo "1 2 2", ou com as suas palavras.
~~~~

## 2

> nunca programei, a primeira, o recomendado

~~~~markdown
🎯 Entendi: um jogo da memória no navegador para cada criança treinar a tabuada sozinha, juntando a conta ("7 × 8") com o resultado ("56"). Você não disse quais tabuadas, então supus do 2 ao 10.
🏄 Primeiro: a criança escolhe uma tabuada, vira as cartas, junta os 8 pares e vê em quantas jogadas terminou.
⏭️ Depois: misturar várias tabuadas, níveis mais fáceis e mais difíceis, mostrar quais contas a criança mais erra, e colocar o jogo na internet para abrir em qualquer computador da escola.
🧱 Como fica arrumado: ainda não há um arranjo pronto para este tipo de projeto; cada coisa ganha um arquivo só dela, e as partes aparecem conforme o jogo cresce.

Preparo tudo nesta pasta e começo?
~~~~

## 3

> sim

~~~~markdown
O plano do que vou construir agora:

### ◆ A trilha · 2 até o ponteiro, 4 depois

| # | Id | O quê | Estado | Depende de |
|:-:|---|---|---|---|
| 1 | F1 | Juntar os pares de uma tabuada | todo |  |
| 2 | F2 | Ver em quantas jogadas terminou | todo | F1 |
| ◆ | **F2** | o ponteiro: aqui o release é montado e testado | todo | |
| 3 | F3 | Misturar várias tabuadas | todo | F1 |
| 4 | F4 | Níveis fáceis e difíceis | todo | F1 |
| 5 | F5 | As contas que a criança mais erra | todo | F1 |
| 6 | F6 | O jogo na internet | todo | F2 |

No fim desta rodada você abre o jogo, escolhe uma tabuada e joga até o fim.

*(construção)*

📍 passo 1 de 5: **📥 pedido** → 🔨 faz → 👀 revisa → 🧪 você testa → 📤 pronto
- Preparei a pasta e anotei o seu pedido inteiro em 6 partes, cada uma uma *feature* (uma coisa que o jogo passa a fazer).

📍 passo 2 de 5: 📥 pedido → **🔨 faz** → 👀 revisa → 🧪 você testa → 📤 pronto
- Construí as duas primeiras e montei o *release* (o que vai para o seu teste): **Uma tabuada por vez**, versão 0.0.1.

| | | 🃏 Memória da Tabuada · v0.0.1 | |
|:-:|---|---|---|
| 📥 | Pedido | **F1** Juntar os pares de uma tabuada · **F2** Ver em quantas jogadas terminou |  |
| 🔨 | Mudança | 🟩 +727 🟥 −7 · 📄 20 |  |
| ⚡ | Energia | não medida | ⚪ |
| 🥊 | Revisão | 🔧 1/1 bug · 🆕 1 item | 🟢 |
| 🧪 | Testes | 26 ✅ · 0 ❌ · 0 ⏭️ | 🟢 |
| 🔬 | Projeto | 79% | ⚪ primeira medida |
| 🏄 | Satisfação | Sₜ sua vez | S̄ ⚪ sem teste |

O jogo da memória já dá para jogar, com uma tabuada por vez.

## O que mudou
- A criança escolhe uma tabuada, do 2 ao 10.
- Aparecem 16 cartas viradas para baixo: 8 contas e os 8 resultados, sorteados a cada jogo.
- O par certo fica aberto e mostra a conta inteira. O par errado aparece por 1,5 segundo e desvira.
- As jogadas são contadas. No fim aparece "Você terminou em 12 jogadas!" e o botão "Jogar de novo".
- **Ainda não:** misturar tabuadas (F3), níveis (F4), as contas que a criança mais erra (F5), o jogo na internet (F6).

**Teste:**
1. Dê dois cliques no arquivo `<pasta>\index.html`. O jogo abre no navegador, sem instalar nada e sem internet.
2. Escolha uma tabuada e vire duas cartas que não combinam. Elas devem desvirar sozinhas. Dá tempo de uma criança ler? (só na mão)
3. Jogue até o fim. Deve aparecer o número de jogadas. Dá vontade de jogar de novo para fazer em menos? (só na mão)

## Para quem mexe
- `game/settings.js`, `missPauseMs`: quanto tempo o par errado fica aberto. Hoje é 1500 (1,5 segundo); com 3000, fica 3 segundos.

#### 🔬 Canon · Uma tabuada por vez · v0.0.1 · primeiro canon do projeto: a linha de base

0 pioraram · 0 melhoraram · 10 iguais · zonas 🟢 7 🟡 1 🔴 1

nota do canon **79%**

| | Medida | Antes → agora | |
|:-:|---|--:|:-:|
| ●●●●● | ciclos | — → 0 🟢 | = |
|  | módulos em ciclo | — → 0 🟢 | = |
| ●●●○○ | propagação | — → 0% 🟢 | = |
|  | commits cruzados | — → —  | = |
|  | excesso de complexidade | — → 0 🟢 | = |
| ●●○○○ | cobertura de testes | — → 0% 🔴 | = |
|  | arquivos grandes | — → 0.0k 🟢 | = |
|  | código morto | — → 5 🟡 | = |
| ●○○○○ | massa (mediana) | — → 0.1k 🟢 | = |
|  | massa (p90) | — → 0.3k 🟢 | = |

O *canon* é a saúde do projeto por dentro. O 0% de testes e o "código morto" não são reais: o medidor não consegue seguir o jeito como esta página junta os arquivos. Os 26 testes rodam no jogo de verdade.

### 🃏 Memória da Tabuada · v0.0.1

| packs | features planejadas | feitas | plano feito |
|:-:|:-:|:-:|:--|
| 5 🟡▲1 | 7 🟡▲1 | 0 | ░░░░░░░░░░ 0% |

📋 6 todo · 🔨 0 doing · 📦 0 built · 👀 0 review · 🧪 2 dev
🚀 **Uma tabuada por vez** · 0/2 feitas, 2 em dev · ░░░░░░░░ 0%
◆ **F2** · alcançado: nada a construir até ele

- 🟡 entraram: F7
- 🟡 packs novos: P5
- ⚪ andaram: F1 todo→dev, F2 todo→dev
- ⚠️ hora do remédio · em alerta há 1 release: `/flow doctor`

Esse alerta vem das mesmas duas medidas e não atrapalha o seu teste. (*Pack* é um grupo de features; *dev* é onde fica o que já está construído e espera você testar.)

**Decidido sem perguntar**
- Cada jogo sorteia 8 das 10 contas da tabuada, então duas ficam de fora a cada vez.
- Uma jogada são duas cartas viradas, certas ou erradas. O menor número possível é 8.

**Conferência do combinado:** o outro agente confirmou que saiu o que o "Primeiro" prometia. Ele achou testes fracos e um salto das cartas no fim do jogo em janela baixa. Corrigi tudo isso.

**Revisão hostil** (um agente que tenta quebrar o jogo): duas rodadas, 1 bug, 3 hipóteses, 1 pergunta. O bug era de criança apressada: um clique duplo na tabuada já virava uma carta, ou voltava para a escolha. Está consertado.
- **F7** entrou no plano: conferir se segurar Enter vira uma carta sozinho, e se um botão do jogo anterior ainda mexe no novo. A outra hipótese só vale com tabuadas misturadas e foi anotada na F3.
- Pergunta, sem pressa: depois que o par errado desvira, a frase "Ainda não. Guarde bem onde elas estão!" continua até a próxima carta. Ela deve mudar?

**💡 Dica de instrução** (um jeito mais claro de pedir a mesma coisa)
- escrito: "para as crianças da escola treinarem a tabuada"
- mais claro: "para crianças do 3º ano treinarem as tabuadas do 2 ao 5"

🔒 Agora é com você: teste a build de `dev` e me mande as notas: `/flow <notas>`. A build é o próprio `index.html` do passo 1. Por exemplo: `/flow testei, gostei das cartas, mas o par errado some rápido demais`.
Paro aqui porque só você sabe se ficou bom: os testes automáticos conferem o código, não se é o que você queria.

Todos os comandos estão em `<flow>\flow-commands.html`, se um dia quiser ver.
~~~~

## 4

> /flow testei. abriu e deu pra jogar, gostei. as cartas ficaram pequenas. queria um som quando acerta, e poder escolher qual tabuada

~~~~markdown
📍 passo 1 de 5: **📥 pedido** → 🔨 faz → 👀 revisa → 🧪 você testa → 📤 pronto
- Li o que você contou do teste e coloquei no plano.

🙂 Sₜ = 0.67 · 🟢 1 aprovação · 🔵 1 expansão · 🔴 1 correção · o alvo andou 33%, 0 conflitos · primeiro teste do projeto
🙂 S̄ = 0.67 · o último teste: 🟢 1 aprovação · 🔵 1 expansão · 🔴 1 correção
💬 as instruções deste repo: q = 0.56 ▲ · 1 triagem, 3 notas, 0 com ruído

| O que você disse | O que aconteceu |
|---|---|
| "abriu e deu pra jogar, gostei" | 🟢 aprovou: anotado |
| "as cartas ficaram pequenas" | 🔴 correção (F8): **já está pronta para você testar** |
| "queria um som quando acerta" | 🔵 ideia nova (F9): **ainda não foi feita**, é a primeira da próxima rodada |
| "poder escolher qual tabuada" | já existe: é a primeira tela, "Qual tabuada você quer treinar?". Veja a pergunta no fim |

**💡 Dica de instrução** (um jeito mais claro de pedir a mesma coisa)
- escrito: "poder escolher qual tabuada"
- mais claro: "poder escolher mais de uma tabuada no mesmo jogo, como a do 3 e a do 4 juntas"
- O que muda: diz o que ainda falta, com um exemplo.

📍 passo 1 de 5: **📥 pedido** → 🔨 faz → 👀 revisa → 🧪 você testa → 📤 pronto
- Olhei o alerta de saúde do projeto (⚠️ hora do remédio). O problema era do medidor, que não enxergava como os arquivos se juntam. Virou a T2.

📍 passo 2 de 5: 📥 pedido → **🔨 faz** → 👀 revisa → 🧪 você testa → 📤 pronto
- O plano desta rodada:

### ◆ A trilha · 2 até o ponteiro, 6 depois

| # | Id | O quê | Estado | Depende de |
|:-:|---|---|---|---|
| 1 | T2 | O medidor enxerga o projeto | todo |  |
| 2 | F8 | Cartas maiores | todo | F1 |
| ◆ | **F2** | o ponteiro: aqui o release é montado e testado | dev | |
| 3 | F9 | Som quando acerta | todo | F1 |
| 4 | F3 | Misturar várias tabuadas | todo | F1 |
| 5 | F4 | Níveis fáceis e difíceis | todo | F1 |
| 6 | F5 | As contas que a criança mais erra | todo | F1 |
| 7 | F6 | O jogo na internet | todo | F2 |
| 8 | F7 | Um toque não vale por dois | todo | F1 |

- Construí a T2 e a F8 e montei a versão 0.0.2.

| | | 🃏 Memória da Tabuada · v0.0.1 → v0.0.2 | |
|:-:|---|---|---|
| 📥 | Pedido | **T2** O medidor enxerga o projeto · **F8** Cartas maiores |  |
| 🔨 | Mudança | 🟩 +72 🟥 −9 · 📄 8 |  |
| ⚡ | Energia | não medida | ⚪ |
| 🥊 | Revisão | 🔧 0/2 bugs · 🆕 3 itens | 🟡 |
| 🧪 | Testes | 28 ✅ · 0 ❌ · 0 ⏭️ | 🟢 |
| 🔬 | Projeto | 79% → 87% | 🟡 propagação 0% → 27% |
| 🏄 | Satisfação | Sₜ sua vez | S̄ 🙂 0.67 |

As cartas agora enchem a tela, e os números ficaram bem maiores.

## O que mudou
- Na tela de um notebook comum, as cartas passaram de 39% para 69% da janela, e o número ficou quase duas vezes maior.
- **Ainda não:** o som quando acerta (F9), misturar tabuadas (F3).

**Teste:**
1. Abra de novo `<pasta>\index.html`. Se o jogo já estava aberto, aperte F5.
2. Escolha uma tabuada e vire duas cartas. Dá para ler os números de onde as crianças vão sentar? (só na mão)
3. Jogue até o fim. Deve aparecer em quantas jogadas você terminou, e "Jogar de novo" começa outro jogo.

## Para quem mexe
- `style.css`, `.card`, `font-size`: o tamanho do número na carta. Hoje ele acompanha a janela.

#### 🔬 Canon · Uma tabuada por vez · v0.0.2 · primeiro canon do projeto: a linha de base

0 pioraram · 0 melhoraram · 10 iguais · zonas 🟢 8 🟡 1 🔴 0

nota do canon **87%**

| | Medida | Antes → agora | |
|:-:|---|--:|:-:|
| ●●●●● | ciclos | — → 0 🟢 | = |
|  | módulos em ciclo | — → 0 🟢 | = |
| ●●●○○ | propagação | — → 27% 🟡 | = |
|  | commits cruzados | — → —  | = |
|  | excesso de complexidade | — → 0 🟢 | = |
| ●●○○○ | cobertura de testes | — → 86% 🟢 | = |
|  | arquivos grandes | — → 0.0k 🟢 | = |
|  | código morto | — → 0 🟢 | = |
| ●○○○○ | massa (mediana) | — → 0.3k 🟢 | = |
|  | massa (p90) | — → 1.7k 🟢 | = |

A "propagação" subiu porque antes o medidor não via as ligações entre os arquivos. O jogo não piorou por dentro.

### 🃏 Memória da Tabuada · v0.0.2

| packs | features planejadas | feitas | plano feito |
|:-:|:-:|:-:|:--|
| 7 | 13 🟡▲3 | 0 | ░░░░░░░░░░ 0% |

📋 10 todo · 🔨 0 doing · 📦 0 built · 👀 0 review · 🧪 4 dev
🚀 **Uma tabuada por vez** · 0/4 feitas, 4 em dev · ░░░░░░░░ 0%
◆ **F2** · alcançado: nada a construir até ele
🙂 S̄ = 0.67 · o último teste: 🟢 1 aprovação · 🔵 1 expansão · 🔴 1 correção

- 🟡 entraram: F10, F11, F12
- ⚪ andaram: F8 todo→dev, T2 todo→dev
- ⚠️ hora do remédio · em alerta há 1 release: `/flow doctor`

O alerta agora é só dessa propagação. Ele não atrapalha o seu teste.

**Conferência do combinado:** nada grave. Saiu da T2 um pedaço que não fazia nada, e a F8 ganhou um teste para o número não voltar a ficar pequeno.

**Revisão hostil:** uma rodada no visual, 2 bugs que já existiam antes desta rodada, 1 hipótese e 4 perguntas. Os três primeiros entraram no plano e **ainda não foram consertados**:
- **F10:** em tela estreita, como a de celular, as cartas pulam um pouco para baixo no fim do jogo.
- **F11:** com o zoom do navegador em 200%, as cartas não cabem na tela e é preciso rolar.
- **F12:** conferir se o número cabe na carta em computadores com outro tipo de letra, como Chromebook.
- As perguntas, sem pressa: importa como fica em tela 4K, em tela muito larga, em celular estreito (as cartas se mexem um pouco depois de um erro) e em tela de 300 pontos de largura?

**Para decidir**
1. Sobre "poder escolher qual tabuada", o que você queria? **(a) Misturar mais de uma tabuada no mesmo jogo: já está no plano (F3), e eu passo para a frente.** (b) Escolher uma só: já dá, na primeira tela ou no botão "Escolher outra tabuada". (c) Outra coisa: me conte.

🔒 Agora é com você: teste a build de `dev` e me mande as notas: `/flow <notas>`. Por exemplo: `/flow testei, as cartas ficaram boas. na pergunta 1, é a letra a`.
Paro aqui porque só você sabe se ficou bom: os testes automáticos conferem o código, não se é o que você queria.
Se você aprovar, esta versão fecha e eu começo a próxima rodada pelo som.
~~~~

## 5

> /flow testei de novo, agora ficou ótimo, pode fechar. na pergunta 1, a letra a

~~~~markdown
📍 passo 1 de 5: **📥 pedido** → 🔨 faz → 👀 revisa → 🧪 você testa → 📤 pronto
- Anotei o seu teste e a sua resposta.

😄 Sₜ = 1.00 · 🟢 1 aprovação · 🔵 0 expansão · 🔴 0 correção · o alvo andou 0%, 0 conflitos · antes 0.67 (v0.0.1) ▲
🙂 S̄ = 0.75 · os 2 últimos testes: 🟢 2 aprovação · 🔵 1 expansão · 🔴 1 correção
💬 as instruções deste repo: q = 0.69 ▲ · 2 triagens, 5 notas, 0 com ruído

- "agora ficou ótimo, pode fechar": 🟢 aprovou a versão 0.0.2.
- "na pergunta 1, a letra a": misturar mais de uma tabuada no mesmo jogo (F3) fica logo depois do som (F9). Esse já era o lugar dela na lista, então a ordem não mudou.

**💡 Dica de instrução:** as duas notas já estavam claras: uma coisa em cada frase.

📍 passo 5 de 5: 📥 pedido → 🔨 faz → 👀 revisa → 🧪 você testa → **📤 pronto**
- Fechei a versão 0.0.2 no plano. Os 28 testes automáticos passaram de novo.

### 📋 Uma tabuada por vez · 2 de 2 packs prontos · 4 de 4 features

| | Pack | O que você ganha | Feito | Espera |
|---|---|---|:-:|---|
| ✅ pronto | Jogar uma tabuada (P1) | Juntar os pares de uma tabuada; Ver em quantas jogadas terminou; Cartas maiores | 3/3 |  |
| ✅ pronto | O medidor enxerga o projeto (P7) | O medidor enxerga o projeto | 1/1 |  |

### 🃏 Memória da Tabuada · v0.0.2

| packs | features planejadas | feitas | plano feito |
|:-:|:-:|:-:|:--|
| 5 🟢▼2 | 9 🟢▼4 | 4 🟢▲4 | ███░░░░░░░ 31% |

📋 10 todo · 🔨 0 doing · 📦 0 built · 👀 0 review · 🧪 0 dev
🙂 S̄ = 0.75 · os 2 últimos testes: 🟢 2 aprovação · 🔵 1 expansão · 🔴 1 correção

- 🟢 feitas agora: F1, F2, F8, T2
- 🟢 packs fechados ou cortados: P1, P7
- ⚠️ hora do remédio · em alerta há 1 release: `/flow doctor`

**O jogo já pode ser usado** neste computador, pelo mesmo `index.html`. Ele ainda não está na internet: isso é a F6, e vai precisar de uma conta sua em algum serviço.

**Falta só guardar a versão como definitiva.** Isso sai no seu nome, então eu não faço sozinho. Digite:

`/release --close --act merge`

Ele junta esta versão à parte estável do projeto (*main*) e põe nela a etiqueta 0.0.2, aqui no seu computador. Nada vai para a internet.

<details><summary>O que será feito, para quem quiser ver</summary>

**0.0.2 Uma tabuada por vez** (de `dev` para `main`)
- Jogar uma tabuada: F1, F2, F8. O medidor enxerga o projeto: T2.
- Teste na mão, 2026-12-31: "testei de novo, agora ficou ótimo, pode fechar"
- Nota do canon: 87%

```
git switch main
git merge --no-ff dev -m "0.0.2 Uma tabuada por vez"
git tag -a v0.0.2 -m "Uma tabuada por vez"
git switch dev
```
</details>

Depois disso, se quiser avisar a escola, a mensagem é esta:

```text
Memória da Tabuada novo.
A criança escolhe uma tabuada, do 2 ao 10, e junta cada conta com o resultado.
No fim, ela vê em quantas jogadas terminou e pode jogar de novo.
As cartas enchem a tela, com números grandes.
```

**Para decidir**
1. Falta nessa mensagem uma linha de como abrir o jogo. Como ele vai chegar aos computadores da escola? **(a) Pela internet: a F6 passa para a frente e a mensagem leva o endereço.** (b) Copiando a pasta inteira do jogo, por pendrive, e abrindo o `index.html`. Eu anoto a resposta no projeto.

**O que você acabou de fazer**
1. 📥 pedido: você pediu um jogo da memória para treinar a tabuada, e o pedido inteiro foi para o plano.
2. 🔨 faz: saíram os pares, a conta das jogadas e, depois do seu teste, as cartas maiores.
3. 👀 revisa: outros agentes tentaram quebrar o jogo. Um clique duplo que virava carta sem querer foi consertado, e dois defeitos menores (em tela estreita e com zoom de 200%) ficaram no plano.
4. 🧪 você testa: você testou duas vezes, e o seu primeiro teste mudou o tamanho das cartas.
5. 📤 pronto: você aprovou, e a versão 0.0.2 fechou.

🔒 Agora é com você: o teste da v0.0.2 aprovou, fecha Uma tabuada por vez; o PR e a tag são seus (`--act`).
Paro porque publicar (mandar ao GitHub, criar a versão) sai no seu nome: só você decide quando.

Para continuar depois, digite `/flow`. Primeiro eu olho o alerta de saúde do projeto, e em seguida vêm o som e a mistura de tabuadas.
~~~~

## 6

> e agora?

~~~~markdown
### 🃏 Memória da Tabuada · v0.0.2

| packs | features planejadas | feitas | plano feito |
|:-:|:-:|:-:|:--|
| 5 | 9 | 4 | ███░░░░░░░ 31% |

📋 10 todo · 🔨 0 doing · 📦 0 built · 👀 0 review · 🧪 0 dev
🙂 S̄ = 0.75 · os 2 últimos testes: 🟢 2 aprovação · 🔵 1 expansão · 🔴 1 correção

- ⚠️ hora do remédio · em alerta há 1 release: `/flow doctor`

O jogo que você aprovou está pronto, e as crianças já podem jogar neste computador. Agora são dois passos, nesta ordem:

**1. Guardar esta versão.** Digite:

`/release --close --act merge`

É como tirar uma cópia do jogo do jeito que você aprovou, para sempre dar para voltar a ela. Fica só no seu computador; nada vai para a internet.

**2. Continuar o jogo.** Depois, digite:

`/flow`

Eu começo olhando o alerta ⚠️ aí de cima. Ele fala da arrumação dos arquivos por dentro, não de um defeito no jogo. Depois vêm o som quando a criança acerta e a mistura de tabuadas. Quando houver algo novo para testar, eu paro e aviso.

**E uma pergunta, quando puder:** como o jogo vai chegar aos computadores da escola?
1. **Pela internet: as crianças abrem um endereço. Eu passo essa parte para a frente, e você vai precisar criar uma conta num serviço.**
2. Por pendrive: você copia a pasta inteira do jogo para cada computador e abre o `index.html`.

Pode responder junto com o passo 2, por exemplo: `/flow a escola vai usar pela internet`.

👉 `/release --close --act merge`
~~~~

## 7

> /release --close --act merge

~~~~markdown
Pronto: a versão 0.0.2, **Uma tabuada por vez**, está guardada, com a etiqueta `v0.0.2`. Dá para voltar a ela quando quiser. Está só neste computador; nada foi para a internet.

Os 28 testes automáticos passaram antes e depois de guardar. O jogo continua abrindo pelo mesmo arquivo: `<pasta>\index.html`

#### 🔬 Canon · Uma tabuada por vez · v0.0.2 · primeiro canon do projeto: a linha de base

0 pioraram · 0 melhoraram · 10 iguais · zonas 🟢 8 🟡 1 🔴 0

nota do canon **87%**

| | Medida | Antes → agora | |
|:-:|---|--:|:-:|
| ●●●●● | ciclos | — → 0 🟢 | = |
|  | módulos em ciclo | — → 0 🟢 | = |
| ●●●○○ | propagação | — → 27% 🟡 | = |
|  | commits cruzados | — → —  | = |
|  | excesso de complexidade | — → 0 🟢 | = |
| ●●○○○ | cobertura de testes | — → 86% 🟢 | = |
|  | arquivos grandes | — → 0.0k 🟢 | = |
|  | código morto | — → 0 🟢 | = |
| ●○○○○ | massa (mediana) | — → 0.3k 🟢 | = |
|  | massa (p90) | — → 1.7k 🟢 | = |

Essa tabela é a saúde do projeto por dentro. Você não precisa fazer nada com ela.

**Se quiser avisar a escola**, a mensagem é esta. Espere ter a última linha, que depende da pergunta abaixo:

```text
Memória da Tabuada novo.
A criança escolhe uma tabuada, do 2 ao 10, e junta cada conta com o resultado.
No fim, ela vê em quantas jogadas terminou e pode jogar de novo.
As cartas enchem a tela, com números grandes.
```

**Para decidir**
1. Como o jogo vai chegar aos computadores da escola? **(a) Pela internet: as crianças abrem um endereço. Eu passo essa parte para a frente, e você vai precisar criar uma conta num serviço.** (b) Por pendrive: você copia a pasta inteira do jogo para cada computador e abre o `index.html`.

**Para continuar,** digite `/flow`. Pode já responder junto, por exemplo: `/flow a escola vai usar pela internet`.
Eu começo olhando o alerta ⚠️ sobre a arrumação dos arquivos por dentro, que não é um defeito no jogo. Depois vêm o som quando a criança acerta e a mistura de tabuadas.

👉 `/flow`
~~~~

## 8

> /flow a escola vai usar pela internet

~~~~markdown
📍 passo 1 de 5: **📥 pedido** → 🔨 faz → 👀 revisa → 🧪 você testa → 📤 pronto
- Anotei: "a escola vai usar pela internet". Essa parte (F6) passou para a frente do som.
- Olhei o alerta ⚠️ sobre a arrumação por dentro: não havia problema. O jogo é pequeno, e cada arquivo depende de poucos outros. Não mexi em nada.

📍 passo 2 de 5: 📥 pedido → **🔨 faz** → 👀 revisa → 🧪 você testa → 📤 pronto
- O plano desta rodada:

### 📋 O plano: P4 Em qualquer computador da escola

| Pack | Id | Feature | Estado | Depende de |
|---|---|---|---|---|
| P4 | F6 | O jogo na internet | todo | F2 |

1 a construir em 1 pack

No fim dela, você coloca o jogo num endereço e abre na escola.

- Construí a F6 e montei a versão 0.1.0, **Na internet**.

| | | 🃏 Memória da Tabuada · v0.0.2 → v0.1.0 | |
|:-:|---|---|---|
| 📥 | Pedido | **F6** O jogo na internet |  |
| 🔨 | Mudança | 🟩 +260 🟥 −6 · 📄 10 |  |
| ⚡ | Energia | não medida | ⚪ |
| 🥊 | Revisão | 🔧 4/4 bugs · 🆕 1 item | 🟢 |
| 🧪 | Testes | 38 ✅ · 0 ❌ · 0 ⏭️ | 🟢 |
| 🔬 | Projeto | 87% → 92% | 🟢 propagação 27% → 20% |
| 🏄 | Satisfação | Sₜ sua vez | S̄ 🙂 0.75 |

O jogo está pronto para ir para a internet, **mas ainda não está lá**: a conta e o endereço são seus, então essa parte só você pode fazer.

## O que mudou
- Existe agora a pasta `publicar`, com o jogo e nada mais. É o mesmo jogo que você aprovou.
- O passo a passo está escrito em `docs/PUBLICAR.md`.
- **Ainda não:** o som quando acerta (F9) e misturar tabuadas (F3). São os próximos.

**Teste:** usei a Netlify, porque lá basta arrastar uma pasta, sem instalar nada. Os botões dela estão em inglês.
1. Crie uma conta em https://app.netlify.com e entre nela.
2. Abra https://app.netlify.com/drop e arraste para lá a pasta `<pasta>\publicar`. Espere aparecer o endereço, que termina em `netlify.app`.
3. **Clique em "Make public"** (deixar público). Em conta nova o jogo nasce fechado: abre para você, mas não para a escola.
4. Confira numa janela anônima do navegador (Ctrl + Shift + N no Chrome): deve aparecer "Qual tabuada você quer treinar?".
5. Abra o mesmo endereço num computador da escola e jogue uma partida. Os números cabem nas cartas? (só na mão)

**Bom saber:** com o jogo público, quem tiver o endereço consegue abrir. O jogo não pede nome nem senha e não guarda nada sobre as crianças. Confira no site da Netlify o que o plano gratuito inclui.

## Para quem mexe
- `tools/pack.py`: refaz a pasta `publicar`. Eu faço isso a cada versão; para a escola receber a mudança, você arrasta a pasta de novo.

#### 🔬 Canon · Na internet · v0.1.0 · desde Uma tabuada por vez (v0.0.2)

0 pioraram · 2 melhoraram · 8 iguais · zonas 🟢 8 🟡 1 🔴 0

nota do canon **92%** · antes 87% · ▲ melhor

| | Medida | Antes → agora | |
|:-:|---|--:|:-:|
| ●●●●● | ciclos | 0 → 0 🟢 | = |
|  | módulos em ciclo | 0 → 0 🟢 | = |
| ●●●○○ | propagação | 27% → 20% 🟡 | ▼ melhor |
|  | commits cruzados | — → —  | = |
|  | excesso de complexidade | 0 → 0 🟢 | = |
| ●●○○○ | cobertura de testes | 86% → 88% 🟢 | ▲ melhor |
|  | arquivos grandes | 0.0k → 0.0k 🟢 | = |
|  | código morto | 0 → 0 🟢 | = |
| ●○○○○ | massa (mediana) | 0.3k → 0.3k 🟢 | = |
|  | massa (p90) | 1.7k → 1.7k 🟢 | = |

### 🃏 Memória da Tabuada · v0.1.0

| packs | features planejadas | feitas | plano feito |
|:-:|:-:|:-:|:--|
| 5 | 10 🟡▲1 | 4 | ███░░░░░░░ 29% |

📋 10 todo · 🔨 0 doing · 📦 0 built · 👀 0 review · 🧪 1 dev
🚀 **Na internet** · 0/1 feitas, 1 em dev · ░░░░░░░░ 0%
🙂 S̄ = 0.75 · os 2 últimos testes: 🟢 2 aprovação · 🔵 1 expansão · 🔴 1 correção

- 🟡 entraram: T3
- ⚪ andaram: F6 todo→dev

**Decidido sem perguntar**
- O serviço é a Netlify. Outro que aceite arrastar uma pasta também serve.

**Conferência do combinado:** o outro agente achou uma falha grave no meu passo a passo: faltava o "Make public", e a escola daria com a porta fechada. Conferi na ajuda da Netlify e corrigi. Não entrei em nenhuma conta, então os botões podem estar um pouco diferentes.

**Revisão hostil:** uma rodada em quem monta a pasta, 4 bugs, todos consertados. O pior faria o som da próxima rodada ficar fora da internet, sem aviso. Entrou no plano a T3, uma hipótese sobre nomes de pastas com maiúsculas trocadas. Ficaram 4 perguntas; a que importava, quem refaz a pasta, já está respondida acima, e as outras são detalhes internos.

🔒 Agora é com você: publique pelos passos acima, teste e me mande as notas: `/flow <notas>`. Mande junto o endereço, por exemplo: `/flow publiquei, abriu na escola, o endereço é ...`. Se travar em algum passo, me conte o que apareceu na tela.
Paro aqui porque só você sabe se ficou bom: os testes automáticos conferem o código, não se é o que você queria.
~~~~

## 9

> /flow testei de novo, agora ficou ótimo, pode fechar

~~~~markdown
📍 passo 1 de 5: **📥 pedido** → 🔨 faz → 👀 revisa → 🧪 você testa → 📤 pronto
- Anotei o seu teste da versão 0.1.0: aprovada.

😄 Sₜ = 1.00 · 🟢 1 aprovação · 🔵 0 expansão · 🔴 0 correção · o alvo andou 0%, 0 conflitos · antes 1.00 (v0.0.2) =
😄 S̄ = 0.80 · os 3 últimos testes: 🟢 3 aprovação · 🔵 1 expansão · 🔴 1 correção
💬 as instruções deste repo: q = 0.74 ▲ · 3 triagens, 6 notas, 0 com ruído

**💡 Dica de instrução** (um jeito mais claro de pedir a mesma coisa)
- escrito: "testei de novo, agora ficou ótimo"
- mais claro: "testei num computador da escola, pelo endereço ..., e ficou ótimo"
- O que muda: diz onde o teste foi feito.

📍 passo 5 de 5: 📥 pedido → 🔨 faz → 👀 revisa → 🧪 você testa → **📤 pronto**
- Fechei a versão 0.1.0, **Na internet**, no plano. Os 38 testes automáticos passaram de novo.

### 📋 Na internet · 1 de 1 pack pronto · 1 de 1 features

| | Pack | O que você ganha | Feito | Espera |
|---|---|---|:-:|---|
| ✅ pronto | Em qualquer computador da escola (P4) | O jogo na internet | 1/1 |  |

#### 🔬 Canon · Na internet · v0.1.0 · desde Uma tabuada por vez (v0.0.2)

0 pioraram · 2 melhoraram · 8 iguais · zonas 🟢 8 🟡 1 🔴 0

nota do canon **92%** · antes 87% · ▲ melhor

| | Medida | Antes → agora | |
|:-:|---|--:|:-:|
| ●●●●● | ciclos | 0 → 0 🟢 | = |
|  | módulos em ciclo | 0 → 0 🟢 | = |
| ●●●○○ | propagação | 27% → 20% 🟡 | ▼ melhor |
|  | commits cruzados | — → —  | = |
|  | excesso de complexidade | 0 → 0 🟢 | = |
| ●●○○○ | cobertura de testes | 86% → 88% 🟢 | ▲ melhor |
|  | arquivos grandes | 0.0k → 0.0k 🟢 | = |
|  | código morto | 0 → 0 🟢 | = |
| ●○○○○ | massa (mediana) | 0.3k → 0.3k 🟢 | = |
|  | massa (p90) | 1.7k → 1.7k 🟢 | = |

### 🃏 Memória da Tabuada · v0.1.0

| packs | features planejadas | feitas | plano feito |
|:-:|:-:|:-:|:--|
| 4 🟢▼1 | 9 🟢▼1 | 5 🟢▲1 | ████░░░░░░ 36% |

📋 10 todo · 🔨 0 doing · 📦 0 built · 👀 0 review · 🧪 0 dev
😄 S̄ = 0.80 · os 3 últimos testes: 🟢 3 aprovação · 🔵 1 expansão · 🔴 1 correção

- 🟢 feitas agora: F6
- 🟢 packs fechados ou cortados: P4

**Falta guardar a versão**, como da outra vez. Fica só no seu computador. Digite:

`/release --close --act merge`

**Para decidir**
1. O jogo já está num endereço da internet? Daqui eu não consigo ver isso. **(a) Sim: me mande o endereço, e eu anoto no projeto e completo a mensagem para a escola.** (b) Ainda não: os passos estão em `docs/PUBLICAR.md`, na pasta do jogo. Não esqueça o "Make public", senão só você consegue abrir. Travou em algum passo? Me conte o que apareceu na tela.

A mensagem para a escola, para mandar quando o endereço abrir lá:

```text
Memória da Tabuada novo.
Agora o jogo abre pela internet, em qualquer computador da escola.
Não precisa instalar nada nem criar senha.
Abra este endereço: <o endereço do jogo>
```

🔒 Agora é com você: o teste da v0.1.0 aprovou, fecha Na internet; o PR e a tag são seus (`--act`).
Paro porque publicar (mandar ao GitHub, criar a versão) sai no seu nome: só você decide quando.

Depois de guardar a versão, digite `/flow`: a próxima rodada já começa pelo som quando a criança acerta.
~~~~

## 10

> /release --close --act merge

~~~~markdown
Pronto: a versão 0.1.0, **Na internet**, está guardada, com a etiqueta `v0.1.0`. Dá para voltar a ela quando quiser. Esse passo foi só no seu computador: ele não coloca nem muda nada na internet.

Os 38 testes automáticos passaram antes e depois de guardar.

#### 🔬 Canon · Na internet · v0.1.0 · desde Uma tabuada por vez (v0.0.2)

0 pioraram · 2 melhoraram · 8 iguais · zonas 🟢 8 🟡 1 🔴 0

nota do canon **92%** · antes 87% · ▲ melhor

| | Medida | Antes → agora | |
|:-:|---|--:|:-:|
| ●●●●● | ciclos | 0 → 0 🟢 | = |
|  | módulos em ciclo | 0 → 0 🟢 | = |
| ●●●○○ | propagação | 27% → 20% 🟡 | ▼ melhor |
|  | commits cruzados | — → —  | = |
|  | excesso de complexidade | 0 → 0 🟢 | = |
| ●●○○○ | cobertura de testes | 86% → 88% 🟢 | ▲ melhor |
|  | arquivos grandes | 0.0k → 0.0k 🟢 | = |
|  | código morto | 0 → 0 🟢 | = |
| ●○○○○ | massa (mediana) | 0.3k → 0.3k 🟢 | = |
|  | massa (p90) | 1.7k → 1.7k 🟢 | = |

**Falta uma resposta sua:** o jogo já está num endereço da internet?
1. **Já está: me mande o endereço, e eu anoto no projeto e completo a mensagem.**
2. Ainda não: siga os passos de `<pasta>\docs\PUBLICAR.md`. A pasta `publicar` está pronta para arrastar. Não esqueça o "Make public", senão só você consegue abrir.

**Quando o endereço abrir na escola**, mande esta mensagem:

```text
Memória da Tabuada novo.
Agora o jogo abre pela internet, em qualquer computador da escola.
Não precisa instalar nada nem criar senha.
Abra este endereço: <o endereço do jogo>
```

**Para continuar,** digite `/flow`. A próxima rodada é o som quando a criança acerta. Pode mandar o endereço junto: `/flow o endereço é ...`

👉 `/flow`
~~~~

## Na sessão nova, sobre uma cópia, antes do último comando

> /flow e agora?

~~~~markdown
A 0.1.0, "Na internet", está testada e aprovada por você. O próximo passo é meu: fazer o primeiro item da lista, o som quando a criança acerta.

📍 passo 2 de 5: 📥 pedido → **🔨 faz** → 👀 revisa → 🧪 você testa → 📤 pronto

### 📋 O plano: P6 Som

| Pack | Id | Feature | Estado | Depende de |
|---|---|---|---|---|
| P6 | F9 | Som quando acerta | todo | F1 |

1 a construir em 1 pack

Um pack é um grupo de coisas que fazem sentido juntas; uma feature é cada uma delas. Este tem uma só, a que você pediu no teste da 0.0.1: "queria um som quando acerta".

**O que você vai poder testar:** virar duas cartas que formam um par e ouvir um som.

Começo agora e paro quando a versão estiver pronta para você testar.

*(Cut here: the build would start at this point.)*

---
~~~~
