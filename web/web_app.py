from flask import Flask, render_template, jsonify, request, redirect, url_for
from ai_service.run_agents import run_agents
import asyncio
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from backoffice.utils.system_functions import (
	list_users, create_user, list_products, delete_user, adjust_stock,
	get_user)
from backoffice.utils.validation import validate_login
from flask_login import (LoginManager, UserMixin, login_user,
						 logout_user, current_user)
import os
from dotenv import load_dotenv
from functools import wraps
from flask import abort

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

login_manager = LoginManager(app)
login_manager.login_view = "login"

DATABASE_PATH = "backoffice/data/inventory.db"

def start_session():
	engine = create_engine(f"sqlite:///{DATABASE_PATH}")
	return Session(engine)

class SessionUser(UserMixin):
	"""The logged-in user, as plain values that Flask-Login can carry around"""
	def __init__(self, user):
		self.id = user.id
		self.name = user.name
		self.role = user.role
		self.branch_id = user.branch_id


@login_manager.user_loader
def load_user(user_id):
	with start_session() as session:
		user = get_user(session, int(user_id))
		return SessionUser(user) if user else None


def safe_next(target):
	"""only allow redirects to pages on this site"""
	if target and target.startswith("/") and not target.startswith(("//", "/\\")):
		return target
	return None

def check_access(*roles):
	"""Check that the current visitor may use this route.
	Returns None if they may, otherwise the response to send back."""
	is_api = request.path.startswith("/api/")

	# Nobody is logged in
	if not current_user.is_authenticated:
		if is_api:
			return jsonify({"error": "Login required"}), 401
		return redirect(url_for("login", next=request.path))

	# Logged in, but with the wrong role
	if current_user.role not in roles:
		if is_api:
			return jsonify({"error": "You don't have permission to do that"}), 403
		return "You don't have permission to view this page.", 403

	# Allowed
	return None


@app.route("/login", methods=["GET", "POST"])
def login():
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
	logout_user()
	return redirect(url_for("login"))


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
	denied = check_access("commoner", "noble")
	if denied:
		return denied
	return render_template("user_index.html")

@app.route("/admin")
def admin():
	denied = check_access("noble")
	if denied:
		return denied
	return render_template("admin_index.html")


def add_user(branch_id, name, email, password):
	session = start_session()
	create_user(session, branch=branch_id, user_name=name, email=email, password=password)
	session.close()


@app.route("/api/users/<int:user_id>", methods=["DELETE"])
def api_delete_user(user_id):
	denied = check_access("noble")
	if denied:
		return denied
	try:
		with start_session() as session:
			delete_user(session, user_id)
	except Exception:
		app.logger.exception("Delete user failed")
		return jsonify({"error": "Could not delete user"}), 500
	return jsonify({"ok": True})

@app.route("/api/products")
def api_products():
	denied = check_access("commoner", "noble")
	if denied:
		return denied
	with start_session() as session:
		products = list_products(session, current_user.branch_id)
	return jsonify(products or [])


@app.route("/api/products/<int:product_id>/quantity", methods=["PATCH"])
def api_update_quantity(product_id):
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

@app.route("/api/users")
def api_list_users():
	denied = check_access("noble")
	if denied:
		return denied
	session = start_session()
	users = list_users(session)
	session.close()
	return jsonify(users)


@app.route("/api/users", methods=["POST"])
def api_add_user():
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
	except Exception as error:
		app.logger.exception("Add user")
		return jsonify({"error": f"{error}"}), 500
	return jsonify({"ok": True}), 201

def startApp():
	app.run(debug=True, port=8005)