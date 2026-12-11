"""MCP Server"""


from fastmcp import FastMCP
from pathlib import Path
import json
import requests
import re
import sys

mcp = FastMCP("Products API Fetching Server")


def make_request(url):
	"""Requests data from External API"""
	response = requests.get(url)

	if response.status_code == 200:
		data = response.json()
		return data
	else:
		raise Exception(f"API failed with status {response.status_code}: {response.text}")


COLUMNS = ["id", "sku", "name", "category", "brand", "unit_price", "available_quantity", "branch_id"]

ALL_PRODUCT_URL = "http://localhost:8005/api/products"
@mcp.tool()
def list_products(limit: int = 50) -> list[dict]:
	"""List products with basic COLUMNS"""
	results = make_request(ALL_PRODUCT_URL)
	print("first item:", results[0], file=sys.stderr, flush=True)
	slim = [{k: p.get(k) for k in COLUMNS} for p in results[:limit]]
	return slim

PRODUCT_URL = "http://localhost:5001/api/v1/products/"
@mcp.tool()
def get_product(product_id: str) -> dict:
	"""Get one product by its numeric id. Example "product 1" means product_id="1"""

	
	match = re.search(r"\d+", product_id)
	if not match:
		return {"error": "product_id must contain a number"}
	return make_request(f"{PRODUCT_URL}{match.group()}")


if __name__ == "__main__":
	mcp.run(transport="http", host="localhost", port=8000)