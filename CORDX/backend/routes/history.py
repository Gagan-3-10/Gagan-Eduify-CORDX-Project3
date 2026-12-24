"""Conversations, feedback, export, preferences, topics and health."""
import time

from flask import Blueprint, Response, current_app, jsonify, request

from backend.utils.validators import ValidationError, validate_id

bp = Blueprint("history", __name__)


def _svc():
    return current_app.extensions["cordx"]


@bp.get("/api/health")
def health():
    svc = _svc()
    return jsonify(status="ok", llm=svc["bot"].llm.info(),
                   kb={"entries": len(svc["kb"]), "topics": len(svc["kb"].topics())},
                   search=svc["retriever"].backend_name)


@bp.get("/api/conversations")
def list_conversations():
    return jsonify(conversations=_svc()["db"].list_conversations(request.args.get("q", "").strip()[:100]))


@bp.post("/api/conversations")
def create_conversation():
    return jsonify(conversation=_svc()["db"].create_conversation()), 201


@bp.get("/api/conversations/<conv_id>")
def get_conversation(conv_id):
    db = _svc()["db"]
    conv = db.get_conversation(validate_id(conv_id, "conversation id"))
    if not conv:
        return jsonify(error="That conversation no longer exists."), 404
    return jsonify(conversation=conv, messages=db.get_messages(conv["id"]))


@bp.delete("/api/conversations/<conv_id>")
def delete_conversation(conv_id):
    if not _svc()["db"].delete_conversation(validate_id(conv_id, "conversation id")):
        return jsonify(error="That conversation no longer exists."), 404
    return jsonify(ok=True)


@bp.post("/api/conversations/<conv_id>/clear")
def clear_conversation(conv_id):
    db = _svc()["db"]
    cid = validate_id(conv_id, "conversation id")
    if not db.get_conversation(cid):
        return jsonify(error="That conversation no longer exists."), 404
    db.clear_conversation(cid)
    return jsonify(ok=True)


@bp.get("/api/conversations/<conv_id>/export")
def export_conversation(conv_id):
    db = _svc()["db"]
    conv = db.get_conversation(validate_id(conv_id, "conversation id"))
    if not conv:
        return jsonify(error="That conversation no longer exists."), 404
    fmt = request.args.get("format", "md")
    if fmt not in ("md", "txt"):
        raise ValidationError("Export format must be md or txt.")
    stamp = time.strftime("%Y-%m-%d %H:%M", time.localtime(conv["created_at"]))
    lines = []
    if fmt == "md":
        lines += [f"# {conv['title']}", f"*Exported from CORDX. Started {stamp}*", ""]
    else:
        lines += [conv["title"], f"Exported from CORDX. Started {stamp}", "=" * 50, ""]
    for m in db.get_messages(conv["id"]):
        who = "You" if m["role"] == "user" else "CORDX"
        lines += ([f"## {who}", "", m["content"], ""] if fmt == "md" else [f"[{who}]", m["content"], ""])
    safe = "".join(ch if ch.isalnum() or ch in "-_ " else "" for ch in conv["title"]).strip().replace(" ", "_")[:40] or "chat"
    mime = "text/markdown" if fmt == "md" else "text/plain"
    return Response("\n".join(lines), mimetype=f"{mime}; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="cordx_{safe}.{fmt}"'})


@bp.post("/api/messages/<msg_id>/feedback")
def feedback(msg_id):
    value = (request.get_json(silent=True) or {}).get("value")
    if value not in (-1, 0, 1):
        raise ValidationError("Feedback must be 1, -1 or 0.")
    if not _svc()["db"].set_feedback(validate_id(msg_id, "message id"), value):
        return jsonify(error="That message no longer exists."), 404
    return jsonify(ok=True, value=value)


@bp.get("/api/preferences")
def get_preferences():
    return jsonify(preferences=_svc()["db"].get_preferences())


@bp.post("/api/preferences")
def set_preferences():
    data = request.get_json(silent=True) or {}
    allowed = {"theme": ("dark", "light"), "animations": (True, False),
               "loading": ("short", "normal", "long")}
    clean = {k: v for k, v in data.items() if k in allowed and v in allowed[k]}
    _svc()["db"].set_preferences(clean)
    return jsonify(preferences=_svc()["db"].get_preferences())


@bp.get("/api/topics")
def topics():
    return jsonify(topics=_svc()["kb"].topics())
