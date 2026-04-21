import csv
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

STOCK_FILE    = "reports/stock_remaining.csv"
FORECAST_FILE = "reports/forecast.csv"
FULFILLMENT_FILE = "reports/fulfillment_report.csv"

#reads output csvs and builds a plain-text summary to pass as context to the LLM
def build_context() -> str:
    lines = []

    # Stock summary
    if os.path.exists(STOCK_FILE):
        with open(STOCK_FILE, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        low  = [r for r in rows if int(r["available_stock"]) <= 8]
        lines.append(f"Total products tracked: {len(rows)}")
        lines.append(f"Low stock products (<=8 units): {len(low)}")
        if low:
            lines.append("Low stock details (first 10):")
            for r in low[:10]:
                lines.append(f"  - {r['product_name']}: {r['available_stock']} units left")

    # Fulfillment summary
    
    if os.path.exists(FULFILLMENT_FILE):
        with open(FULFILLMENT_FILE, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        fulfilled = sum(1 for r in rows if r["status"] == "FULFILLED")
        partial   = sum(1 for r in rows if r["status"] == "PARTIAL")
        rejected  = sum(1 for r in rows if r["status"] == "REJECTED")
        total_rev = sum(float(r["total_value"]) for r in rows)
        lines.append(f"\nFulfillment report summary:")
        lines.append(f"  Total orders  : {len(rows)}")
        lines.append(f"  Fulfilled     : {fulfilled}")
        lines.append(f"  Partial       : {partial}")
        lines.append(f"  Rejected      : {rejected}")
        lines.append(f"  Total revenue : {round(total_rev, 2)}")

    # Forecast summary
    if os.path.exists(FORECAST_FILE):
        with open(FORECAST_FILE, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        lines.append("\nDemand forecast (top products, next 7 days):")
        for r in rows:
            lines.append(
                f"  - {r['product_name']} ({r['category']}): "
                f"stock={r['current_stock']}, "
                f"predicted demand={r['predicted_next_7d']}, "
                f"status={r['stock_status']}"
            )

    return "\n".join(lines) if lines else "No warehouse data available yet."


#groq prompt
def ask(question: str) -> str:
    context = build_context()

    system_prompt = """You are a helpful warehouse inventory assistant.
You answer questions about stock levels, demand forecasts, and restock needs.
Be concise — answer in 2-4 sentences max.
Only use the data provided. Do not make up product names or numbers."""

    user_prompt = f"""Warehouse data:
{context}

Question: {question}"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_prompt},
        ],
        temperature=0.4,
        max_tokens=150,
    )

    return response.choices[0].message.content.strip()


if __name__ == "__main__":
    print(ask("Which products need restocking urgently?"))