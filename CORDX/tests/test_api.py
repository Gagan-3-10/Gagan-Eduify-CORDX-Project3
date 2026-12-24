import json
from unittest import mock

from backend.ai.response_generator import LLMClient, LLMError


def post(client, url, **payload):
    return client.post(url, data=json.dumps(payload), content_type="application/json")


def test_health(client):
    data = client.get("/api/health").get_json()
    assert data["status"] == "ok" and data["kb"]["entries"] >= 60 and data["llm"]["enabled"] is False


def test_frontend_is_served(client):
    assert client.get("/").status_code == 200
    assert client.get("/css/style.css").status_code == 200
    assert client.get("/api/nope").status_code == 404


def test_chat_creates_and_persists_conversation(client):
    r = post(client, "/api/chat", message="What is a generator?")
    assert r.status_code == 200
    body = r.get_json()
    cid = body["conversation"]["id"]
    assert body["conversation"]["title"].startswith("What is a generator")
    assert body["assistant_message"]["meta"]["source"] == "knowledge_base"

    post(client, "/api/chat", message="and a decorator?", conversation_id=cid)
    conv = client.get(f"/api/conversations/{cid}").get_json()
    assert [m["role"] for m in conv["messages"]] == ["user", "assistant", "user", "assistant"]


def test_validation(client):
    assert post(client, "/api/chat", message="   ").status_code == 400
    assert post(client, "/api/chat", message="x" * 9000).status_code == 400
    assert post(client, "/api/chat", message="hi", conversation_id=999999).status_code == 404
    assert client.get("/api/conversations/abc").status_code == 400


def test_regenerate(client):
    cid = post(client, "/api/chat", message="What is Python?").get_json()["conversation"]["id"]
    r = post(client, "/api/chat", conversation_id=cid, regenerate=True)
    assert r.status_code == 200
    msgs = client.get(f"/api/conversations/{cid}").get_json()["messages"]
    assert [m["role"] for m in msgs] == ["user", "assistant"]


def test_feedback(client):
    body = post(client, "/api/chat", message="What is a set?").get_json()
    mid = body["assistant_message"]["id"]
    assert post(client, f"/api/messages/{mid}/feedback", value=1).status_code == 200
    cid = body["conversation"]["id"]
    msgs = client.get(f"/api/conversations/{cid}").get_json()["messages"]
    assert msgs[-1]["feedback"] == 1
    assert post(client, f"/api/messages/{mid}/feedback", value=5).status_code == 400


def test_search_clear_delete_export(client):
    cid = post(client, "/api/chat", message="Explain zzyzx unique marker in lambda").get_json()["conversation"]["id"]
    found = client.get("/api/conversations?q=zzyzx").get_json()["conversations"]
    assert any(c["id"] == cid for c in found)

    md = client.get(f"/api/conversations/{cid}/export?format=md")
    assert md.status_code == 200 and "attachment" in md.headers["Content-Disposition"]
    assert "## You" in md.get_data(as_text=True)
    assert client.get(f"/api/conversations/{cid}/export?format=txt").status_code == 200
    assert client.get(f"/api/conversations/{cid}/export?format=pdf").status_code == 400

    assert post(client, f"/api/conversations/{cid}/clear").status_code == 200
    assert client.get(f"/api/conversations/{cid}").get_json()["messages"] == []
    assert client.delete(f"/api/conversations/{cid}").status_code == 200
    assert client.get(f"/api/conversations/{cid}").status_code == 404


def test_preferences_and_topics(client):
    assert post(client, "/api/preferences", theme="light", bogus="x").get_json()["preferences"] == {"theme": "light"}
    assert client.get("/api/preferences").get_json()["preferences"]["theme"] == "light"
    assert post(client, "/api/preferences", loading="long").get_json()["preferences"]["loading"] == "long"
    assert "loading" not in post(client, "/api/preferences", loading="forever").get_json()["preferences"] or \
        client.get("/api/preferences").get_json()["preferences"]["loading"] == "long"
    assert len(client.get("/api/topics").get_json()["topics"]) >= 6


def test_llm_success_and_failure_paths(shared_app, client):
    bot = shared_app.extensions["cordx"]["bot"]
    original = bot.llm
    try:
        bot.llm = LLMClient("openai", "test-key", "m")
        with mock.patch.object(LLMClient, "generate", return_value="AI says hi"):
            body = post(client, "/api/chat", message="What are Python decorators?").get_json()
            assert body["assistant_message"]["content"] == "AI says hi"
            assert body["assistant_message"]["meta"]["source"] == "ai_with_kb"
        with mock.patch.object(LLMClient, "generate", side_effect=LLMError("The AI service is rate-limiting requests.")):
            body = post(client, "/api/chat", message="What are Python decorators?").get_json()
            assert "rate-limiting" in body["assistant_message"]["content"]
            assert body["assistant_message"]["meta"]["source"] == "knowledge_base"
            body = post(client, "/api/chat", message="how do I bake a chocolate cake").get_json()
            assert body["assistant_message"]["meta"]["source"] == "error"
    finally:
        bot.llm = original
