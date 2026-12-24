"""CORDX - Python question-answering chatbot. Run with:  python app.py"""
import logging
import threading
import webbrowser

from flask import Flask, jsonify, request, send_from_directory
from werkzeug.exceptions import HTTPException

from backend.ai.chatbot import Chatbot
from backend.ai.knowledge_base import KnowledgeBase
from backend.ai.response_generator import LLMClient
from backend.ai.retrieval import Retriever
from backend.database.db import Database
from backend.routes import chat, history
from backend.utils.validators import ValidationError
from config import Config

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


def create_app(overrides: dict = None) -> Flask:
    cfg = {k: getattr(Config, k) for k in dir(Config) if k.isupper()}
    cfg.update(overrides or {})

    app = Flask(__name__, static_folder=None)
    app.config.update(cfg)

    kb = KnowledgeBase(cfg["KNOWLEDGE_DIR"])
    retriever = Retriever(kb, cfg["EMBEDDING_BACKEND"])
    llm = LLMClient(cfg["LLM_PROVIDER"], cfg["LLM_API_KEY"], cfg["LLM_MODEL"], cfg["LLM_BASE_URL"], cfg["LLM_TIMEOUT"])
    bot = Chatbot(kb, retriever, llm, cfg["KB_CONFIDENCE_THRESHOLD"], cfg["HISTORY_WINDOW"])
    app.extensions["cordx"] = {"kb": kb, "retriever": retriever, "db": Database(cfg["DATABASE_PATH"]), "bot": bot}

    app.register_blueprint(chat.bp)
    app.register_blueprint(history.bp)

    frontend = cfg["FRONTEND_DIR"]

    @app.get("/")
    def index():
        return send_from_directory(frontend, "index.html")

    @app.get("/<path:path>")
    def static_files(path):
        if path.startswith("api/"):
            return jsonify(error="Not found."), 404
        return send_from_directory(frontend, path)

    @app.errorhandler(ValidationError)
    def bad_request(exc):
        return jsonify(error=str(exc)), 400

    @app.errorhandler(HTTPException)
    def http_error(exc):
        return jsonify(error=exc.description), exc.code

    @app.errorhandler(Exception)
    def server_error(exc):
        app.logger.exception("Unhandled error")
        return jsonify(error="Something went wrong on the server. Please try again."), 500

    @app.after_request
    def headers(resp):
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        resp.headers.setdefault("Referrer-Policy", "no-referrer")
        if not request.path.startswith("/api/"):
            resp.headers["Cache-Control"] = "no-cache"  # always pick up the latest CSS/JS after an update
        return resp

    return app


app = create_app()

if __name__ == "__main__":
    info = app.extensions["cordx"]["bot"].llm.info()
    mode = f"AI model: {info['provider']} / {info['model']}" if info["enabled"] else "Knowledge base only (no AI model configured)"
    print(f"\n  CORDX is running at http://127.0.0.1:{Config.PORT}\n  {mode}\n")
    if not Config.DEBUG:  # open the browser for you once the server is up
        threading.Timer(1.2, webbrowser.open, args=(f"http://127.0.0.1:{Config.PORT}",)).start()
    app.run(host="127.0.0.1", port=Config.PORT, debug=Config.DEBUG)
