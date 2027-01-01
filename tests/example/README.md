# A Vila, o exemplo do Flow

Uma workspace inventada que usa tudo o que o `flow.py` lê. Não é um projeto de verdade: é a caixa de testes
de `tests/test_example.py`, que monta o git de cada projeto, roda os comandos do `flow.py` e compara a saída
com a gravada em `tests/golden/flow/`.

- `app` (🧺 Feira): `indie`, `mode: semi`, `ship: direct`. Dois releases fechados, um pronto para o teste
  na mão (que pediu uma correção e abriu uma ideia), um colhido com parte em `dev`; pedidos à `lib` em cada estado, e ao `blog` e ao `site`, que não podem recebê-los; um ledger com canon e
  notas (as de antes dos tipos e as de depois), para o quadrante e o remédio, e lotes com e sem custo medido, para a energia. Um dos lotes é uma volta inteira (o estado de antes, o que o Flow recomendou, o estado depois), e os outros mostram o que falta a uma linha antiga (F192). A trilha tem o ponteiro já alcançado. O pack P4 guarda, entre parênteses depois do nome curto, as linhas que o sim aprovou, e o app é lido também com `explain: result`, o de quem nunca programou (F255). Diz o que varia no teste (`flow-cases.json`, F234): quem usa e o tamanho da lista, com um caso jogado duas vezes e um dito pela metade. Guarda `--subagents` ligada.
- `lib` (🧮 Contas): `client`, `mode: auto`, `explain: plain`, `ship: pr`. Uma feature `built` com a pilha no
  limite, uma em `review` já mergeada em `dev` (o `--sync` vê), e os pedidos da `app` adotados. Uma rc em prova (`v0.2.1-rc1`, cortada em `dev`), para a qual a `app` ainda não moveu: o item da `app` que move para a `lib` (`lib@v0.2.0`, na F7) ainda diz a versão de antes. O seu ledger tem um canon em que faltou o arquivo dos autoloads (F186): a cobertura e o código morto ficam em dúvida, e o doctor não pede remédio por eles. Nele também faltou ler como os arquivos de uma página se juntam, e a história que o git não abriu (F249): essas medidas saem com ⚪, sem número. Guarda `--verify`, deixa a revisão hostil desligada, e um `--dont-ask` que só vale em `manual`.
- `blog`: uma pasta nomeada na workspace, ainda sem Flow.
- `site`: nomeado na workspace, sem pasta.

**O exemplo vai primeiro.** Uma feature que muda o que o `flow.py` lê ou imprime muda este exemplo na mesma
branch e grava de novo a saída: `FLOW_REGOLD=1 python -m unittest tests.test_example`.
