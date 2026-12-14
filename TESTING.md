# Testando o Flow

Obrigado por testar. O Flow ainda é privado (a versão está em `skills/flow/VERSION`): o que você achar aqui decide o que muda antes de ele
abrir.

## O que é, em uma linha

Um conjunto de skills do Claude Code que leva um projeto do plano à versão. Você diz o que quer e testa;
o `/flow` faz o resto: planeja, constrói, monta a versão e para quando é a sua vez (testar, publicar, dar
ideias). Quem quiser dirigir cada passo usa `/flow --manual` e as skills uma a uma.

## Instalar

Precisa de: [Claude Code](https://code.claude.com), Python 3.10+, git. O [`gh`](https://cli.github.com)
é opcional; sem ele, o `/pr` te entrega o texto e o link do PR em vez de abrir sozinho.

1. Descompacte o zip numa pasta que vai ficar (as skills apontam para ela).
2. Abra o Claude Code nessa pasta e diga: **instale o flow**.

O agente confere o que precisa, instala e te diz o próximo passo. Se você já tiver uma skill com o mesmo
nome (`/feature`, `/roadmap`, `/checklist`...), ela vai para `~/.claude/skills-backup-<data>` antes;
nada é apagado.

Para atualizar, descompacte o zip novo numa pasta nova, abra o Claude Code nela e diga **atualize o
flow**: ele religa as skills à pasta nova e mostra o que mudou desde a sua versão (a lista está em
`docs/CHANGES.md`). Depois a pasta antiga pode ser apagada.

Para desinstalar, diga **desinstale o flow** na mesma pasta, ou rode `install.ps1 -Uninstall` (Windows)
ou `sh install.sh --uninstall` (macOS, Linux).

## Um teste de 20 minutos

Num repo seu, de verdade, com git (de preferência um branch ou uma cópia):

1. `/flow init`, e escolha o jeito de trabalhar: `indie` (você sozinho), `client` (sozinho, escopo de um
   cliente), `team` (com outras pessoas, PRs com review), e o modo: automático (recomendado) ou manual.
   Num projeto que já usa o Flow, `/flow auto` verifica o repo e liga o automático; `/flow semi` liga o
   semi-automático, que mostra o plano de cada release e espera o seu `/flow sim` antes de construir.
   Ele propõe os arquivos e só escreve depois do seu sim.
2. `/flow` com umas ideias soltas, do jeito que você falaria ("quero X, o Y está lento, talvez Z"). Ele
   planeja, constrói o primeiro pedaço, monta a versão e para pedindo o seu teste.
3. Teste. Depois `/flow` com o que você achou ("testei, o X ficou bom, o Y quebrou"). Ele tria, segue
   construindo e para de novo no próximo teste.

🔒 Em qualquer modo, nada é empurrado, aberto ou escrito em seu nome sem `--act`, e uma versão só fecha
depois do seu teste. No `--manual`, cada skill para e espera o seu sim.

## O que eu quero saber

- **Onde travou:** a skill pediu algo que não fazia sentido, errou o estado, quebrou o script?
  Cole a mensagem.
- **Onde sobrou:** pergunta demais, relatório longo demais, cerimônia demais para o tamanho do projeto?
- **Onde faltou:** algo do seu jeito de trabalhar que não coube (outro tracker, outro fluxo de branch,
  monorepo, outra linguagem)?
- **O `/flow init` acertou o seu projeto?** O que você teve de corrigir no `flow.json`?
- Sistema, versão do Claude Code e qual preset você usou.

Manda do jeito que sair, em tópicos ou num áudio. Se der, junte o `.claude/flow.json` do projeto e a saída
de `python ~/.claude/skills/flow/scripts/flow.py`.

## Para ler mais

`README.md` (o resumo), `docs/CHANGES.md` (o que mudou), `skills/flow/contract.md` (as
regras que toda skill segue).
