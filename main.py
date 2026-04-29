from contextlib import asynccontextmanager

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

import database
import scraper

connected: list[WebSocket] = []
scheduler = AsyncIOScheduler()


async def check_all_prices():
    for p in database.get_all():
        price = scraper.fetch_price(p["url"], p["selector"])
        if price is None:
            continue
        database.record_price(p["id"], price)
        if price <= p["target_price"]:
            msg = {
                "event": "drop",
                "name": p["name"],
                "price": price,
                "target": p["target_price"],
            }
            for ws in list(connected):
                try:
                    await ws.send_json(msg)
                except Exception:
                    connected.remove(ws)


@asynccontextmanager
async def lifespan(app: FastAPI):
    database.init()
    scheduler.add_job(check_all_prices, "interval", minutes=30, id="price_check")
    scheduler.start()
    yield
    scheduler.shutdown()


app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def index():
    return FileResponse("static/index.html")


@app.get("/products")
def list_products():
    return database.get_all()


@app.post("/products")
def add_product(name: str, url: str, selector: str, target_price: float):
    pid = database.add(name, url, selector, target_price)
    return {"id": pid, "name": name}


@app.delete("/products/{pid}")
def remove_product(pid: int):
    database.remove(pid)
    return {"ok": True}


@app.get("/history/{pid}")
def price_history(pid: int):
    return database.get_history(pid)


@app.post("/check")
async def manual_check():
    await check_all_prices()
    return {"ok": True}


@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await ws.accept()
    connected.append(ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        if ws in connected:
            connected.remove(ws)
