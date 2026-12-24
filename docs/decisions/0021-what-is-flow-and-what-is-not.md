# 0021: what is Flow and what is not

Status: accepted · 2026-12-24 · the line is the author's; the two questions that apply it are [P]

## The author's words

- 2026-12-23 · a tester asked for the hand test of each release as a spreadsheet, with a history per release, kept in
  Google Sheets or in a spreadsheet of Claude, and for `/test-notes` to read it and answer in it (F154, F155, F156).
- [D] 2026-12-24 · "eu acho que chegou a hora de começar a filtrar o que é flow e o que não é flow. não acho que isso
  seja flow. a preocupação desse usuário é: fez mil regras de negócio, tem 300 testes e tá demorando. Ele quer
  exportar os testes? ele pede ao flow que o faça. mas isso não tem q ser nativo do flow. não vamos gastar token com
  isso. mas eu acho que o que é flow nisso: a divisão do canon entre requisito, código e teste, e a estruturação do
  teste, junto com os remédios pra eventualmente o caso dele (excesso de cobertura ou redundância de cobertura)."

## What was decided

1. **Flow is the process and the canon.** The process: an idea becomes a plan, a build, a hand test and a release.
   The canon: requirement, code and tests, how each is structured, measured and remedied.
2. **A format, an export or a link to a tool of one project is not Flow.** Who wants it asks Flow for it in their own
   project: the agent builds it there, and that project's `flow.md` keeps how. Nothing native, and no tokens of Flow
   spent on it.
3. **Behind a request for a tool, look for the problem of the canon.** Here: many rules, hundreds of tests, a slow
   hand test. What is Flow in it is the structure of the tests (F129, the layer each test enters) and a remedy for
   coverage in excess or repeated (F157).
4. **Two questions for a request that comes in** [P]: does every project of Flow gain from it, or one? Is it about the
   process or the canon, or about a tool around them? One project, or a tool → it is answered as item 2 says, and it
   does not enter the plan.

## What moved

- F154, F155 and F156 left the plan, and the pack P77 with them. The tester's project goes on with its sheet, which it
  already keeps by hand, by its own `flow.md`.
- F157 entered P66, after F129.
