from _kb_common import E, save
T = "Python Basics"
items = [
E("what-is-python", T, "What is Python?",
  ["What is Python?", "Tell me about Python programming language", "Why should I learn Python?"],
  ["python language", "interpreted language", "python features"],
r"""
**Definition:** Python is a high-level, interpreted, general-purpose programming language known for readable code.

**Key features**
- Simple, English-like syntax that uses indentation instead of braces
- Dynamically typed: you don't declare variable types
- Huge standard library and ecosystem (web, data science, AI, automation)
- Works on Windows, macOS and Linux

**Example**
```python
name = "CORDX"
print(f"Hello, {name}!")
```
**Output**
```text
Hello, CORDX!
```
**Real-world use:** web back ends (Instagram uses Django), data analysis, machine learning, scripting and automation.
"""),
E("variables-datatypes", T, "Variables and Data Types",
  ["What are variables and data types in Python?", "Explain Python data types", "How do I declare a variable in Python?"],
  ["int float str bool", "dynamic typing", "type()", "variable"],
r"""
**Definition:** A variable is a name that refers to a value. Python figures out the type from the value (dynamic typing).

**Built-in types**
| Type | Example | Notes |
|---|---|---|
| `int` | `42` | Any size |
| `float` | `3.14` | Decimal numbers |
| `str` | `"hi"` | Text, immutable |
| `bool` | `True` | `True` / `False` |
| `list` | `[1, 2]` | Ordered, mutable |
| `tuple` | `(1, 2)` | Ordered, immutable |
| `set` | `{1, 2}` | Unique items |
| `dict` | `{"a": 1}` | Key-value pairs |
| `NoneType` | `None` | "No value" |

**Example**
```python
age = 25            # int
price = 9.99        # float
name = "Asha"       # str
print(type(age), type(name))
age = "twenty"      # allowed: the name can point to a new type
```
**Output**
```text
<class 'int'> <class 'str'>
```
Use `int("5")`, `str(5)`, `float("1.5")` to convert between types.
"""),
E("list-vs-tuple", T, "List vs Tuple",
  ["What is the difference between a list and a tuple?", "List vs tuple in Python", "When should I use a tuple instead of a list?"],
  ["list tuple difference", "mutable immutable", "tuples"],
r"""
**Short answer:** lists can be changed (mutable). Tuples cannot (immutable).

| | List | Tuple |
|---|---|---|
| Syntax | `[1, 2, 3]` | `(1, 2, 3)` |
| Mutable | Yes | No |
| Speed / memory | Slightly slower, more memory | Faster, smaller |
| Hashable (usable as dict key) | No | Yes, if items are hashable |
| Typical use | Collection that changes | Fixed records, coordinates, return values |

**Example**
```python
nums = [1, 2, 3]
nums.append(4)         # fine
point = (10, 20)
# point[0] = 5         # TypeError: 'tuple' object does not support item assignment
x, y = point           # unpacking
print(nums, x, y)
```
**Output**
```text
[1, 2, 3, 4] 10 20
```
Use a tuple when the data should not change; use a list when you need to add, remove or sort items.
"""),
E("equality-vs-identity", T, "== vs is",
  ["What is the difference between == and is?", "== vs is in Python", "When to use is instead of =="],
  ["==", "is operator", "identity operator", "equality operator", "is vs =="],
r"""
**Short answer:** `==` checks whether two values are *equal*. `is` checks whether two names point to the *same object* in memory.

**Example**
```python
a = [1, 2, 3]
b = [1, 2, 3]
c = a
print(a == b)   # same contents
print(a is b)   # different objects
print(a is c)   # same object
print(id(a) == id(c))
```
**Output**
```text
True
False
True
True
```
**Rules of thumb**
- Compare values with `==`.
- Use `is` only for singletons: `x is None`, `x is True`.
- Don't use `is` with numbers or strings. Small ints and some strings are cached, so results can surprise you. Python even warns about `x is 5`.
"""),
E("loops", T, "Loops: for and while",
  ["How do loops work in Python?", "Explain for loop and while loop", "What is the difference between break and continue?"],
  ["for loop", "while loop", "break", "continue", "range", "enumerate"],
r"""
**Definition:** Loops repeat a block of code.

**for loop:** goes through each item of a sequence.
```python
for i in range(3):          # 0, 1, 2
    print(i)

for index, fruit in enumerate(["apple", "kiwi"], start=1):
    print(index, fruit)
```
**while loop:** repeats while a condition is true.
```python
count = 3
while count > 0:
    print(count)
    count -= 1
```
**Control keywords**
- `break` stops the loop immediately.
- `continue` skips to the next iteration.
- `else` on a loop runs only if the loop was *not* ended by `break`.

**Output of the first example**
```text
0
1
2
```
Prefer `for` when you know what you are looping over, and `while` when you loop until something happens.
"""),
E("conditionals", T, "Conditional Statements",
  ["How do if else statements work in Python?", "Explain conditional statements", "What is elif?"],
  ["if else", "elif", "ternary", "conditional expression", "match case"],
r"""
**Definition:** Conditionals run code only when a condition is true.

```python
score = 72
if score >= 90:
    grade = "A"
elif score >= 60:
    grade = "B"
else:
    grade = "C"
print(grade)

# one-line version (conditional expression)
label = "pass" if score >= 40 else "fail"
```
**Output**
```text
B
```
- Python checks conditions top to bottom and runs the first true branch.
- Empty values (`0`, `""`, `[]`, `None`) count as `False`.
- Python 3.10+ also has `match` / `case` for pattern matching.
"""),
E("strings", T, "Strings and f-strings",
  ["How do strings work in Python?", "Explain string methods", "What are f-strings?"],
  ["string methods", "f-string", "slicing", "split join", "format"],
r"""
**Definition:** A string is an immutable sequence of characters.

```python
s = "Hello, Python"
print(s[0], s[-1])        # indexing
print(s[7:])              # slicing -> Python
print(s.upper(), s.lower())
print(s.replace("Hello", "Hi"))
print("a,b,c".split(","))     # ['a', 'b', 'c']
print("-".join(["x", "y"]))   # x-y
name, n = "Asha", 3
print(f"{name} has {n * 2} points")   # f-string
```
**Output**
```text
H n
Python
HELLO, PYTHON hello, python
Hi, Python
['a', 'b', 'c']
x-y
Asha has 6 points
```
Strings can't be changed in place. Methods like `.replace()` return a *new* string.
"""),
E("dictionaries", T, "Dictionaries",
  ["What is a dictionary in Python?", "How do dictionaries work?", "Explain dict methods"],
  ["dict", "key value", "get()", "items()", "hash map"],
r"""
**Definition:** A dictionary stores key-value pairs with fast lookup by key (a hash map). Keys must be hashable and unique. Insertion order is preserved.

```python
user = {"name": "Asha", "age": 30}
user["city"] = "Pune"            # add
print(user.get("email", "n/a"))  # safe lookup with default
for key, value in user.items():
    print(key, "->", value)
del user["age"]
squares = {n: n * n for n in range(4)}   # dict comprehension
print(squares)
```
**Output**
```text
n/a
name -> Asha
age -> 30
city -> Pune
{0: 0, 1: 1, 2: 4, 3: 9}
```
Use `d[key]` when a missing key is a bug (raises `KeyError`) and `d.get(key)` when it is normal.
"""),
E("sets", T, "Sets",
  ["What is a set in Python?", "Explain set operations", "How do I remove duplicates from a list?"],
  ["set", "union", "intersection", "remove duplicates", "unique items"],
r"""
**Definition:** A set is an unordered collection of unique, hashable items.

```python
a, b = {1, 2, 3}, {3, 4}
print(a | b)    # union
print(a & b)    # intersection
print(a - b)    # difference
print(a ^ b)    # symmetric difference
items = [3, 1, 3, 2, 1]
print(list(set(items)))              # remove duplicates (order not kept)
print(list(dict.fromkeys(items)))    # remove duplicates, keep order
```
**Output**
```text
{1, 2, 3, 4}
{3}
{1, 2}
{1, 2, 4}
[1, 2, 3]
[3, 1, 2]
```
Membership tests (`x in my_set`) are very fast, on average O(1).
"""),
E("functions", T, "Functions, *args and **kwargs",
  ["How do functions work in Python?", "What are *args and **kwargs?", "Explain default arguments and return values"],
  ["def", "*args", "**kwargs", "default arguments", "return", "parameters"],
r"""
**Definition:** A function is a reusable block of code defined with `def`.

```python
def greet(name, greeting="Hello"):     # default argument
    return f"{greeting}, {name}!"

def total(*args, **kwargs):            # any number of arguments
    print(args, kwargs)
    return sum(args)

print(greet("Asha"))
print(greet("Ravi", greeting="Namaste"))
print(total(1, 2, 3, unit="kg"))
```
**Output**
```text
Hello, Asha!
Namaste, Ravi!
(1, 2, 3) {'unit': 'kg'}
6
```
- `*args` collects extra positional arguments into a tuple.
- `**kwargs` collects extra keyword arguments into a dict.
- A function without `return` returns `None`.
- Never use a mutable default like `def f(x=[])`. See "Mutable default argument bug".
"""),
E("lambda", T, "Lambda Functions",
  ["What is a lambda function in Python?", "Explain lambda with example", "How do map, filter and sorted use lambda?"],
  ["lambda", "anonymous function", "map filter", "sorted key"],
r"""
**Definition:** A lambda is a small anonymous function written as one expression: `lambda arguments: expression`.

```python
square = lambda x: x * x
print(square(5))

words = ["pear", "fig", "banana"]
print(sorted(words, key=lambda w: len(w)))
print(list(map(lambda n: n * 2, [1, 2, 3])))
print(list(filter(lambda n: n % 2 == 0, range(6))))
```
**Output**
```text
25
['fig', 'pear', 'banana']
[2, 4, 6]
[0, 2, 4]
```
Use lambdas for short throwaway functions. For anything longer, write a normal `def`. It is easier to read and debug.
"""),
E("recursion", T, "Recursion",
  ["What is recursion in Python?", "Explain recursion with an example", "What is a base case?"],
  ["recursion", "base case", "recursive function", "recursion limit"],
r"""
**Definition:** Recursion is when a function calls itself to solve a smaller version of the same problem.

Every recursive function needs a **base case** (when to stop) and a **recursive case** (a step toward the base case).

```python
def countdown(n):
    if n == 0:            # base case
        print("Go!")
        return
    print(n)
    countdown(n - 1)      # recursive case

countdown(3)
```
**Output**
```text
3
2
1
Go!
```
Python limits recursion depth (about 1000 by default, `sys.getrecursionlimit()`). For very deep problems, use a loop.
"""),
E("file-handling", T, "File Handling",
  ["How does file handling work in Python?", "How do I read and write a file in Python?", "What does with open do?"],
  ["open()", "read file", "write file", "with open", "pathlib", "csv", "json file"],
r"""
**Definition:** Python reads and writes files with `open()`. Use `with` so the file is always closed, even if an error happens.

```python
# write
with open("notes.txt", "w", encoding="utf-8") as f:
    f.write("line 1\nline 2\n")

# read all
with open("notes.txt", encoding="utf-8") as f:
    print(f.read())

# read line by line (memory friendly)
with open("notes.txt", encoding="utf-8") as f:
    for line in f:
        print(line.strip())
```
**Modes:** `"r"` read, `"w"` write (erases), `"a"` append, `"b"` binary (add to the others, e.g. `"rb"`).

For paths use `pathlib.Path("folder") / "file.txt"`. For structured data use the `json` and `csv` modules.
"""),
E("exception-handling", T, "Exception Handling",
  ["How does exception handling work in Python?", "Explain try except finally", "How do I raise an exception?"],
  ["try except", "finally", "raise", "custom exception", "error handling"],
r"""
**Definition:** Exception handling lets your program react to errors instead of crashing.

```python
def divide(a, b):
    try:
        result = a / b
    except ZeroDivisionError:
        print("Cannot divide by zero")
        return None
    except TypeError as e:
        print("Bad types:", e)
        return None
    else:
        return result          # runs only if no exception
    finally:
        print("done")          # always runs

print(divide(10, 2))
print(divide(1, 0))
```
**Output**
```text
done
5.0
Cannot divide by zero
done
None
```
- Catch specific exceptions, not a bare `except:`.
- `raise ValueError("message")` signals your own error.
- Create custom errors with `class MyError(Exception): pass`.
"""),
E("modules-packages", T, "Modules, Packages and Virtual Environments",
  ["What are modules and packages in Python?", "How do I use pip and virtual environments?", "How do I install a Python package?"],
  ["import", "pip install", "venv", "virtual environment", "requirements.txt", "module", "package"],
r"""
**Module:** a `.py` file you can import. **Package:** a folder of modules (with an `__init__.py`).

```python
import math
from datetime import date
print(math.sqrt(16), date.today().year)
```
**Virtual environments** keep each project's libraries separate.
```bash
python -m venv .venv
# Windows:        .venv\Scripts\activate
# macOS / Linux:  source .venv/bin/activate
pip install requests
pip freeze > requirements.txt
pip install -r requirements.txt
```
Always create a virtual environment per project so versions don't clash.
"""),
E("list-comprehension", T, "List Comprehension",
  ["Explain list comprehension", "What is list comprehension in Python?", "How do I write a comprehension with a condition?"],
  ["list comprehension", "comprehension", "dict comprehension", "set comprehension"],
r"""
**Definition:** A list comprehension builds a list in one readable line: `[expression for item in iterable if condition]`.

```python
squares = [n * n for n in range(6)]
evens = [n for n in range(10) if n % 2 == 0]
labels = ["even" if n % 2 == 0 else "odd" for n in range(3)]
pairs = [(x, y) for x in (1, 2) for y in "ab"]
print(squares, evens, labels, pairs)
```
**Output**
```text
[0, 1, 4, 9, 16, 25] [0, 2, 4, 6, 8] ['even', 'odd', 'even'] [(1, 'a'), (1, 'b'), (2, 'a'), (2, 'b')]
```
It's usually faster and cleaner than a loop with `.append()`. If it gets complicated, use a normal loop. The same idea works for sets `{...}` and dicts `{k: v ...}`.
"""),
E("regex", T, "Regular Expressions",
  ["What are regular expressions in Python?", "How do I use the re module?", "How do I validate an email with regex?"],
  ["regex", "re module", "re.search", "re.findall", "pattern matching"],
r"""
**Definition:** A regular expression is a pattern for searching and matching text. Python provides it in the `re` module.

```python
import re
text = "Call 98765-43210 or 91234-56789"
print(re.findall(r"\d{5}-\d{5}", text))
m = re.search(r"(\w+)@(\w+)\.com", "mail asha@example.com now")
print(m.group(1), m.group(2))
print(re.sub(r"\s+", " ", "too    many   spaces"))
```
**Output**
```text
['98765-43210', '91234-56789']
asha example
too many spaces
```
Common pieces: `\d` digit, `\w` word character, `\s` space, `+` one or more, `*` zero or more, `?` optional, `()` group. Always write patterns as raw strings (`r"..."`).
"""),
]
save("python_basics.json", items)
