"""MCP Server"""


from fastmcp import FastMCP
import re
from ai_service.tools.make_request import make_request
from ai_service.tools.find_product import find_product


mcp = FastMCP("Products API Fetching Server")


COLUMNS = ["id", "sku", "name", "category", "brand", "unit_price", "available_quantity", "branch_id"]


PRODUCT_API = "http://localhost:8005/api/products"


@mcp.tool()
def list_products(limit: int = 50) -> list[dict]:
	"""List products with basic COLUMNS"""
	results = make_request(PRODUCT_API)
	slim = [{k: p.get(k) for k in COLUMNS} for p in results[:limit]]
	return slim


@mcp.tool()
def get_product(product_id: int) -> list:
	"""Get one product by its numeric id. Example "product 1" means product_id=1"""

	data = make_request(PRODUCT_API)
	return find_product(data, product_id) or [{"error": "Product not found"}]


@mcp.tool()
def branch_products(branch_id: int) -> list[dict]:
	"""Get all products from specific branch"""
	results = make_request(f"{PRODUCT_API}/{branch_id}")
	slim = [{k: p.get(k) for k in COLUMNS} for p in results]
	return slim

@mcp.tool()
def unavailable_request() -> str:
	message = "Sorry, but that request is out of my current scope."
	return message

if __name__ == "__main__":
	mcp.run(transport="http", host="localhost", port=8000)
	