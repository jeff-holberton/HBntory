#!/usr/bin/env python3
import requests
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from pathlib import Path
import random
import json
from backoffice.models.model_branch import Branch

def generate_stock():
    """
    gets the product list from the product API and the branch ids from the database
    then initiates the database with the stock data and
    randomizes the stock quantity for every product on each branch
    """
    PARENT_DIR = Path(__file__).resolve().parent.parent
    DATABASE_PATH = PARENT_DIR / "data" / "inventory.db"
    STOCK_PATH = PARENT_DIR / "config" / "stock.json"
    url = "http://localhost:5001/api/v1/products"

    # Getting product data
    response = requests.get(url)
    data = response.json()

    # Getting branch id data
    engine = create_engine(f"sqlite:///{DATABASE_PATH}")

    with Session(engine) as session:
        branches = select(Branch.id)
        branch_ids = session.scalars(branches).all() 

    # Creating Python dictionary for stock data
    total_stock = {}
    stock_list = []
    total_stock["stock"] = stock_list

    # Creating every stock for each branch (with random quantity)
    for branch in branch_ids:
        for product in data["results"]:
            current_product = {"branch_id": branch, "product_id": product["id"], "available_quantity": random.randint(1, 100)}
            stock_list.append(current_product)

    # Sorting so it is pretty
    sorted_stock = {
        "stock": sorted(total_stock["stock"], key=lambda x: (x["branch_id"], x["product_id"]))
    }

    # Writes data to json file
    with open(STOCK_PATH, "w", encoding="utf-8") as file:
        json.dump(sorted_stock, file, indent=4)

if __name__ == "__main__":
    generate_stock()