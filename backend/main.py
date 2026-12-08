from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import json
import time
from pathlib import Path

app = FastAPI(title="Portfolio API", version="0.1.0")

origins = [
    "https://tylerswarm.com",
    "https://www.tylerswarm.com",
    "http://localhost",
    "http://127.0.0.1",
    "http://192.168.1.179",
    "http://192.168.1.179:4545",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_start_time = time.time()
STATUS_FILE = Path("/app/status/status.json")

PROJECTS = [
    {
        "name": "Portfolio Website",
        "description": "My personal portfolio site built with FastAPI and Nginx.",
        "tech": ["FastAPI", "Docker", "Nginx", "JavaScript"],
    },
    {
        "name": "Homelab Infrastructure",
        "description": "Monitoring, networking, and containerized services in my homelab.",
        "tech": ["Prometheus", "Grafana", "Docker", "Linux"],
    },
]


def format_duration(total_seconds: float) -> str:
    total_seconds = int(total_seconds)
    days = total_seconds // 86400
    hours = (total_seconds % 86400) // 3600
    minutes = (total_seconds % 3600) // 60
    if days > 0:
        return f"{days}d {hours}h {minutes}m"
    return f"{hours}h {minutes}m"


def get_api_uptime() -> str:
    return format_duration(time.time() - api_start_time)


def get_host_uptime() -> str:
    try:
        with open("/proc/uptime", "r", encoding="utf-8") as f:
            uptime_seconds = float(f.read().split()[0])
        return format_duration(uptime_seconds)
    except Exception:
        return "Unavailable"


def get_service_summary():
    unavailable = {
        "docker_available": False,
        "containers_running": None,
        "healthy": None,
        "degraded": None,
        "down": None,
        "services": [],
    }

    try:
        with STATUS_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)

        required_fields = (
            "docker_available",
            "containers_running",
            "healthy",
            "degraded",
            "down",
            "services",
        )
        if not all(field in data for field in required_fields):
            return unavailable

        return {field: data[field] for field in required_fields}

    except (OSError, json.JSONDecodeError, TypeError, ValueError):
        return unavailable


@app.get("/")
def root():
    return {"message": "Portfolio API is running"}


@app.get("/api/health")
def health():
    service_summary = get_service_summary()
    return {
        "status": "ok",
        "api_reachable": True,
        "api_uptime": get_api_uptime(),
        "host_uptime": get_host_uptime(),
        "containers_running": service_summary["containers_running"],
        "docker_available": service_summary["docker_available"],
        "service_health": {
            "healthy": service_summary["healthy"],
            "degraded": service_summary["degraded"],
            "down": service_summary["down"],
        },
        "prometheus_targets": None,
        "timestamp": int(time.time()),
    }


@app.get("/api/projects")
def projects():
    return PROJECTS


@app.get("/api/services")
def services():
    service_summary = get_service_summary()
    return {
        "docker_available": service_summary["docker_available"],
        "containers_running": service_summary["containers_running"],
        "service_health": {
            "healthy": service_summary["healthy"],
            "degraded": service_summary["degraded"],
            "down": service_summary["down"],
        },
        "services": service_summary["services"],
        "timestamp": int(time.time()),
    }
