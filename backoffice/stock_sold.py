#!/usr/bin/python3
"""
Updates available_quantity of a stock row
"""

from model_stock import Stock
from model_branch import Branch
from sqlalchemy import (create_engine)
from sqlalchemy.orm import sessionmaker

def stock_sold(username, privilege, database, product_id, branch_id, product_sold):
	if product_sold < 0:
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
	if product.available_quantity - product_sold < 0:
		print("Stock cannot be reduced below 0.")
		print(f"Stock available: {product.available_quantity}")
		print(f"Product sold: {product_sold}")
	else:
		product.available_quantity = product.available_quantity - product_sold
		session.commit()

	session.close()

if __name__ == "__main__":
	stock_sold("root", "root", "inventory.db", 1, 6, 6)