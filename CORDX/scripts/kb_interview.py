from _kb_common import E, save
T = "Interview Prep and Coding Problems"
items = [
E("interview-prep", T, "Python Interview Preparation Guide",
  ["Prepare me for Python interviews", "What are common Python interview questions?", "How do I prepare for a Python interview?"],
  ["interview", "interview questions", "interview preparation", "python interview"],
r"""
**Topics interviewers ask most**
1. Data types: mutable vs immutable, list vs tuple vs set vs dict
2. Core features: `*args` / `**kwargs`, decorators, generators, comprehensions, context managers
3. OOP: inheritance, polymorphism, dunder methods, `@property`
4. Internals: GIL, memory management, shallow vs deep copy, `==` vs `is`
5. Error handling and file handling
6. Coding problems: strings, arrays, recursion, sorting, hash maps
7. Libraries relevant to the role (Pandas, Flask, Django...)

**Practice plan**
- Revisit each topic above and write a short example from memory
- Solve 2 to 3 easy problems daily (reverse a string, palindrome, anagram, two-sum, fibonacci)
- Explain your thinking out loud and state time complexity
- Ask CORDX: "What is the difference between a shallow and a deep copy?" or "Write a program to check for a palindrome"
"""),
E("mutable-immutable", T, "Mutable vs Immutable Types",
  ["What is the difference between mutable and immutable?", "Which Python types are immutable?", "Why are strings immutable?"],
  ["mutable", "immutable", "immutability", "hashable"],
r"""
**Mutable** objects can be changed after creation: `list`, `dict`, `set`, most custom classes.
**Immutable** objects cannot: `int`, `float`, `str`, `tuple`, `frozenset`, `bool`, `bytes`.

```python
a = [1, 2]
b = a
b.append(3)
print(a)             # [1, 2, 3]: same object changed

s = "hi"
t = s.upper()        # new string; s is unchanged
print(s, t)
```
**Output**
```text
[1, 2, 3]
hi HI
```
Immutable objects are hashable (usable as dict keys), safe to share, and can be cached by Python.
"""),
E("shallow-deep-copy", T, "Shallow Copy vs Deep Copy",
  ["What is the difference between a shallow and a deep copy?", "How does copy.deepcopy work?", "How do I copy a list in Python?"],
  ["shallow copy", "deep copy", "copy.copy", "copy.deepcopy", "copy a list"],
r"""
- **Assignment** (`b = a`): no copy; both names point to the same object.
- **Shallow copy** (`copy.copy`, `list(a)`, `a[:]`, `a.copy()`): new outer container, but inner objects are shared.
- **Deep copy** (`copy.deepcopy`): everything is copied recursively.

```python
import copy
a = [[1, 2], [3, 4]]
shallow = copy.copy(a)
deep = copy.deepcopy(a)
a[0].append(99)
print(shallow[0])   # affected
print(deep[0])      # independent
```
**Output**
```text
[1, 2, 99]
[1, 2]
```
""", "intermediate"),
E("is-python-interpreted", T, "Is Python Compiled or Interpreted?",
  ["Is Python interpreted or compiled?", "What is bytecode?", "How does Python run my code?"],
  ["interpreted", "compiled", "bytecode", "cpython", "pyc", "python virtual machine"],
r"""
Both. Python source is first **compiled to bytecode** (stored in `__pycache__/*.pyc`), then the **Python Virtual Machine** executes that bytecode line by line. So it is usually called an interpreted language, but the compile step exists.

`CPython` is the standard implementation (written in C). Others include PyPy (faster, JIT) and Jython. You can inspect bytecode with the `dis` module:
```python
import dis
dis.dis(lambda x: x + 1)
```
""", "intermediate"),
E("prog-reverse-string", T, "Program: Reverse a String",
  ["Write a program to reverse a string", "How do I reverse a string in Python?", "Reverse a string without slicing"],
  ["reverse string", "reverse a string", "string reversal", "reversed()"],
r"""
**Problem:** return the characters of a string in reverse order.

**Approach:** slicing with a step of -1 is the shortest. A loop shows the idea.

```python
def reverse_string(text: str) -> str:
    return text[::-1]

def reverse_loop(text: str) -> str:      # alternative
    result = ""
    for ch in text:
        result = ch + result
    return result

print(reverse_string("CORDX"))
print(reverse_loop("Python"))
print("".join(reversed("abc")))
```
**Output**
```text
XDROC
nohtyP
cba
```
**Complexity:** time O(n), space O(n). (The repeated `+` in the loop version can be O(n^2) for very long strings. Prefer slicing or `"".join(reversed(...))`.)
"""),
E("prog-prime-number", T, "Program: Check Prime Number",
  ["Write a Python program to check whether a number is prime", "How do I check if a number is prime?", "Prime number program in Python"],
  ["prime number", "is prime", "prime check", "primes"],
r"""
**Problem:** decide whether `n` is prime (greater than 1 and divisible only by 1 and itself).

**Approach:** a number that isn't prime has a divisor no larger than its square root, so test only up to `sqrt(n)`.

```python
import math

def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    for d in range(3, math.isqrt(n) + 1, 2):
        if n % d == 0:
            return False
    return True

for n in (1, 2, 17, 21, 97):
    print(n, is_prime(n))
```
**Output**
```text
1 False
2 True
17 True
21 False
97 True
```
**Explanation:** negatives, 0 and 1 are not prime; 2 is the only even prime; after that only odd divisors need checking.
**Complexity:** time O(sqrt(n)), space O(1). For many numbers use the Sieve of Eratosthenes.
"""),
E("prog-factorial", T, "Program: Factorial",
  ["Write a Python program to find factorial", "How do I calculate factorial in Python?", "Factorial using recursion and loop"],
  ["factorial", "n!", "math.factorial"],
r"""
**Problem:** compute `n! = n x (n-1) x ... x 1` (with `0! = 1`).

```python
import math

def factorial_loop(n: int) -> int:
    if n < 0:
        raise ValueError("Factorial is not defined for negative numbers")
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result

def factorial_rec(n: int) -> int:
    if n < 0:
        raise ValueError("Factorial is not defined for negative numbers")
    return 1 if n <= 1 else n * factorial_rec(n - 1)

print(factorial_loop(5), factorial_rec(5), math.factorial(5), factorial_loop(0))
```
**Output**
```text
120 120 120 1
```
**Complexity:** time O(n). Space O(1) for the loop and O(n) for recursion (call stack). In real code use `math.factorial`.
"""),
E("prog-fibonacci", T, "Program: Fibonacci Series",
  ["Write a program for the Fibonacci series", "How do I generate Fibonacci numbers in Python?", "Fibonacci with memoization"],
  ["fibonacci", "fibonacci series", "fib", "memoization", "lru_cache"],
r"""
**Problem:** each number is the sum of the previous two: 0, 1, 1, 2, 3, 5, 8, ...

```python
from functools import lru_cache

def fib_series(n: int) -> list:
    a, b, out = 0, 1, []
    for _ in range(n):
        out.append(a)
        a, b = b, a + b
    return out

@lru_cache(maxsize=None)
def fib(n: int) -> int:          # recursive, but cached
    return n if n < 2 else fib(n - 1) + fib(n - 2)

print(fib_series(10))
print(fib(50))
```
**Output**
```text
[0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
12586269025
```
**Complexity:** the loop is O(n) time and O(1) extra space. Plain recursion without caching is O(2^n), which is why `lru_cache` matters.
"""),
E("prog-palindrome-anagram", T, "Program: Palindrome and Anagram",
  ["Write a program to check a palindrome", "How do I check if two strings are anagrams?", "Palindrome program in Python"],
  ["palindrome", "anagram", "check palindrome", "is palindrome"],
r"""
**Palindrome:** reads the same forwards and backwards. **Anagram:** same letters in a different order.

```python
def is_palindrome(text: str) -> bool:
    cleaned = [c.lower() for c in text if c.isalnum()]
    return cleaned == cleaned[::-1]

def is_anagram(a: str, b: str) -> bool:
    from collections import Counter
    norm = lambda s: Counter(c.lower() for c in s if c.isalnum())
    return norm(a) == norm(b)

print(is_palindrome("A man, a plan, a canal: Panama"))
print(is_palindrome("hello"))
print(is_anagram("Listen", "Silent"))
```
**Output**
```text
True
False
True
```
**Complexity:** O(n) time, O(n) space.
"""),
E("prog-two-sum-binary-search", T, "Program: Two Sum and Binary Search",
  ["Solve the two sum problem", "How does binary search work in Python?", "Write binary search"],
  ["two sum", "binary search", "hash map", "search algorithm", "bisect"],
r"""
**Two Sum:** find two indices whose values add up to a target. Use a dictionary to remember what you've seen.
```python
def two_sum(nums, target):
    seen = {}                       # value -> index
    for i, n in enumerate(nums):
        if target - n in seen:
            return [seen[target - n], i]
        seen[n] = i
    return []

print(two_sum([2, 7, 11, 15], 9))
```
**Output:** `[0, 1]`   **Complexity:** O(n) time, O(n) space (the brute-force double loop is O(n^2)).

**Binary search** (the list must be sorted): repeatedly halve the search range.
```python
def binary_search(arr, target):
    lo, hi = 0, len(arr) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if arr[mid] == target:
            return mid
        if arr[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1

print(binary_search([1, 3, 5, 7, 9], 7))
```
**Output:** `3`   **Complexity:** O(log n). Python's `bisect` module does this for you.
""", "intermediate"),
E("sorting-algorithms", T, "Sorting in Python and Sorting Algorithms",
  ["How do I sort a list in Python?", "Explain bubble sort and quick sort", "What is the difference between sort() and sorted()?"],
  ["sorting", "sort()", "sorted()", "bubble sort", "quick sort", "merge sort", "timsort"],
r"""
**Built-in:** `list.sort()` sorts in place and returns `None`. `sorted(iterable)` returns a new list. Both use **Timsort**, O(n log n), and accept `key=` and `reverse=`.

```python
people = [("Asha", 30), ("Ravi", 25)]
print(sorted(people, key=lambda p: p[1]))
print(sorted([3, 1, 2], reverse=True))
```
**Output**
```text
[('Ravi', 25), ('Asha', 30)]
[3, 2, 1]
```
**Quick sort (idea):** pick a pivot, split into smaller / equal / larger, sort each side recursively.
```python
def quick_sort(a):
    if len(a) <= 1:
        return a
    pivot = a[len(a) // 2]
    return (quick_sort([x for x in a if x < pivot]) + [x for x in a if x == pivot]
            + quick_sort([x for x in a if x > pivot]))
print(quick_sort([5, 2, 9, 1]))
```
Average O(n log n), worst case O(n^2). Bubble sort is O(n^2) and only useful for learning.
""", "intermediate"),
E("data-structures-stack-queue", T, "Stacks, Queues and Linked Lists",
  ["How do I implement a stack or queue in Python?", "What is a linked list?", "Explain data structures in Python"],
  ["stack", "queue", "linked list", "deque", "data structures", "heap", "heapq"],
r"""
**Stack (LIFO):** use a list.
```python
stack = []
stack.append(1); stack.append(2)
print(stack.pop())        # 2
```
**Queue (FIFO):** use `collections.deque` (a list's `pop(0)` is O(n)).
```python
from collections import deque
q = deque([1, 2, 3])
q.append(4)
print(q.popleft())        # 1
```
**Linked list:** nodes that point to the next node.
```python
class Node:
    def __init__(self, value, next=None):
        self.value, self.next = value, next

head = Node(1, Node(2, Node(3)))
node = head
while node:
    print(node.value, end=" ")
    node = node.next
```
**Output:** `1 2 3`

Also useful: `heapq` (priority queue), `collections.Counter`, `defaultdict`, `OrderedDict`.
""", "intermediate"),
E("coding-problem-practice", T, "Solve a Python Coding Problem (Practice)",
  ["Solve a Python coding problem", "Give me a Python coding problem to practice", "Python practice exercises"],
  ["coding problem", "practice problem", "exercise", "coding challenge", "practice questions"],
r"""
Here is a worked problem. Try it yourself first, then compare.

**Problem:** Given a string, return the first character that does not repeat. Return `None` if every character repeats.

**Approach:** count every character once (a dictionary), then scan the string again and return the first character whose count is 1.

```python
from collections import Counter

def first_unique(text: str):
    counts = Counter(text)
    for ch in text:
        if counts[ch] == 1:
            return ch
    return None

print(first_unique("swiss"))
print(first_unique("aabb"))
```
**Output**
```text
w
None
```
**Complexity:** time O(n), space O(k) where k is the number of different characters.

**More practice (ask me to solve any):** reverse a string, check a palindrome, factorial, Fibonacci, prime check, two-sum, binary search, count word frequency, flatten a nested list.
"""),
]
save("python_interview.json", items)
