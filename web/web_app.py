from flask import Flask, render_template, jsonify, request
from ai_service.run_agents import run_agents
import asyncio

app = Flask(__name__)


def get_products():
    # TODO: call your database / products API here.
    # It must return a list of dictionaries like your JSON example.
    return [
        {"id": 35, "sku": "HB-PRN-1501", "name": "Label Printer",
         "category": "Operations", "unit_price": 119.99,
         "tags": ["printer", "labels"]},
        {"id": 2, "sku": "TEST-002", "name": "Desktop Computer",
         "category": "IT", "unit_price": 899, "tags": ["computer"]},
    ]

@app.route("/")
def index():
	return render_template("customer_index.html")

@app.route("/chat", methods={"POST"})
def chat():
	data = request.get_json(silent=True) or {}
	message = str(data.get("message", "")).strip()

	if not message:
		return jsonify({"error": "Message is required"}), 400

	try:
		reply = asyncio.run(run_agents(message))
	except Exception:
		app.logger.exception("Agent failed")
		return jsonify({"error": "The assistant is unavailable"}), 502
	return jsonify({"reply": reply})

@app.route("/user")
def user():
	return render_template("user_index.html")

@app.route("/admin")
def admin():
	return render_template("admin_index.html")

@app.route("/api/products")
def api_products():
	return jsonify(get_products())

# TODO: replace these three stubs with imports of your team's functions
def list_users():
    return [{"id": 1, "branch_id": 2, "name": "Test User",
             "email": "test@example.com", "role": "staff"}]


def add_user(branch_id, name, email, role):
    raise NotImplementedError


def delete_user(user_id):
    raise NotImplementedError


@app.route("/api/users")
def api_list_users():
    return jsonify(list_users())


@app.route("/api/users", methods=["POST"])
def api_add_user():
    data = request.get_json(silent=True) or {}
    fields = ["branch_id", "name", "email", "role"]
    values = {f: str(data.get(f, "")).strip() for f in fields}
    if not all(values.values()) or not values["branch_id"].isdecimal():
        return jsonify({"error": "All fields are required; branch is a number"}), 400
    values["branch_id"] = int(values["branch_id"])
    try:
        add_user(**values)
    except Exception:
        app.logger.exception("Add user failed")
        return jsonify({"error": "Could not add user"}), 500
    return jsonify({"ok": True}), 201


@app.route("/api/users/<int:user_id>", methods=["DELETE"])
def api_delete_user(user_id):
    try:
        delete_user(user_id)
    except Exception:
        app.logger.exception("Delete user failed")
        return jsonify({"error": "Could not delete user"}), 500
    return jsonify({"ok": True})



if __name__ == "__main__":
	app.run(debug=True, port=8005)