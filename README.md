<div align="center">

# pilot-clickhouse

🚀 Explore ClickHouse extraction, analysis, and a Vue dashboard.

[English](README.md) / [한국어](README-ko.md) / [Research and verification](docs/overview.md)

</div>

Synthetic service events flow from a read-only Python API into a Vue dashboard. Demo mode works
without a database. ClickHouse mode queries a local or existing instance using bound parameters.
The interface explicitly identifies its data source.

## Quick start

Requires Python 3.15, [uv](https://docs.astral.sh/uv/), Node.js, and npm.

```bash
cd src
uv sync
uv run uvicorn pilot_clickhouse.api:app --host 127.0.0.1 --port 8000
```

In a second terminal:

```bash
cd frontend
npm ci
npm run dev
```

Open the address Vite prints, usually http://127.0.0.1:5173. The frontend proxies `/api` to port
8000. The default `PILOT_DATA_SOURCE=demo` uses deterministic synthetic data rather than a database.

## Local ClickHouse

Start Docker and set a local-only password. See `.env.sample` for variable names. The Compose
file binds HTTP to loopback; it is for development, not deployment.

```bash
export CLICKHOUSE_PASSWORD='<local-password>'
docker compose up -d
export CLICKHOUSE_URL=http://localhost:8123
export CLICKHOUSE_USER=pilot
export CLICKHOUSE_DATABASE=pilot
cd src
uv run python -m pilot_clickhouse.seed
PILOT_DATA_SOURCE=clickhouse uv run uvicorn pilot_clickhouse.api:app --host 127.0.0.1 --port 8000
```

Compose creates the `pilot` database. The seed command creates `pilot.events` and inserts synthetic
data only if the table is empty.
It is intended for a dedicated local test instance. The dashboard extracts at most 100,000 events;
larger result sets fail rather than returning partial statistics.

## Checks

```bash
cd src
uv run ruff check .
uv run ruff format --check .
uv run ty check .
uv run pytest
cd ../frontend
npm ci
npm run build
```

For browser regression tests, start the API on port 18301 and Vite on port 15301 with
`API_PROXY_TARGET=http://127.0.0.1:18301 npm run dev -- --port 15301`, then run `npm run test:ui`.

## References

- [ClickHouse Python integration](https://clickhouse.com/integrations/python)
- [ClickHouse StockHouse](https://github.com/ClickHouse/stockhouse), Vue dashboard and API example,
  Apache 2.0. This pilot independently implements its own interface and data pipeline.
- [ClickHouse JavaScript examples](https://github.com/ClickHouse/clickhouse-js/tree/main/examples)
- [jyje Python pilot template](https://github.com/jyje/template-pilot-ai-python)

## License

[MIT](LICENSE)
