# 0016: Flow cares for the instruction

Status: accepted · 2026-12-20 · F21 and F92 built 2026-12-20 (0.11.6); F57 to be built

## The author's words

- [D] "o flow é principalmente para os nao-software skills" (decision 0006, changed the same day).
- [D] "vamos focar no education com flow. no limite o flow assume que todo mundo é iniciante e da feedback de instrução pra aprimorar da instrução continuamente pq é a tarefa que ele zela. então o zelo dele vai ser reconhecido pelo operador, já que ele está sendo usado justamente pra zelar pela qualidade".
- [D] "é a linguagem do repo que o operador pode ser mais ou menos familiar, entao ainda nao vamo sumarizar uma variavel latente intra repo "operador" mas pode ser uma ideia bem pro futuro".
- [D] "acho quie tem q ter o minimo de sinal de qualidade de instruçaõ em todos os modos. O flow precisa ser cauteloso e assumir baixa qualidade de instrução de todos os operadores, de inicio. ele está zelando pelo o repo fazendo isso".

## What was decided

1. **Everyone is a beginner, to start.** Flow takes every instruction as one to sharpen, in every mode, with no
   flag: caring for the instruction is part of its job, as caring for the canon is.
2. **It teaches by the author's own words,** never by a lesson: beside an instruction it read, the sharper way of
   saying it (F92), at least one signal in each report of the triage.
3. **The quality belongs to the repo** (F21): "as instruções deste repo", in its own ledger. No name, no person, no
   comparison between people; one repo may read poorly and another well, by the language of each. It starts low,
   not neutral, and rises with what the triages show. [D] "e um estimador dinamico do tipo q_t+1 = q_t com alguma
   correção, nao so um estimador local daquela instrucao": `q ← q + α (y − q)` from `q = 0.3`, where `y` is the share
   of a triage's notes with no noise (one the plan already had, one merged, a conflict) and `α = n / (n + 5)` grows
   with its notes. A note on something that works and was not seen is Flow's, not noise.
4. **The domain is the language** (F57): the plans and reports speak of the things of the domain, and the author
   learns by using them.
5. **The focus:** these come next, before the carousel (P47), which keeps its plan.

An operator variable inside a repo is an idea for later [P].

## Changed on 2026-12-20 (F94)

[D] Test of 0.11.6: "nao ta claro pra mim q isso é uma recomendação pra melhorar minha instrução [...] acho que
Afinar ta muito ruim"; "acho que Dica de Instrução fica melhor, é tipo um "Dica do Dia" instrumentalizado". The
section is **💡 Dica de instrução**, under it the line "um jeito mais claro de pedir a mesma coisa". The chip of the
quadrant that said "afinar" says **🔵 ruído**: "ruido é perfeito", the word of the theory, $I_t = i_t + $ ruído.

## Changed on 2026-12-20 (F95)

[D] "torna a dica uma config ligavel / desligavel do flow. pode ser q tenha algum pro que nao queira dicas e nem ser
chamada a atenção sobre seu prompt skills". The tip and the 💬 line are the flag `tips`, on by default (point 1
stands: everyone a beginner, to start); `/flow config --no-tips` keeps them off in a project, and the quality is
still worked out from the ledger, ready when they come back.
