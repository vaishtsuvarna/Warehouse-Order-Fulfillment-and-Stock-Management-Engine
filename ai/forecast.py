import csv
import os
from collections import defaultdict
from datetime import datetime, timedelta
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

ORDERS_FILE   = "data/generated/warehouse_orders.csv"
PRODUCTS_FILE = "data/generated/products.csv"
FORECAST_OUT  = "reports/forecast.csv"
TOP_N         = 10   # forecast top 10 most ordered products


#load data

def load_products() -> dict:
    products = {}
    with open(PRODUCTS_FILE, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            products[row["product_id"]] = {
                "name":     row["product_name"],
                "category": row["category"],
                "stock":    int(row["available_stock"]),
            }
    return products


def load_recent_orders(days: int = 30) -> dict:
    #loads orders from last N days and sums quantity by product_id
    cutoff = datetime.now() - timedelta(days=days)
    totals = defaultdict(int)
    with open(ORDERS_FILE, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            order_date = datetime.strptime(row["order_date"], "%Y-%m-%d")
            if order_date >= cutoff:
                totals[row["product_id"]] += int(row["quantity"])
    return totals


#groq prompt
def get_forecast(product_name: str, category: str,
                 current_stock: int, last_30_qty: int) -> dict:
   #asks Groq to predict demand for next 7 days based on product info and recent orders
    prompt = f"""You are a warehouse demand forecasting assistant.

Product     : {product_name}
Category    : {category}
Current stock: {current_stock} units
Orders in last 30 days: {last_30_qty} units

Based on this data:
1. Predict the demand (total units likely to be ordered) for the NEXT 7 days. Give only a number.
2. Give a one-line restock recommendation (max 12 words).

Respond in exactly this format:
PREDICTED_DEMAND: <number>
RECOMMENDATION: <one line>"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=80,
    )

    text = response.choices[0].message.content.strip()
    predicted = 0
    recommendation = "No recommendation available."

    for line in text.splitlines():
        if line.startswith("PREDICTED_DEMAND:"):
            try:
                predicted = int(line.split(":")[1].strip())
            except ValueError:
                predicted = last_30_qty // 4   # fallback: 1 week avg
        elif line.startswith("RECOMMENDATION:"):
            recommendation = line.split(":", 1)[1].strip()

    return {"predicted_demand": predicted, "recommendation": recommendation}


def run_forecast():
    print("Loading data...")
    products     = load_products()
    recent_orders = load_recent_orders(days=30)

    # Pick top N most ordered products
    top_products = sorted(recent_orders.items(),
                          key=lambda x: x[1], reverse=True)[:TOP_N]

    results = []
    for pid, qty_30d in top_products:
        if pid not in products:
            continue
        p = products[pid]
        print(f"  Forecasting {p['name']}...")
        forecast = get_forecast(p["name"], p["category"], p["stock"], qty_30d)

        # stock status
        if p["stock"] == 0:
            status = "OUT OF STOCK"
        elif p["stock"] < forecast["predicted_demand"]:
            status = "RESTOCK NEEDED"
        else:
            status = "SUFFICIENT"

        results.append({
            "product_id":        pid,
            "product_name":      p["name"],
            "category":          p["category"],
            "current_stock":     p["stock"],
            "orders_last_30d":   qty_30d,
            "predicted_next_7d": forecast["predicted_demand"],
            "stock_status":      status,
            "recommendation":    forecast["recommendation"],
        })

    os.makedirs("reports", exist_ok=True)
    fields = ["product_id", "product_name", "category", "current_stock",
              "orders_last_30d", "predicted_next_7d", "stock_status", "recommendation"]
    with open(FORECAST_OUT, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results)

    print(f"\nForecast written -> {FORECAST_OUT}  ({len(results)} products)")
    return results


if __name__ == "__main__":
    run_forecast()