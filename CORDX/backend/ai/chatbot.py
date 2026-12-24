"""CORDX answer pipeline.

1. Small talk and greetings
2. Code questions (debug / explain / optimise / predict output) -> static analysis (+ LLM if configured)
3. Semantic search of the knowledge base
4. LLM answer grounded in the retrieved notes (if configured)
5. Honest fallback. CORDX never invents an answer.
"""
import logging
import re
from typing import List, Optional, Tuple

from backend.utils import formatter

from . import code_analysis
from .knowledge_base import KnowledgeBase
from .response_generator import LLMClient, LLMError
from .retrieval import Hit, Retriever

log = logging.getLogger("cordx.chatbot")

CODE_FENCE = re.compile(r"```(?:python|py)?\s*\n(.*?)```", re.S | re.I)
CODE_LINE = re.compile(
    r"^\s*(def |class |import |from \S+ import |for .+:|while .+:|if .+:|elif .+:|else:|try:|except|finally:|with .+:|"
    r"return\b|print\(|@\w+|[A-Za-z_][\w.\[\]'\", ]*\s*(=|\+=|-=)\s*[^=]|[A-Za-z_][\w.]*\(.*\)\s*$)"
)
FOLLOW_UP_HINT = re.compile(r"\b(it|this|that|them|those|these|more|example|another|why|how)\b", re.I)

INTENTS = [
    ("predict", re.compile(r"\b(output|prints?|result|what will|what does .* (print|return|display))\b", re.I)),
    ("debug", re.compile(r"\b(debug|error|bug|fix|wrong|not working|doesn'?t work|fails?|traceback|exception|issue)\b", re.I)),
    ("optimize", re.compile(r"\b(optimi[sz]e|improve|faster|efficient|refactor|clean ?up|best practice|pythonic)\b", re.I)),
    ("explain", re.compile(r"\b(explain|what does|line by line|how does|understand|walk me through)\b", re.I)),
]

GREETING = re.compile(r"^\s*(hi+|hello+|hey+|namaste|yo|good (morning|afternoon|evening))\b[\s!.,]*$", re.I)
THANKS = re.compile(r"^\s*(thanks?|thank you|thx|ty|great|awesome|cool)\b[\s!.,]*$", re.I)
ABOUT = re.compile(r"\b(who are you|what are you|what is cordx|what can you do|help me get started)\b", re.I)


