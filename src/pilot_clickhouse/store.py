"""ClickHouse-backed extraction using bound parameters."""

import os
from datetime import UTC, datetime, timedelta
from typing import Any

import clickhouse_connect

from .analytics import Event, analyze, demo_events


def get_dashboard(days: int) -> dict[str, Any]:
    mode = os.environ.get("PILOT_DATA_SOURCE", "demo")
    if mode == "demo":
        return {"source": "demo", "days": days, **analyze(demo_events(), days)}
    if mode != "clickhouse":
        raise ValueError("PILOT_DATA_SOURCE must be demo or clickhouse")
    client = clickhouse_connect.get_client(
        dsn=os.environ.get("CLICKHOUSE_URL", "http://localhost:8123"),
        username=os.environ.get("CLICKHOUSE_USER", "default"),
        password=os.environ.get("CLICKHOUSE_PASSWORD", ""),
        database=os.environ.get("CLICKHOUSE_DATABASE", "pilot"),
        connect_timeout=3,
        send_receive_timeout=10,
    )
    today = datetime.now(UTC).date()
    start = datetime.combine(today - timedelta(days=days - 1), datetime.min.time(), UTC)
    end = datetime.combine(today + timedelta(days=1), datetime.min.time(), UTC)
    try:
        result = client.query(
            "SELECT timestamp, service, latency_ms, status FROM events "
            "WHERE timestamp >= {start:DateTime} AND timestamp < {end:DateTime} "
            "ORDER BY timestamp DESC LIMIT 100001",
            parameters={"start": start, "end": end},
        )
        if len(result.result_rows) > 100000:
            raise ValueError("The selected window contains too many events; choose a shorter range")
        events = [
            Event(timestamp.replace(tzinfo=UTC), str(service), int(latency), str(status))
            for timestamp, service, latency, status in result.result_rows
        ]
    finally:
        client.close()
    return {"source": "clickhouse", "days": days, **analyze(events, days, today)}
