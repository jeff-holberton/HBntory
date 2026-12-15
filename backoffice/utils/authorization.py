#!/usr/bin/env python3
"""Login handling and role-based access control for the backoffice."""
from functools import wraps
from flask import jsonify
from flask_login import LoginManager, current_user, login_required
from backoffice.models.model_user import User

ADMIN_ROLE = "noble"
COMMON_ROLE = "commoner"

login_manager = LoginManager()
_start_session = None


def init_auth(app, start_session):
    """Attach the login manager to the app and remember how to open a DB."""
    global _start_session
    _start_session = start_session
    login_manager.init_app(app)


@login_manager.user_loader
def load_user(user_id):
    """Load the logged-in user from the database on each request."""
    with _start_session() as db:
        return db.get(User, int(user_id))


@login_manager.unauthorized_handler
def unauthorized():
    """Answer with JSON instead of redirecting to a login page."""
    return jsonify({"error": "login required"}), 401


def require_role(role):
    """Allow the route only for a logged-in, active user with this role."""
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapper(*args, **kwargs):
            if current_user.role != role:
                return jsonify({"error": "forbidden"}), 403
            return view(*args, **kwargs)
        return wrapper
    return decorator


def require_own_branch(branch_id):
    """Return a 403 response if branch_id is not the user's branch."""
    if branch_id != current_user.branch_id:
        return jsonify({"error": "forbidden"}), 403
    return None