from sqlalchemy import update
from model_stock import Stock
from model_branch import Branch
from model_user import User
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker, Session
from pathlib import Path
from system_functions import list_users, adjust_stock

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "inventory.db"

product_id = 1
branch_id = 1

engine = create_engine(f"sqlite:///{DATABASE_PATH}")


# Testing user functions
# users = list_users()

# for user in users:
#     print(f"User ID = {user.id}")


# Checking stock functions

with Session(engine) as session:
    query = select(Stock).where(
        Stock.branch_id == 1,
        Stock.product_id == 1
    )

    product = session.scalars(query).first()

print(product.available_quantity)

adjust_stock(1, 1, "reduce", 0)

with Session(engine) as session:
    query = select(Stock).where(
        Stock.branch_id == 1,
        Stock.product_id == 1
    )

    product = session.scalars(query).first()

print(product.available_quantity)
