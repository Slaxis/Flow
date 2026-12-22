# Testando o Flow

Obrigado por testar! O que você achar aqui decide o que muda no próximo release.

## O que é

Você diz ao Claude Code o que quer no seu projeto e testa o resultado. O Flow faz o resto: anota o
pedido, escreve o código e os testes, monta uma versão nova e para quando é a sua vez de testar.

👉 **Abra a `flow-cheat-sheet.html`, nesta pasta.** É uma tela só: um pedido, a instalação e os três comandos para você se virar.
Quando quiser saber mais, `flow-commands.html` tem todos os comandos, dois exemplos e o que quer dizer cada palavra.

## Instalar (5 minutos)

Você precisa do [Claude Code](https://code.claude.com), do Python (3.10 ou mais novo) e do git.

1. Cole uma linha no terminal. No Windows, no PowerShell:

   ```powershell
   irm https://raw.githubusercontent.com/Slaxis/Flow/main/install.ps1 | iex
   ```

   No Mac ou no Linux:

   ```sh
   curl -fsSL https://raw.githubusercontent.com/Slaxis/Flow/main/install.sh | sh
   ```

2. No Claude Code, escreva `/reload-skills`, ou abra uma sessão nova.

O instalador confere se falta algo e diz o quê. Se você já tinha um comando com o mesmo nome, ele é guardado
numa pasta de backup; nada é apagado.

## O teste (20 minutos)

Use um projeto seu, com git. Se tiver medo de estragar, faça uma cópia antes.

1. **`/flow init`**: ele pergunta como você trabalha (sozinho, para um cliente, em time) e o modo.
   Escolha o **automático** se não souber. Ele mostra os arquivos que vai criar e só cria depois do seu sim.
2. **`/flow` + o que você quer**, do jeito que falaria: "quero um botão de exportar, e a busca está lenta".
   Ele planeja, faz e para pedindo o seu teste.
3. **Teste de verdade** e escreva **`/flow` + o que achou**: "exportar funcionou, a busca continua lenta".
   Ele transforma isso em pedidos novos e segue. Quando estiver bom, `/flow tá bom` fecha a versão.

Atalho: `/f` é o mesmo que `/flow`, e `/f` sozinho quer dizer "segue" (o `/flow yes`).

**O que mais queremos ver testado:** antes de te entregar, outro agente, que não escreveu o código, tenta quebrar o
que foi feito. É a revisão hostil. Ela já vem ligada, e `/hostile` sozinho sugere 5 pontos do seu projeto para
atacar e espera você escolher. O que ele acha entra sozinho no seu plano, já com prioridade. Cada ataque gasta bastante do seu limite do Claude.

🔒 Ele nunca publica nada em seu nome (GitHub, PR, tag) e nunca fecha uma versão sem o seu teste.

Se travar: `/flow --manual` mostra onde você está. Se o `/flow` não aparecer, escreva `/reload-skills`
ou abra uma sessão nova.

## O que eu quero saber

- **Onde você travou?** Cole a mensagem que apareceu.
- **O que sobrou?** Pergunta demais, texto longo demais, passo que não fazia sentido?
- **O que faltou?** Algo do seu jeito de trabalhar que não coube?
- **A revisão hostil achou algo?** Era um bug de verdade, ou alarme falso?
- **A cheat sheet ajudou?** Você entendeu o que fazer só com ela?
- Seu sistema (Windows, Mac, Linux) e o modo que você escolheu.

Manda do jeito que sair: em tópicos, num áudio, num print, ou numa
[issue do GitHub](https://github.com/Slaxis/Flow/issues).

## Atualizar e desinstalar

- **Versão nova:** o Flow procura uma vez por dia, quando você abre uma sessão, e se atualiza sozinho. Ele avisa
  quando fez. Se você mexeu nos arquivos dele, ele só avisa que saiu uma versão.
- **Tinha instalado pelo zip?** Cole a linha de instalar. Os comandos passam a usar a cópia do GitHub, e a pasta
  antiga pode ir para o lixo.
- **É seguro?** Pergunte ao Claude Code, em qualquer projeto: **o flow é seguro?** Ele responde a partir do
  `SECURITY.md`: o que roda sozinho, o que vai para a rede, quem pode mudar isso e como desligar a atualização.
- **Tirar o Flow:** abra o Claude Code na pasta `.claude/flow`, dentro da sua pasta de usuário, e escreva
  **desinstale o flow**.

## Para quem quer mais

`README.md` (o resumo, em inglês), `docs/CHANGES.md` (o que mudou em cada versão) e
`skills/flow/contract.md` (as regras que todo comando segue).
