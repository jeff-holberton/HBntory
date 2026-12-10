import json


def format_products_table(products_json: str) -> str:
    """Formats product JSON into a markdown table.

    Args:
        products_json: A JSON string containing one product object or a list of product objects.

    Returns:
        A markdown table with one row per product.
    """
    try:
        data = json.loads(products_json)
    except json.JSONDecodeError as e:
        return f"Invalid JSON: {e}"

    if isinstance(data, dict):
        data = [data]

    data = sorted(data, key=lambda p: p["id"])

    columns = ["id", "sku", "name", "category", "brand", "unit_price"]

    lines = [
        "| " + " | ".join(columns) + " |",
        "| " + " | ".join("---" for _ in columns) + " |",
    ]
    for product in data:
        row = [str(product.get(col, "")) for col in columns]
        lines.append("| " + " | ".join(row) + " |")

    return "\n".join(lines)