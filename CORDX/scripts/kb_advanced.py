from _kb_common import E, save
T = "Advanced Python"
items = [
E("decorators", T, "Decorators",
  ["What are Python decorators?", "Explain Python decorators", "How do I write a decorator?"],
  ["decorator", "@", "wrapper function", "functools.wraps"],
r"""
**Definition:** A decorator is a function that takes another function and returns an improved version of it, without changing the original code. The `@name` line above a function is shorthand for `func = name(func)`.

```python
import functools, time

def timer(func):
    @functools.wraps(func)            # keeps the original name and docstring
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        print(f"{func.__name__} took {time.perf_counter() - start:.4f}s")
        return result
    return wrapper

@timer
def add(a, b):
    return a + b

print(add(2, 3))
```
**Output** (time varies)
```text
add took 0.0000s
5
```
**Real-world use:** logging, timing, access control (`@login_required` in Flask), caching (`@functools.lru_cache`), retries.
""", "intermediate"),
E("generators", T, "Generators",
  ["What is a generator in Python?", "Explain yield", "Generator vs list"],
  ["generator", "yield", "lazy evaluation", "generator expression"],
r"""
**Definition:** A generator is a function that uses `yield` to produce values one at a time, pausing between them. It doesn't build the whole result in memory.

```python
def countdown(n):
    while n > 0:
        yield n
        n -= 1

for x in countdown(3):
    print(x)

squares = (n * n for n in range(1_000_000))   # generator expression
print(next(squares), next(squares), next(squares))
```
**Output**
```text
3
2
1
0 1 4
```
**Why use them:** huge or endless data (reading big files, streams) with tiny memory use. A generator can only be consumed once.
""", "intermediate"),
E("iterators", T, "Iterators and Iterables",
  ["What is an iterator in Python?", "Difference between iterator and iterable", "How do __iter__ and __next__ work?"],
  ["iterator", "iterable", "__iter__", "__next__", "StopIteration"],
r"""
**Definition:** An *iterable* can be looped over (it has `__iter__`). An *iterator* produces the next value on demand (it has `__next__`) and raises `StopIteration` when finished.

```python
nums = [10, 20]
it = iter(nums)
print(next(it), next(it))
# next(it)  -> StopIteration

class Count:
    def __init__(self, stop): self.i, self.stop = 0, stop
    def __iter__(self): return self
    def __next__(self):
        if self.i >= self.stop:
            raise StopIteration
        self.i += 1
        return self.i

print(list(Count(3)))
```
**Output**
```text
10 20
[1, 2, 3]
```
A `for` loop calls `iter()` once, then `next()` repeatedly. Generators are the easy way to write iterators.
""", "intermediate"),
E("async-await", T, "Asynchronous Programming (asyncio)",
  ["Explain asynchronous programming", "What is async await in Python?", "How does asyncio work?"],
  ["asyncio", "async", "await", "coroutine", "event loop", "asynchronous"],
r"""
**Definition:** Asynchronous code lets one thread switch to other tasks while it waits (for network, disk, timers). It is ideal for many I/O-bound tasks.

```python
import asyncio

async def fetch(name, delay):
    await asyncio.sleep(delay)      # pretend network call
    return f"{name} done"

async def main():
    results = await asyncio.gather(fetch("A", 1), fetch("B", 1), fetch("C", 1))
    print(results)

asyncio.run(main())
```
**Output** (takes about 1 second, not 3)
```text
['A done', 'B done', 'C done']
```
- `async def` creates a coroutine; `await` pauses it until a result is ready.
- Use `asyncio` for I/O (web requests, databases). For CPU-heavy work use multiprocessing.
- Never call blocking functions like `time.sleep()` inside async code.
""", "advanced"),
E("threading-multiprocessing", T, "Multithreading vs Multiprocessing and the GIL",
  ["What is the difference between multithreading and multiprocessing?", "What is the GIL in Python?", "When should I use threads or processes?"],
  ["multithreading", "multiprocessing", "GIL", "global interpreter lock", "threading", "concurrent.futures"],
r"""
**GIL (Global Interpreter Lock):** in standard CPython only one thread runs Python bytecode at a time.

| | Threads (`threading`) | Processes (`multiprocessing`) |
|---|---|---|
| Memory | Shared | Separate per process |
| Affected by GIL | Yes | No (each has its own) |
| Best for | I/O-bound work (network, files) | CPU-bound work (math, image processing) |
| Overhead | Low | Higher |

```python
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

def work(n):
    return n * n

if __name__ == "__main__":
    with ThreadPoolExecutor() as pool:       # I/O-bound
        print(list(pool.map(work, range(4))))
    with ProcessPoolExecutor() as pool:      # CPU-bound
        print(list(pool.map(work, range(4))))
```
**Output**
```text
[0, 1, 4, 9]
[0, 1, 4, 9]
```
Rule of thumb: waiting on something? Use threads or `asyncio`. Crunching numbers? Use processes.
""", "advanced"),
E("memory-management", T, "Python Memory Management",
  ["Explain Python memory management", "How does garbage collection work in Python?", "What is reference counting?"],
  ["memory management", "garbage collection", "reference counting", "gc module", "sys.getrefcount"],
r"""
**Definition:** Python manages memory automatically using a private heap, reference counting and a cyclic garbage collector.

**How it works**
1. Every object keeps a count of how many names refer to it.
2. When the count reaches 0, the memory is freed immediately.
3. Objects that reference each other in a cycle can't reach 0, so the `gc` module periodically finds and frees them.
4. Small objects are served from pools (`pymalloc`) for speed. Small ints and some strings are cached and reused.

```python
import sys, gc
a = [1, 2, 3]
b = a                       # second reference
print(sys.getrefcount(a))   # 3 (a, b and the call argument)
del b
print(gc.collect() >= 0)    # force a collection
```
**Tips:** use generators for big data, `__slots__` for many small objects, and `weakref` for caches that shouldn't keep objects alive.
""", "advanced"),
E("context-managers", T, "Context Managers (with statement)",
  ["What is a context manager?", "How does the with statement work?", "How do I create a context manager?"],
  ["context manager", "with statement", "__enter__", "__exit__", "contextlib"],
r"""
**Definition:** A context manager sets something up, then guarantees cleanup, even if an error occurs. You use it with `with`.

```python
from contextlib import contextmanager

@contextmanager
def opened(label):
    print("start", label)
    try:
        yield label
    finally:
        print("cleanup", label)

with opened("db") as name:
    print("working with", name)
```
**Output**
```text
start db
working with db
cleanup db
```
Class-based version: define `__enter__` and `__exit__`. Typical uses: files, locks, database transactions, temporary settings.
""", "intermediate"),
E("closures-scope", T, "Scope and Closures (LEGB)",
  ["What is a closure in Python?", "Explain variable scope", "What is the LEGB rule?"],
  ["closure", "scope", "LEGB", "global", "nonlocal", "local variable"],
r"""
**LEGB rule:** Python looks up a name in this order: **L**ocal, **E**nclosing function, **G**lobal, **B**uilt-in.

**Closure:** an inner function that remembers variables from the function that created it.

```python
def make_counter():
    count = 0
    def inc():
        nonlocal count      # modify the enclosing variable
        count += 1
        return count
    return inc

c = make_counter()
print(c(), c(), c())
```
**Output**
```text
1 2 3
```
Use `global` to change a module-level variable inside a function and `nonlocal` for an enclosing function's variable. Prefer passing values and returning results.
""", "intermediate"),
E("type-hints", T, "Type Hints",
  ["What are type hints in Python?", "How do I use typing?", "Does Python enforce type hints?"],
  ["type hints", "typing module", "annotations", "mypy", "Optional"],
r"""
**Definition:** Type hints document the expected types of variables, parameters and return values.

```python
from typing import Optional

def find_user(user_id: int) -> Optional[str]:
    users = {1: "Asha"}
    return users.get(user_id)

names: list[str] = ["a", "b"]
```
Python does **not** enforce hints at runtime. They help editors (autocomplete), readers, and tools like `mypy` or `pyright` catch bugs before you run the code.
""", "intermediate"),
]
save("python_advanced.json", items)
