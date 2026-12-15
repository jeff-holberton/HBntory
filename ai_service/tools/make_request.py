"""Requests data from URL"""


import requests


def make_request(url):
	"""Requests data from External API"""
	response = requests.get(url)

	if response.status_code == 200:
		data = response.json()
		return data
	else:
		raise Exception(f"API failed with status {response.status_code}: {response.text}")
