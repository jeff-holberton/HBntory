"""Finds a product """


from ai_service.tools.make_request import make_request


def find_product(data: list, product_id: int) -> dict:
    """Searches the product API for a specific product"""
    result = []
    for p in data:
        if p["id"] == product_id:
            result.append(p)
    return result
