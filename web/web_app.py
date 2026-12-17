from flask import Flask, render_template, jsonify, request, redirect, url_for
from ai_service.run_agents import run_agents
import asyncio
from backoffice.utils.system_functions import (
	list_users, create_user, list_products, delete_user, adjust_stock,
	update_user, user_info, reactivate_user)
from backoffice.utils.validation import validate_login
from flask_login import login_user, logout_user, current_user
import os
from dotenv import load_dotenv
from web.authorization import login_manager, SessionUser, safe_next, check_access
from web.db import start_session

app = Flask(__name__)
load_dotenv()
secret_key = os.getenv("SECRET_KEY")
if not secret_key:
	raise RuntimeError("Set the SECRET_KEY environment variable first")
app.config.update(
	SECRET_KEY=secret_key,
	SESSION_COOKIE_SAMESITE="Lax",
	SESSION_COOKIE_HTTPONLY=True,
)
login_manager.init_app(app)


@app.route("/login", methods=["GET", "POST"])
def login():
    """
    shows the login form and checks the entered email and password
    logs in on successful check else shows an error
    """
	if request.method == "POST":
		email = request.form.get("email", "")
		password = request.form.get("password", "")
		with start_session() as session:
			user = validate_login(session, email, password)
			if user:
				login_user(SessionUser(user))
				return redirect(safe_next(request.args.get("next")) or url_for("index"))
		return render_template("login.html", error="Invalid email or password"), 401
	return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
	"""logs out the current user and returns the login page url"""
	logout_user()
	return redirect(url_for("login"))


@app.route("/")
def index():
    """shows the public chat home page"""
	return render_template("customer_index.html")


@app.route("/chat", methods={"POST"})
def chat():
    """
    gets the answer to a customers question from the AI agent
    or returns error message on failure
    """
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


# ---------------- Product Routing ---------------------------------------------------------

@app.route("/api/products")
def api_products():
    """returns all products in stock att the users branch"""
	with start_session() as session:
		products = list_products(session, current_user.branch_id)
	return jsonify(products or [])


@app.route("/api/products/<int:product_id>/quantity", methods=["PATCH"])
def api_update_quantity(product_id):
    """
    calls function to add, reduce or set a products stock at the common users branch
    returns a success message or appropriate error on failure
    """
	denied = check_access("commoner")
	if denied:
		return denied
	data = request.get_json(silent=True) or {}
	delta, amount = data.get("delta"), data.get("amount")
	if delta not in ("add", "reduce", "set") or type(amount) is not int or amount < 0:
		return jsonify({"error": "Invalid action or amount"}), 400

	try:
		with start_session() as session:
			error, new, error_code = adjust_stock(
				session, product_id, current_user.branch_id, delta, amount)
		if error:
			return jsonify({"error": error}), error_code
	except Exception:
		app.logger.exception("Quantity update failed")
		return jsonify({"error": "Could not update quantity"}), 500
	return jsonify({"quantity": new})


# ---------------- User Management Routing ---------------------------------------------------------
@app.route("/user")
def user():
    """shows the products page for the logged in user"""
	denied = check_access("commoner", "noble")
	if denied:
		return denied
	return render_template("user_index.html")


@app.route("/admin")
def admin():
    """shows the user management page for the logged in admin"""
	denied = check_access("noble")
	if denied:
		return denied
	return render_template("admin_index.html")

@app.route("/admin")
def add_user(branch_id, name, email, password):
    """
    starts a session and creates a new common user.
    is called by api_add_user() below
    """
	with start_session() as session:
		create_user(session, branch=branch_id, user_name=name,
					email=email, password=password)


@app.route("/api/users", methods=["POST"])
def api_add_user():
    """
    lets an admin create a new common user from the JSON input.
	returns a success or 400 with the reason the creation failed
	"""
	denied = check_access("noble")
	if denied:
		return denied
	data = request.get_json(silent=True) or {}
	fields = ["branch_id", "name", "email", "password"]
	values = {f: str(data.get(f, "")).strip() for f in fields}
 
	if not all(values.values()) or not values["branch_id"].isdecimal():
		return jsonify({"error": "All fields are required; branch is a number"}), 400
	values["branch_id"] = int(values["branch_id"])
 
	try:
		add_user(**values)
	except ValueError as error:
		return jsonify({"error": str(error)}), 400
	except Exception as error:
		app.logger.exception("Add user")
		return jsonify({"error": f"{error}"}), 500
	return jsonify({"ok": True}), 201


@app.route("/api/users/<int:user_id>", methods=["PATCH"])
def api_update_user(user_id):
    """
    lets an admin update a common users details.
	returns the updated user or 400 with the reason why the edit failed
	"""
	denied = check_access("noble")
	if denied:
		return denied
	data = request.get_json(silent=True) or {}
	try:
		with start_session() as session:
			user = update_user(session, user_id,
							   name=data.get("name"),
							   email=data.get("email"),
							   password=data.get("password"),
							   branch=data.get("branch_id"))
			return jsonify(user_info(user))
	except ValueError as error:
		return jsonify({"error": str(error)}), 400


@app.route("/api/users/<int:user_id>", methods=["DELETE"])
def api_delete_user(user_id):
    """
    lets an admin soft-delete a common user so they can no longer log in.
	prevents the admin from deactivating their own account
	"""
	denied = check_access("noble")
	if denied:
		return denied
	if user_id == current_user.id:
		return jsonify({"error": "You can't delete your own account"}), 403
	try:
		with start_session() as session:
			delete_user(session, user_id)
	except Exception:
		app.logger.exception("Delete user failed")
		return jsonify({"error": "Could not delete user"}), 500
	return jsonify({"ok": True})


@app.route("/api/users/<int:user_id>/restore", methods=["PATCH"])
def api_restore_user(user_id):
    """lest an admin reactivate an existing deactivated user"""
	denied = check_access("noble")
	if denied:
		return denied
	try:
		with start_session() as session:
			reactivate_user(session, user_id)
	except ValueError as error:
		return jsonify({"error": str(error)}), 400
	return jsonify({"ok": True})


@app.route("/api/users")
def api_list_users():
    """return every user as JSON"""
	denied = check_access("noble")
	if denied:
		return denied
	session = start_session()
	users = list_users(session)
	session.close()
	return jsonify(users)


def startApp():
	app.run(debug=True, port=8005)
