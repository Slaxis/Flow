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

---

# O que deu

Medido em 2026-12-31, com `claude-opus-5-6`. Dados: [`2026-12-31-receita-do-app-web.json`](2026-12-31-receita-do-app-web.json), com o texto dos dois pedidos.

| | Com a receita (3 apps) | Sem ela (3 apps) | |
|---|--:|--:|---|
| Energia da 1ª feature | 151 · 161 · 173 mil | 99 · 107 · 111 mil | separados: +51% na mediana |
| **Energia da 2ª feature** | **169 · 169 · 183 mil** | **114 · 125 · 126 mil** | **separados: +36% na mediana** |
| Arquivos de código na 2ª | 21 · 25 · 27 | 7 · 8 · 11 | separados |
| Linhas de código escritas na 2ª | 216 · 226 · 253 | 140 · 142 · 157 | separados |
| Propagação depois da 2ª | 7,9 · 7,9 · 12,1% | 12,0 · 12,4 · 14,1% | os lados se tocam |
| Aceitação da 2ª, com os dados antigos | 41/41 e 3/3, nos três | 41/41 e 3/3, nos três | iguais |

- **H-a, a principal: ao contrário.** A segunda feature custou mais no app com receita, nos três.
- **H-b: não se viu diferença,** pela regra escrita antes: um app com receita (12,1%) ficou acima de um sem (12,0%). Os outros dois ficaram bem abaixo.
- **H-c: confirmada.** A primeira feature custou mais.
- **H-d: confirmada.** Os seis fazem tudo o que foi pedido.

## Como ler

- A frase da receita "a segunda feature mexe na pasta do seu assunto" não aconteceu aqui: a mudança cruzava as camadas (a regra, o que se guarda, o
  aviso, a tela), e cada camada tem o seu arquivo. Mais arquivos por mudança, e mais linhas para ligar um no outro.
- Parte da diferença é a leitura da própria receita, que os agentes de um lado fazem e os do outro não. Ela não explica as linhas nem os arquivos a mais.
- **O lado sem receita não nasceu bagunçado:** só com os princípios da árvore, os três saíram com duas pastas de assunto, sem ciclo. A comparação é
  da receita com os princípios, e não com "tudo num arquivo".
- O que não foi medido: a décima mudança, um app grande, dois assuntos no mesmo app, a facilidade de uma pessoa entender a árvore (a razão de ser da F239), e outro
  tipo de segunda feature. São seis apps, um pedido e um modelo.

## A outra prova: o começo de verdade

O agente seguiu `/flow quero um site onde o pessoal do prédio reserva o salão de festas, sem dar briga de data` numa pasta vazia. **Valeu:** o primeiro pedaço nasceu nas pastas da
receita, com `layers.toml`, 0 violações, 0 ciclos, 17 imports lidos, 19 testes verdes, e a linha "🧱 as regras da reserva, o que fica guardado e as telas, cada um no
seu lugar; assim uma tela nova nunca mexe nas regras". Limites: as respostas da pessoa estavam escritas antes, e as duas revisões por outros agentes não rodaram.

O que ele achou no caminho virou item: o alarme falso da cobertura de testes (F253) e o que no texto do começo faz adivinhar (F255).
