"""Initialize the pilot database with synthetic records; run only for a local demo."""

import os

import clickhouse_connect

from .analytics import demo_events


def main() -> None:
    client = clickhouse_connect.get_client(
        dsn=os.environ.get("CLICKHOUSE_URL", "http://localhost:8123"),
        username=os.environ.get("CLICKHOUSE_USER", "default"),
        password=os.environ.get("CLICKHOUSE_PASSWORD", ""),
    )
    try:
        client.command(
            "CREATE TABLE IF NOT EXISTS pilot.events (timestamp DateTime('UTC'), "
            "service LowCardinality(String), latency_ms UInt32, "
            "status LowCardinality(String)) ENGINE = MergeTree ORDER BY (timestamp, service)"
        )
        row = client.query("SELECT count() FROM pilot.events").first_row
        if row is None:
            raise RuntimeError("ClickHouse returned no count")
        if row[0] == 0:
            client.insert(
                "pilot.events",
                [[e.timestamp, e.service, e.latency_ms, e.status] for e in demo_events()],
                column_names=["timestamp", "service", "latency_ms", "status"],
            )
            print("Inserted synthetic events into pilot.events")
        else:
            print("pilot.events already has data; leaving it unchanged")
    finally:
        client.close()


if __name__ == "__main__":
    main()
