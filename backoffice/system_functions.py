from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from sqlalchemy import update
from model_stock import Stock
from model_branch import Branch
from model_user import User
from email_validator import validate_email as validate, EmailNotValidError
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker, Session
from pathlib import Path

ph = PasswordHasher()

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "inventory.db"
ROLES = {"commoner", "noble"}
ADMIN = "noble"


def user_info(user):
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role,
        "branch_id": user.branch_id,
    }


def create_user(session, user_name, password, email, role, branch):
	email = email.strip().lower()
 
	validate_branch(session, branch)
	validate_email(session, email)
	validate_password(password)
	validate_role(role)
	
 
	email = email.strip().lower()
	user = User(name=user_name, email=email, pwd_hash=ph.hash(password),
                role=role, branch_id=branch)
	session.add(user)
	return user


def validate_password(password):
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
	try:
		validate(email, check_deliverability=False)
	except EmailNotValidError as e:
		return str(e)
	compare = session.query(User).filter_by(email=email).first()
	if compare is not None and compare.id != skip_id:
		raise ValueError("email already in use")


def validate_role(role):
	if role not in ROLES:
		raise ValueError("Role invalid, has to be exactly \"commoner\" or \"noble\"")


def validate_branch(session, branch_id):
	if session.get(Branch, branch_id) is None:
		raise ValueError("branch does not exist")


def update_user(session, id, name=None, email=None, role=None, branch=None):
	pass


def list_users():
	# CHECK FOR ADMIN PRIVILEGE

	engine = create_engine(f"sqlite:///{DATABASE_PATH}")
	
	with Session(engine) as session:
		query = select(User)

		users = session.scalars(query).all()

	return users

def adjust_stock(product_id, branch_id, delta, quantity):
	# This could be enum?
	options = ["add", "reduce", "set"]
	
	if delta not in options:
		print("Please choose add, reduce, or set.")
		return
	if quantity < 0:
		print("Quantity change cannot be negative.")
		return
	if delta == "reduce" or delta == "add" and quantity == 0:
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
