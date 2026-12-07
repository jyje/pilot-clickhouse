from datetime import UTC, date, datetime

from fastapi.testclient import TestClient

from pilot_clickhouse.analytics import Event, analyze
from pilot_clickhouse.api import app


def test_aggregation_and_date_boundaries():
    events = [
        Event(datetime(2026, 1, 2, tzinfo=UTC), "api", 100, "ok"),
        Event(datetime(2026, 1, 3, tzinfo=UTC), "api", 200, "error"),
        Event(datetime(2026, 1, 1, tzinfo=UTC), "worker", 50, "ok"),
    ]
    result = analyze(events, 2, date(2026, 1, 3))
    assert result["summary"] == {
        "events": 2,
        "errors": 1,
        "error_rate": 50,
        "avg_latency_ms": 150,
        "services": 1,
    }
    assert [point["events"] for point in result["series"]] == [1, 1]


def test_empty_window():
    result = analyze([], 1, date(2026, 1, 3))
    assert result["summary"]["error_rate"] == 0
    assert result["series"][0]["events"] == 0


def test_demo_api_and_invalid_filter(monkeypatch):
    monkeypatch.setenv("PILOT_DATA_SOURCE", "demo")
    client = TestClient(app)
    response = client.get("/api/dashboard?days=7")
    assert response.status_code == 200
    assert response.json()["source"] == "demo"
    assert len(response.json()["series"]) == 7
    assert client.get("/api/dashboard?days=31").status_code == 422


def test_bad_configuration_does_not_return_fake_data(monkeypatch):
    monkeypatch.setenv("PILOT_DATA_SOURCE", "invalid")
    response = TestClient(app).get("/api/dashboard")
    assert response.status_code == 503
    assert "source" not in response.json()
