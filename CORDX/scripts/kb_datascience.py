from _kb_common import E, save
T = "Data Science and Machine Learning"
items = [
E("data-science-workflow", T, "Data Science Workflow with Python",
  ["What is data science in Python?", "What are the steps in a data science project?", "Which Python libraries are used for data science?"],
  ["data science", "data analysis", "workflow", "eda", "jupyter"],
r"""
**Typical workflow**
1. **Define the question.** What do you want to know or predict?
2. **Collect data.** CSV files, databases, APIs.
3. **Clean data.** Missing values, duplicates, wrong types.
4. **Explore (EDA).** Summaries and charts.
5. **Model.** Statistics or machine learning.
6. **Evaluate and communicate.** Metrics, charts, a report.

**Core libraries:** NumPy (arrays), Pandas (tables), Matplotlib / Seaborn / Plotly (charts), SciPy and statsmodels (statistics), scikit-learn (machine learning), Jupyter (interactive notebooks).

```python
import pandas as pd
df = pd.read_csv("sales.csv")
print(df.describe())
print(df.isna().sum())
```
""", "beginner"),
E("machine-learning-sklearn", T, "Machine Learning with scikit-learn",
  ["How do I do machine learning in Python?", "What is scikit-learn?", "Show a simple machine learning example"],
  ["machine learning", "scikit-learn", "sklearn", "classification", "regression", "model", "fit predict"],
r"""
**Definition:** scikit-learn offers ready-made machine learning algorithms with one simple pattern: `fit()` to learn and `predict()` to use.

```python
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

X, y = load_iris(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

model = RandomForestClassifier(random_state=42)
model.fit(X_train, y_train)
print(accuracy_score(y_test, model.predict(X_test)))
```
**Output** (about)
```text
1.0
```
**Types:** supervised (labelled data: classification, regression), unsupervised (clustering, dimensionality reduction). For deep learning use PyTorch or TensorFlow.
""", "intermediate"),
E("overfitting-train-test", T, "Overfitting and Train/Test Split",
  ["What is overfitting?", "Why do we split data into train and test sets?", "What is cross-validation?"],
  ["overfitting", "underfitting", "train test split", "cross validation", "generalization"],
r"""
**Overfitting:** the model memorises the training data (including noise) and performs badly on new data. **Underfitting:** the model is too simple to learn the pattern.

**Train/test split:** you train on one part of the data and measure performance on a part the model has never seen. That estimates real-world performance.

```python
from sklearn.model_selection import cross_val_score
from sklearn.linear_model import LogisticRegression
from sklearn.datasets import load_iris

X, y = load_iris(return_X_y=True)
scores = cross_val_score(LogisticRegression(max_iter=500), X, y, cv=5)
print(scores.mean())
```
**Signs of overfitting:** very high training score but much lower test score.
**Fixes:** more data, simpler model, regularisation, cross-validation, early stopping.
""", "intermediate"),
E("data-cleaning-pandas", T, "Data Cleaning with Pandas",
  ["How do I clean data in Pandas?", "How do I handle missing values?", "How do I remove duplicates in a DataFrame?"],
  ["data cleaning", "missing values", "dropna", "fillna", "drop_duplicates", "NaN"],
r"""
```python
import pandas as pd
df = pd.DataFrame({"name": ["A", "B", "B", None], "age": [25, None, None, 40]})

print(df.isna().sum())                       # count missing values
df = df.drop_duplicates()                    # remove duplicate rows
df["age"] = df["age"].fillna(df["age"].median())   # fill missing numbers
df = df.dropna(subset=["name"])              # drop rows missing a name
df["age"] = df["age"].astype(int)            # fix types
print(df)
```
**Output**
```text
  name  age
0    A   25
1    B   32
```
Check your data first (`df.info()`, `df.describe()`), decide whether to drop or fill each gap, and keep the original file untouched.
""", "beginner"),
]
save("python_data_science.json", items)
