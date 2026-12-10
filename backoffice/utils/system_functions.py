import sys
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from sqlalchemy import update
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker, Session
from pathlib import Path


PARENT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(PARENT_DIR))

from models.model_stock import Stock
from models.model_branch import Branch
from models.model_user import User

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = PARENT_DIR / "data" / "inventory.db"
ROLES = {"commoner", "noble"}
ADMIN = "noble"

ph = PasswordHasher()


def create_user(user_name, password, email, role, branch):
	hash = ph.hash(password)
	
	pass


def update_user(id, name=None, email=None, role=None, branch=None):
	pass


def list_users():
	# CHECK FOR ADMIN PRIVILEGE

	engine = create_engine(f"sqlite:///{DATABASE_PATH}")
	
	with Session(engine) as session:
		query = select(User)

		users = session.scalars(query).all()

	# return list of dictionaries
	return users

def adjust_stock(product_id, branch_id, delta, quantity):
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
	branch = session.query(
		Branch).where(Branch.id == branch_id).first()
 
	# Check if branch exists
	if not valid_branch(branch):
		return

	# Find product at branch
	product = session.query(
		Stock).where(
		Stock.product_id == product_id, Stock.branch_id == branch_id).order_by(
		Stock.product_id).first()

	# Check if product exists at branch
	if not valid_product(product):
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
	

def valid_branch(branch):
	if branch == None:
		print("Branch does not exist")
		return False
	return True

def valid_product(product):
	if product == None:
		print("Product does not exist")
		return False
	return True
		

if __name__ == "__main__":
	adjust_stock("root", "root", "inventory.db", 1, 1, 6)
