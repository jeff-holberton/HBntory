"""Pulls stock from backoffice for MCP use"""


from sqlalchemy.orm import Session
from backoffice.utils.system_functions import list_products as stock_with_details


def get_stock(engine, branch_id):
    """Stock from the database plus product details from the product API.
    branch_id 0 means every branch."""
    with Session(engine) as session:
        return stock_with_details(session, branch_id)