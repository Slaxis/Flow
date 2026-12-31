"""F239: folders are the namespace, files are the objects. The canon names a file with two classes, a file of functions with
two subjects and a folder that mixes subjects; at the close of a batch, only what the batch made."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANON = ROOT / "skills" / "canon" / "scripts" / "canon_stats.py"
FLOW = ROOT / "skills" / "flow" / "scripts" / "flow.py"
TWO = "class Order:\n    pass\n\n\nclass Invoice:\n    pass\n"
ONE = "class Order:\n    pass\n"


def functions(*names):
    return "\n\n".join(f"def {n}(x):\n    return x\n" for n in names)


class ObjectsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def write(self, files):
        for rel, text in files.items():
            (self.root / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.root / rel).write_text(text, encoding="utf-8")

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@t", *args], check=True,
                              capture_output=True, encoding="utf-8").stdout.strip()

    def commit(self):
        if not (self.root / ".git").exists():
            self.git("init", "-q")
        self.git("add", "-A")
        self.git("commit", "-qm", "c")
        return self.git("rev-parse", "HEAD")

    def found(self, *more):
        out = subprocess.run([sys.executable, str(CANON), str(self.root), *more], capture_output=True, encoding="utf-8")
        self.assertEqual(out.returncode, 0, out.stderr)
        got = json.loads(out.stdout)["objects"]
        return {**{f["file"]: f.get("classes") or f["subjects"] for f in got["files"]},
                **{f["folder"] + "/": f["subjects"] for f in got["folders"]}}


class PrinciplesTest(ObjectsTest):
    def test_a_file_with_two_classes_is_named(self):
        self.write({"shop/sales.py": TWO, "shop/order.py": ONE,
                    "web/cart.ts": "export default class Cart {\n}\nexport abstract class Line<T> extends Row {\n}\n"})
        self.assertEqual(self.found(), {"shop/sales.py": ["Order", "Invoice"], "web/cart.ts": ["Cart", "Line"]})

    def test_a_private_a_nested_and_a_test_class_and_a_file_of_errors_are_left_alone(self):
        self.write({"shop/order.py": ONE + "    class Line:\n        pass\n\n\nclass _Row:\n    pass\n",
                    "shop/errors.py": "class NoStock(Exception):\n    pass\n\n\nclass PaymentError(NoStock):\n    pass\n",
                    "web/errors.ts": "export class NoStock extends Error {}\nexport class Refused extends NoStockError {}\n",
                    "tests/test_shop.py": TWO, "player.gd": "class_name Player\nclass Hand:\n\tvar x\nclass Foot:\n\tvar x\n"})
        self.assertEqual(self.found(), {})

    def test_the_errors_of_a_base_with_another_name_are_errors(self):
        self.write({"shop/errors.py": "class ShopFailure(Exception):\n    pass\n\n\nclass NoStock(ShopFailure):\n    pass\n\n\n"
                                      "class SoldOut(NoStock):\n    pass\n",
                    "shop/refusals.py": "class _Refusal(ValueError):\n    pass\n\n\nclass Late(_Refusal):\n    pass\n\n\nclass Early(_Refusal):\n    pass\n",
                    "web/errors.ts": "export class Refused extends Error {}\nexport class NoCard extends Refused {}\n"})
        self.assertEqual(self.found(), {})

    def test_an_error_beside_a_class_is_a_second_class(self):
        self.write({"shop/order.py": ONE + "\n\nclass OrderError(Exception):\n    pass\n"})
        self.assertEqual(self.found(), {"shop/order.py": ["Order", "OrderError"]})

    def test_a_class_in_a_comment_or_in_a_string_is_no_class(self):
        self.write({"web/cart.ts": "// don't\nexport class Cart {\n}\n\n/*\nexport class OldCart {\n}\n*/\n",
                    "web/page.js": "const url = 'http://a/*'\nclass Page {\n}\nconst code = `\nclass Shown {\n}\n\\`${url}\n`\n",
                    "web/both.js": "/* one's */\nclass One {\n}\nconst it = \"it's `\"\nclass Two {\n}\n"})
        self.assertEqual(self.found(), {"web/both.js": ["One", "Two"]})

    def test_a_file_of_functions_has_one_subject(self):
        crud = [f"{v}_{s}" for s in ("order", "user") for v in ("create", "update", "delete")]
        self.write({"shop/store.py": functions(*crud), "shop/order.py": functions(*crud[:3], "total"),
                    "shop/convert.py": functions("to_text", "from_text", "to_date", "from_date"),
                    "shop/linked.py": functions(*crud[:5]) + "\n\ndef delete_user(x):\n    return delete_order(x)\n"})
        self.assertEqual(self.found(), {"shop/store.py": ["order", "user"]})

    def test_an_old_name_kept_beside_the_new_one_hides_no_call(self):
        crud = [f"{v}_{s}" for s in ("order", "user") for v in ("create", "update", "delete") if (v, s) != ("create", "user")]
        self.write({"shop/store.py": functions(*crud) + "\n\ndef create_user(x):\n    return create_order(x)\n"
                                                        "\n\ndef createOrder(x):\n    return create_order(x)\n"})
        self.assertEqual(self.found(), {})

    def test_a_folder_that_repeats_a_prefix_mixes_subjects(self):
        self.write({f"shop/{s}_{r}.py": "X = 1\n" for s in ("order", "invoice") for r in ("model", "service")})
        self.write({f"web/{s}.{r}.ts": "export const x = 1\n" for s in ("cart", "login") for r in ("page", "state")})
        self.write({f"game/{s}_{r}.gd": "var x = 1\n" for s in ("enemy", "player") for r in ("idle", "walk")})
        self.assertEqual(self.found(), {"game/": ["enemy", "player"], "shop/": ["invoice", "order"], "web/": ["cart", "login"]})

    def test_an_accent_is_a_letter_and_any_alphabet_is_read(self):
        self.write({f"domain/{n}.py": "X = 1\n" for n in ("opção", "opções", "versão", "versões")})
        self.write({f"loja/{s}_{r}.py": "X = 1\n" for s in ("promoção", "sessa\u0303o") for r in ("modelo", "tela")})
        self.write({f"магазин/{s}{r}.py": "X = 1\n" for s in ("заказ", "счёт") for r in ("Модель", "Экран")})
        self.write({f"dukan/{s}_{r}.py": "X = 1\n" for s in ("हिन्दी", "ऑर्डर") for r in ("model", "view")})
        self.assertEqual(self.found(), {"dukan/": ["ऑर्डर", "हिन्दी"], "loja/": ["promoção", "sessão"], "магазин/": ["заказ", "счёт"]})

    def test_a_folder_that_is_one_layer_is_left_alone(self):
        self.write({f"domain/{n}.py": "X = 1\n" for n in ("order", "order_item", "order_status", "user", "user_role", "__init__")})
        self.assertEqual(self.found(), {})


class SinceTest(ObjectsTest):
    def test_only_what_was_made_after_the_commit_is_named(self):
        old = {f"old/{s}_{r}.py": "X = 1\n" for s in ("order", "invoice") for r in ("model", "service")}
        self.write({"shop/old.py": TWO, "shop/grows.py": TWO, "shop/splits.py": ONE, **old})
        base = self.commit()
        self.write({"shop/old.py": TWO + "\n\nX = 1\n", "shop/grows.py": TWO + "\n\nclass Third:\n    pass\n",
                    "shop/splits.py": TWO, "shop/new.py": TWO, "old/order_view.py": "X = 1\n"})
        made = {"shop/grows.py": ["Order", "Invoice", "Third"], "shop/splits.py": ["Order", "Invoice"], "shop/new.py": ["Order", "Invoice"]}
        self.assertEqual(self.found("--since", base), made, "before the commit too")
        self.commit()
        self.assertEqual(self.found("--since", base), made)
        self.assertEqual(self.found("--since", "HEAD"), {})

    def test_two_subjects_of_functions_were_not_two_classes(self):
        self.write({"shop/store.py": functions(*[f"{v}_{s}" for s in ("order", "user") for v in ("create", "update", "delete")])})
        base = self.commit()
        self.write({"shop/store.py": TWO})
        self.assertEqual(self.found("--since", base), {"shop/store.py": ["Order", "Invoice"]}, "as many names, of another kind")

    def test_what_only_moved_was_not_made(self):
        names = [f"{s}_{r}.py" for s in ("order", "invoice") for r in ("model", "service")]
        self.write({"shop/sales.py": TWO, **{f"shop/{n}": f"X = '{n}'\n" for n in names}})
        base = self.commit()
        self.git("mv", "shop", "store")
        self.commit()
        self.assertEqual(self.found("--since", base), {})

    def test_what_moved_and_left_an_import_or_was_not_added_was_not_made(self):
        for how, left in (("moved, an import left at the old path", "from store.sales import Invoice, Order\n"), ("moved, not added", None)):
            with self.subTest(how):
                self.write({"shop/sales.py": TWO})
                base = self.commit()
                (self.root / "shop" / "sales.py").unlink()
                self.write({"store/sales.py": TWO, **({"shop/sales.py": left} if left else {})})
                self.assertEqual(self.found("--since", base), {})
                if left:
                    self.commit()
                    self.assertEqual(self.found("--since", base), {}, "committed too")
                (self.root / "store" / "sales.py").unlink()

    def test_a_copy_of_a_file_that_is_still_there_was_made(self):
        self.write({"shop/sales.py": TWO})
        base = self.commit()
        self.write({"shop/sales.py": TWO + "\n\nX = 1\n", "store/sales.py": TWO})
        self.commit()
        self.assertEqual(self.found("--since", base), {"store/sales.py": ["Order", "Invoice"]})

    def test_a_folder_that_was_already_mixed_is_left_out_whatever_files_it_has_now(self):
        self.write({f"shop/{s}_{r}.py": f"X = '{s} {r}'\n" for s in ("order", "invoice") for r in ("model", "service")})
        base = self.commit()
        for s in ("order", "invoice"):
            (self.root / f"shop/{s}_service.py").unlink()
            self.write({f"shop/{s}_api.py": functions(f"open_{s}", f"close_{s}")})
        self.commit()
        self.assertEqual(self.found("--since", base), {}, "the same two subjects, there before")
        self.git("mv", "shop", "store")
        self.commit()
        self.assertEqual(self.found("--since", base), {}, "under another name too")

    def test_a_clean_folder_is_not_excused_by_a_mixed_one_a_file_came_from(self):
        self.write({f"shop/{s}_{r}.py": f"X = '{s} {r}'\n" for s in ("order", "invoice") for r in ("model", "service", "view")})
        self.write({"web/cart_page.py": "X = 1\n"})
        base = self.commit()
        self.git("mv", "shop/order_view.py", "web/order_view.py")
        self.write({"web/order_page.py": "X = 2\n", "web/cart_view.py": "X = 3\n"})
        self.commit()
        self.assertEqual(self.found("--since", base), {"web/": ["cart", "order"]})

    def test_files_gathered_in_one_folder_mix_it(self):
        self.write({f"{s}/{s}_{r}.py": f"X = '{s}{r}'\n" for s in ("order", "invoice") for r in ("model", "service")})
        base = self.commit()
        (self.root / "all").mkdir()
        for f in ("order/order_model.py", "order/order_service.py", "invoice/invoice_model.py", "invoice/invoice_service.py"):
            self.git("mv", f, "all/")
        self.commit()
        self.assertEqual(self.found("--since", base), {"all/": ["invoice", "order"]})

    def test_a_branch_with_the_name_of_a_folder_is_a_commit(self):
        self.write({"shop/old.py": TWO, "docs/a.md": "a\n"})
        self.commit()
        self.git("branch", "docs")
        self.write({"shop/new.py": TWO})
        self.assertEqual(self.found("--since", "docs"), {"shop/new.py": ["Order", "Invoice"]})

    def test_a_commit_nobody_knows_is_said(self):
        self.write({"shop/sales.py": TWO})
        self.commit()
        out = subprocess.run([sys.executable, str(CANON), str(self.root), "--since", "nowhere"], capture_output=True, encoding="utf-8")
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("nowhere", out.stderr.strip().splitlines()[-1])


class CloseOfABatchTest(ObjectsTest):
    def close(self, base):
        out = subprocess.run([sys.executable, str(FLOW), "--ledger", base, "--ids", "F1"], cwd=self.root, capture_output=True,
                             encoding="utf-8")
        self.assertEqual(out.returncode, 0, out.stderr)
        return [l for l in out.stdout.splitlines() if "🗂️" in l]

    def test_the_close_of_a_batch_names_what_it_made_and_nothing_else(self):
        self.write({".claude/flow.json": json.dumps({"title": "Shop", "ids": "F", "language": "en", "ship": "direct"}),
                    "shop/old.py": TWO, "shop/order.py": ONE})
        base = self.commit()
        self.write({"shop/order.py": ONE + "    size = 1\n"})
        kept = self.commit()
        self.assertEqual(self.close(base), [], "a batch that keeps the principles sees nothing")
        self.write({"shop/new.py": TWO})
        self.commit()
        self.assertEqual(self.close(kept), ["- 🗂️ `shop/new.py` holds 2 classes (`Order`, `Invoice`): one class per file, named after it"])
        lines = (self.root / ".claude" / "flow-ledger.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertTrue(all("objects" not in json.loads(l) for l in lines), "a check of now, no field of the ledger")


if __name__ == "__main__":
    unittest.main()
