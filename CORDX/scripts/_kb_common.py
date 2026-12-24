import json, pathlib
OUT = pathlib.Path(__file__).resolve().parent.parent / "knowledge_base"
def E(id, topic, title, questions, keywords, answer, level="beginner"):
    return {"id": id, "topic": topic, "title": title, "questions": questions,
            "keywords": keywords, "level": level, "answer": answer.strip("\n")}
def save(name, entries):
    (OUT / name).write_text(json.dumps(entries, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
