# O placar do Flow e o primeiro remédio de cada projeto

Coletado em 2026-12-16 com o Flow 0.4.0. Os dados completos estão no `.json` de mesmo nome. Serve à
teoria da 0.5 ([`canon-theory.md`](../canon-theory.md), seções "O placar" e "Os remédios"): são os
exemplos calculados, não um achado sobre uma hipótese.

## Como foi feito

- **A nota $Q$** é a conta da seção "O placar" da teoria: cada medida vira um $z$ entre 0 (no limiar
  vermelho) e 1 (no limiar verde), e a nota é a média dos $z$ pesada por $w = P \times F$: o peso do
  princípio (1 a 5, a ordem dos princípios do `principles.md`) vezes a solidez da medida (●●● 3, ●●○ 2,
  ●○○ 1). Uma medida sem valor ("—") fica fora da conta. Os pesos por medida: ciclos, módulos em ciclo e
  propagação 15; commits cruzados 10; complexidade 8; código morto 6; cobertura, arquivos grandes e os
  dois fechos 4.
- **Os princípios** estão na numeração de 2026-12-16 à tarde (C1 = hierarquia de dependências, o mais
  pesado); o `principles.md` tem a tabela de antes e agora.
- **O puxão** de uma medida é o quanto ela derruba a nota: peso × (1 − $z$). O primeiro remédio é o da
  medida de maior puxão.
- **Os três releases do Flow** foram medidos de novo, cada um no seu commit, com a régua de hoje (o
  `canon_stats` do commit `9ffd478`, depois do F40 e do F41). Por isso os números diferem dos que o
  ledger guardou na época: a régua antiga contava `research/` como produto e não via os testes que rodam
  um script pelo caminho.
- **Os nove projetos** vêm da linha de base de 2026-12-14
  ([`2026-12-14-canon-baseline.md`](2026-12-14-canon-baseline.md)), medida com a régua antiga. As duas
  medidas que a régua nova mudou (commits cruzados, cobertura de testes) ficaram fora da conta.

## Os três releases do Flow

| Release | Commit | $Q$ | $\Delta Q$ | Os testes do release | $\bar S$ |
|---|---|:-:|:-:|---|:-:|
| 0.3.3 Base | `05e1e2e` | 0,787 | — | nenhum registrado no ledger | — |
| 0.3.22 O canon em todos os repos (medido na 0.3.19) | `de7edbe` | 0,829 | +0,042 | 0.3.19: 0 aprovações, 5 demandas; 0.3.19: 1 e 2; 0.3.22: 1 e 0 | 2 / 9 = 0,22 |
| Flow .4 Release (0.4.0) | `9ffd478` | 0,824 | −0,005 | os três últimos: 0.3.19 (1 e 2), 0.3.22 (1 e 0), 0.3.27 (1 e 0); o teste da 0.4.0 ainda não veio | 3 / 5 = 0,60 |

A queda de 0,005 na 0.4.0 está dentro da faixa morta ($|\Delta Q| < 0{,}01$): o canon ficou parado.

O que puxa a nota do Flow para baixo, na 0.4.0:

| | Medida | Valor | Zona | $z$ | Puxão |
|:-:|---|--:|:-:|:-:|:-:|
| ●●○ | complexidade > 10 | 22 | 🔴 | 0,00 | 8 × 1,00 = 8,00 |
| ●○○ | arquivos grandes | 2 | 🟡 | 0,00 | 4 × 1,00 = 4,00 |
| ●●● | propagação | 11% | 🟡 | 0,95 | 15 × 0,06 = 0,83 |
| ●○○ | fecho (p90) | 26,7k | 🟡 | 0,93 | 4 × 0,07 = 0,27 |
| ●○○ | fecho (mediana) | 10,5k | 🟡 | 0,97 | 4 × 0,04 = 0,14 |

As outras medidas estão no verde (puxão 0); commits cruzados está sem amostra ("—"). O primeiro remédio
do Flow é **simplificar**, que é o item T25.

## O primeiro remédio de cada projeto da linha de base

| Projeto | $Q$ | A medida de maior puxão | Valor | Zona | Puxão | O remédio |
|---|:-:|---|--:|:-:|:-:|---|
| cards | 0,93 | ●●○ código morto | 2 | 🟡 | 2,4 | apagar (só se piorar: está no amarelo) |
| names | 0,80 | ●●● propagação | 25% | 🟡 | 11,25 | modularizar (só se piorar: está no amarelo) |
| hexes | 0,75 | ●●○ complexidade > 10 | 13 | 🔴 | 8 | simplificar |
| flow (0.3.18) | 0,71 | ●●○ complexidade > 10 | 21 | 🔴 | 8 | simplificar |
| game-c | 0,35 | ●●● ciclos | 2 | 🔴 | 15 | modularizar: quebrar os ciclos |
| game-b | 0,32 | ●●● ciclos | 2 | 🔴 | 15 | modularizar: quebrar os ciclos |
| game-a | 0,27 | ●●● ciclos | 3 | 🔴 | 15 | modularizar: quebrar os ciclos |
| engine | 0,23 | ●●● ciclos | 4 | 🔴 | 15 | modularizar: quebrar os ciclos |
| waves | 0,00 | ●●● ciclos | 2 | 🔴 | 15 | modularizar: quebrar os ciclos |

## O que os números mostram sobre a própria conta

- **Um ciclo conta duas vezes.** "Ciclos" e "módulos em ciclo" medem o mesmo fato e pesam 15 cada um: um
  projeto com um ciclo perde 30 dos 71 pontos de peso da conta de uma vez. É por isso que cinco projetos ficam
  abaixo de 0,35. A teoria propõe contar os dois como uma medida só.
- **No limiar vermelho o $z$ já é zero.** "Arquivos grandes = 2" está no amarelo (o vermelho é 3 ou
  mais) e mesmo assim vale $z = 0$. A zona e o $z$ concordam em todo lugar, menos exatamente no limiar.
- **Seis dos nove projetos pedem o mesmo remédio,** modularizar. Faz sentido construir esse primeiro.
