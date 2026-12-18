# Remédio: simplificar

**Chamado por:** excesso de complexidade (C4), a soma de quanto cada função passa de 10. **O que cura:** funções que decidem demais. **Solidez do
remédio:** ●●●○○, pelo catálogo de refatorações de Fowler e pela regra do Flow "dados, não desvios".

## 1. Confirmar o diagnóstico

Leia `functions.worst` e abra as funções com mais caminhos, as que mais mudam primeiro (`history.hotspots`).
Diga, de cada uma, que decisões ela junta. Às vezes a complexidade é uma tabela escrita em `if`s, e às vezes
é o próprio problema. Um analisador de argumentos de linha de comando, por exemplo, tem um caminho por
opção. Quando é isso, diga e não trate.

## 2. A rede

Se a função não é alcançada por teste, o primeiro item é o de `testar.md` para ela.

## 3. Os itens

Um item por função, com um destes movimentos, nesta ordem de preferência:

- **trocar uma cadeia de `if` por uma tabela de dados** (um dicionário, um arquivo de dados), quando os
  ramos diferem só em valores;
- **extrair uma função por decisão**, com um nome que diga a decisão;
- **retornar cedo** nos casos de guarda, em vez de aninhar.

Cada item diz a função, o número de caminhos de agora e o alvo (no máximo 10), e deixa os testes verdes.