class Chatbot:
    def __init__(self, kb: KnowledgeBase, retriever: Retriever, llm: LLMClient,
                 threshold: float = 0.30, history_window: int = 10):
        self.kb, self.retriever, self.llm = kb, retriever, llm
        self.threshold = threshold
        self.history_window = history_window

    # ------------------------------------------------------------------ helpers
    @staticmethod
    def extract_code(text: str) -> Tuple[str, str]:
        """Returns (code, remaining_text). Code is "" when none is found."""
        blocks = CODE_FENCE.findall(text)
        if blocks:
            return "\n".join(b.strip("\n") for b in blocks), CODE_FENCE.sub("", text).strip()
        lines = text.splitlines()
        if len(lines) < 2:
            return "", text
        start = next((i for i, ln in enumerate(lines) if CODE_LINE.match(ln)), None)
        if start is None:
            return "", text
        code_lines = lines[start:]
        looks = sum(1 for ln in code_lines if CODE_LINE.match(ln) or not ln.strip() or ln.startswith((" ", "\t")))
        if looks / max(len(code_lines), 1) < 0.7:
            return "", text
        return "\n".join(code_lines), "\n".join(lines[:start]).strip()

    @staticmethod
    def detect_intent(text: str) -> str:
        for name, pattern in INTENTS:
            if pattern.search(text):
                return name
        return "general"

    def _contextual_query(self, question: str, history: List[dict]) -> str:
        """Short follow-ups such as "give an example" borrow the previous question for search."""
        if len(question.split()) <= 5 and FOLLOW_UP_HINT.search(question):
            last_user = next((m["content"] for m in reversed(history) if m["role"] == "user"), "")
            if last_user:
                return f"{last_user[:300]} {question}"
        return question

    def _follow_ups(self, hits: List[Hit], used_id: Optional[str]) -> List[str]:
        """Up to 3 suggested next questions: related matches first, then same-topic entries."""
        out = [h.entry["questions"][0] for h in hits if h.entry["id"] != used_id and h.score >= 0.12][:3]
        used = self.kb.get(used_id) if used_id else None
        if used and len(out) < 3:
            for e in self.kb.entries:
                q = e["questions"][0]
                if e["topic"] == used["topic"] and e["id"] != used_id and q not in out:
                    out.append(q)
                    if len(out) == 3:
                        break
        return out

    @staticmethod
    def _meta(source: str, label: str, confidence: float = 0.0, hits: Optional[List[Hit]] = None, **extra) -> dict:
        meta = {"source": source, "label": label, "confidence": round(confidence, 2),
                "matched": [{"id": h.entry["id"], "title": h.entry["title"], "score": round(h.score, 2)}
                            for h in (hits or [])[:3]]}
        meta.update(extra)
        return meta

    # ------------------------------------------------------------------ main entry
    def answer(self, question: str, history: List[dict], variant: int = 0) -> dict:
        history = history[-self.history_window:]

        small = self._small_talk(question)
        if small:
            return {"content": small, "meta": self._meta("system", "CORDX")}

        code, prose = self.extract_code(question)
        intent = self.detect_intent(prose or question)
        search_text = prose if (code and prose) else self._contextual_query(question, history)
        hits = self.retriever.search(search_text, k=5)
        confident = [h for h in hits if h.score >= self.threshold]

        if code:
            return self._code_answer(question, code, intent, history, hits, confident)

        if self.llm.enabled:
            context = "\n\n".join(f"### {h.entry['title']}\n{h.entry['answer']}" for h in confident[:2]) or None
            try:
                text = self.llm.generate(question, history, context)
            except LLMError as exc:
                if confident:
                    return self._kb_answer(confident, hits, variant,
                                           notice=f"> The AI model is unavailable right now ({exc}) Showing the verified knowledge-base answer instead.\n\n")
                return {"content": f"**Something went wrong.** {exc}", "meta": self._meta("error", "Error", hits=hits)}
            source = ("ai_with_kb", "AI answer, grounded in knowledge base") if confident else ("ai_generated", "AI generated")
            return {"content": text,
                    "meta": self._meta(source[0], source[1], confident[0].score if confident else 0.0, confident,
                                       follow_ups=self._follow_ups(hits, confident[0].entry["id"] if confident else None))}

        if confident:
            return self._kb_answer(confident, hits, variant)

        closest = [h.entry for h in hits if h.score >= 0.12][:3]
        return {"content": formatter.format_fallback(closest, llm_enabled=False),
                "meta": self._meta("fallback", "Not in knowledge base", hits=hits,
                                   follow_ups=[e["questions"][0] for e in closest])}

    # ------------------------------------------------------------------ branches
    def _kb_answer(self, confident: List[Hit], hits: List[Hit], variant: int, notice: str = "") -> dict:
        chosen = confident[variant % len(confident)] if variant else confident[0]
        related = [h.entry for h in hits if h.entry["id"] != chosen.entry["id"]]
        return {"content": notice + formatter.format_kb_answer(chosen.entry, related),
                "meta": self._meta("knowledge_base", "Verified knowledge base", chosen.score, [chosen],
                                   follow_ups=self._follow_ups(hits, chosen.entry["id"]),
                                   level=chosen.entry.get("level", "beginner"))}

    def _code_answer(self, question, code, intent, history, hits, confident) -> dict:
        if len(code) > code_analysis.MAX_CODE_CHARS:
            return {"content": "That code is too long for me to analyse. Paste the part that matters "
                               f"(under {code_analysis.MAX_CODE_CHARS} characters).",
                    "meta": self._meta("error", "Input too long")}
        tree, error = code_analysis.parse(code)

        if self.llm.enabled:
            note = ""
            if error:
                note = (f"\n\n(Automatic check: Python reports a syntax error on line {error['line']}: {error['msg']}.)")
            context = "\n\n".join(f"### {h.entry['title']}\n{h.entry['answer']}" for h in confident[:1]) or None
            try:
                text = self.llm.generate(question + note, history, context)
                return {"content": text, "meta": self._meta("ai_generated", "AI generated + static check", 0.0, confident,
                                                           intent=intent, follow_ups=self._follow_ups(hits, None))}
            except LLMError as exc:
                log.info("LLM unavailable for code question: %s", exc)
                prefix = f"> The AI model is unavailable ({exc}) Showing the built-in code check instead.\n\n"
        else:
            prefix = ""

        sections = [prefix]
        if error:
            where = f" on line {error['line']}" if error["line"] else ""
            sections.append(f"## Syntax error{where}\n\nPython reports: **{error['msg']}**")
            if error["text"]:
                caret = " " * max((error["col"] or 1) - 1, 0) + "^"
                sections.append(f"```text\n{error['text']}\n{caret}\n```")
            if error["hint"]:
                sections.append(f"**Likely cause:** {error['hint']}")
            sections.append("Fix this first, then paste the code again and I can check the rest.")
        else:
            findings = code_analysis.lint(tree)
            if intent == "explain":
                sections.append("## Line-by-line explanation\n\n" + "\n".join(code_analysis.explain_lines(tree)))
            else:
                sections.append("## Code check\n\nNo syntax errors found.")
            if findings:
                sections.append("### Issues and suggestions\n\n" + "\n".join(f"- {f}" for f in findings))
            elif intent != "explain":
                sections.append("No common problems were detected by the built-in checks.")
            if intent in ("predict", "debug", "optimize"):
                what = {"predict": "predict the exact output of code",
                        "debug": "find logic errors that are not visible in the structure",
                        "optimize": "suggest deeper performance or design improvements"}[intent]
                sections.append(f"> **Limit of the built-in checker:** it cannot {what}, because CORDX never runs your code "
                                "and no AI model is connected. Connect one in `.env` (see the README) for a full answer.")
        return {"content": formatter.format_code_report(sections),
                "meta": self._meta("static_analysis", "Static code check (code was not executed)", 0.0, confident[:1],
                                   intent=intent, follow_ups=self._follow_ups(hits, None))}

    def _small_talk(self, text: str) -> Optional[str]:
        if GREETING.match(text):
            return ("Hello! I'm **CORDX**, your Python assistant. Ask me a concept, paste code to debug, "
                    "or request a program to be written.")
        if THANKS.match(text):
            return "You're welcome! Ask me anything else about Python."
        if ABOUT.search(text) and len(text.split()) < 12:
            ai = "an AI model is connected" if self.llm.enabled else "no AI model is connected, so I answer from my verified knowledge base"
            return (f"I'm **CORDX**, a Python question-answering assistant. Right now {ai}.\n\n"
                    "I can explain concepts, write example programs, check your code for syntax errors and common "
                    "mistakes, and prepare you for interviews. I never run your code on the server.")
        return None
