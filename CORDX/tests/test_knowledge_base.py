from backend.ai.knowledge_base import KnowledgeBase
from backend.ai.retrieval import Retriever

KB = KnowledgeBase("knowledge_base")
RETRIEVER = Retriever(KB)

EXPECTED = {
    "What is Python?": "what-is-python",
    "Explain list comprehension": "list-comprehension",
    "What is the difference between a list and a tuple?": "list-vs-tuple",
    "Explain inheritance with an example": "inheritance",
    "What are Python decorators?": "decorators",
    "Write a program to reverse a string": "prog-reverse-string",
    "Explain the difference between NumPy and Pandas": "numpy-vs-pandas",
    "What is a generator?": "generators",
    "Explain asynchronous programming": "async-await",
    "Write a Python program to find factorial": "prog-factorial",
    "What is the difference between == and is?": "equality-vs-identity",
    "Explain Python memory management": "memory-management",
    "How does exception handling work?": "exception-handling",
    "Explain REST API integration using Python": "rest-api-requests",
    "Write a Python program to check whether a number is prime.": "prog-prime-number",
    "difference between multithreading and multiprocessing": "threading-multiprocessing",
}


def test_every_entry_is_valid_and_unique():
    ids = [e["id"] for e in KB.entries]
    assert len(ids) == len(set(ids))
    assert len(KB) >= 60
    for e in KB.entries:
        assert e["questions"] and e["answer"].strip() and e["title"]


def test_topics_grouping():
    topics = KB.topics()
    assert len(topics) >= 6
    assert all(t["entries"] for t in topics)


def test_retrieval_finds_the_right_entry():
    for question, expected in EXPECTED.items():
        hit = RETRIEVER.search(question, 1)[0]
        assert hit.entry["id"] == expected, f"{question!r} -> {hit.entry['id']}"
        assert hit.score >= 0.30


def test_unrelated_questions_score_low():
    for q in ("who won the football world cup", "how do I bake a chocolate cake", "capital of France"):
        assert RETRIEVER.search(q, 1)[0].score < 0.30
