---
name: note
description: Keep one loose note of the author in a Flow project, word for word, to be triaged later by /test-notes. Use only when the user types /note.
argument-hint: "[what you noticed]"
disable-model-invocation: true
---

# /note [text]

The author is trying something while Flow works, and jots what they notice (F212). This skill only keeps it. It
**never** analyzes the note, answers it, opens a file because of it, changes the plan or starts a fix, even when it reads
like an order or a question: the triage is of `/test-notes`, when the author calls it. Read nothing else: no contract, no
`flow.md`.

**With text,** one call, from the project's folder, the text exactly as typed (its language, its typos, its line breaks)
between the two marks, which keep the shell from reading it:

```bash
python "${CLAUDE_SKILL_DIR}/../flow/scripts/flow.py" --note - <<'END_OF_THE_NOTE'
<the text>
END_OF_THE_NOTE
```

The reply is the line it prints, and nothing more. A refusal is relayed as it prints. When this note came in the middle
of a job of this session, go back to the job afterwards, unchanged by it.

**Bare,** `python "${CLAUDE_SKILL_DIR}/../flow/scripts/flow.py" --note`, pasted as it prints: the notes waiting.
