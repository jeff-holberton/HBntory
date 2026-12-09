#!/bin/usr/env python3
from fastmcp import FastMCP
from pathlib import Path
import json
import requests

mcp = FastMCP("Products API Fetching Server")

url = "http://localhost:5001"
def make_request(url):
	response = requests.get(url)

	if response.status_code == 200:
		data = response.json()
		return data
	else:
		raise Exception(f"API failed with status {response.status_code}: {response.text}")

@mcp.resource("products://catalog")
def list_products() -> list[dict]:
	"""Get all products and their details"""
	url_parameters = "/api/v1/products"
	return make_request(url + url_parameters)["results"]

@mcp.tool()
def list_products() -> str:
	"""Get all products and their details"""
	url_parameters = "/api/v1/products"
	return json.dumps(make_request(url + url_parameters)["results"])

@mcp.tool()
def get_product(product_id: str) -> dict:
	"""Get one product by product id"""
	url_parameters = "/api/v1/products/" + product_id
	return make_request(url + url_parameters)

if __name__ == "__main__":
	mcp.run(transport="http", host="localhost", port=8000)