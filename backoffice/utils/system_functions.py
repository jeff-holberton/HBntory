import sys
import json
import requests
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from sqlalchemy import update
from email_validator import validate_email as validate, EmailNotValidError
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker, Session
from pathlib import Path
from backoffice.models.model_stock import Stock
from backoffice.models.model_branch import Branch
from backoffice.models.model_user import User

PARENT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(PARENT_DIR))
BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = PARENT_DIR / "data" / "inventory.db"
ROLES = {"commoner", "noble"}
ADMIN = "noble"
ph = PasswordHasher()


def user_info(user):
	"""returns a users information as a dict"""
	return {
		"id": user.id,
		"name": user.name,
		"email": user.email,
		"role": user.role,
		"branch_id": user.branch_id,
	}


def get_user(session, id):
	"""return the user with the matching id"""
	return session.get(User, id)


def delete_user(session, id):
    """deletes an existing user"""
    user = validate_user(session, user)
    session.delete(user)
    session.commit()


def create_user(session, branch, user_name, email, role, password="1Qasdadsasd"):
	"""Creates a new user"""
	email = email.strip().lower()

	validate_branch(session, branch)
	validate_email(session, email)
	validate_password(password)
	validate_role(role)

	user = User(name=user_name, email=email, pwd_hash=ph.hash(password),
					role=role, branch_id=branch)
	session.add(user)
	session.commit()
	return user


def update_user(session, id, name=None, email=None, password=None, role=None, branch=None):
	"""Updates an existing users information"""
	user = validate_user(session, id)

	if name is not None:
		user.name = name
	if branch is not None:
		validate_branch(session, branch)
		user.branch_id = branch
	if email is not None:
		email = email.strip().lower()
		validate_email(session, email, id)
		user.email = email
	if password is not None:
		validate_password(password)
		user.pwd_hash = (ph.hash(password))
	if role is not None:
		validate_role(role)
		user.role = role
	session.commit()
	return user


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
		return "password must be 12 characters or longer, contain lower and uppercase characters, a number and no spaces"


def validate_email(session, email, skip_id=None):
	"""Checks that the email is unique and of a valid format"""
	try:
		validate(email, check_deliverability=False)
	except EmailNotValidError as e:
		return str(e)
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


def list_users(session):
	"""Returns all users"""
	query = select(User)
	users = session.scalars(query).all()

	user_list = []

	for user in users:
		user_dict = {
			"id": user.id,
			"name": user.name,
			"email": user.email,
			"role": user.role,
			"branch_id": user.branch_id
		}
		user_list.append(user_dict)

	return user_list

def list_products(session, branch_id):
	"""Returns all product at user's branch"""
	try:
		validate_branch(session, branch_id)
	except ValueError:
		return

	# add validation that user belongs to branch
	
	# Getting stock id and available quantity from database
	query = select(
		Stock.product_id, Stock.branch_id, Stock.available_quantity).where(
		Stock.branch_id == branch_id)
	stock = session.execute(query).all()

	# Getting product details from API
	url = "http://localhost:5001/api/v1/products"
	response = requests.get(url)
	data = response.json()

	stock_list = []
	for product in data["results"]:
		for item in stock:
			if product["id"] == item[0]:
				stock_dict = product
				stock_dict["available_quantity"] = item[2]
				stock_dict["branch_id"] = item[1]
				stock_list.append(stock_dict)

	return stock_list




def adjust_stock(product_id, branch_id, delta, quantity):
	"""
	checks the delta entered and performs the requsted
	action to add, reduce or set stock level
	"""
	# This could be enum?
	options = ["add", "reduce", "set"]
	print(quantity)
	if delta not in options:
		print("Please choose add, reduce, or set.")
		return
	if quantity < 0:
		print("Quantity change cannot be negative.")
		return
	if (delta == "reduce" or delta == "add") and quantity == 0:
		print("Quantity change cannot be 0.")
		return

	engine = create_engine(f"sqlite:///{DATABASE_PATH}")

	Session = sessionmaker(bind=engine)
	session = Session()

	# Find branch
	validate_branch(session, branch_id)
	# Find product at branch
	product = session.query(
		Stock).where(
		Stock.product_id == product_id, Stock.branch_id == branch_id).order_by(
		Stock.product_id).first()

	# Check if product exists at branch
	if not validate_product(session, product):
		return

	if delta == "add":
		product.available_quantity = product.available_quantity + quantity
	elif delta == "set":
		product.available_quantity = quantity
	elif delta == "reduce":
		# Check that this doesnt go below 0
		if product.available_quantity - quantity < 0:
			print("Stock cannot be reduced below 0.")
			print(f"Stock available: {product.available_quantity}")
			print(f"Product sold: {quantity}")
		else:
			product.available_quantity = product.available_quantity - quantity
	else:
		print("Please choose a valid action")
		return

	session.commit()
	session.close()


def validate_product(session, product):
	"""Checks that the prodcut id is valid"""
	if session.get(Stock, product) is None:
		raise ValueError("Product does not exist, consult stock list for valid product ids")
	return True


if __name__ == "__main__":
	adjust_stock("root", "root", "inventory.db", 1, 1, 6)
