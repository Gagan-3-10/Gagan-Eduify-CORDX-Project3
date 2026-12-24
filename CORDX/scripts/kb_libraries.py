from _kb_common import E, save
T = "Libraries and Frameworks"
items = [
E("numpy-vs-pandas", T, "NumPy vs Pandas",
  ["Explain the difference between NumPy and Pandas", "NumPy vs Pandas", "When should I use NumPy or Pandas?"],
  ["numpy pandas difference", "numpy vs pandas", "array vs dataframe"],
r"""
| | NumPy | Pandas |
|---|---|---|
| Core object | `ndarray` (n-dimensional array) | `Series` and `DataFrame` (labelled table) |
| Data | One type per array (numbers) | Mixed types per column, missing values |
| Strength | Fast math on large numeric arrays | Cleaning, filtering, grouping, joining tabular data |
| Index | Positions only | Labelled rows and columns |
| Built on | C | NumPy |

```python
import numpy as np, pandas as pd
arr = np.array([1, 2, 3])
print(arr * 2)
df = pd.DataFrame({"name": ["A", "B"], "score": [80, 90]})
print(df[df["score"] > 85])
```
**Output**
```text
[2 4 6]
  name  score
1    B     90
```
Use **NumPy** for numerical computing and **Pandas** for real-world, table-like datasets. They are usually used together.
""", "intermediate"),
E("numpy-basics", T, "NumPy Basics",
  ["What is NumPy?", "How do I use NumPy arrays?", "Explain NumPy broadcasting"],
  ["numpy", "ndarray", "broadcasting", "np.array", "vectorization"],
r"""
**Definition:** NumPy provides fast multi-dimensional arrays and vectorised math (no Python loops needed).

```python
import numpy as np
a = np.array([[1, 2, 3], [4, 5, 6]])
print(a.shape, a.mean(), a.sum(axis=0))
print(a * 10)                    # applies to every element
print(a + np.array([1, 0, 1]))   # broadcasting: row is added to each row
print(np.arange(0, 1, 0.25))
```
**Output**
```text
(2, 3) 3.5 [5 7 9]
[[10 20 30]
 [40 50 60]]
[[2 2 4]
 [5 5 7]]
[0.   0.25 0.5  0.75]
```
**Broadcasting** stretches smaller arrays to match larger ones so you can combine different shapes.
""", "intermediate"),
E("pandas-basics", T, "Pandas Basics",
  ["What is Pandas?", "How do I use a Pandas DataFrame?", "How do I read a CSV with Pandas?"],
  ["pandas", "dataframe", "read_csv", "groupby", "series", "pd."],
r"""
**Definition:** Pandas is the main Python library for working with tabular data.

```python
import pandas as pd
df = pd.DataFrame({"city": ["Pune", "Pune", "Delhi"], "sales": [10, 20, 5]})
print(df.head())
print(df["sales"].sum())
print(df.groupby("city")["sales"].sum())
df["double"] = df["sales"] * 2
# df = pd.read_csv("data.csv"); df.to_csv("out.csv", index=False)
```
**Output**
```text
    city  sales
0   Pune     10
1   Pune     20
2  Delhi      5
35
city
Delhi     5
Pune     30
Name: sales, dtype: int64
```
Useful: `df.info()`, `df.describe()`, `df.dropna()`, `df.merge()`, `df.sort_values()`, `df.loc[]` (by label) and `df.iloc[]` (by position).
""", "intermediate"),
E("matplotlib", T, "Matplotlib",
  ["How do I plot a graph in Python?", "What is Matplotlib?", "How do I make a bar chart?"],
  ["matplotlib", "plt.plot", "pyplot", "chart", "graph", "visualization"],
r"""
**Definition:** Matplotlib is the standard Python library for charts.

```python
import matplotlib.pyplot as plt
x = [1, 2, 3, 4]
y = [1, 4, 9, 16]

fig, ax = plt.subplots()
ax.plot(x, y, marker="o", label="squares")
ax.set_title("Squares")
ax.set_xlabel("n")
ax.set_ylabel("n squared")
ax.legend()
plt.show()                 # or fig.savefig("chart.png")
```
Other charts: `ax.bar()`, `ax.hist()`, `ax.scatter()`, `ax.pie()`. For quick statistical plots, look at Seaborn; for interactive ones, Plotly.
""", "beginner"),
E("web-frameworks", T, "Flask vs Django vs FastAPI",
  ["Explain Flask, Django and FastAPI", "Which Python web framework should I use?", "Flask vs Django"],
  ["flask", "django", "fastapi", "web framework", "web development"],
r"""
| | Flask | Django | FastAPI |
|---|---|---|---|
| Style | Micro-framework, minimal | "Batteries included" | Modern, async, API-first |
| Includes | Routing, templates | ORM, admin, auth, forms | Validation, auto docs |
| Best for | Small apps, learning, custom stacks | Large sites, CMS, e-commerce | High-performance REST APIs |

**Flask**
```python
from flask import Flask, jsonify
app = Flask(__name__)

@app.get("/hello")
def hello():
    return jsonify(message="Hello")

# flask --app app run
```
**FastAPI**
```python
from fastapi import FastAPI
app = FastAPI()

@app.get("/items/{item_id}")
def read_item(item_id: int):
    return {"id": item_id}

# uvicorn main:app --reload   (docs at /docs)
```
Pick Django for a full product, FastAPI for APIs, Flask for flexibility and small projects.
""", "intermediate"),
E("rest-api-requests", T, "REST API Integration with requests",
  ["Explain REST API integration using Python", "How do I call an API in Python?", "How do I use the requests library?"],
  ["rest api", "requests library", "api", "http request", "json response", "get post"],
r"""
**Definition:** A REST API lets programs exchange data over HTTP. In Python you call one with the `requests` library (`pip install requests`).

```python
import requests

url = "https://api.github.com/repos/python/cpython"
try:
    resp = requests.get(url, headers={"Accept": "application/json"}, timeout=10)
    resp.raise_for_status()                # raises on 4xx / 5xx
    data = resp.json()
    print(data["full_name"], data["language"])
except requests.RequestException as err:
    print("Request failed:", err)

# sending data
# requests.post(url, json={"name": "Asha"}, timeout=10)
```
**Output** (live data)
```text
python/cpython Python
```
**Good practice:** always set `timeout`, check the status code, handle errors, keep API keys in environment variables (never in code), and respect rate limits.
""", "intermediate"),
E("database-sqlite", T, "Database Connectivity (SQLite)",
  ["How do I connect Python to a database?", "How do I use SQLite in Python?", "What is SQL injection and how do I avoid it?"],
  ["sqlite3", "database", "sql", "cursor", "execute", "mysql", "postgresql"],
r"""
**Definition:** Python's built-in `sqlite3` module talks to a file-based SQL database. Other databases use drivers such as `psycopg2` (PostgreSQL) or `mysql-connector-python`, and the same pattern.

```python
import sqlite3

with sqlite3.connect("app.db") as conn:
    conn.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT)")
    conn.execute("INSERT INTO users (name) VALUES (?)", ("Asha",))   # placeholder
    for row in conn.execute("SELECT id, name FROM users"):
        print(row)
```
**Output**
```text
(1, 'Asha')
```
**Security:** always pass values with `?` placeholders. Never build SQL with f-strings. That prevents SQL injection. For larger apps consider an ORM such as SQLAlchemy.
""", "intermediate"),
E("testing-pytest", T, "Testing with pytest and unittest",
  ["How do I test Python code?", "What is pytest?", "How do I write unit tests?"],
  ["pytest", "unittest", "unit test", "testing", "assert", "fixtures"],
r"""
**Definition:** Automated tests check that your code keeps working as you change it.

```python
# calc.py
def add(a, b):
    return a + b

# test_calc.py
import pytest
from calc import add

def test_add():
    assert add(2, 3) == 5

@pytest.mark.parametrize("a,b,expected", [(0, 0, 0), (-1, 1, 0)])
def test_add_cases(a, b, expected):
    assert add(a, b) == expected

def test_error():
    with pytest.raises(TypeError):
        add("a", 1)
```
Run with `pip install pytest` then `pytest -v`. Files named `test_*.py` and functions named `test_*` are found automatically. `unittest` is the built-in alternative.
""", "intermediate"),
E("automation-scripting", T, "Automation and Scripting",
  ["How do I automate tasks with Python?", "What is Python scripting?", "How do I rename or move many files with Python?"],
  ["automation", "scripting", "os module", "pathlib", "shutil", "schedule", "selenium", "subprocess"],
r"""
**Definition:** Python is popular for automating repetitive work: files, spreadsheets, e-mails, web pages, system commands.

```python
from pathlib import Path
import shutil

downloads = Path.home() / "Downloads"
for file in downloads.glob("*.pdf"):
    target = downloads / "PDFs"
    target.mkdir(exist_ok=True)
    shutil.move(str(file), target / file.name)
```
**Handy tools**
- `pathlib`, `shutil`, `os`: files and folders
- `subprocess`: run system commands
- `openpyxl` / `pandas`: Excel and CSV
- `smtplib`: send e-mail
- `requests` + `BeautifulSoup`: scrape websites
- `selenium` / `playwright`: control a browser
- `schedule` or cron / Task Scheduler: run on a timer
""", "beginner"),
E("libraries-overview", T, "Popular Python Libraries",
  ["Explain Python libraries", "What are the most popular Python libraries?", "Which Python library should I use for...?"],
  ["python libraries", "libraries", "standard library", "pip packages", "popular libraries"],
r"""
**Definition:** A library is reusable code you import instead of writing yourself. Python ships with a large **standard library** and has 500,000+ packages on PyPI (install with `pip install name`).

| Area | Libraries |
|---|---|
| Built in | `os`, `pathlib`, `json`, `csv`, `datetime`, `re`, `collections`, `itertools`, `random`, `math`, `sqlite3` |
| Data science | NumPy, Pandas, SciPy, Matplotlib, Seaborn, Plotly |
| Machine learning | scikit-learn, PyTorch, TensorFlow, XGBoost |
| Web | Flask, Django, FastAPI, requests |
| Automation / scraping | BeautifulSoup, Selenium, Playwright, openpyxl |
| Testing | pytest, unittest |
| Desktop / games | Tkinter, PyQt, Pygame |

```python
import json, random
from collections import Counter
print(Counter("banana").most_common(1))
print(json.dumps({"ok": True}))
```
**Output**
```text
[('a', 3)]
{"ok": true}
```
Ask me about any one of them, e.g. "What is Pandas?" or "Explain Flask vs Django".
"""),
]
save("python_libraries.json", items)
