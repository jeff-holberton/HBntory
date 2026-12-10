import json


def format_products_table(data: list[dict] | dict) -> str:
    """Formats product JSON into a markdown table."""
    
    
    if isinstance(data, dict):
        data = [data]

    data = sorted(data, key=lambda p: p["id"])

    columns = ["id", "sku", "name", "category", "brand", "unit_price"]
    
    lines = []
    
    for product in data:
        row = [str(product.get(col, "")) for col in columns]
        lines.append("| " + " | ".join(row) + " |")

    return "\n".join(lines)
