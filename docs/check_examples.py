"""Compare the tables, lists and Python examples of the docs with the source."""
import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / "ovos_mark1"
HIDDEN_PARAMS = ("self", "grid", "bus")
errors = []


def tree(path):
    return ast.parse(path.read_text(encoding="utf-8"))


def classes(path):
    return {n.name: n for n in tree(path).body if isinstance(n, ast.ClassDef)}


def signature(func, hidden=("self",)):
    args = func.args.args
    defaults = [None] * (len(args) - len(func.args.defaults)) + func.args.defaults
    shown = [a.arg if d is None else f"{a.arg}={ast.unparse(d)}"
             for a, d in zip(args, defaults) if a.arg not in hidden]
    return f"{func.name}({', '.join(shown)})"


def members(cls):
    out = []
    for node in cls.body:
        if not isinstance(node, ast.FunctionDef) or node.name.startswith("_"):
            continue
        is_property = any(getattr(d, "id", "") == "property" for d in node.decorator_list)
        out.append(node.name if is_property else signature(node))
    return out


def marked_block(page, marker):
    """The lines of the table or list that follows ``<!-- marker -->``."""
    text = (ROOT / "docs" / page).read_text(encoding="utf-8")
    after = text.split(f"<!-- {marker} -->\n", 1)[1]
    return after.split("\n\n", 1)[0].splitlines()


def rows(page, name):
    return [[c.strip().strip("`") for c in line.strip("|").split("|")]
            for line in marked_block(page, f"table: {name}")[2:]]


def compare(what, documented, actual):
    print(f"{what}: {len(documented)} documented, {len(actual)} in the source")
    for item in sorted(set(documented) - set(actual)):
        errors.append(f"{what}: documented, not in the source: {item}")
    for item in sorted(set(actual) - set(documented)):
        errors.append(f"{what}: in the source, not documented: {item}")
    if len(documented) != len(set(documented)):
        errors.append(f"{what}: a row is there twice")


def icon_rows():
    out = []
    for name, cls in classes(PKG / "faceplate" / "icons.py").items():
        base = cls.bases[0].id
        attrs = [t.id for n in cls.body if isinstance(n, ast.Assign) for t in n.targets]
        inverted = "encoded" in attrs and base == "FaceplateGrid"
        out.append((name, base, "display(invert=False)" if inverted else "display()"))
    return out


def animation_signatures(module):
    found = classes(PKG / "faceplate" / module)
    out = []
    for name, cls in found.items():
        if name.startswith("_"):
            continue
        init = next((n for n in cls.body
                     if isinstance(n, ast.FunctionDef) and n.name == "__init__"), None)
        if init is None:
            out.append(name)
        else:
            out.append(name + signature(init, HIDDEN_PARAMS)[len("__init__"):])
    return out


def check_tables():
    compare("icons", [tuple(r) for r in rows("faceplate.md", "icons")], icon_rows())
    grid = classes(PKG / "faceplate" / "__init__.py")["FaceplateGrid"]
    compare("grid members", [r[0] for r in rows("faceplate.md", "grid-methods")], members(grid))
    compare("animations", [r[0] for r in rows("animations.md", "animations")],
            animation_signatures("animations.py"))
    compare("automata", [r[0] for r in rows("animations.md", "automata")],
            animation_signatures("cellular_automaton.py"))
    eyes = classes(PKG / "eyes" / "__init__.py")["Eyes"]
    compare("eyes methods",
            [r[0] for name in ("eyes-once", "eyes-loops") for r in rows("eyes.md", name)],
            members(eyes))


def check_sysfs():
    path = PKG / "sysfs.py"
    api = classes(path)["Mark1SysfsAPI"]
    unsupported = [f.name for f in api.body if isinstance(f, ast.FunctionDef)
                   and any(isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "_unsupported"
                           for n in ast.walk(f))]
    listed = [line[2:].strip("`") for line in marked_block("sysfs-backend.md", "list: sysfs-unsupported")]
    compare("sysfs unsupported methods", listed, unsupported)
    constants = {n.targets[0].id: n.value.value for n in tree(path).body
                 if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant)}
    documented = rows("sysfs-backend.md", "sysfs-limits")
    print(f"sysfs limits: {len(documented)} compared")
    for name, value, _ in documented:
        if str(constants.get(name)) != value:
            errors.append(f"sysfs limits: {name} is {constants.get(name)}, documented {value}")


def defined_names(module):
    base = ROOT.joinpath(*module.split("."))
    path = base / "__init__.py" if base.is_dir() else base.with_suffix(".py")
    if not path.is_file():
        return None
    names = set()
    for node in tree(path).body:
        if isinstance(node, (ast.ClassDef, ast.FunctionDef)):
            names.add(node.name)
        elif isinstance(node, ast.ImportFrom):
            names.update(a.asname or a.name for a in node.names)
    return names


def check_python_blocks():
    count = 0
    for page in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]:
        for block in re.findall(r"^```python\n(.*?)^```", page.read_text(encoding="utf-8"),
                                re.M | re.S):
            count += 1
            try:
                parsed = ast.parse(block)
            except SyntaxError as e:
                errors.append(f"{page.name}: example does not parse: {e}")
                continue
            for node in ast.walk(parsed):
                if not isinstance(node, ast.ImportFrom) or not node.module.startswith("ovos_mark1"):
                    continue
                names = defined_names(node.module)
                for alias in node.names:
                    if names is None or alias.name not in names:
                        errors.append(f"{page.name}: {node.module} has no {alias.name}")
    print(f"python examples: {count} parsed, ovos_mark1 imports looked up in the source")


check_tables()
check_sysfs()
check_python_blocks()
for error in errors:
    print("FAIL", error)
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
