import csv
import os
import random
from datetime import datetime, timedelta

random.seed(42)

NUM_PRODUCTS = 500
NUM_ORDERS   = 2000
OUTPUT_DIR   = "data/generated"
START_DATE   = datetime.now() - timedelta(days=365)


CATEGORIES = {
    "Electronics": {"prefix": "EL", "price_range": (500,  15000), "stock_range": (10,  200)},
    "Clothing":    {"prefix": "CL", "price_range": (200,  3000),  "stock_range": (50,  500)},
    "Food":        {"prefix": "FD", "price_range": (50,   800),   "stock_range": (100, 1000)},
    "Furniture":   {"prefix": "FN", "price_range": (1000, 30000), "stock_range": (5,   100)},
    "Sports":      {"prefix": "SP", "price_range": (300,  8000),  "stock_range": (20,  300)},
}

PRODUCT_NAMES = {
    "Electronics": [
        "Wireless Headphones", "Smart Watch", "Bluetooth Speaker", "USB Hub",
        "Mechanical Keyboard", "Gaming Mouse", "HD Webcam", "Portable Charger",
        "LED Monitor", "Graphics Tablet", "SSD Drive", "RAM Module",
        "Noise Cancelling Earbuds", "Smart Lamp", "Action Camera",
        "Smart TV", "Dash Cam", "VR Headset", "Drone Kit", "HDMI Switch",
    ],
    "Clothing": [
        "Cotton T-Shirt", "Denim Jeans", "Hoodie", "Running Shoes",
        "Formal Shirt", "Chino Pants", "Winter Jacket", "Sports Shorts",
        "Polo Shirt", "Tracksuit", "Raincoat", "Leather Belt",
        "Woollen Sweater", "Casual Sneakers", "Cargo Pants",
        "Linen Shirt", "Puffer Vest", "Yoga Leggings", "Swim Shorts", "Beanie Hat",
    ],
    "Food": [
        "Instant Noodles Pack", "Protein Bar Box", "Green Tea Box",
        "Mixed Nuts Bag", "Olive Oil Bottle", "Honey Jar", "Oat Flakes Bag",
        "Dark Chocolate Box", "Canned Chickpeas", "Pasta Pack",
        "Quinoa Bag", "Coffee Beans Pack", "Coconut Milk Can", "Granola Bag",
        "Almond Butter Jar", "Brown Rice Bag", "Chia Seeds Pack",
        "Protein Powder Tub", "Apple Cider Vinegar", "Dried Mango Pack",
    ],
    "Furniture": [
        "Ergonomic Office Chair", "Standing Desk", "Bookshelf",
        "Coffee Table", "Filing Cabinet", "Monitor Stand", "Desk Lamp",
        "Storage Ottoman", "Folding Table", "Bean Bag Chair",
        "Nightstand", "TV Unit", "Shoe Rack", "Wall Shelf", "Wardrobe",
        "Recliner Chair", "Bed Frame", "Study Table", "Kitchen Stool", "Sofa Bed",
    ],
    "Sports": [
        "Yoga Mat", "Resistance Bands Set", "Dumbbells Pair", "Jump Rope",
        "Foam Roller", "Pull-up Bar", "Kettlebell", "Cycling Gloves",
        "Tennis Racket", "Football", "Swimming Goggles", "Gym Bag",
        "Protein Shaker", "Knee Support", "Badminton Set",
        "Skipping Rope", "Boxing Gloves", "Ankle Weights", "Ab Roller", "Sports Bottle",
    ],
}

# Seasonal demand weights per month (Jan=0 ... Dec=11)

SEASONAL_WEIGHTS = {
    "Electronics": [0.6, 0.5, 0.7, 0.7, 0.8, 0.7, 0.7, 0.8, 0.9, 1.0, 1.4, 1.8],
    "Clothing":    [0.5, 0.5, 0.9, 1.1, 1.0, 1.2, 1.3, 1.0, 1.1, 0.8, 0.7, 1.3],
    "Food":        [1.0, 0.9, 1.0, 1.0, 1.1, 1.0, 1.0, 1.0, 1.0, 1.1, 1.2, 1.3],
    "Furniture":   [0.6, 0.6, 0.9, 1.2, 1.3, 1.1, 0.9, 1.0, 1.1, 0.9, 0.7, 0.7],
    "Sports":      [1.3, 1.1, 1.2, 1.3, 1.4, 1.5, 1.4, 1.3, 1.0, 0.8, 0.7, 0.6],
}

#generate products
def generate_products() -> list:
    products  = []
    cats      = list(CATEGORIES.keys())
    per_cat   = NUM_PRODUCTS // len(cats)

    for cat in cats:
        cfg   = CATEGORIES[cat]
        names = PRODUCT_NAMES[cat]

        for i in range(per_cat):
            base = names[i % len(names)]
            
            name = base if i < len(names) else f"{base} Pro" if i < len(names)*2 else f"{base} Lite"

            stock = random.randint(*cfg["stock_range"])
            
            if random.random() < 0.15:
                stock = random.randint(0, 8)

            idx = len(products) + 1
            pid = f"{cfg['prefix']}{idx:04d}"

            products.append({
                "product_id":      pid,
                "product_name":    name,
                "category":        cat,
                "available_stock": stock,
                "price":           round(random.uniform(*cfg["price_range"]), 2),
            })

    random.shuffle(products)
    return products


def weighted_date(category: str) -> str:
   #genrates random order date
    while True:
        delta  = random.randint(0, 364)
        date   = START_DATE + timedelta(days=delta)
        weight = SEASONAL_WEIGHTS[category][date.month - 1]
        if random.random() < weight / 1.8:
            return date.strftime("%Y-%m-%d")

def generate_orders(products: list) -> list:
    orders = []
    for i in range(NUM_ORDERS):
        p   = random.choice(products)
        cat = p["category"]

        qty = random.randint(50, 200) if random.random() < 0.10 else random.randint(1, 25)

        orders.append({
            "order_id":   f"ORD{i+1:05d}",
            "product_id": p["product_id"],
            "quantity":   qty,
            "order_date": weighted_date(cat),
        })

    orders.sort(key=lambda x: x["order_date"])
    return orders

#save to csv
def write_csv(path, rows, fields):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"  written -> {path}  ({len(rows)} rows)")

if __name__ == "__main__":
    print("Generating products...")
    products = generate_products()
    write_csv(f"{OUTPUT_DIR}/products.csv", products,
              ["product_id", "product_name", "category", "available_stock", "price"])

    print("Generating orders...")
    orders = generate_orders(products)
    write_csv(f"{OUTPUT_DIR}/warehouse_orders.csv", orders,
              ["order_id", "product_id", "quantity", "order_date"])

    from collections import Counter
    print("\n--- summary ---")
    cats = Counter(p["category"] for p in products)
    for c, n in cats.items():
        print(f"  {c:<12} {n} products")
    low   = sum(1 for p in products if int(p["available_stock"]) <= 8)
    bulk  = sum(1 for o in orders if int(o["quantity"]) >= 50)
    print(f"\n  Low-stock products  : {low}  (triggers Power BI alerts)")
    print(f"  Bulk orders (>=50)  : {bulk}  (triggers AI anomaly detection)")
    print(f"  Date range          : {orders[0]['order_date']} -> {orders[-1]['order_date']}")
    print("\nDone.")