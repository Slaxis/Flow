# Remédio: modularizar

**Chamado por:** ciclos, módulos em ciclo, propagação, commits cruzados, arquivos grandes, massa (C1, C5).
**O que cura:** partes que não sabem qual vem antes, mudanças que vazam pelo repo, coisas que mudam juntas
morando separadas. **Solidez do remédio:** ●●●○○. O critério de Parnas (1972) e o desenho guiado pelo
domínio (Evans) são a fonte. A revisão de 2023 sobre o desenho guiado pelo domínio achou 36 estudos com
benefícios relatados, e pede mais avaliação empírica.

A ordem é: o domínio primeiro, as costuras depois, e os padrões só onde a costura pede um.

## 1. Confirmar o diagnóstico

Leia o `canon_stats` (`graph`, `history.cochange_code`, `functions`) e abra os arquivos que ele aponta. A
medida é um indício, não um veredito. Um detector de arquitetura errou 63,1% dos casos num estudo de 2026,
e o Flow já errou duas das suas três vermelhas. Diga em uma linha o que a medida mostra no código:

- um **ciclo**: quais módulos, e qual import fecha o círculo;
- **propagação** ou **massa** altas: o módulo que todos importam, ou que importa todos;
- **commits cruzados**: os pares de `cochange_code` com `same_package: false`;
- um **arquivo grande**: as razões diferentes para mudar que ele junta.

Quando a leitura não confirma o problema (um ciclo só de tipos, um "arquivo grande" que é uma tabela de
dados), pare. Reporte que o diagnóstico não se confirmou e o porquê: isso também é um achado, sobre a
régua.

## 2. A rede

Leia `reached_by_tests_ratio` e os testes dos módulos que vão mudar. Se algum deles não é alcançado por
teste, o primeiro item é o de `testar.md` para esses módulos.

## 3. O domínio

Nomeie as **partes do domínio** que o código mistura, nas palavras que o README e o `CLAUDE.md` usam: o que
o sistema faz, para quem, e com que dados. Duas a cinco partes, cada uma numa frase. O teste de Parnas é a
pergunta: que decisão esta parte esconde das outras? Uma parte que não esconde nada não é uma parte.

## 4. As costuras

Para cada problema confirmado no passo 1, desenhe a costura: o que fica de cada lado, e a única direção em
que um lado pode importar o outro.

- **Quebrar um ciclo:** mova o que os dois usam para uma terceira parte, abaixo dos dois. Ou inverta uma
  das setas: quem está abaixo recebe uma função, ou declara a interface que o de cima implementa.
- **Baixar a propagação:** o módulo que todos importam vira uma fachada pequena, e o resto dele vai para
  dentro da sua parte.
- **Juntar o que muda junto:** os pares que o histórico mostra mudando juntos vão para a mesma parte.
- **Partir um arquivo grande:** uma razão para mudar por arquivo, seguindo as partes do passo 3.

Um padrão de projeto (fachada, inversão de dependência, adaptador) entra só quando a costura pede um.
Nunca é ponto de partida.

Quando o projeto não tem `.flow/layers.toml`, proponha um com as partes e a ordem entre elas.

## 5. Os itens

Devolva os passos como itens pequenos para o `/roadmap`, nunca como código. Cada item:

- move uma coisa só, e deixa os testes verdes ao terminar;
- diz a medida, o número de agora e o que deve mudar ("ciclos 1 → 0", "propagação 31% → abaixo de 30%");
- vem na ordem em que os passos dependem um do outro: a rede primeiro, a parte de baixo antes da de cima.

Três a seis itens. Se forem mais, proponha só os primeiros, os que fazem a medida mexer, e diga o resto numa
linha. É a figueira-estranguladora (Fowler): o novo cresce em volta do velho, aos poucos.
