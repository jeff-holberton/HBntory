from sqlalchemy import update
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker, Session
from pathlib import Path
from utils.system_functions import list_users, adjust_stock

from models.model_stock import Stock
from models.model_branch import Branch
from models.model_user import User

from utils.create_table import create_table

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "data" / "inventory.db"

product_id = 1
branch_id = 1

# create_table()

engine = create_engine(f"sqlite:///{DATABASE_PATH}")

# # Testing querying the database
# with Session(engine) as session:
#     query = select(Stock)
#     products = session.scalars(query).all()
#     query = select(User)
#     users = session.scalars(query).all()
#     query = select(Branch)
#     branches = session.scalars(query).all()

# for product in products:
#     print(product.available_quantity, product.product_id, product.branch_id)
# for user in users:
#     print(user.id, user.branch_id, user.name, user.email, user.pwd_hash, user.role)
# for branch in branches:
#     print(branch.id, branch.location, branch.address)


# Testing user functions
# users = list_users()

# for user in users:
#     print(f"User ID = {user.id}")


#Checking stock functions

with Session(engine) as session:
    query = select(Stock).where(
        Stock.branch_id == 1,
        Stock.product_id == 1
    )

    product = session.scalars(query).first()

print(product.available_quantity)

adjust_stock(1, 1, "add", -1)

with Session(engine) as session:
    query = select(Stock).where(
        Stock.branch_id == 1,
        Stock.product_id == 1
    )

    product = session.scalars(query).first()

print(product.available_quantity)
