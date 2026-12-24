from _kb_common import E, save
T = "Object-Oriented Programming"
items = [
E("oop-overview", T, "Object-Oriented Programming (Classes and Objects)",
  ["Teach me Object-Oriented Programming", "What is OOP in Python?", "What are classes and objects?"],
  ["oop", "class", "object", "self", "__init__", "constructor", "object oriented"],
r"""
**Definition:** OOP organises code into **classes** (blueprints) that create **objects** (instances) bundling data (attributes) and behaviour (methods).

```python
class Dog:
    species = "Canis familiaris"        # class attribute (shared)

    def __init__(self, name, age):      # constructor
        self.name = name                # instance attributes
        self.age = age

    def speak(self):
        return f"{self.name} says Woof"

rex = Dog("Rex", 3)
print(rex.speak(), rex.species)
```
**Output**
```text
Rex says Woof Canis familiaris
```
**The four pillars:** encapsulation, inheritance, polymorphism and abstraction (each has its own topic here).

`self` is the object the method is called on. Python passes it automatically.
"""),
E("inheritance", T, "Inheritance",
  ["Explain inheritance with an example", "What is inheritance in Python?", "What is super() and multiple inheritance?"],
  ["inheritance", "super()", "parent class", "child class", "method resolution order", "MRO", "multiple inheritance"],
r"""
**Definition:** Inheritance lets a child class reuse and extend the attributes and methods of a parent class.

```python
class Animal:
    def __init__(self, name):
        self.name = name
    def speak(self):
        return "..."

class Cat(Animal):                      # Cat inherits from Animal
    def __init__(self, name, indoor):
        super().__init__(name)          # call the parent constructor
        self.indoor = indoor
    def speak(self):                    # override
        return f"{self.name} says Meow"

c = Cat("Misty", True)
print(c.speak(), isinstance(c, Animal))
```
**Output**
```text
Misty says Meow True
```
Python supports multiple inheritance (`class C(A, B)`). It resolves methods using the **MRO**, viewable with `C.__mro__`. Prefer composition ("has a") when "is a" doesn't fit.
""", "beginner"),
E("polymorphism", T, "Polymorphism",
  ["What is polymorphism in Python?", "Explain method overriding and duck typing", "Give an example of polymorphism"],
  ["polymorphism", "method overriding", "duck typing", "operator overloading"],
r"""
**Definition:** Polymorphism means one interface, many forms. The same call works on different types, each behaving in its own way.

```python
class Circle:
    def __init__(self, r): self.r = r
    def area(self): return 3.14159 * self.r ** 2

class Square:
    def __init__(self, s): self.s = s
    def area(self): return self.s ** 2

for shape in (Circle(1), Square(2)):    # duck typing: no common parent needed
    print(type(shape).__name__, round(shape.area(), 2))
```
**Output**
```text
Circle 3.14
Square 4
```
Python achieves it through method overriding, **duck typing** ("if it has an `area()` it works") and operator overloading (`__add__`, `__eq__`, ...).
"""),
E("encapsulation", T, "Encapsulation",
  ["What is encapsulation in Python?", "How do private variables work in Python?", "What is @property?"],
  ["encapsulation", "private", "name mangling", "property", "getter setter", "data hiding"],
r"""
**Definition:** Encapsulation bundles data with the methods that use it and controls access to that data.

Python uses conventions rather than strict locks:
- `name` public
- `_name` "internal, please don't touch"
- `__name` name-mangled (becomes `_Class__name`) to avoid accidental overrides

```python
class Account:
    def __init__(self, balance):
        self._balance = balance

    @property
    def balance(self):                 # read-only access
        return self._balance

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be positive")
        self._balance += amount

acc = Account(100)
acc.deposit(50)
print(acc.balance)
```
**Output**
```text
150
```
`@property` lets you add validation later without changing how callers use the attribute.
"""),
E("abstraction", T, "Abstraction and Abstract Base Classes",
  ["What is abstraction in Python?", "How do abstract classes work?", "What is ABC and abstractmethod?"],
  ["abstraction", "abstract class", "ABC", "abstractmethod", "interface"],
r"""
**Definition:** Abstraction hides details and exposes only what is needed. In Python, abstract base classes (`abc` module) define methods that subclasses *must* implement.

```python
from abc import ABC, abstractmethod

class Payment(ABC):
    @abstractmethod
    def pay(self, amount): ...

class UPI(Payment):
    def pay(self, amount):
        return f"Paid {amount} via UPI"

print(UPI().pay(500))
# Payment()  -> TypeError: Can't instantiate abstract class
```
**Output**
```text
Paid 500 via UPI
```
Use it to guarantee that every subclass offers the same methods.
""", "intermediate"),
E("dunder-methods", T, "Magic (Dunder) Methods",
  ["What are dunder methods in Python?", "Explain __str__ and __repr__", "What are magic methods?"],
  ["dunder", "magic methods", "__str__", "__repr__", "__len__", "__eq__", "__add__"],
r"""
**Definition:** Dunder ("double underscore") methods let your classes work with Python's built-in syntax.

| Method | Triggered by |
|---|---|
| `__init__` | `Class(...)` |
| `__str__` | `print(obj)`, `str(obj)` (for users) |
| `__repr__` | debugging output (for developers) |
| `__len__` | `len(obj)` |
| `__eq__` | `a == b` |
| `__add__` | `a + b` |
| `__getitem__` | `obj[i]` |

```python
class Vec:
    def __init__(self, x, y): self.x, self.y = x, y
    def __add__(self, o): return Vec(self.x + o.x, self.y + o.y)
    def __repr__(self): return f"Vec({self.x}, {self.y})"

print(Vec(1, 2) + Vec(3, 4))
```
**Output**
```text
Vec(4, 6)
```
""", "intermediate"),
E("dataclasses", T, "Dataclasses",
  ["What is a dataclass in Python?", "How do I use @dataclass?", "Dataclass vs normal class"],
  ["dataclass", "@dataclass", "dataclasses module", "frozen"],
r"""
**Definition:** `@dataclass` automatically writes `__init__`, `__repr__` and `__eq__` for classes that mainly store data.

```python
from dataclasses import dataclass, field

@dataclass
class Student:
    name: str
    marks: list = field(default_factory=list)   # safe mutable default
    passed: bool = False

s = Student("Asha", [80, 90])
print(s)
print(s == Student("Asha", [80, 90]))
```
**Output**
```text
Student(name='Asha', marks=[80, 90], passed=False)
True
```
Add `frozen=True` for immutable objects and `order=True` for sorting support.
""", "intermediate"),
]
save("python_oop.json", items)
