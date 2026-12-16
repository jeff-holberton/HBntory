from email_validator import validate_email as validate, EmailNotValidError
from backoffice.models.model_branch import Branch
from backoffice.models.model_user import User
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, InvalidHashError

ROLES = {"commoner", "noble"}
ADMIN = "noble"
ph = PasswordHasher()

def validate_user(session, user):
	"""Checks that the user id exists"""
	user = session.get(User, user)
	if user is None:
		raise ValueError("user does not exist")
	else:
		return user


def validate_password(password):
	"""Checks that the entered password matches all requirements"""
	checks = [
		len(password) >= 12,
		any(char.islower() for char in password),
		any(char.isupper() for char in password),
		any(char.isdigit() for char in password),
		not any(char.isspace() for char in password)
	]
	if not all(checks):
		raise ValueError("Password must be 12 characters or longer, contain lower and uppercase characters, a number and no spaces")


def validate_email(session, email, skip_id=None):
	"""Checks that the email is unique and of a valid format"""
	try:
		validate(email, check_deliverability=False)
	except EmailNotValidError as e:
		raise e
	compare = session.query(User).filter_by(email=email).first()
	if compare is not None and compare.id != skip_id:
		raise ValueError("email already in use")


def validate_role(role):
	"""Checks that the requested role is valid"""
	if role not in ROLES:
		raise ValueError("Role invalid, has to be exactly \"commoner\" or \"noble\"")


def validate_branch(session, branch_id):
	"""Checks that the branch id exists"""
	if session.get(Branch, branch_id) is None:
		raise ValueError("branch does not exist")


def validate_login(session, email, password):
    """
    Checks that the password hash matches what is
    stored against the email password hash
    """
    user = session.query(User).filter_by(
        email=email.strip().lower()).first()
    if user is None or not user.is_active:
        return None
    try:
        ph.verify(user.pwd_hash, password)
    except (VerifyMismatchError, InvalidHashError):
        return None
    return user