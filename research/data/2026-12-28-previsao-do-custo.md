# Dá para prever o custo de um lote com o que o ledger guarda hoje?

Medido em 2026-12-28, no ledger do Flow: 42 lotes com energia. **Leitura exploratória,** sem hipótese escrita antes. Cada lote, do
11º em diante, foi previsto só com os lotes anteriores a ele. "Erro típico ×1,9" quer dizer que metade das previsões errou por um
fator de até 1,9, para mais ou para menos.

| O que se usa para prever a energia | Erro típico | 80% dos casos até | Dentro do dobro |
|---|--:|--:|--:|
| a mediana de todos os anteriores | ×2,30 | ×4,66 | 44% |
| a mediana dos que tiveram, ou não, revisão hostil | ×1,86 | ×3,19 | 59% |
| o tamanho do pedido, em palavras do item | ×2,41 | ×4,04 | 28% |
| as linhas mudadas, que só se sabem depois | ×1,62 | ×2,84 | 62% |

Para os minutos ativos, na mesma ordem: ×2,15, ×1,96, ×2,31 e ×2,13.

- Saber **o que vai rodar** já ajuda; saber **quantas palavras tem o pedido** não ajuda.
- Nem conhecer as linhas basta: o que falta no ledger é o tipo da tarefa, o que ela lê e quanto cada agente gastou.
- Um projeto, um operador, 32 previsões, três modelos misturados. São números de partida, não um achado.
