#!/usr/bin/env python3
import json
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from utils import system_functions
from pathlib import Path

PARENT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(PARENT_DIR))

from models.model_branch import Branch, Base
from models.model_stock import Stock
from models.model_user import User
from .generate_stock_data import generate_stock

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = PARENT_DIR / "data" / "inventory.db"
USER_PATH = PARENT_DIR / "config" / "users.json"
BRANCH_PATH = PARENT_DIR / "config" / "branches.json"
STOCK_PATH = PARENT_DIR / "config" / "stock.json"

def create_table():
    with open(USER_PATH, "r") as file:
        users_data = json.load(file)
    with open(BRANCH_PATH, "r") as file:
        branches_data = json.load(file)


    engine = create_engine(f"sqlite:///{DATABASE_PATH}")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        branches = []
        for branch in branches_data["branches"]:
            branches.append(Branch(location=branch["location"], address=branch["address"]))
        session.add_all(branches)

        users = []
        for user in users_data["users"]:
            users.append(User(name=user["name"], email=user["email"], pwd_hash=user["pwd_hash"], role=user["role"], branch_id=user["branch_id"]))
            
        session.add_all(users)

        session.commit()

    generate_stock()
    with open(STOCK_PATH, "r") as file:
        stock_data = json.load(file)

    with Session(engine) as session:
        stock = []
        for product in stock_data["stock"]:
            stock.append(Stock(branch_id=product["branch_id"], product_id=product["product_id"], available_quantity=product["available_quantity"]))
        session.add_all(stock)

        session.commit()

if __name__ == "__main__":
    generate_table()