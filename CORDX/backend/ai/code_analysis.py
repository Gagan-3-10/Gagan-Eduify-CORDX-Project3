"""Static analysis of user-submitted Python code.

SECURITY: this module only *parses* code with ast. It never runs, imports or evals it.
"""
import ast
import builtins
from typing import List, Optional

MAX_CODE_CHARS = 8000
BUILTIN_NAMES = set(dir(builtins)) | {"__file__", "__name__", "__doc__"}
SHADOWABLE = {"list", "dict", "set", "str", "int", "float", "sum", "max", "min", "len", "input",
              "id", "type", "map", "filter", "tuple", "object", "file", "all", "any", "sorted"}

SYNTAX_HINTS = {
    "expected ':'": "A colon `:` is missing at the end of the line (after `if`, `for`, `while`, `def`, `class`, `else`, etc.).",
    "unterminated string": "A string is missing its closing quote.",
    "was never closed": "A bracket or parenthesis was opened but never closed.",
    "unexpected indent": "This line is indented more than it should be.",
    "expected an indented block": "The line after a colon must be indented.",
    "unindent does not match": "Indentation is inconsistent. Use 4 spaces everywhere and don't mix tabs and spaces.",
    "invalid syntax": "Python can't understand this line. Check for a missing operator, comma, bracket or keyword.",
    "Missing parentheses in call to 'print'": "In Python 3, print is a function: `print(\"text\")`.",
    "cannot assign to": "The left side of `=` must be a variable. Use `==` to compare values.",
    "invalid syntax. Maybe you meant '==' or ':=' instead of '='?": "Use `==` to compare values inside a condition.",
}


def _short(node, limit: int = 60) -> str:
    try:
        text = ast.unparse(node)
    except Exception:
        text = "..."
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 3] + "..."


def parse(code: str):
    """Returns (tree, error_dict)."""
    try:
        return ast.parse(code), None
    except SyntaxError as exc:
        hint = next((h for key, h in SYNTAX_HINTS.items() if key in (exc.msg or "")), None)
        lines = code.splitlines()
        line_text = lines[exc.lineno - 1] if exc.lineno and exc.lineno <= len(lines) else ""
        return None, {"line": exc.lineno, "col": exc.offset, "msg": exc.msg, "text": line_text, "hint": hint}
    except (ValueError, RecursionError, MemoryError) as exc:
        return None, {"line": None, "col": None, "msg": str(exc) or "The code could not be parsed.",
                      "text": "", "hint": None}


def lint(tree: ast.AST) -> List[str]:
    findings: List[str] = []
    imported = {}
    used = set()
    defined = set()
    loaded = []

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            args = node.args
            if not isinstance(node, ast.Lambda):
                defined.add(node.name)
            for a in args.posonlyargs + args.args + args.kwonlyargs + [x for x in (args.vararg, args.kwarg) if x]:
                defined.add(a.arg)
            for d in args.defaults + [d for d in args.kw_defaults if d]:
                if isinstance(d, (ast.List, ast.Dict, ast.Set)):
                    findings.append(
                        f"Line {d.lineno}: mutable default argument `{_short(d)}`. It is shared between calls. "
                        "Use `None` as the default and create the list or dict inside the function.")
        elif isinstance(node, ast.ClassDef):
            defined.add(node.name)
        elif isinstance(node, ast.Import):
            for a in node.names:
                name = (a.asname or a.name).split(".")[0]
                imported[name] = node.lineno
                defined.add(name)
        elif isinstance(node, ast.ImportFrom):
            for a in node.names:
                name = a.asname or a.name
                if name != "*":
                    imported[name] = node.lineno
                defined.add(name)
        elif isinstance(node, ast.ExceptHandler):
            if node.name:
                defined.add(node.name)
            if node.type is None:
                findings.append(f"Line {node.lineno}: bare `except:` hides every error, even Ctrl+C. "
                                "Catch a specific exception such as `except ValueError:`.")
        elif isinstance(node, ast.Name):
            if isinstance(node.ctx, (ast.Store, ast.Del)):
                defined.add(node.id)
                if node.id in SHADOWABLE and isinstance(node.ctx, ast.Store):
                    findings.append(f"Line {node.lineno}: `{node.id}` replaces a built-in name. "
                                    "Pick another variable name, or `{0}()` will stop working.".format(node.id))
            else:
                used.add(node.id)
                loaded.append(node)
        elif isinstance(node, ast.Global):
            defined.update(node.names)
        elif isinstance(node, ast.Compare):
            for op, comp in zip(node.ops, node.comparators):
                if isinstance(op, (ast.Eq, ast.NotEq)) and isinstance(comp, ast.Constant) and comp.value is None:
                    findings.append(f"Line {node.lineno}: compare with None using `is None` / `is not None`, not `==`.")
                if isinstance(op, (ast.Is, ast.IsNot)) and isinstance(comp, ast.Constant) \
                        and isinstance(comp.value, (str, int, float)) and not isinstance(comp.value, bool):
                    findings.append(f"Line {node.lineno}: `is` compares identity, not value. Use `==` for numbers and strings.")
        elif isinstance(node, ast.For):
            it = node.iter
            if isinstance(it, ast.Call) and getattr(it.func, "id", "") == "range" and it.args \
                    and isinstance(it.args[0], ast.Call) and getattr(it.args[0].func, "id", "") == "len":
                findings.append(f"Line {node.lineno}: `for i in range(len(x))` can usually be `for item in x` "
                                "(or `enumerate(x)` if you need the index).")
        elif isinstance(node, ast.Assign) and isinstance(node.value, ast.Call) \
                and getattr(node.value.func, "id", "") == "open":
            findings.append(f"Line {node.lineno}: use `with open(...) as f:` so the file is always closed.")

    for node in loaded:
        if node.id not in defined and node.id not in BUILTIN_NAMES:
            findings.append(f"Line {node.lineno}: `{node.id}` is never defined. This will raise a NameError "
                            "(check for a typo or a missing import).")
    for name, line in imported.items():
        if name not in used:
            findings.append(f"Line {line}: `{name}` is imported but never used.")

    seen, unique = set(), []
    for f in findings:
        if f not in seen:
            seen.add(f)
            unique.append(f)
    return unique


