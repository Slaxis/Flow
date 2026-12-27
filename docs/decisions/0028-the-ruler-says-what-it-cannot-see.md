# 0028: the ruler says what it cannot see

Status: accepted · 2026-12-27 · the warning is the author's; which measures stop asking for a remedy is [P], approved

## The author's words

- [D] 2026-12-25 · "A régua do /canon dá alarme falso em biblioteca de Godot"; "Avisar quando o arquivo de autoload da
  linguagem não existe no repo [...] O aviso sai no /canon e no /flow doctor".
- [D] 2026-12-27 · `/f` to the plan of F186 and to its two recommendations.

## The decision

- A language read by data may take links from a file outside the code (`autoload.file`). When the repo uses the language
  and has no such file, but registers them another way (`autoload.registered_by`: in Godot, a call of
  `add_autoload_singleton`), the canon says which file it did not find and which measures may be wrong
  (`graph.blind_spots`, kept in the line of the release as `blind_spots`).
- **A link not seen errs in one direction.** Test coverage and dead code can only look worse than they are: in doubt,
  the doctor shows their value with ⚪, with no urgency, and asks no remedy by them. Cycles, propagation and mass can
  only be hidden: their alerts stand.
- The first release that takes the measure for sure starts it again, with nothing before it to have risen from.
- Flow does not read by itself the autoloads a plugin registers: the project says where they are, in its own language
  file. The one library seen registers them by a table no general pattern reads.

## What it costs

- A library that only tells its users to register an autoload by hand gets no warning: nothing in its code says so. The
  sign was added when, of five libraries of the author with no `project.godot`, four turned out to register none.
- The score of the canon still counts the measures in doubt.
- A release measured before this has no mark: the doctor changes from the next one measured.
