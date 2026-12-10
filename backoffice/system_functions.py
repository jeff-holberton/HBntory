from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from sqlalchemy import update
from model_stock import Stock
from model_branch import Branch
from model_user import User
from sqlalchemy import (create_engine)
from sqlalchemy.orm import sessionmaker

ph = PasswordHasher()

ROLES = {"commoner", "noble"}
ADMIN = "noble"


def create_user(user_name, password, email, role, branch):
	hash = ph.hash(password)
	
	pass


def update_user(id, name=None, email=None, role=None, branch=None):
	pass


def add_stock(product_id, branch_id, quantity):
	pass


def reduce_stock(product_id, branch_id, reduction):
	if reduction < 0:
		print("quantity sold cannot be negative")
		return
	engine = create_engine("sqlite:///inventory.db")

	Session = sessionmaker(bind=engine)
	session = Session()
	branch = session.query(
		Branch).where(Branch.id == branch_id).first()
 
	if branch == None:
		print("u a dumb B that aint a real B")
		return
	"""another check if the product id is valid"""
 
	product = session.query(
		Stock).where(
		Stock.product_id == product_id, Stock.branch_id == branch_id).order_by(
		Stock.product_id).first()

	# Check that this doesnt go below 0?!?!
	if product.available_quantity - reduction < 0:
		print("Stock cannot be reduced below 0.")
		print(f"Stock available: {product.available_quantity}")
		print(f"Product sold: {reduction}")
	else:
		product.available_quantity = product.available_quantity - reduction
		session.commit()

	session.close()


def set_stock(product_id, branch_id, quantity):
	pass


def adjust_stock(product_id, branch_id, delta):
	pass


if __name__ == "__main__":
	adjust_stock("root", "root", "inventory.db", 1, 1, 6)