def explain_lines(tree: ast.Module, limit: int = 60) -> List[str]:
    """A rule-based, line-by-line description of what the code does."""
    out: List[str] = []

    def describe(stmt) -> Optional[str]:
        if isinstance(stmt, ast.Import):
            return "Imports " + ", ".join(f"`{a.name}`" for a in stmt.names)
        if isinstance(stmt, ast.ImportFrom):
            return f"Imports {', '.join('`' + a.name + '`' for a in stmt.names)} from `{stmt.module}`"
        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
            kind = "async function" if isinstance(stmt, ast.AsyncFunctionDef) else "function"
            return f"Defines the {kind} `{stmt.name}({_short(stmt.args)})`"
        if isinstance(stmt, ast.ClassDef):
            bases = f" (inherits from {', '.join('`' + _short(b) + '`' for b in stmt.bases)})" if stmt.bases else ""
            return f"Defines the class `{stmt.name}`{bases}"
        if isinstance(stmt, ast.Assign):
            return f"Stores `{_short(stmt.value)}` in {', '.join('`' + _short(t) + '`' for t in stmt.targets)}"
        if isinstance(stmt, ast.AnnAssign):
            return f"Declares `{_short(stmt.target)}` as `{_short(stmt.annotation)}`"
        if isinstance(stmt, ast.AugAssign):
            return f"Updates `{_short(stmt.target)}` by applying `{type(stmt.op).__name__}` with `{_short(stmt.value)}`"
        if isinstance(stmt, ast.For):
            return f"Loops: for each `{_short(stmt.target)}` in `{_short(stmt.iter)}`"
        if isinstance(stmt, ast.While):
            return f"Repeats while `{_short(stmt.test)}` is true"
        if isinstance(stmt, ast.If):
            return f"Checks whether `{_short(stmt.test)}`"
        if isinstance(stmt, ast.Return):
            return f"Returns `{_short(stmt.value)}`" if stmt.value else "Returns nothing (None)"
        if isinstance(stmt, ast.Raise):
            return f"Raises `{_short(stmt.exc)}`" if stmt.exc else "Re-raises the current error"
        if isinstance(stmt, ast.Try):
            handlers = ", ".join(f"`{_short(h.type)}`" if h.type else "any error" for h in stmt.handlers)
            return f"Tries the block below and handles {handlers or 'errors'}"
        if isinstance(stmt, (ast.With, ast.AsyncWith)):
            return "Opens a managed resource: " + ", ".join(f"`{_short(i.context_expr)}`" for i in stmt.items)
        if isinstance(stmt, ast.Expr):
            if isinstance(stmt.value, ast.Call):
                return f"Calls `{_short(stmt.value)}`"
            return f"Evaluates `{_short(stmt.value)}`"
        if isinstance(stmt, ast.Assert):
            return f"Asserts that `{_short(stmt.test)}` is true"
        if isinstance(stmt, ast.Break):
            return "Exits the loop"
        if isinstance(stmt, ast.Continue):
            return "Skips to the next loop iteration"
        if isinstance(stmt, ast.Pass):
            return "Does nothing (placeholder)"
        return None

    def walk(body, depth):
        for stmt in body:
            if len(out) >= limit:
                return
            text = describe(stmt)
            if text:
                out.append(f"{'  ' * depth}- **Line {stmt.lineno}:** {text}")
            for attr in ("body", "handlers", "orelse", "finalbody"):
                children = getattr(stmt, attr, None)
                if not children:
                    continue
                if attr == "orelse" and isinstance(stmt, ast.If) and not (
                        len(children) == 1 and isinstance(children[0], ast.If)):
                    out.append(f"{'  ' * (depth + 1)}- *Otherwise (else):*")
                if attr == "handlers":
                    for h in children:
                        out.append(f"{'  ' * (depth + 1)}- **Line {h.lineno}:** If `{_short(h.type) if h.type else 'any error'}` occurs")
                        walk(h.body, depth + 2)
                else:
                    walk(children, depth + 1)

    walk(tree.body, 0)
    if len(out) >= limit:
        out.append("- *(Explanation shortened. Paste a smaller section for more detail.)*")
    return out
