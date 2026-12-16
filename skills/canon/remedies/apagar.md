# Remédio: apagar

**Chamado por:** código morto (C8). **O que cura:** código que ninguém chama e que, mesmo assim, se lê.
**Solidez do remédio:** ●●●○○. O código morto atrapalha a leitura (Romano et al.), mas a detecção é
heurística.

## 1. Confirmar o diagnóstico

Para cada candidato de `dead_code_candidates`, procure com Grep o nome em todo o repo: nas strings, nas
configurações, nos pontos de entrada, nos plugins e nos imports dinâmicos. Nada disso aparece no grafo.
Fica só o que nenhuma busca acha. Diga quantos candidatos caíram e por quê: isso é um achado sobre a
régua.

## 2. Os itens

Um item que apaga os confirmados, com os testes verdes antes e depois. O que se apaga fica no histórico do
git, e nada se comenta "por via das dúvidas". O item diz a medida e o número ("código morto 4 → 0").
