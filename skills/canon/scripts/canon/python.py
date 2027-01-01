"""Python, read with the `ast`: the name of a module, its imports, its functions and their paths."""
import ast
import os
import sys
from collections import defaultdict


def py_module_name(root, rel):
    """The module name by Python's rule: it goes up while there is an __init__.py."""
    parts = rel[:-3].split("/")
    if parts[-1] == "__init__":
        parts = parts[:-1]
    d = os.path.dirname(rel)
    pkg = []
    while d and os.path.isfile(os.path.join(root, d, "__init__.py")):
        pkg.insert(0, os.path.basename(d))
        d = os.path.dirname(d)
    if not d:  # the root itself may be a package (e.g. measuring only src/mypackage)
        up = os.path.abspath(root)
        while os.path.isfile(os.path.join(up, "__init__.py")):
            pkg.insert(0, os.path.basename(up))
            up = os.path.dirname(up)
    stem = os.path.splitext(os.path.basename(rel))[0]
    if stem == "__init__":
        return ".".join(pkg) or os.path.basename(os.path.dirname(rel)) or stem
    return ".".join(pkg + [stem])


def complexity(node):
    """Approximate cyclomatic complexity (McCabe) of a function."""
    c = 1
    for n in ast.walk(node):
        if isinstance(n, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.IfExp, ast.ExceptHandler)):
            c += 1
        elif isinstance(n, ast.BoolOp):
            c += len(n.values) - 1
        elif isinstance(n, ast.comprehension):
            c += len(n.ifs)
        elif hasattr(ast, "match_case") and isinstance(n, ast.match_case):
            c += 1
    return c


def py_analyze(text):
    """Imports (name, level) and measures of the functions/classes of a Python file."""
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return None
    imports, funcs, classes = [], [], []
    tests = asserts = 0
    has_main = False
    top = {"classes": [(n.name, [ast.unparse(b) for b in n.bases]) for n in tree.body if isinstance(n, ast.ClassDef)],
           "functions": {n.name: {x.id for x in ast.walk(n) if isinstance(x, ast.Name)}
                         for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}}
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            imports += [(a.name, 0, None) for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            imports.append((n.module or "", n.level, [a.name for a in n.names]))
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            length = (getattr(n, "end_lineno", n.lineno) or n.lineno) - n.lineno + 1
            funcs.append({"name": n.name, "line": n.lineno, "lines": length, "complexity": complexity(n)})
            if n.name.startswith("test"):
                tests += 1
        elif isinstance(n, ast.ClassDef):
            methods = sum(isinstance(b, (ast.FunctionDef, ast.AsyncFunctionDef)) for b in n.body)
            length = (getattr(n, "end_lineno", n.lineno) or n.lineno) - n.lineno + 1
            classes.append({"name": n.name, "line": n.lineno, "lines": length, "methods": methods})
        elif isinstance(n, ast.Assert):
            asserts += 1
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr.startswith("assert"):
            asserts += 1
        elif isinstance(n, ast.If) and isinstance(n.test, ast.Compare):
            src = ast.dump(n.test)
            if "__name__" in src and "__main__" in src:
                has_main = True
    return {"imports": imports, "funcs": funcs, "classes": classes, "tests": tests, "asserts": asserts,
            "has_main": has_main, "top": top,
            "has_code": not all(isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str)
                                for n in tree.body)}


def py_index(root, files):
    """The files by the names they are imported by: the one of Python's rule, and the longer ones of the path, by which a folder
    with no `__init__.py` is imported from above (F249). `paths`: the same by the whole path, where a relative import leads. A
    folder with no `__init__.py` never has the name of one of the standard library: Python finds its own first."""
    names, paths = defaultdict(list), {}
    for rel in files:
        whole = dotted(rel)
        paths[whole] = [rel]
        name = py_module_name(root, rel)
        names[name].append(rel)
        parts = whole.split(".")
        for n in range(name.count(".") + 2, len(parts) + 1):
            if parts[-n] not in sys.stdlib_module_names:
                names[".".join(parts[-n:])].append(rel)
    return names, paths


def dotted(rel):
    """The path of a file as a name; the folder, for its `__init__.py`."""
    parts = rel[:-3].split("/")
    return ".".join(parts[:-1] if parts[-1] == "__init__" else parts)


def imported_from(rel, name):
    """The folder a file is imported from by this name; "" for the root."""
    return "/".join(dotted(rel).split(".")[:-len(name.split("."))])


def py_resolve(imp, rel, names, paths):
    """The files of the repo an import leads to. One with the name of a module of the standard library is found before it only from
    the folder of who imports, or from the root."""
    name, level, wanted = imp
    if level:
        folder = rel.split("/")[:-1]
        if level - 1 > len(folder):  # above the repo
            return []
        names, name = paths, ".".join(folder[:len(folder) - level + 1] + ([name] if name else []))
    elif name.split(".")[0] in sys.stdlib_module_names:
        names = {c: near for c, files in names.items() if c.split(".")[0] == name.split(".")[0]
                 and (near := [f for f in files if imported_from(f, c) in ("", os.path.dirname(rel))])}
    found = [c for n in wanted or () if (c := f"{name}.{n}" if name else n) in names]
    if not found:
        parts = name.split(".")
        found = next(([c] for n in range(len(parts), 0, -1) if (c := ".".join(parts[:n])) in names), [])
    # homonyms: it prefers the one of the same root as the importer
    return [max(names[c], key=lambda f: len(os.path.commonprefix([f, rel]))) for c in found]
