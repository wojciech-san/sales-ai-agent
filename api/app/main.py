from fastapi import FastAPI
from .routes import campaigns, health, sales

app = FastAPI(title="Sales Data API (db_marek121)", version="1.0.0")

app.include_router(health.router)
app.include_router(campaigns.router)
app.include_router(sales.router)