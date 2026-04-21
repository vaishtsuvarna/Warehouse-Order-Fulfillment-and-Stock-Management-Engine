import csv
import os
from datetime import datetime
from src.validator import validate_order
from src.reporter import write_fulfillment_report, write_stock_remaining

#data loading
def load_products(filepath: str) -> dict:
    products = {}
    with open(filepath, newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            pid = row['product_id'].strip()
            products[pid] = {
                'product_name':    row['product_name'].strip(),
                'available_stock': int(row['available_stock'].strip()),
                'price':           float(row['price'].strip())
            }
    return products


def load_orders(filepath: str) -> list:
    orders = []
    with open(filepath, newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            orders.append({
                'order_id':   row['order_id'].strip(),
                'product_id': row['product_id'].strip(),
                'quantity':   row['quantity'].strip(),
                'order_date': row['order_date'].strip()
            })
    return orders


def process_order(order: dict, products: dict) -> dict:
    pid      = order['product_id']
    qty      = int(order['quantity'])
    stock    = products[pid]['available_stock']
    price    = products[pid]['price']

    if qty <= stock:
        # Full fulfillment
        status          = 'FULFILLED'
        quantity_filled = qty
        quantity_short  = 0

    elif stock > 0:
        # Partial fulfillment 
        status          = 'PARTIAL'
        quantity_filled = stock
        quantity_short  = qty - stock

    else:
        # Zero stock — nothing to ship
        status          = 'REJECTED'
        quantity_filled = 0
        quantity_short  = qty

    # Deduct fulfilled quantity from live stock
    products[pid]['available_stock'] -= quantity_filled

    return {
        'order_id':        order['order_id'],
        'product_id':      pid,
        'product_name':    products[pid]['product_name'],
        'quantity_ordered': qty,
        'quantity_filled': quantity_filled,
        'quantity_short':  quantity_short,
        'status':          status,
        'order_date':      order['order_date'],
        'total_value':     round(quantity_filled * price, 2),
        'rejection_reason': ''
    }


def fulfill_orders(orders: list, products: dict) -> list:
    
    results = []

    for order in orders:
        is_valid, reason = validate_order(order, products)

        if not is_valid:
            # Build a rejection record without touching stock
            results.append({
                'order_id':         order['order_id'],
                'product_id':       order['product_id'],
                'product_name':     products.get(order['product_id'], {}).get('product_name', 'N/A'),
                'quantity_ordered': order['quantity'],
                'quantity_filled':  0,
                'quantity_short':   order['quantity'],
                'status':           'REJECTED',
                'order_date':       order['order_date'],
                'total_value':      0.0,
                'rejection_reason': reason
            })
        else:
            results.append(process_order(order, products))

    return results



def print_summary(results: list):
    total      = len(results)
    fulfilled  = sum(1 for r in results if r['status'] == 'FULFILLED')
    partial    = sum(1 for r in results if r['status'] == 'PARTIAL')
    rejected   = sum(1 for r in results if r['status'] == 'REJECTED')
    total_rev  = sum(r['total_value'] for r in results)

    print("\n" + "═" * 45)
    print("       Warehouse Fulfillment Summary")
    print("═" * 45)
    print(f"  Total Orders  : {total}")
    print(f"  Fulfilled     : {fulfilled}")
    print(f"  Partial       : {partial}")
    print(f"  Rejected      : {rejected}")
    print(f"  Total Revenue : ₹{total_rev:,.2f}")
    print("═" * 45 + "\n")


#entry point
if __name__ == '__main__':
    PRODUCTS_FILE = 'products.csv'
    ORDERS_FILE   = 'warehouse_orders.csv'
    REPORT_OUT    = 'fulfillment_report.csv'
    STOCK_OUT     = 'stock_remaining.csv'

    print("🔄  Loading data...")
    products = load_products(PRODUCTS_FILE)
    orders   = load_orders(ORDERS_FILE)
    print(f"    {len(products)} products | {len(orders)} orders loaded")

    print("⚙️   Processing orders...")
    results = fulfill_orders(orders, products)

    write_fulfillment_report(results, REPORT_OUT)
    write_stock_remaining(products, STOCK_OUT)
    print_summary(results)