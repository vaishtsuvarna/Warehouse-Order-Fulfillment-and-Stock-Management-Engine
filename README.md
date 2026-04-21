# Warehouse Order Fulfillment & Stock Management Engine

A Python application that processes product inventory and customer orders, validates them against business rules, updates stock, and generates fulfillment reports — extended with AI demand forecasting, a chatbot assistant, a FastAPI backend, and Power BI dashboards.

---

## Core Task

### What It Does
- Reads `products.csv` and `warehouse_orders.csv`
- Validates each order against three rules:
  - Product must exist in the catalogue
  - Quantity must be greater than 0
  - Order date must be a valid date
- Processes orders and assigns a status:
  - `FULFILLED` — quantity ≤ available stock
  - `PARTIAL` — quantity > stock but stock > 0 (ships what's available)
  - `REJECTED` — invalid order or zero stock
- Deducts fulfilled quantity from live stock
- Outputs `fulfillment_report.csv` and `stock_remaining.csv`

### Project Structure
```
warehouse-project/
├── src/
│   ├── engine.py        # fulfillment logic
│   ├── validator.py     # order validation rules
│   ├── reporter.py      # CSV output writer
│   └── __init__.py
├── api/
│   ├── server.py        # FastAPI app
│   └── templates/
│       └── dashboard.html
├── ai/
│   ├── forecast.py      # demand forecasting
│   ├── chatbot.py       # inventory Q&A
│   └── __init__.py
├── data/
│   ├── raw/             # original input CSVs
│   └── generated/       # Faker-generated dataset
├── tests/
│   └── test_fulfillment.py
├── reports/             # output CSVs
├── run.py               # entry point
├── generate_data.py     # data generator
├── conftest.py
└── .env
```

### Unit Tests
All 5 required test cases implemented in `tests/test_fulfillment.py`:

| Test | What It Checks |
|---|---|
| `test_invalid_product_rejected` | Unknown product ID → REJECTED |
| `test_negative_quantity_rejected` | Quantity ≤ 0 → REJECTED |
| `test_stock_deduction` | Stock reduced correctly after FULFILLED order |
| `test_partial_fulfillment` | Ships available stock, records shortfall |
| `test_full_fulfillment` | Full order shipped, correct total value |

Run with:
```bash
pytest tests/ -v
```

---

## Extra Features Added

### 1. Data Generation
`generate_data.py` generates a realistic dataset using Python's `random` module:
- 500 products across 5 categories (Electronics, Clothing, Food, Furniture, Sports)
- 2,000 orders spanning 12 months with seasonal demand patterns
- ~15% of products intentionally set to critically low stock
- ~10% bulk orders to simulate anomalies

```bash
python generate_data.py
```

Output goes to `data/generated/`.

### 2. AI Demand Forecasting
`ai/forecast.py` calls the Groq API (llama-3.3-70b) to:
- Analyse last 30 days of order history for the top 10 products
- Predict demand for the next 7 days
- Assign a stock status: `SUFFICIENT`, `RESTOCK NEEDED`, or `OUT OF STOCK`
- Output `reports/forecast.csv` for Power BI

### 3. AI Chatbot Assistant
`ai/chatbot.py` answers natural language questions about the warehouse using live CSV data as context. Example questions:
- *"Which products need restocking urgently?"*
- *"How many orders were partially fulfilled?"*
- *"What is the stock status for Electronics?"*

### 4. FastAPI Backend
`api/server.py` exposes the engine and AI features as REST endpoints:

| Endpoint | Description |
|---|---|
| `GET /` | Web dashboard (HTML) |
| `POST /api/run-engine` | Run fulfillment engine |
| `POST /api/run-forecast` | Generate AI forecast |
| `POST /api/chat` | Ask the chatbot a question |
| `GET /api/stock` | Current stock as JSON |
| `GET /api/report` | Fulfillment report as JSON |

Start with:
```bash
uvicorn api.server:app --reload
```

### 5. Web Dashboard
A simple HTML dashboard served at `http://127.0.0.1:8000` with:
- Run Engine and Generate Forecast buttons
- Forecast results table showing predicted demand and stock status
- Chatbot bubble (bottom-right corner)

### 6. Power BI Dashboard
Five charts connected to the CSV outputs across three pages:

| Chart | Source |
|---|---|
| Donut — fulfillment status | `fulfillment_report.csv` |
| Line — order volume over time | `fulfillment_report.csv` |
| Scatter — quantity ordered vs revenue | `fulfillment_report.csv` |
| Bar — low stock products by category | `stock_remaining.csv` + `products.csv` |
| Line — predicted vs actual demand | `forecast.csv` |

---

## Setup

```bash
pip install fastapi uvicorn groq python-dotenv jinja2 faker
```

Add to `.env` at project root:
```
GROQ_API_KEY=your_key_here
```

### Run Order
```bash
python generate_data.py     # generate data
python run.py               # run fulfillment engine
uvicorn api.server:app --reload  # start API + dashboard
```
