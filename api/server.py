import os
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

from src import (
    load_products, load_orders,
    fulfill_orders,
    write_fulfillment_report, write_stock_remaining,
    print_summary,
)
from ai.forecast import run_forecast
from ai.chatbot  import ask

app       = FastAPI(title="Warehouse Management API")
templates = Jinja2Templates(directory="api/templates")


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    
    forecast_data = []
    forecast_path = "reports/forecast.csv"
    if os.path.exists(forecast_path):
        import csv
        with open(forecast_path, newline="", encoding="utf-8") as f:
            forecast_data = list(csv.DictReader(f))

    return templates.TemplateResponse(
    request=request,
    name="dashboard.html",
    context={"forecast_data": forecast_data},
)


@app.post("/api/run-engine")
async def run_engine():
    
    try:
        products = load_products("data/generated/products.csv")
        orders   = load_orders("data/generated/warehouse_orders.csv")
        results  = fulfill_orders(orders, products)
        write_fulfillment_report(results, "reports/fulfillment_report.csv")
        write_stock_remaining(products,   "reports/stock_remaining.csv")
        fulfilled = sum(1 for r in results if r["status"] == "FULFILLED")
        partial   = sum(1 for r in results if r["status"] == "PARTIAL")
        rejected  = sum(1 for r in results if r["status"] == "REJECTED")
        return {"status": "ok", "fulfilled": fulfilled,
                "partial": partial, "rejected": rejected}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})


@app.post("/api/run-forecast")
async def run_forecast_endpoint():
    
    try:
        results = run_forecast()
        return {"status": "ok", "products_forecast": len(results)}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})


class ChatRequest(BaseModel):
    question: str

@app.post("/api/chat")
async def chat(req: ChatRequest):
    
    try:
        answer = ask(req.question)
        return {"answer": answer}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})


@app.get("/api/stock")
async def get_stock():
    
    import csv
    path = "reports/stock_remaining.csv"
    if not os.path.exists(path):
        return JSONResponse(status_code=404, content={"error": "Run engine first"})
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


@app.get("/api/report")
async def get_report():
    
    import csv
    path = "reports/fulfillment_report.csv"
    if not os.path.exists(path):
        return JSONResponse(status_code=404, content={"error": "Run engine first"})
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))