"""MCP Server"""


from fastmcp import FastMCP
from pathlib import Path
import json
import requests
import re

mcp = FastMCP("Products API Fetching Server")


url = "http://localhost:5001"
def make_request(url):
	"""Requests data from External API"""
	response = requests.get(url)

	if response.status_code == 200:
		data = response.json()
		return data
	else:
		raise Exception(f"API failed with status {response.status_code}: {response.text}")


FIELDS = ("id", "sku", "name", "category", "brand", "unit_price")


@mcp.tool()
def list_products(limit: int = 50) -> list[dict]:
    """List products with basic fields"""
    results = make_request(url + "/api/v1/products")["results"]
    slim = [{k: p[k] for k in FIELDS} for p in results[:limit]]
    return slim


@mcp.tool()
def get_product(product_id: str) -> dict:
	"""Get one product by its numeric id. Example "product 1" means product_id="1"""
	match = re.search(r"\d+", product_id)
	if not match:
		return {"error": "product_id must contain a number"}
	return make_request(f"{url}/api/v1/products/{match.group()}")


if __name__ == "__main__":
	mcp.run(transport="http", host="localhost", port=8000)