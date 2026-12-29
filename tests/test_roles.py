"""F174: the contract names who works in Flow, and a skill that opens an agent says which of them it is (decision 0024)."""
import re
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parent.parent / "skills"
AUXILIARIES = ("builder", "hostile reviewer", "verifier", "lab", "scout")
OPENS = re.compile(r"fresh agent|agent per angle|built by agents", re.I)
NAMED = re.compile(r"\*\*(?:the )?(" + "|".join(AUXILIARIES) + r")\*\*", re.I)


def sections(path: Path) -> dict[str, str]:
    """The text of a skill by its headings, with no frontmatter: that one tells when to use the skill, and opens nothing."""
    body = re.sub(r"\A---\n.*?\n---\n", "", path.read_text(encoding="utf-8"), flags=re.S)
    parts = re.split(r"(?m)^(#{1,4} .*)$", body)
    return dict(zip(["", *parts[1::2]], parts[::2]))


class RolesTest(unittest.TestCase):
    contract = (SKILLS / "flow" / "contract.md").read_text(encoding="utf-8")
    roles = contract[contract.index("## 11. The roles"):]

    def rows(self):
        head, *rows = [[c.strip() for c in line.strip("|").split("|")] for line in self.roles.splitlines()
                       if line.startswith("|") and "---" not in line]
        return head, {re.sub(r"[^a-z ]", "", r[0].lower()).strip(): r for r in rows}

    def test_the_contract_names_each_role_with_what_it_reads_returns_and_may_write(self):
        head, rows = self.rows()
        self.assertEqual(head, ["Role", "Does", "Reads", "Returns", "May write"])
        self.assertEqual(set(rows), {"the operator", "flow the controller", *(f"the {a}" for a in AUXILIARIES)})
        for name, cells in rows.items():
            self.assertEqual(len(cells), 5, name)
            self.assertTrue(all(cells), f"{name}: a blank says nothing")

    def test_only_the_controller_writes_the_plan_and_the_integration_branch(self):
        _, rows = self.rows()
        self.assertIn("the only one that writes the plan and the integration branch", " ".join(self.roles.split()))
        self.assertIn("the plan, the integration branch", rows["flow the controller"][4])
        for a in AUXILIARIES:
            self.assertRegex(rows[f"the {a}"][4], r"^(nothing|its own branch|new tests)", a)

    def test_a_call_carries_the_path_of_a_file_and_never_a_summary(self):
        self.assertIn("the path of each file, never a summary of it", " ".join(self.roles.split()))
        feature = " ".join((SKILLS / "feature" / "SKILL.md").read_text(encoding="utf-8").split())
        self.assertIn("the path of the plan as it was approved and the two commits of the diff", feature)

    def test_every_skill_that_opens_an_agent_names_its_role(self):
        opened = 0
        for path in sorted(SKILLS.glob("*/*.md")):
            if path.name == "contract.md":
                continue
            for title, text in sections(path).items():
                if OPENS.search(text):
                    opened += 1
                    with self.subTest(f"{path.parent.name}/{path.name} {title}"):
                        self.assertRegex(text, NAMED)
        self.assertGreaterEqual(opened, 5, "the search no longer sees the agents it was written for")

    def test_the_brief_of_the_hostile_reviewer_opens_by_its_role(self):
        for name in ("SKILL.md", "research.md"):
            self.assertIn("```\nYou are the hostile reviewer.", (SKILLS / "hostile" / name).read_text(encoding="utf-8"), name)

    def test_each_agent_of_feature_is_the_role_of_its_section(self):
        found = sections(SKILLS / "feature" / "SKILL.md")
        for start, role in (("### The hostile review", "hostile reviewer"), ("### `--verify`", "verifier"),
                            ("### `--subagents`", "builder"), ("### `--delegate`", "builder")):
            text = next(t for title, t in found.items() if title.startswith(start))
            self.assertIn(role, NAMED.findall(text), start)


if __name__ == "__main__":
    unittest.main()
