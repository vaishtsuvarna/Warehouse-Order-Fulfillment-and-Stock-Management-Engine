from src import load_products, load_orders, fulfill_orders
from src import write_fulfillment_report, write_stock_remaining, print_summary

products = load_products('data/generated/products.csv')
orders   = load_orders('data/generated/warehouse_orders.csv')
results  = fulfill_orders(orders, products)
write_fulfillment_report(results, 'reports/fulfillment_report.csv')
write_stock_remaining(products, 'reports/stock_remaining.csv')
print_summary(results)