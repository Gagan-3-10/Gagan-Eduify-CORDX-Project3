from _kb_common import E, save
T = "Debugging and Best Practices"
items = [
E("common-errors", T, "Common Python Errors Explained",
  ["What do common Python errors mean?", "What is a TypeError, NameError or IndexError?", "How do I read a traceback?"],
  ["NameError", "TypeError", "IndexError", "KeyError", "ValueError", "AttributeError", "traceback", "error message"],
r"""
**Reading a traceback:** read from the **bottom**. The last line is the error type and message; the line above it points to where it happened.

| Error | Meaning | Typical fix |
|---|---|---|
| `SyntaxError` | Code isn't valid Python | Missing `:`, bracket or quote |
| `IndentationError` | Wrong indentation | Use 4 spaces consistently |
| `NameError` | Name not defined | Typo, or used before assigning/importing |
| `TypeError` | Wrong type for an operation | `"5" + 5` -> convert with `int()` or `str()` |
| `ValueError` | Right type, bad value | `int("abc")`: validate input |
| `IndexError` | List index out of range | Check `len(list)` |
| `KeyError` | Dict key missing | Use `.get()` or check `in` |
| `AttributeError` | Object has no such attribute | Check the type (often `None`) |
| `ZeroDivisionError` | Divide by zero | Check the divisor |
| `FileNotFoundError` | Wrong path | Check path and working directory |
| `ImportError` / `ModuleNotFoundError` | Module missing | `pip install` it in the active environment |

To get a precise diagnosis, paste your code and the full error message.
"""),
E("debugging-tools", T, "Debugging Tools and Techniques",
  ["How do I debug Python code?", "How do I use pdb or breakpoint?", "How do I use logging instead of print?"],
  ["debug", "pdb", "breakpoint", "logging", "debugger", "print debugging", "vs code debugger"],
r"""
**1. Print / log values**
```python
import logging
logging.basicConfig(level=logging.DEBUG)
logging.debug("x=%s", x)
```
`logging` beats `print` because levels can be switched off and messages go to files.

**2. Built-in debugger:** add `breakpoint()` where you want to stop. Useful commands: `n` next line, `s` step into, `c` continue, `p var` print, `l` list code, `q` quit.

**3. VS Code debugger:** click left of a line number to set a breakpoint, press **F5**, then step with F10 / F11 and inspect the Variables panel.

**4. Isolate:** shrink the code until the bug remains, then fix that small case.
**5. Write a test** that fails, fix the bug, and keep the test.
"""),
E("mutable-default-bug", T, "Mutable Default Argument Bug",
  ["Why does my function remember values between calls?", "What is the mutable default argument problem?", "Why is my list default argument shared?"],
  ["mutable default", "default argument", "def f(x=[])", "list default"],
r"""
**The bug:** default values are created *once*, when the function is defined, not on every call.

```python
def add_item(item, bucket=[]):      # BUG
    bucket.append(item)
    return bucket

print(add_item(1))
print(add_item(2))                  # surprise!
```
**Output**
```text
[1]
[1, 2]
```
**Fix:** use `None` and create the list inside.
```python
def add_item(item, bucket=None):
    if bucket is None:
        bucket = []
    bucket.append(item)
    return bucket
```
Same rule for `{}` and `set()`.
"""),
E("indentation-errors", T, "IndentationError and Syntax Problems",
  ["Why am I getting IndentationError?", "How do I fix unexpected indent?", "Why does Python say expected an indented block?"],
  ["IndentationError", "unexpected indent", "expected an indented block", "unindent does not match", "tabs and spaces"],
r"""
Python uses indentation to define blocks, so it must be consistent.

**Common causes and fixes**
- *expected an indented block:* the line after `if`, `for`, `def`, `class`, `try`... must be indented. Use `pass` for an empty block.
- *unexpected indent:* a line is indented more than the code before it.
- *unindent does not match any outer indentation level:* mixed tabs and spaces or uneven spaces.

```python
def hello():
    print("hi")      # 4 spaces: correct
```
In VS Code: set "Insert Spaces", 4 spaces, and run **Convert Indentation to Spaces** from the command palette. Turn on "Render Whitespace" to see tabs.
"""),
E("module-not-found", T, "ModuleNotFoundError",
  ["Why do I get ModuleNotFoundError?", "No module named error in Python", "pip installed but import still fails"],
  ["ModuleNotFoundError", "No module named", "pip install not working", "ImportError", "wrong interpreter"],
r"""
**Meaning:** Python can't find the module in the interpreter that is running your script.

**Fix checklist**
1. Install it: `pip install <package>` (the import name can differ, e.g. `pip install scikit-learn` -> `import sklearn`).
2. Make sure the **same** interpreter is used. Use `python -m pip install <package>` instead of plain `pip`.
3. Activate your virtual environment first (`.venv\Scripts\activate` or `source .venv/bin/activate`).
4. In VS Code choose the interpreter: **Ctrl+Shift+P -> Python: Select Interpreter**.
5. Don't name your own file after a library (a file called `random.py` or `requests.py` hides the real one).
6. Check the spelling and capitalisation.
"""),
E("pep8-best-practices", T, "Best Practices and Code Optimization",
  ["How can I write better Python code?", "What is PEP 8?", "How do I optimize Python code?"],
  ["pep8", "best practices", "optimization", "clean code", "performance", "pythonic", "code quality"],
r"""
**Readability (PEP 8)**
- `snake_case` for variables and functions, `PascalCase` for classes, `UPPER_CASE` for constants
- 4-space indentation, lines under about 88 characters
- Meaningful names; docstrings for public functions
- Auto-format with `black`, lint with `ruff` or `flake8`

**Pythonic habits**
- Loop over items, not indexes: `for x in items` / `enumerate(items)`
- Use `with` for files, comprehensions for simple transforms, `f-strings` for text
- Compare to `None` with `is`; never use bare `except:`; avoid mutable default arguments

**Performance**
- Measure first (`timeit`, `cProfile`), then optimise the real bottleneck
- Use the right data structure: `set` / `dict` lookups are O(1), `list` lookups are O(n)
- Build strings with `"".join(parts)`, not `+=` in a loop
- Use generators for big data and `functools.lru_cache` for repeated calculations
- For heavy numeric work use NumPy instead of Python loops
""", "intermediate"),
E("debug-my-code", T, "Debug My Python Code",
  ["Debug my Python code", "Help me fix my code", "Find the error in this Python code", "My code is not working"],
  ["debug my code", "fix my code", "find the error", "code not working", "find the bug"],
r"""
Paste your code in your next message and I'll check it. For the best result include:

1. **The code**, ideally in a ```python block
2. **The full error message** (the whole traceback), if there is one
3. **What you expected** and **what actually happened**

**What I check without an AI model connected:** syntax errors (with the line and a likely cause), undefined names and typos, mutable default arguments, bare `except`, `== None`, misuse of `is`, unused imports, and files opened without `with`. CORDX never runs your code.

With an AI model connected (see the README), I can also trace logic errors, predict output and rewrite the code with an explanation.
"""),
]
save("python_debugging.json", items)
