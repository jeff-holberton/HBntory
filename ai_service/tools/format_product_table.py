import json
from html import escape


def format_products_table(data: list[dict] | dict) -> str:
    """Formats product JSON into a HTML table"""
    
    if isinstance(data, dict):
        data = [data]

    data = sorted(data, key=lambda p: p["id"])
    columns = ["id", "sku", "name", "category", "brand", "unit_price", "available_quantity", "branch_id"]
    
    lines = []
    
    header = "".join(f"<th>{escape(c)}</th>" for c in columns)
    rows = "".join(
        "<tr>" + "".join(f"<td>{escape(str(p.get(c, '')))}</td>" for c in columns) + "</tr>"
        for p in data
    )
    return (
        f"<div class='table-wrap'><table class='product-table'>"
        f"<thead><tr>{header}</tr></thead><tbody>{rows}</tbody></table></div>"
    )
