from backend.ai import code_analysis


def test_small_talk(bot):
    out = bot.answer("hello", [])
    assert out["meta"]["source"] == "system"
    assert "CORDX" in out["content"]


def test_knowledge_base_answer_is_labelled(bot):
    out = bot.answer("What are Python decorators?", [])
    assert out["meta"]["source"] == "knowledge_base"
    assert "decorator" in out["content"].lower()
    assert out["meta"]["follow_ups"]


def test_unknown_question_never_invents_an_answer(bot):
    out = bot.answer("how do I bake a chocolate cake", [])
    assert out["meta"]["source"] == "fallback"
    assert "reliable answer" in out["content"]


def test_follow_up_uses_previous_question(bot):
    history = [{"role": "user", "content": "What is a generator?"},
               {"role": "assistant", "content": "..."}]
    out = bot.answer("give me another example", history)
    assert out["meta"]["matched"][0]["id"] == "generators"


def test_syntax_error_is_reported_with_line(bot):
    out = bot.answer("Find the error in this Python code:\n```python\nfor i in range(3)\n    print(i)\n```", [])
    assert out["meta"]["source"] == "static_analysis"
    assert "line 1" in out["content"].lower()
    assert "colon" in out["content"].lower()


def test_code_without_fences_is_detected(bot):
    out = bot.answer("debug this\ndef add(a, b):\nreturn a + b", [])
    assert out["meta"]["source"] == "static_analysis"
    assert "indented block" in out["content"].lower() or "Syntax error" in out["content"]


def test_lint_findings(bot):
    code = "import os\ndef f(x, items=[]):\n    if x == None:\n        pritn(x)\n    try:\n        pass\n    except:\n        pass\n"
    tree, err = code_analysis.parse(code)
    assert err is None
    text = "\n".join(code_analysis.lint(tree))
    for needle in ("mutable default", "is None", "pritn", "bare `except", "`os` is imported"):
        assert needle in text


def test_explain_lines(bot):
    out = bot.answer("explain this code line by line\n```python\nx = 5\nfor i in range(x):\n    print(i)\n```", [])
    assert "Line 2" in out["content"] and "Loops" in out["content"]


def test_code_is_never_executed(bot):
    marker = "/tmp/cordx_should_not_exist"
    bot.answer(f"what is the output\n```python\nopen('{marker}', 'w').write('x')\n```", [])
    import os
    assert not os.path.exists(marker)


def test_output_prediction_is_honest_without_llm(bot):
    out = bot.answer("what is the output of\n```python\nprint(1 + 1)\n```", [])
    assert "cannot" in out["content"].lower()
