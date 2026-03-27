import logging
import os
from datetime import datetime, timezone

from flask import Flask, jsonify, request

# ---------------------------------------------------------------------------
# Logging configuration
# ---------------------------------------------------------------------------
LOG_DIR = os.path.join(os.path.dirname(__file__), "logs")
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, "app.log")

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s  %(levelname)-8s  %(name)s  %(funcName)s:%(lineno)d  %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(),
    ],
)

logger = logging.getLogger("rag_app")

# ---------------------------------------------------------------------------
# Flask application
# ---------------------------------------------------------------------------
app = Flask(__name__)


# ---------------------------------------------------------------------------
# Endpoint 1 – Health check
# ---------------------------------------------------------------------------
@app.route("/", methods=["GET"])
def health_check():
    """Return a simple health-check response."""
    logger.info("Health-check endpoint called")
    response = {
        "status": "ok",
        "message": "RAG Sample Flask App is running",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    logger.debug("Health-check response: %s", response)
    return jsonify(response), 200


# ---------------------------------------------------------------------------
# Endpoint 2 – List items (simulates a knowledge-base document listing)
# ---------------------------------------------------------------------------
SAMPLE_ITEMS = [
    {"id": 1, "title": "Introduction to RAG", "category": "AI"},
    {"id": 2, "title": "Vector Databases Overview", "category": "Infrastructure"},
    {"id": 3, "title": "Prompt Engineering Best Practices", "category": "AI"},
    {"id": 4, "title": "Flask REST API Design", "category": "Web"},
    {"id": 5, "title": "Python Logging Guide", "category": "Python"},
]


@app.route("/api/items", methods=["GET"])
def get_items():
    """Return the list of sample knowledge-base items."""
    logger.info("GET /api/items called")
    category = request.args.get("category")
    if category:
        logger.debug("Filtering items by category: %s", category)
        filtered = [i for i in SAMPLE_ITEMS if i["category"].lower() == category.lower()]
        logger.info("Returning %d item(s) for category '%s'", len(filtered), category)
        return jsonify({"items": filtered, "count": len(filtered)}), 200

    logger.info("Returning all %d items", len(SAMPLE_ITEMS))
    return jsonify({"items": SAMPLE_ITEMS, "count": len(SAMPLE_ITEMS)}), 200


# ---------------------------------------------------------------------------
# Endpoint 3 – Query (simulates a RAG query)
# ---------------------------------------------------------------------------
@app.route("/api/query", methods=["POST"])
def query():
    """
    Accept a JSON body with a ``query`` field and return a simulated
    RAG-style answer along with the retrieved context documents.
    """
    logger.info("POST /api/query called")

    data = request.get_json(silent=True)
    if not data or "query" not in data:
        logger.warning("Request body is missing or does not contain 'query' field")
        return jsonify({"error": "Request body must be JSON with a 'query' field"}), 400

    user_query = data["query"]
    logger.debug("Received query: %r", user_query)

    # Simulate retrieval – return items whose title contains any query word
    query_words = set(user_query.lower().split())
    retrieved = [
        item for item in SAMPLE_ITEMS
        if any(word in item["title"].lower() for word in query_words)
    ]
    logger.debug("Retrieved %d document(s) for query", len(retrieved))

    # Simulate generation
    if retrieved:
        answer = (
            f"Based on the retrieved documents, here is a simulated answer to: '{user_query}'. "
            f"Relevant sources: {', '.join(i['title'] for i in retrieved)}."
        )
    else:
        answer = f"No relevant documents found for query: '{user_query}'."

    logger.info("Query processed successfully. Retrieved docs: %d", len(retrieved))

    response = {
        "query": user_query,
        "answer": answer,
        "retrieved_documents": retrieved,
    }
    return jsonify(response), 200


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    debug_mode = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    host = os.environ.get("FLASK_HOST", "127.0.0.1")
    port = int(os.environ.get("FLASK_PORT", "5000"))
    logger.info("Starting RAG Sample Flask App on http://%s:%d (debug=%s)", host, port, debug_mode)
    app.run(host=host, port=port, debug=debug_mode)
