import sys
import json
import requests
from argon2 import PasswordHasher
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from pathlib import Path
from backoffice.models.model_stock import Stock
from backoffice.models.model_branch import Branch
from backoffice.models.model_user import User
from backoffice.utils.validation import (validate_user, validate_password,
						validate_email, validate_role,
						validate_branch)

PARENT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(PARENT_DIR))
BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = PARENT_DIR / "data" / "inventory.db"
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
    user = validate_user(session, id)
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
	"""Returns all product at user's branch or all branches"""
	if branch_id != 0 and session.get(Branch, branch_id) is None:
		raise ValueError("Branch not found")

	# add validation that user belongs to branch
	
	# Getting stock id and available quantity from database
	if branch_id == 0:
		query = select(
			Stock.product_id, Stock.branch_id, Stock.available_quantity)
		stock = session.execute(query).all()
	else:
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
				stock_list.append({**product, "available_quantity": item[2], "branch_id": item[1]})

	return stock_list




def adjust_stock(session, product_id, branch_id, delta, quantity):
	"""
	checks the delta entered and performs the requested
	action to add, reduce or set stock level
	"""

	# Find branch
	try:
		validate_branch(session, branch_id)
	except:
		return "Invalid branch", 0, 404
	# Find product at branch
	product = session.get(Stock, (product_id, branch_id))
	if product is None:
		return "Product doesn't exist at this branch", 0, 404

	# This could be enum?
	error = ""
	error_code = 0
	new = product.available_quantity
	options = ["add", "reduce", "set"]
	print(quantity)
	if delta not in options:
		error = "Please choose add, reduce, or set."
		error_code = 400
		return error, new, error_code
	if quantity < 0:
		error = "Quantity change cannot be negative."
		error_code = 400
		return error, new, error_code
	if (delta == "reduce" or delta == "add") and quantity == 0:
		error = "Quantity change cannot be 0."
		error_code = 400
		return error, new, error_code
	
	if delta == "add":
		product.available_quantity = product.available_quantity + quantity
	elif delta == "set":
		product.available_quantity = quantity
	elif delta == "reduce":
		# Check that this doesnt go below 0
		if product.available_quantity - quantity < 0:
			error = f"""Stock cannot be reduced below 0.
			Stock available: {product.available_quantity}
			Product sold: {quantity}"""
			error_code = 400
			return error, new, error_code
		else:
			product.available_quantity = product.available_quantity - quantity
	else:
		error = "Please choose a valid action"
		return error, new, error_code
	new = product.available_quantity
	session.commit()
	return error, new, error_code


def validate_product(session, product):
	"""Checks that the prodcut id is valid"""
	if session.get(Stock, product) is None:
		raise ValueError("Product does not exist, consult stock list for valid product ids")
	return True


if __name__ == "__main__":
	adjust_stock("root", "root", "inventory.db", 1, 1, 6)
