from datetime import datetime

def validate_order(order: dict, products: dict) -> tuple[bool, str]:
    # Rule 1: Product must exist
    if order['product_id'] not in products:
        return False, f"Product '{order['product_id']}' does not exist"

    # Rule 2: Quantity must be a positive integer
    try:
        qty = int(order['quantity'])
    except ValueError:
        return False, f"Quantity '{order['quantity']}' is not a valid integer"

    if qty <= 0:
        return False, f"Quantity must be > 0, got {qty}"

    # Rule 3: order_date must be a valid date
    try:
        datetime.strptime(order['order_date'], '%Y-%m-%d')
    except ValueError:
        return False, f"Date '{order['order_date']}' is not valid (expected YYYY-MM-DD)"

    return True, "OK"