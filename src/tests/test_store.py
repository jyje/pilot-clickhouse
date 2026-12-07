from datetime import UTC, datetime
from types import SimpleNamespace

import pytest

from pilot_clickhouse import store


class FakeClient:
    def __init__(self, rows):
        self.rows = rows
        self.closed = False
        self.query_text = ""
        self.params = {}

    def query(self, query, *, parameters):
        self.query_text = query
        self.params = parameters
        return SimpleNamespace(result_rows=self.rows)

    def close(self):
        self.closed = True


def test_clickhouse_extracts_rows_with_bound_window(monkeypatch):
    timestamp = datetime.now(UTC).replace(tzinfo=None)
    client = FakeClient([(timestamp, "api", 140, "error")])
    monkeypatch.setenv("PILOT_DATA_SOURCE", "clickhouse")
    monkeypatch.setattr(store.clickhouse_connect, "get_client", lambda **kwargs: client)
    result = store.get_dashboard(7)
    assert result["source"] == "clickhouse"
    assert result["summary"]["events"] == 1
    assert result["summary"]["avg_latency_ms"] == 140
    assert result["summary"]["error_rate"] == 100
    assert "{start:DateTime}" in client.query_text
    assert (client.params["end"] - client.params["start"]).days == 7
    assert client.closed


def test_excessive_result_fails_instead_of_truncating(monkeypatch):
    client = FakeClient([None] * 100001)
    monkeypatch.setenv("PILOT_DATA_SOURCE", "clickhouse")
    monkeypatch.setattr(store.clickhouse_connect, "get_client", lambda **kwargs: client)
    with pytest.raises(ValueError, match="too many events"):
        store.get_dashboard(7)
    assert client.closed
