import json
from html import escape


BRANCHES = {
    1: "Sydney",
    2: "Melbourne",
    }


def cell_value(product: dict, key: str) -> str:
    """Returns the display text for one cell."""
    value = product.get(key, "")
    if key == "branch_id":
        return BRANCHES.get(value, str(value))
    return str(value)


def format_products_table(data: list[dict] | dict) -> str:
    """Formats product JSON into a HTML table"""
    
    if isinstance(data, dict):
        data = [data]

    data = sorted(data, key=lambda p: p["id"])
    columns = {
    "id": "ID",
    "sku": "SKU",
    "name": "Name",
    "category": "Category",
    "brand": "Brand",
    "unit_price": "Price",
    "branch_id": "Branch",
    "available_quantity": "Quanitiy", 
    }

    
    lines = []
    
    header = "".join(f"<th>{escape(label)}</th>" for label in columns.values())
    rows = "".join(
        "<tr>" + "".join(f"<td>{escape(str(p.get(key, '')))}</td>" for key in columns) + "</tr>"
        for p in data
    )
    return (
        f"<div class='table-wrap'><table class='product-table'>"
        f"<thead><tr>{header}</tr></thead><tbody>{rows}</tbody></table></div>"
    )
