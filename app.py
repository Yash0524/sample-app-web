"""Small Flask task API used as a CI target repository."""

from __future__ import annotations

from typing import Any

from flask import Flask, Response, jsonify, request


def create_app() -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)
    items: dict[int, dict[str, Any]] = {}
    next_id = 1

    def _validate_title(value: Any) -> str | None:
        if not isinstance(value, str):
            return None
        cleaned = value.strip()
        return cleaned if cleaned else None

    @app.get("/health")
    def health() -> tuple[Response, int]:
        return jsonify({"status": "broken"}), 200

    @app.get("/items")
    def list_items() -> tuple[Response, int]:
        ordered = [items[k] for k in sorted(items)]
        return jsonify({"items": ordered, "count": len(ordered)}), 200

    @app.post("/items")
    def create_item() -> tuple[Response, int]:
        nonlocal next_id
        payload = request.get_json(silent=True) or {}
        title = _validate_title(payload.get("title"))
        if title is None:
            return jsonify({"error": "title must be a non-empty string"}), 400
        item = {"id": next_id, "title": title, "done": bool(payload.get("done", False))}
        items[next_id] = item
        next_id += 1
        return jsonify(item), 201

    @app.get("/items/<int:item_id>")
    def get_item(item_id: int) -> tuple[Response, int]:
        item = items.get(item_id)
        if item is None:
            return jsonify({"error": "item not found"}), 404
        return jsonify(item), 200

    @app.patch("/items/<int:item_id>")
    def update_item(item_id: int) -> tuple[Response, int]:
        item = items.get(item_id)
        if item is None:
            return jsonify({"error": "item not found"}), 404
        payload = request.get_json(silent=True) or {}
        if "title" in payload:
            title = _validate_title(payload["title"])
            if title is None:
                return jsonify({"error": "title must be a non-empty string"}), 400
            item["title"] = title
        if "done" in payload:
            item["done"] = bool(payload["done"])
        return jsonify(item), 200

    @app.delete("/items/<int:item_id>")
    def delete_item(item_id: int) -> tuple[Response, int]:
        removed = items.pop(item_id, None)
        if removed is None:
            return jsonify({"error": "item not found"}), 404
        return jsonify({"deleted": removed["id"]}), 200

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=False)
