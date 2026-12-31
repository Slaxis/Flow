# A receita do app web barateia a segunda feature?

T107. **O plano desta página foi escrito e commitado antes de qualquer medida.** Os resultados entram abaixo dele, sem mudar o plano.

## Pergunta

Um app web pequeno que nasce na arrumação da receita (`skills/canon/recipes/web.md`, tamanho `app`) custa menos para mudar do que o
mesmo app construído só com os princípios da árvore (contrato, seção 6)?

## Hipóteses

- **H-a (a principal):** a segunda feature gasta menos energia no app com receita.
- **H-b:** o app com receita tem menor custo de propagação, depois da segunda feature.
- **H-c:** a primeira feature gasta mais energia no app com receita.
- **H-d:** a receita não muda o que funciona: os dois lados passam nos mesmos testes de aceitação.

## Como se mede

- **Seis apps, três de cada lado,** a partir do mesmo pedido, inventado: a lista de presença de um futebol semanal, com lista de espera. Não é o
  exemplo da receita, para que ela não entregue a resposta.
- Cada app é feito por dois agentes novos, do mesmo modelo: um constrói a primeira feature; o outro, que não viu o primeiro, constrói a segunda. O texto
  da segunda é igual nos seis. A única diferença entre os lados é o `flow.md`: `recipe: web, size app`, com o endereço da receita, ou `recipe: none`.
- Só a biblioteca padrão do Python, para não depender de instalação. O contrato de HTTP é dado no pedido.
- **Energia:** a do Flow, tokens pesados pelo preço, lida da conversa de cada agente.
- **Canon:** `canon_stats` depois de cada feature. **Aceitação:** uma suíte que os agentes não veem, incluindo abrir, na segunda, os dados gravados pela primeira.

## O que conta como resposta

Com três de cada lado, só se diz que há diferença quando **os três valores de um lado ficam todos abaixo dos três do outro** (por acaso, 1 vez
em 20 em cada direção). Senão: "não se viu diferença", com os números. Um app que falha na aceitação continua na conta, e é dito.

- H-a confirmada → a receita deixa de ser só proposta para o tamanho `app`.
- Sem diferença → a receita diz isso, e fica pelo que se vê no canon, se H-b valer.
- Ao contrário → a receita é revista, com a pergunta ao autor.

**Fora do alcance:** os tamanhos `page` e `system`, projetos longos, outras linguagens e outros modelos. A segunda feature é a primeira mudança
de um app, não a vigésima, que é onde a arrumação deveria pagar mais.

## A outra prova

Um agente faz o começo de verdade (`/flow <pedido>`) numa pasta vazia, seguindo a skill, com as respostas de alguém que não programa. Vale se o primeiro pedaço
nascer nas pastas da receita, com `layers.toml`, 0 violações com imports lidos, e a linha 🧱 em palavras de todo dia.
