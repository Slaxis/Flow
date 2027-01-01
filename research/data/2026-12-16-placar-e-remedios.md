# O placar do Flow e o primeiro remédio de cada projeto

Coletado em 2026-12-16 com o Flow 0.4.0. Os dados completos estão no `.json` de mesmo nome. Serve à
teoria da 0.5 ([`canon-theory.md`](../canon-theory.md), seções "O placar" e "Os remédios"): são os
exemplos calculados, não um achado sobre uma hipótese.

> **Correção, 2026-12-27 (T94).** Os números abaixo ficam como foram coletados. Três coisas mudaram depois: a satisfação
> separa correção de expansão, os ciclos contam uma vez só na nota, e um amarelo estável não pede remédio. Com isso, os
> releases ficam em 0,650, 0,739 e 0,734, com $\bar S$ de 0,67 e 0,80
> ([`2026-12-27-placar-refeito.json`](2026-12-27-placar-refeito.json)), e são cinco, não seis, os projetos que pedem
> modularizar.

## Como foi feito

- **A nota $Q$** é a conta da seção "O placar" da teoria: cada medida vira um $z$ entre 0 (no limiar
  vermelho) e 1 (no limiar verde), e a nota é a média dos $z$ pesada pela solidez $w$ de cada medida, de
  1 a 5 (a tabela "Solidez e zonas" do `principles.md`): ciclos e módulos em ciclo 5; propagação 4;
  commits cruzados e complexidade 3; cobertura, arquivos grandes e código morto 2; os dois fechos 1. Uma
  medida sem valor ("—") fica fora da conta.
- **Os princípios** estão na numeração de 2026-12-16 à tarde (C1 = hierarquia de dependências, o mais
  sustentado); o `principles.md` tem a tabela de antes e agora.
- **O puxão** de uma medida é o quanto ela derruba a nota: peso × (1 − $z$). O primeiro remédio é o da
  medida de maior puxão.
- **Os três releases do Flow** foram medidos de novo, cada um no seu commit, com a régua de hoje (o
  `canon_stats` do commit `5c30c56`, depois do F40 e do F41). Por isso os números diferem dos que o
  ledger guardou na época: a régua antiga contava `research/` como produto e não via os testes que rodam
  um script pelo caminho.
- **Os nove projetos** vêm da linha de base de 2026-12-14
  ([`2026-12-14-canon-baseline.md`](2026-12-14-canon-baseline.md)), medida com a régua antiga. As duas
  medidas que a régua nova mudou (commits cruzados, cobertura de testes) ficaram fora da conta.

## Os três releases do Flow

| Release | Commit | $Q$ | $\Delta Q$ | Os testes do release | $\bar S$ |
|---|---|:-:|:-:|---|:-:|
| 0.3.3 Base | `4261ccc` | 0,720 | — | nenhum registrado no ledger | — |
| 0.3.22 O canon em todos os repos (medido na 0.3.19) | `69c8c35` | 0,791 | +0,071 | 0.3.19: 0 aprovações, 5 demandas; 0.3.19: 1 e 2; 0.3.22: 1 e 0 | 2 / 9 = 0,22 |
| Flow .4 Release (0.4.0) | `5c30c56` | 0,787 | −0,004 | os três últimos: 0.3.19 (1 e 2), 0.3.22 (1 e 0), 0.3.27 (1 e 0); o teste da 0.4.0 ainda não veio | 3 / 5 = 0,60 |

A queda de 0,004 na 0.4.0 está dentro da faixa morta ($|\Delta Q| < 0{,}01$): o canon ficou parado.

O que puxa a nota do Flow para baixo, na 0.4.0:

| | Medida | Valor | Zona | $z$ | Puxão |
|:-:|---|--:|:-:|:-:|:-:|
| ●●●○○ | complexidade > 10 | 22 | 🔴 | 0,00 | 3 × 1,00 = 3,00 |
| ●●○○○ | arquivos grandes | 2 | 🟡 | 0,00 | 2 × 1,00 = 2,00 |
| ●●●●○ | propagação | 11% | 🟡 | 0,94 | 4 × 0,06 = 0,22 |
| ●○○○○ | fecho (p90) | 26,7k | 🟡 | 0,93 | 1 × 0,07 = 0,07 |
| ●○○○○ | fecho (mediana) | 10,5k | 🟡 | 0,96 | 1 × 0,04 = 0,04 |

As outras medidas estão no verde (puxão 0); commits cruzados está sem amostra ("—"). O primeiro remédio
do Flow é **simplificar**, que é o item T25.

## O primeiro remédio de cada projeto da linha de base

| Projeto | $Q$ | A medida de maior puxão | Valor | Zona | Puxão | O remédio |
|---|:-:|---|--:|:-:|:-:|---|
| cards | 0,93 | ●●○○○ código morto | 2 | 🟡 | 0,8 | apagar (só se piorar: está no amarelo) |
| names | 0,83 | ●●●●○ propagação | 25% | 🟡 | 3,0 | modularizar (só se piorar: está no amarelo) |
| hexes | 0,70 | ●●●○○ complexidade > 10 | 13 | 🔴 | 3,0 | simplificar |
| flow (0.3.18) | 0,69 | ●●●○○ complexidade > 10 | 21 | 🔴 | 3,0 | simplificar |
| game-c | 0,30 | ●●●●● ciclos | 2 | 🔴 | 5,0 | modularizar: quebrar os ciclos |
| game-b | 0,26 | ●●●●● ciclos | 2 | 🔴 | 5,0 | modularizar: quebrar os ciclos |
| game-a | 0,22 | ●●●●● ciclos | 3 | 🔴 | 5,0 | modularizar: quebrar os ciclos |
| engine | 0,19 | ●●●●● ciclos | 4 | 🔴 | 5,0 | modularizar: quebrar os ciclos |
| waves | 0,00 | ●●●●● ciclos | 2 | 🔴 | 5,0 | modularizar: quebrar os ciclos |

## O que os números mostram sobre a própria conta

- **Um ciclo conta duas vezes.** "Ciclos" e "módulos em ciclo" medem o mesmo fato e pesam 5 cada um: um
  projeto com um ciclo perde 10 dos 23 pontos de peso da conta de uma vez. É por isso que cinco projetos
  ficam abaixo de 0,4. A teoria propõe contar os dois como uma medida só.
- **No limiar vermelho o $z$ já é zero.** "Arquivos grandes = 2" está no amarelo (o vermelho é 3 ou
  mais) e mesmo assim vale $z = 0$. A zona e o $z$ concordam em todo lugar, menos exatamente no limiar.
- **Seis dos nove projetos pedem o mesmo remédio,** modularizar. Faz sentido construir esse primeiro.
