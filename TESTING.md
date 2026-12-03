# Testando o Flow

Obrigado por testar. O Flow ainda é privado (0.2.0): o que você achar aqui decide o que muda antes de ele
abrir.

## O que é, em uma linha

Um conjunto de skills do Claude Code que leva um projeto do plano à versão: você joga ideias no
`/roadmap`, constrói com `/feature`, abre os PRs com `/pr`, testa a build na mão, manda as notas no
`/test-notes` e fecha a versão com `/release`. O `/flow` diz onde você está e o que rodar em seguida.

## Instalar

Precisa de: [Claude Code](https://code.claude.com), Python 3.10+, git. O [`gh`](https://cli.github.com)
é opcional; sem ele, o `/pr` te entrega o texto e o link do PR em vez de abrir sozinho.

1. Descompacte o zip numa pasta que vai ficar (as skills apontam para ela).
2. Rode o instalador:
   - **Windows:** `powershell -ExecutionPolicy Bypass -File install.ps1`
   - **macOS / Linux:** `sh install.sh`

   Ele liga cada skill em `~/.claude/skills`. Se você já tiver uma skill com o mesmo nome (`/feature`,
   `/roadmap`, `/checklist`...), ela vai para `~/.claude/skills-backup-<data>` antes; nada é apagado.
3. No Claude Code: `/reload-skills` (ou abra uma sessão nova), depois `/flow`.

Para desinstalar: `install.ps1 -Uninstall` ou `sh install.sh --uninstall`, e devolva o backup, se houver.

## Um teste de 20 minutos

Num repo seu, de verdade, com git (de preferência um branch ou uma cópia):

1. `/flow init`, e escolha o jeito de trabalhar: `indie` (você sozinho), `client` (sozinho, escopo de um
   cliente), `team` (com outras pessoas, PRs com review). Ele propõe os arquivos e só escreve depois do seu
   sim.
2. `/roadmap` com umas ideias soltas, do jeito que você falaria ("quero X, o Y está lento, talvez Z").
3. `/checklist` para ver as 10 próximas.
4. `/feature <id>` em uma coisa pequena. Ele mostra o plano e espera. Responda, deixe construir.
5. `/flow` de novo: ele deve saber o que vem em seguida.

Rodado sem flags, nada é empurrado, aberto ou escrito em seu nome: os commits ficam locais. `--act` libera
push e PR; `--dont-ask` tira as paradas para o sim.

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

`README.md` (o resumo), `docs/DESIGN.md` (o desenho e de onde ele vem), `skills/flow/contract.md` (as
regras que toda skill segue).
