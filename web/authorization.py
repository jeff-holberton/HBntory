"""Login handling and role-based access checks for the backoffice."""
from flask import jsonify, redirect, request, url_for
from flask_login import LoginManager, UserMixin, current_user
from backoffice.utils.system_functions import get_user
from web.db import start_session

login_manager = LoginManager()
login_manager.login_view = "login"


class SessionUser(UserMixin):
	"""The logged-in user, as plain values for Flask-Login """
	def __init__(self, user):
		self.id = user.id
		self.name = user.name
		self.role = user.role
		self.branch_id = user.branch_id


@login_manager.user_loader
def load_user(user_id):
	"""Reload the user on each request; inactive users are logged out"""
	with start_session() as session:
		user = get_user(session, int(user_id))
		if user is None or not user.is_active:
			return None
		return SessionUser(user)


def safe_next(target):
	"""only allow redirects to pages on this site"""
	if target and target.startswith("/") and not target.startswith(("//", "/\\")):
		return target
	return None


def check_access(*roles):
	"""
    Check that the current visitor may use this route
	Returns None if they can, otherwise the response to send back
    """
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
