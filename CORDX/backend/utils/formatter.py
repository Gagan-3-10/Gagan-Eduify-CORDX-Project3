"""Builds the Markdown shown to the user for non-LLM answers."""
from typing import List


def format_kb_answer(entry: dict, related: List[dict]) -> str:
    return f"## {entry['title']}\n\n{entry['answer'].strip()}\n"


def format_fallback(closest: List[dict], llm_enabled: bool) -> str:
    lines = [
        "## I don't have a reliable answer for that",
        "",
        "I checked my Python knowledge base and nothing matched closely enough. "
        "I would rather say so than guess and risk giving you wrong information.",
        "",
    ]
    if closest:
        lines.append("**Closest topics I do cover:**")
        lines += [f"- {c['title']}" for c in closest]
        lines.append("")
    if llm_enabled:
        lines.append("Try rephrasing the question with more detail.")
    else:
        lines.append(
            "**Tip:** CORDX can answer a much wider range of questions when an AI model is connected. "
            "Add an API key to your `.env` file (see the README), restart the app, and ask again."
        )
    return "\n".join(lines)


def format_code_report(sections: List[str]) -> str:
    return "\n\n".join(s for s in sections if s)
