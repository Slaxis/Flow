# Pesquisa: engenharia de software com agentes

A pesquisa do autor do Flow, ao lado do instrumento. A pergunta, as hipóteses e o método ficam escritos
antes de medir; cada achado aponta para os dados de onde saiu. Decisão: `docs/decisions/0006-four-aims.md`.

`[D]` é do autor; `[P]` é proposta do Claude, à espera de um sim, um corte ou outra versão.

Para explicar o Flow a alguém sem matemática: [`pitch.md`](pitch.md), o Flow em palavras simples.

Leituras ainda sem achado: [`data/2026-12-24-fases-dos-tres-blocos.md`](data/2026-12-24-fases-dos-tres-blocos.md), o que a
literatura diz dos três blocos do canon ao longo da vida de um projeto (a base do T86); e
[`data/2026-12-25-fontes-complexidade-fabrica-e-agentes.md`](data/2026-12-25-fontes-complexidade-fabrica-e-agentes.md),
o que ela diz dos tipos de decisão dentro da complexidade e do remédio de cada forma, da fábrica escura e de agentes
que chamam agentes (a base da decisão 0024, a equipe do Flow). Medido sobre ela:
[`data/2026-12-29-agentes-com-nome.md`](data/2026-12-29-agentes-com-nome.md), o modelo e a carga em que um agente com nome roda.

Medido com o plano escrito antes: [`data/2026-12-31-receita-do-app-web.md`](data/2026-12-31-receita-do-app-web.md), a receita do app web contra
os princípios da árvore sozinhos. Num app pequeno, as duas primeiras features custaram mais com a receita.

## Pergunta

[D] 2026-12-13 · **Um canon melhor barateia a mudança?**

Canon é o conjunto de arquivos versionados que define um sistema: requisito, testes e código
(`skills/canon/references/principles.md`). "Barateia" quer dizer: a mesma ideia custa menos para quem
especifica e para o agente que implementa.

## Hipóteses

Moram em [`canon-theory.md`](canon-theory.md#hipóteses), junto com o modelo e as medidas que as testam
(H1 a H22); o que saiu do texto está em [`canon-theory-notas.md`](canon-theory-notas.md). Aqui não se repetem, para não divergirem.

## Método

- **Unidade:** o lote, uma linha do ledger (`.claude/flow-ledger.jsonl` de cada projeto).
- **Custo da mudança:** commits, arquivos, linhas `+/-` e testes, já no ledger; tokens e tempo ativo, desde
  o F3 (0.12.4); itens que voltam do teste na mão.
- **Estado do canon:** o `canon_stats` gravado a cada release fechado (F11), e a linha de base dos repos
  (T8, `data/2026-12-14-canon-baseline.md`, refeita por `baseline.py`). GDScript entra desde o F12.
- **Projetos:** só os do autor (Flow, Engine, os jogos, as libs). Nada medido no processo do trabalho
  entra aqui.
- **Variáveis de confusão,** registradas em cada linha e separadas na análise:
  - o modelo (a Engine já tem lotes de dois modelos);
  - a versão do Flow (de 0.3.1 a 0.3.7 nos ledgers de hoje);
  - o tamanho e o tipo do projeto (jogo, lib, ferramenta);
  - o tamanho da ideia, que o número de ids só aproxima.
- **Dados:** o que for cruzado ou congelado para um achado vai em `data/`, com a data e a origem.

## Achados

Uma entrada por achado, a mais nova em cima.

### 2026-12-21 · O tamanho da mudança explica a maior parte da energia de um lote
- Hipótese: nenhuma; leitura exploratória, que deu origem a H15, H16 e H17.
- Dados: `data/2026-12-21-energia-dos-lotes.md`, 13 lotes do Flow, de 2026-12-20 a 2026-12-21. A correlação entre o log
  da energia e o log das linhas é 0,87, e fica entre 0,84 e 0,90 tirando um lote de cada vez. A revisão hostil gastou 77
  mil tokens por bug do lote.
- O que muda no Flow: nada ainda. Comparar modos e efforts pela energia de uma feature, sem descontar o tamanho, engana.

### 2026-12-16 · Duas das três medidas vermelhas do Flow eram erro da régua
- Hipótese: nenhuma; é uma ameaça ao instrumento, e a origem da regra "confirmar o diagnóstico antes de
  tratar" dos remédios.
- Dados: `data/2026-12-16-placar-e-remedios.md`, os três últimos releases do Flow medidos de novo com a
  régua de hoje. Na 0.4.0 o bloco mostrava três vermelhas: complexidade (22 funções), commits cruzados
  (100%) e cobertura de testes (50%). A segunda era 1 commit em 134; a terceira não via o `build.py`, que
  o teste roda pelo caminho, e contava `research/` como produto. Só a primeira era do código. Um estudo
  de 2026 achou a mesma proporção num detector de arquitetura: 63,1% de falsos
  (`data/2026-12-16-fontes-remedios-e-escada.md`).
- O que muda no Flow: a régua foi consertada (F40, F41), o que fecha o achado de 2026-12-14 abaixo; e o
  remédio abre o código antes de propor qualquer coisa (F42).

### 2026-12-16 · Na linha de base, seis de nove projetos pedem o mesmo remédio
- Hipótese: nenhuma; orienta a ordem de construção dos remédios.
- Dados: `data/2026-12-16-placar-e-remedios.md`, a linha de base `C_0` de 9 projetos (T8) passada pela
  conta do puxão. Seis pedem modularizar (cinco deles por ciclos), dois pedem simplificar, um pede apagar.
- Correção de 2026-12-27 (T94): são cinco. O sexto e o que pede apagar estão no amarelo estável, que não se trata.
- O que muda no Flow: o primeiro remédio a construir é modularizar (F42). E um ciclo conta duas vezes na
  nota ("ciclos" e "módulos em ciclo"): a teoria propõe contar as duas medidas como uma.

### 2026-12-14 · O alcance dos testes do canon não vê testes que rodam o código por processo
- Hipótese: nenhuma; é uma ameaça ao instrumento (C2 na numeração de hoje, H2).
- Dados: `data/2026-12-14-canon-baseline.md`, a linha de base `C_0` de 9 projetos (T8). O Flow tem 83
  testes, todos passando, e alcance 0,25: os testes chamam `flow.py` e `build.py` por `subprocess`, e o
  grafo de imports não liga um teste ao script que ele roda.
- O que muda no Flow: nada ainda; o alcance do Flow fica fora da H2 até o canon ver chamadas por processo
  (sugestão S14).

O formato de uma entrada:

```
### <data> · <o achado, numa frase>
- Hipótese: H<n>, a favor | contra | nenhuma
- Dados: `data/<arquivo>`, n lotes de <projetos>, de <data> a <data>
- O que muda no Flow: <um item do roadmap, ou nada>
```
