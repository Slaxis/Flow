# Feira: roadmap

## Releases

| Release | Packs | O que o autor vê | Id |
|---|---|---|---|
| 0.1.0 A lista | P1 | harvested · a lista de compras, item por item | L1 |
| 0.2.0 Os preços | P2 | harvested · o preço de cada item e o total da feira | L2 |
| A feira no bolso | P3 | planned · a lista no celular, mesmo sem internet | L3 |
| Contas divididas | P4 | harvested · o total dividido entre quem foi à feira | L4 |

## Packs

| Id | Pack | Features | Release |
|---|---|---|---|
| P1 | A lista | F1, F2 | 0.1.0 A lista |
| P2 | Os preços | F3 | 0.2.0 Os preços |
| P3 | No bolso | F4, F5, F11 | A feira no bolso |
| P4 | Dividir ([D] 2026-11-22: "🎯 Entendi: dividir a conta da feira. 🏄 Primeiro: ver quanto cada um paga. ⏭️ Depois: cobrar pelo celular.") | F6, F7, F8 | Contas divididas |
| P5 | Arrumação ([D] "um comando só") | T2 | |

## A história de cada pack

| Pack | Ícone | O que é | Ordem | No fim | Teste na mão |
|---|---|---|---|---|---|
| P4 | ➗ | a conta da feira dividida entre quem foi | começa por quem foi, depois divide e arredonda | cada um sabe quanto pagar, sem sobrar centavo | feche uma feira de 10 reais entre 3; a soma das partes dá 10 |

## Trilha

| Ponteiro | Trilha |
|---|---|
| F5 | F4, F6, F5, F7, F8, T2, F9, F10 |

## Backlog

| Id | Item | Release |
|---|---|---|
| T1 | o teste na mão: usar a versão de `dev` numa feira de verdade | |
| F1 | adicionar um item à lista | 0.1.0 |
| F2 | riscar o item comprado | 0.1.0 |
| F3 | o preço de cada item e o total | 0.2.0 |
| F4 | guardar a lista no aparelho | |
| F5 | abrir a lista sem internet | |
| F6 | quem foi à feira | |
| F7 | dividir o total em partes iguais, com a `lib` nova (lib@v0.2.0) | |
| F8 | arredondar a parte de cada um | |
| T2 | o build do aparelho num comando | |
| F9 | uma ideia solta, ainda fora de todo pack | |
| F10 | comparar dois jeitos de ler a nota do mercado, um agente em cada | |
| F11 | a Feira na loja de aplicativos | |

## Pedidos

| Id | Para | Pedido | Espera | Estado |
|---|---|---|---|---|
| R1 | lib | somar valores com centavos | F3 | |
| R2 | lib | dividir um valor em partes iguais sem perder centavo | F7 | |
| R3 | lib | arredondar para o centavo de baixo | F8 | |
| R4 | lib | somar em moedas diferentes | | |
| R5 | site | uma página que mostre a feira | | |
| R6 | lib | somar uma lista de valores | | done |
| R7 | blog | uma receita com a lista da feira | | |
