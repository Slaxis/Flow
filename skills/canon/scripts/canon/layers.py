"""The layers the author declares in `.flow/layers.toml`, read with or without `tomllib`."""
import ast
import fnmatch
import re


def read_toml(path):
    """tomllib from Python 3.11; on 3.10, the little TOML a layers file uses: `key = [...]` (an array may
    span lines), `key = "text"`, `[section]` and comments."""
    try:
        import tomllib
    except ImportError:
        tomllib = None
    if tomllib:
        with open(path, "rb") as f:
            return tomllib.load(f)
    import ast
    data, table, key, buf = {}, None, None, ""
    with open(path, encoding="utf-8") as f:
        for raw in f:
            line = re.sub(r"\s+#[^\"']*$|^\s*#.*$", "", raw).strip()
            if key:
                buf += " " + line
            elif re.fullmatch(r"\[[\w.-]+\]", line):
                table = data.setdefault(line[1:-1], {})
                continue
            elif "=" in line:
                key, _, buf = (s.strip() for s in line.partition("="))
                key = key.strip('"')
            else:
                continue
            if buf.count("[") == buf.count("]"):
                (data if table is None else table)[key] = ast.literal_eval(buf.replace("true", "True").replace("false", "False"))
                key, buf = None, ""
    return data


def load_layers(path):
    data = read_toml(path)
    order = data.get("order") or []
    globs = data.get("layers") or {}
    missing = [o for o in order if o not in globs]
    if missing:
        raise ValueError(f"layers with no pattern in [layers]: {missing}")
    return order, {k: [g.replace("\\", "/") for g in v] for k, v in globs.items()}


def layer_of(rel, order, globs):
    for name in order:
        for g in globs[name]:
            if fnmatch.fnmatch(rel, g) or (g.endswith("/**") and rel.startswith(g[:-3] + "/")):
                return name
    return None
