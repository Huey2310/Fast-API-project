from datetime import datetime, timezone
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

app = FastAPI(title="GridSight API", version="0.1.0")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


def get_mock_grid_data() -> dict:
    """Simple in-memory sample data for a beginner project."""
    timestamp = datetime.now(timezone.utc).isoformat()

    overview = {
        "substation": "North Ridge 13.8kV",
        "timestamp_utc": timestamp,
        "total_load_mw": 600.42,
        "power_factor": 0.97,
        "voltage_avg_kv": 13.76,
        "frequency_hz": 59.98,
    }

    feeders = [
        {
            "name": "Feeder A",
            "load_kw": 1820,
            "voltage_kv": 13.72,
            "current_a": 77,
            "power_factor": 0.98,
            "status": "normal",
        },
        {
            "name": "Feeder B",
            "load_kw": 2140,
            "voltage_kv": 13.69,
            "current_a": 91,
            "power_factor": 0.95,
            "status": "watch",
        },
        {
            "name": "Feeder C",
            "load_kw": 1375,
            "voltage_kv": 13.85,
            "current_a": 61,
            "power_factor": 0.99,
            "status": "normal",
        },
    ]

    alarms = [
        {
            "severity": "high",
            "message": "Feeder B harmonic distortion above threshold",
            "device": "PQ Meter #B-02",
            "time": "4 min ago",
        },
        {
            "severity": "medium",
            "message": "Capacitor bank stage switch delay detected",
            "device": "Bank Controller #CB-1",
            "time": "21 min ago",
        },
        {
            "severity": "low",
            "message": "Load profile drift from weekday baseline",
            "device": "EMS Forecast Module",
            "time": "43 min ago",
        },
    ]

    daily_energy_mwh = [
        {"day": "Mon", "mwh": 118.2},
        {"day": "Tue", "mwh": 121.9},
        {"day": "Wed", "mwh": 125.4},
        {"day": "Thu", "mwh": 123.7},
        {"day": "Fri", "mwh": 127.1},
        {"day": "Sat", "mwh": 109.8},
        {"day": "Sun", "mwh": 104.5},
    ]

    return {
        "overview": overview,
        "feeders": feeders,
        "alarms": alarms,
        "daily_energy_mwh": daily_energy_mwh,
    }


@app.get("/")
async def root():
    return RedirectResponse(url="/dashboard", status_code=307)


@app.get("/api")
async def api_root():
    return {
        "project": "GridSight API",
        "description": "Starter API for electrical distribution monitoring.",
        "endpoints": [
            "/api/overview",
            "/api/feeders",
            "/api/alarms",
            "/api/energy/daily",
        ],
    }


@app.get("/api/overview")
async def api_overview():
    return get_mock_grid_data()["overview"]


@app.get("/api/feeders")
async def api_feeders():
    return {"items": get_mock_grid_data()["feeders"]}


@app.get("/api/alarms")
async def api_alarms():
    return {"items": get_mock_grid_data()["alarms"]}


@app.get("/api/energy/daily")
async def api_daily_energy():
    return {"items": get_mock_grid_data()["daily_energy_mwh"]}


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    data = get_mock_grid_data()
    overview = data["overview"]

    kpis = [
        {"title": "Total Load", "value": f"{overview['total_load_mw']} MW", "change": "vs last hour +0.14"},
        {"title": "Avg Voltage", "value": f"{overview['voltage_avg_kv']} kV", "change": "within tolerance"},
        {"title": "Power Factor", "value": str(overview["power_factor"]), "change": "target > 0.95"},
        {"title": "Frequency", "value": f"{overview['frequency_hz']} Hz", "change": "grid stable"},
    ]

    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "title": "GridSight Dashboard",
            "station": overview["substation"],
            "kpis": kpis,
            "recent_events": data["alarms"],
        },
    )


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}
