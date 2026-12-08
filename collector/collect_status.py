#!/usr/bin/env python3

import json
import os
import subprocess
import tempfile
from pathlib import Path

OUTPUT = Path("/home/sd/portfolio/status/status.json")

RULES = [
    {
        "matchers": ["cloudflared"],
        "key": "cloudflare-tunnel",
        "group": "edge",
        "label": "Cloudflare Tunnel",
        "url": None,
        "depends_on": ["nginx-proxy-manager"],
        "connects_to": ["nginx-proxy-manager"],
    },
    {
        "matchers": ["nginx-proxy-manager", "npm"],
        "key": "nginx-proxy-manager",
        "group": "edge",
        "label": "Nginx Proxy Manager",
        "url": None,
        "depends_on": [],
        "connects_to": ["portfolio-frontend", "portfolio-api"],
    },
    {
        "matchers": ["portfolio-frontend"],
        "key": "portfolio-frontend",
        "group": "application",
        "label": "Portfolio Frontend",
        "url": "https://tylerswarm.com",
        "depends_on": ["portfolio-api"],
        "connects_to": ["portfolio-api"],
    },
    {
        "matchers": ["portfolio-backend"],
        "key": "portfolio-api",
        "group": "application",
        "label": "Portfolio API",
        "url": "https://api.tylerswarm.com",
        "depends_on": ["status-collector"],
        "connects_to": ["prometheus", "loki"],
    },
    {
        "matchers": ["prometheus"],
        "key": "prometheus",
        "group": "observability",
        "label": "Prometheus",
        "url": None,
        "depends_on": [],
        "connects_to": ["grafana"],
    },
    {
        "matchers": ["grafana"],
        "key": "grafana",
        "group": "observability",
        "label": "Grafana",
        "url": None,
        "depends_on": ["prometheus", "loki"],
        "connects_to": [],
    },
    {
        "matchers": ["loki"],
        "key": "loki",
        "group": "observability",
        "label": "Loki",
        "url": None,
        "depends_on": [],
        "connects_to": ["grafana"],
    },
]


def empty_summary():
    return {
        "docker_available": False,
        "containers_running": None,
        "healthy": None,
        "degraded": None,
        "down": None,
        "services": [],
    }


def collect():
    running = subprocess.run(
        ["docker", "ps", "-q"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.splitlines()

    all_ids = subprocess.run(
        ["docker", "ps", "-aq"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.splitlines()

    services = []
    healthy = degraded = down = 0

    if all_ids:
        result = subprocess.run(
            [
                "docker", "inspect",
                "--format",
                '{{.Name}}|{{.State.Status}}|{{if .State.Health}}{{.State.Health.Status}}{{else}}none{{end}}',
                *all_ids,
            ],
            check=True,
            capture_output=True,
            text=True,
        )

        for line in result.stdout.splitlines():
            parts = line.split("|")
            if len(parts) != 3:
                continue

            name, docker_state, health_status = parts
            name = name.lstrip("/")
            lowered = name.lower()

            meta = next(
                (
                    rule for rule in RULES
                    if any(m in lowered for m in rule["matchers"])
                ),
                None,
            )

            if meta is None:
                continue

            status = "down"

            if docker_state == "running":
                status = "healthy"
            elif docker_state in ("restarting", "paused", "created"):
                status = "degraded"

            if health_status == "healthy":
                status = "healthy"
            elif health_status == "unhealthy":
                status = "down"
            elif health_status == "starting":
                status = "degraded"

            if status == "healthy":
                healthy += 1
            elif status == "degraded":
                degraded += 1
            else:
                down += 1

            services.append({
                "key": meta["key"],
                "name": name,
                "label": meta["label"],
                "group": meta["group"],
                "status": status,
                "docker_state": docker_state,
                "url": meta["url"],
                "depends_on": meta["depends_on"],
                "connects_to": meta["connects_to"],
            })

    group_order = {"edge": 0, "application": 1, "observability": 2}
    services.sort(
        key=lambda s: (group_order.get(s["group"], 99), s["label"].lower())
    )

    return {
        "docker_available": True,
        "containers_running": len(running),
        "healthy": healthy,
        "degraded": degraded,
        "down": down,
        "services": services,
    }


def main():
    try:
        data = collect()
    except Exception:
        data = empty_summary()

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    fd, temp_path = tempfile.mkstemp(
        dir=str(OUTPUT.parent),
        prefix=".status-",
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f)
            f.write("\n")

        os.chmod(temp_path, 0o644)
        os.replace(temp_path, OUTPUT)
    finally:
        if os.path.exists(temp_path):
            os.unlink(temp_path)


if __name__ == "__main__":
    main()
