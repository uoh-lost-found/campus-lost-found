"""Campus Lost & Found - small Flask starter app.

Data is kept in memory on purpose. The goal of this first version is to show
the main flow from the product backlog (report -> review -> match -> verify ->
hand over), not to be a finished system.
"""
import os
from datetime import datetime

from flask import Flask, jsonify, request

CATEGORIES = {"keys", "wallet", "id card", "phone"}


def create_app():
    app = Flask(__name__)
    app.config["ADMIN_KEY"] = os.environ.get("ADMIN_KEY", "dev-admin")
    items = {}  # id -> dict
    counter = {"n": 0}

    def is_admin():
        return request.headers.get("X-Admin-Key") == app.config["ADMIN_KEY"]

    def public(item):
        # never show the secret proof details to normal users
        return {k: v for k, v in item.items() if k != "proof"}

    def parse_when(text):
        try:
            return datetime.fromisoformat(text)
        except (TypeError, ValueError):
            return None

    def make_item(kind, data):
        category = (data.get("category") or "").strip().lower()
        location = (data.get("location") or "").strip()
        when = parse_when(data.get("when"))
        description = (data.get("description") or "").strip()
        if category not in CATEGORIES:
            return None, "category must be one of: " + ", ".join(sorted(CATEGORIES))
        if not location or not description or when is None:
            return None, "location, description and a valid date/time are required"
        if kind == "found" and not data.get("photo"):
            return None, "a photo is required for a found item"
        counter["n"] += 1
        item = {
            "id": counter["n"], "kind": kind, "category": category,
            "location": location, "when": when.isoformat(),
            "description": description, "photo": data.get("photo"),
            "status": "pending",
        }
        if kind == "found":
            item["proof"] = {
                "colour": (data.get("colour") or "").strip().lower(),
                "brand": (data.get("brand") or "").strip().lower(),
            }
        items[item["id"]] = item
        return item, None

    @app.post("/lost")
    def report_lost():
        item, err = make_item("lost", request.get_json(silent=True) or {})
        if err:
            return jsonify(error=err), 400
        return jsonify(public(item)), 201

    @app.post("/found")
    def report_found():
        item, err = make_item("found", request.get_json(silent=True) or {})
        if err:
            return jsonify(error=err), 400
        return jsonify(public(item)), 201

    @app.get("/items")
    def search():
        q = (request.args.get("q") or "").lower()
        category = request.args.get("category")
        found = [public(i) for i in items.values()
                 if i["status"] == "published"
                 and (not category or i["category"] == category)
                 and (not q or q in i["description"].lower() or q in i["location"].lower())]
        return jsonify(found)

    @app.get("/admin/pending")
    def pending():
        if not is_admin():
            return jsonify(error="admin only"), 403
        return jsonify([public(i) for i in items.values() if i["status"] == "pending"])

    def review(item_id, new_status):
        if not is_admin():
            return jsonify(error="admin only"), 403
        item = items.get(item_id)
        if not item or item["status"] != "pending":
            return jsonify(error="no pending item with that id"), 404
        item["status"] = new_status
        return jsonify(public(item))

    @app.post("/admin/<int:item_id>/approve")
    def approve(item_id):
        return review(item_id, "published")

    @app.post("/admin/<int:item_id>/reject")
    def reject(item_id):
        return review(item_id, "rejected")

    @app.get("/admin/<int:item_id>/matches")
    def matches(item_id):
        if not is_admin():
            return jsonify(error="admin only"), 403
        lost = items.get(item_id)
        if not lost or lost["kind"] != "lost":
            return jsonify(error="lost item not found"), 404
        words = set(lost["description"].lower().split())
        result = []
        for other in items.values():
            if other["kind"] != "found" or other["status"] != "published":
                continue
            if other["category"] != lost["category"]:
                continue
            score = 1
            if other["location"].lower() == lost["location"].lower():
                score += 2
            if words & set(other["description"].lower().split()):
                score += 1
            days = abs((parse_when(other["when"]) - parse_when(lost["when"])).days)
            if days <= 3:
                score += 1
            result.append({"found_id": other["id"], "score": score})
        result.sort(key=lambda r: r["score"], reverse=True)
        return jsonify(result)

    @app.post("/claims")
    def claim():
        data = request.get_json(silent=True) or {}
        found = items.get(data.get("found_id"))
        if not found or found["kind"] != "found" or found["status"] != "published":
            return jsonify(error="found item not available"), 404
        colour = (data.get("colour") or "").strip().lower()
        brand = (data.get("brand") or "").strip().lower()
        if colour != found["proof"]["colour"] or brand != found["proof"]["brand"]:
            return jsonify(error="ownership details do not match"), 403
        found["status"] = "verified"
        return jsonify(public(found))

    @app.post("/admin/<int:item_id>/handover")
    def handover(item_id):
        if not is_admin():
            return jsonify(error="admin only"), 403
        item = items.get(item_id)
        if not item or item["status"] != "verified":
            return jsonify(error="item must be verified before handover"), 409
        item["status"] = "resolved"
        return jsonify(public(item))

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
