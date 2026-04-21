import csv, os

def write_fulfillment_report(results: list, filepath: str):
   # Writes fulfillment_report.csv with details of each order's processing result.
    fieldnames = [
        'order_id', 'product_id', 'product_name',
        'quantity_ordered', 'quantity_filled', 'quantity_short',
        'status', 'order_date', 'total_value', 'rejection_reason'
    ]
    os.makedirs(os.path.dirname(filepath), exist_ok=True) if os.path.dirname(filepath) else None
    with open(filepath, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    print(f"Fulfillment report written - {filepath}")


def write_stock_remaining(products: dict, filepath: str):
    # Writes stock_remaining.csv with current stock levels for all products.
    os.makedirs(os.path.dirname(filepath), exist_ok=True) if os.path.dirname(filepath) else None
    with open(filepath, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['product_id', 'product_name', 'available_stock', 'price'])
        writer.writeheader()
        for pid, info in products.items():
            writer.writerow({
                'product_id':      pid,
                'product_name':    info['product_name'],
                'available_stock': info['available_stock'],
                'price':           info['price']
            })

    print(f"Stock remaining report written-> {filepath}")