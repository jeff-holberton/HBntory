from flask import Flask, render_template, jsonify, request
from ai_service.run_agents import run_agents
import asyncio
from backoffice.utils.system_functions import list_users, create_user, list_products, delete_user, adjust_stock
from sqlalchemy import create_engine
from sqlalchemy.orm import Session


app = Flask(__name__)
DATABASE_PATH = "backoffice/data/inventory.db"

def start_session():
    engine = create_engine(f"sqlite:///{DATABASE_PATH}")
    return Session(engine)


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

@app.route("/api/products", defaults={"branch_id": 0})
@app.route("/api/products/<int:branch_id>")
def api_products(branch_id):
    session = start_session()
    products = list_products(session, branch_id)
    session.close()
    return jsonify(products)


def add_user(branch_id, name, email, password):
    session = start_session()
    create_user(session, branch=branch_id, user_name=name, email=email, password=password)
    session.close()


@app.route("/api/users/<int:user_id>", methods=["DELETE"])
def api_delete_user(user_id):
    try:
        with start_session() as session:
            delete_user(session, user_id)
    except Exception:
        app.logger.exception("Delete user failed")
        return jsonify({"error": "Could not delete user"}), 500
    return jsonify({"ok": True})


@app.route("/api/products/<int:branch_id>/<int:product_id>/quantity", methods=["PATCH"])
def api_update_quantity(branch_id, product_id):
    data = request.get_json(silent=True) or {}
    delta, amount = data.get("delta"), data.get("amount")
    if delta not in ("add", "reduce", "set") or type(amount) is not int or amount < 0:
        return jsonify({"error": "Invalid action or amount"}), 400

    try:
        with start_session() as session:
            error, new, error_code = adjust_stock(
                session, product_id, branch_id, delta, amount)
        if error:
            return jsonify({"error": error}), error_code
    except Exception:
        app.logger.exception("Quantity update failed")
        return jsonify({"error": "Could not update quantity"}), 500
    return jsonify({"quantity": new})


@app.route("/api/users")
def api_list_users():
    session = start_session()
    users = list_users(session)
    session.close()
    return jsonify(users)


@app.route("/api/users", methods=["POST"])
def api_add_user():
    data = request.get_json(silent=True) or {}
    fields = ["branch_id", "name", "email", "password"]
    values = {f: str(data.get(f, "")).strip() for f in fields}
    if not all(values.values()) or not values["branch_id"].isdecimal():
        return jsonify({"error": "All fields are required; branch is a number"}), 400
    values["branch_id"] = int(values["branch_id"])
    try:
        add_user(**values)
    except Exception as error:
        app.logger.exception("Add user")
        return jsonify({"error": f"{error}"}), 500
    return jsonify({"ok": True}), 201

def startApp():
	app.run(debug=True, port=8005)