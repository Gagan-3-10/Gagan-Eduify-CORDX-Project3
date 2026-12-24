"""Loads the JSON knowledge base. Add new .json files to knowledge_base/ to extend CORDX."""
import json
from collections import OrderedDict
from pathlib import Path
from typing import Dict, List

REQUIRED = ("id", "topic", "title", "questions", "answer")


class KnowledgeBase:
    def __init__(self, directory: str):
        self.directory = Path(directory)
        self.entries: List[dict] = []
        self.load()

    def load(self):
        seen = set()
        self.entries = []
        for path in sorted(self.directory.glob("*.json")):
            with open(path, encoding="utf-8") as f:
                items = json.load(f)
            for item in items:
                missing = [k for k in REQUIRED if k not in item]
                if missing:
                    raise ValueError(f"{path.name}: entry {item.get('id', '?')} is missing {missing}")
                if item["id"] in seen:
                    raise ValueError(f"Duplicate knowledge-base id: {item['id']}")
                seen.add(item["id"])
                item.setdefault("keywords", [])
                item.setdefault("level", "beginner")
                item["source_file"] = path.name
                self.entries.append(item)

    def get(self, entry_id: str):
        return next((e for e in self.entries if e["id"] == entry_id), None)

    def topics(self) -> List[Dict]:
        grouped: "OrderedDict[str, list]" = OrderedDict()
        for e in self.entries:
            grouped.setdefault(e["topic"], []).append(
                {"id": e["id"], "title": e["title"], "question": e["questions"][0]}
            )
        return [{"name": name, "entries": items} for name, items in grouped.items()]

    def __len__(self):
        return len(self.entries)
