# O Flow em palavras simples

[D] 2026-12-24 · o autor explicou o Flow a um amigo, de improviso e sem matemática, e pediu para guardar a
essência: "é uma forma de explicar o flow sem matemática, de maneira mais simples". Este texto é essa
explicação, arrumada; as palavras dele estão no fim. A teoria inteira, com as medidas, está em
[`canon-theory.md`](canon-theory.md).

## Em três frases

Todo projeto tem a sua bíblia, o canon: o que foi pedido, o código e os testes. Você pede e testa; um agente
constrói, e gasta energia para isso. O Flow conduz esse vaivém como um processo de software e persegue uma
pergunta só: como deixar você mais satisfeito gastando menos energia?

## A explicação

1. **A bíblia do projeto.** Cada projeto é um canon de três partes: o requisito (o que foi pedido), o código
   e os testes.
2. **Quem faz o quê.** Você é o operador. A cada passo, você instrui um agente, por uma skill, a fazer uma
   coisa. O agente gasta energia (tokens) para fazer a mudança.
3. **O teste.** Você testa e conta o que achou, do seu jeito. Esse retorno livre mostra a sua satisfação:
   algumas coisas ficaram completas, outras estão erradas, outras você quer diferentes.
4. **A conta.** Tudo isso se mede: a satisfação de um lado, a energia do outro. A pergunta que o Flow
   persegue é como dar mais da primeira gastando menos da segunda.
5. **O processo.** Enquanto isso, o Flow conduz você por um processo de software: os pedidos viram uma lista
   de features, e cada feature é construída, testada, revisada e fechada.
6. **Cada um no seu nível.** Quem não programa fica no `/flow auto`: só testa e conta o que achou. Quem quer
   o controle usa o `/flow manual`: revisa feature a feature e liga parâmetros como `--subagents`, para
   construir em paralelo. Cada operador usa o que sabe e consegue.
7. **Por que espalhar.** Quanto mais gente usa, mais retorno chega. O retorno melhora a ferramenta, e a
   ferramenta melhor serve a todos.

## O que o pitch não diz

- É para onde o Flow vai. Hoje a satisfação, a energia e o estado do canon já são medidos e gravados a cada
  rodada; as regras de escolha ainda são escritas à mão (o quadrante, o remédio, a lista de prioridades). A
  teoria diz o que está provado e o que é hipótese.
- "Bíblia" é a imagem do autor para o canon; nos comandos e nos relatórios a palavra é canon.

## As palavras do autor

> a ideia é a seguinte: cada projeto teu é uma bíblia: requisito, código, teste. você é o operador. a cada
> passo, você instrui um agente usando uma skill pra fazer uma parada. o agente gasta uma energia (token) pra
> fazer a mudança. você testa, e o resultado desse teste, pelo teu feedback livre, demonstra sua satisfação:
> algumas coisas tão completas, outras tão erradas, outras você quer mudar. tudo isso pode ser quantificado.
> e o agente tenta resolver: como eu maximizo a satisfação do operador, gastando pouca energia? é o que ele
> tenta fazer, em paralelo a conduzir você num processo de software. requisições viram uma lista de
> features, que são criadas, testadas, revisadas e finalizadas.
>
> só que aí cada operador escolhe o seu nível de automação. alguns amigos meus que não sabem nada ficam em
> /flow auto, só dando feedback de teste. outros micram mais no /flow manual, revisando feature a feature e
> usando parâmetros como --subagents pra paralelizar. então cada usuário vai usar o que sabe e consegue.
>
> e aí eu tô espalhando, porque galera usando eu pego feedback, melhora a minha ferramenta e melhora a
> ferramenta de geral.
