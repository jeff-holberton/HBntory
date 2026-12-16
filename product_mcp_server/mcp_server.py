"""MCP Server"""


from fastmcp import FastMCP
import re
from ai_service.tools.make_request import make_request
from ai_service.tools.find_product import find_product


from fastmcp import FastMCP
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from backoffice.utils.system_functions import list_products as stock_with_details
from ai_service.tools.find_product import find_product


mcp = FastMCP("Products API Fetching Server")


COLUMNS = ["id", "sku", "name", "category", "brand", "unit_price", "available_quantity", "branch_id"]


engine = create_engine("sqlite:///backoffice/data/inventory.db")


@mcp.tool()
def list_products(limit: int = 50) -> list[dict]:
	"""List products with basic COLUMNS"""
	return get_stock(0)


@mcp.tool()
def get_product(product_id: int) -> list:
	"""Get one product by its numeric id. Example "product 1" means product_id=1"""

	data = get_stock(0)
	return find_product(data, product_id) or [{"error": "Product not found"}]


@mcp.tool()
def branch_products(branch_id: int) -> list[dict]:
	"""Get all products from specific branch"""
	try:
		results = get_stock(branch_id)
	except ValueError:
		return [{"error": "Branch not found"}]
	return results

@mcp.tool()
def unavailable_request() -> str:
	message = "Sorry, but that request is out of my current scope."
	return message

def get_stock(branch_id):
    """Stock from the database plus product details from the product API.
    branch_id 0 means every branch."""
    with Session(engine) as session:
        return stock_with_details(session, branch_id)

if __name__ == "__main__":
	mcp.run(transport="http", host="localhost", port=8000)
	