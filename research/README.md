# Pesquisa: engenharia de software com agentes

A pesquisa do autor do Flow, ao lado do instrumento. A pergunta, as hipóteses e o método ficam escritos
antes de medir; cada achado aponta para os dados de onde saiu. Decisão: `docs/decisions/0006-four-aims.md`.

`[D]` é do autor; `[P]` é proposta do Claude, à espera de um sim, um corte ou outra versão.

## Pergunta

[D] 2026-12-13 · **Um canon melhor barateia a mudança?**

Canon é o conjunto de arquivos versionados que define um sistema: requisito, testes e código
(`skills/canon/references/principles.md`). "Barateia" quer dizer: a mesma ideia custa menos para quem
especifica e para o agente que implementa.

## Hipóteses

- **H1** [P] 2026-12-13 · Quanto maior o fecho de contexto dos módulos que um lote toca, mais tokens o
  agente gasta por linha mudada.
- **H2** [P] 2026-12-13 · Quanto menos do código os testes alcançam, mais itens voltam do teste na mão
  (notas do `/test-notes` sobre o que acabou de ser feito).
- **H3** [P] 2026-12-13 · Num hotspot (muda muito e é grande), um lote fica maior para uma ideia do mesmo
  tamanho.

## Método

- **Unidade:** o lote, uma linha do ledger (`.claude/flow-ledger.jsonl` de cada projeto).
- **Custo da mudança:** commits, arquivos, linhas `+/-` e testes, já no ledger; tokens e tempo ativo,
  quando o F3 gravar; itens que voltam do teste na mão.
- **Estado do canon:** o `canon_stats` gravado a cada release fechado (F11), e a linha de base dos repos
  (T8). GDScript só entra depois do F12.
- **Projetos:** só os do autor (Flow, Engine, os jogos, as libs). Nada medido no processo do trabalho
  entra aqui.
- **Variáveis de confusão,** registradas em cada linha e separadas na análise:
  - o modelo (a Engine já tem lotes de dois modelos);
  - a versão do Flow (de 0.3.1 a 0.3.7 nos ledgers de hoje);
  - o tamanho e o tipo do projeto (jogo, lib, ferramenta);
  - o tamanho da ideia, que o número de ids só aproxima.
- **Dados:** o que for cruzado ou congelado para um achado vai em `data/`, com a data e a origem.

## Achados

Nenhum ainda. Uma entrada por achado, a mais nova em cima:

```
### <data> · <o achado, numa frase>
- Hipótese: H<n>, a favor | contra | nenhuma
- Dados: `data/<arquivo>`, n lotes de <projetos>, de <data> a <data>
- O que muda no Flow: <um item do roadmap, ou nada>
```
