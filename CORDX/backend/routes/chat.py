"""Chat endpoint."""
from flask import Blueprint, current_app, jsonify, request

from backend.utils.validators import ValidationError, validate_id, validate_message

bp = Blueprint("chat", __name__)


def _title_from(text: str) -> str:
    text = " ".join(text.split())
    return text if len(text) <= 48 else text[:45].rstrip() + "..."


@bp.post("/api/chat")
def chat():
    svc = current_app.extensions["cordx"]
    db, bot = svc["db"], svc["bot"]
    cfg = current_app.config
    data = request.get_json(silent=True) or {}
    regenerate = bool(data.get("regenerate"))

    conv_id = data.get("conversation_id")
    if conv_id:
        conv_id = validate_id(conv_id, "conversation id")
        if not db.get_conversation(conv_id):
            return jsonify(error="That conversation no longer exists."), 404

    if regenerate:
        if not conv_id:
            raise ValidationError("Nothing to regenerate.")
        messages = db.get_messages(conv_id)
        while messages and messages[-1]["role"] == "assistant":
            db.delete_message(messages.pop()["id"])
        if not messages:
            raise ValidationError("Nothing to regenerate.")
        question = messages[-1]["content"]
        history = messages[:-1]
        user_msg = messages[-1]
        try:
            variant = max(0, int(data.get("variant", 1)))
        except (TypeError, ValueError):
            variant = 1
    else:
        question = validate_message(data.get("message"), cfg["MAX_MESSAGE_CHARS"])
        if not conv_id:
            conv_id = db.create_conversation(_title_from(question))["id"]
        history = db.get_messages(conv_id)
        user_msg = db.add_message(conv_id, "user", question)
        if not history:
            db.rename_conversation(conv_id, _title_from(question))
        variant = 0

    result = bot.answer(question, history, variant=variant)
    assistant_msg = db.add_message(conv_id, "assistant", result["content"], result["meta"])
    return jsonify(conversation=db.get_conversation(conv_id), user_message=user_msg, assistant_message=assistant_msg)
