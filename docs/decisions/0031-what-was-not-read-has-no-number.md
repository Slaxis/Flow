# 0031: what was not read has no number

Status: accepted · 2026-12-31 · [P], from two hostile reviews and the round of T109; it extends 0028

## Where it came from

- A memory game with 26 green tests read 0% of tests and 5 dead files: its page joins the files by plain `<script>` tags, and the
  canon follows imports. The doctor asked for a remedy, and its author had never programmed.
- A repo git refuses to open (a container, a shared disk) read as one with no commits. A Python package with no `__init__.py` read as one
  with no imports, so its "0 violations" proved nothing.

## The decision

- **Read, where it is cheap and safe with the standard library.** An import of a folder with no `__init__.py` leads to its file by the path. The
  plain scripts of a page are joined by the names one declares at its top level and the others use; a test reaches them the same way.
- **Where it still cannot be read, there is no number.** The canon measures twice: with the links it read, and with every one there may
  be and was not read. A measure that lands in the same zone both times stands, so code no test can reach still reads red. One that
  would change zone has no value: not in the score, no zone, ⚪ in the block and in the doctor, with the reason in everyday words.
- **The doctor asks nothing by a measure not read,** nor by what it was in a release before: that one may have been the guess.
- [P] 2027-01-01 (F257) **Nor by one that says nothing at this size.** Above its green, the propagation of a project of fewer than 30 code files
  shows its number with ⚪, out of the score, and the reason in everyday words: it says how few the files are. A cycle and code no test reaches are told at any size.
- The autoloads of Godot (0028) stay as they are: there the value is shown, in doubt.

## What it costs

- Names are read by patterns, not by a parser: a local name equal to a global one of another file is left out, and a name
  shared by a way no pattern knows leaves its page "not read".
- A page whose scripts truly have nothing to do with each other reads the same as one that hides how they join.
- A project with a page of plain scripts, or with folders with no `__init__.py`, sees its numbers move at the next release with no change of its
  own: more links read, so more cycles and more propagation found, more code reached by tests and less called dead.
