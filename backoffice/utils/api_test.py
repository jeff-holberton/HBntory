#!/usr/bin/env python3

import requests

url = "http://localhost:5001/api/v1/products"


response = requests.get(url)
data = response.json()

# print(data)

for product in data["results"]:
    print(product["id"])