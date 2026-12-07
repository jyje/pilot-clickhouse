"""Read-only dashboard analytics and a deterministic local example."""

from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from datetime import UTC, date, datetime, timedelta
from typing import Any


@dataclass(frozen=True)
class Event:
    timestamp: datetime
    service: str
    latency_ms: int
    status: str


def demo_events(today: date | None = None) -> list[Event]:
    """Produce repeatable event counts on dates relative to today."""
    today = today or datetime.now(UTC).date()
    services = ("api", "worker", "gateway")
    events = []
    for offset in range(29, -1, -1):
        for index in range(10 + ((29 - offset) * 7) % 11):
            timestamp = datetime.combine(today - timedelta(days=offset), datetime.min.time(), UTC)
            events.append(
                Event(
                    timestamp + timedelta(minutes=index * 37),
                    services[index % 3],
                    42 + (index * 29 + offset * 11) % 230,
                    "error" if (index + offset) % 19 == 0 else "ok",
                )
            )
    return events


def analyze(events: list[Event], days: int, today: date | None = None) -> dict[str, Any]:
    """Aggregate events from the last N UTC calendar days, including today."""
    today = today or datetime.now(UTC).date()
    start = today - timedelta(days=days - 1)
    selected = [event for event in events if start <= event.timestamp.date() <= today]
    counts: Counter[str] = Counter(event.timestamp.date().isoformat() for event in selected)
    grouped: dict[str, list[Event]] = defaultdict(list)
    for event in selected:
        grouped[event.service].append(event)
    errors = sum(event.status == "error" for event in selected)
    return {
        "summary": {
            "events": len(selected),
            "errors": errors,
            "error_rate": round(errors / len(selected) * 100, 1) if selected else 0,
            "avg_latency_ms": round(sum(e.latency_ms for e in selected) / len(selected), 1)
            if selected
            else 0,
            "services": len(grouped),
        },
        "series": [
            {
                "date": (start + timedelta(days=i)).isoformat(),
                "events": counts[(start + timedelta(days=i)).isoformat()],
            }
            for i in range(days)
        ],
        "services": [
            {
                "name": name,
                "events": len(rows),
                "avg_latency_ms": round(sum(e.latency_ms for e in rows) / len(rows), 1),
                "errors": sum(e.status == "error" for e in rows),
            }
            for name, rows in sorted(grouped.items(), key=lambda item: -len(item[1]))
        ],
        "recent": [
            {**asdict(e), "timestamp": e.timestamp.isoformat()}
            for e in sorted(selected, key=lambda x: x.timestamp, reverse=True)[:8]
        ],
    }
