# Research and verification

The API extracts rows with a parameterized time interval and computes counts, average latency,
and error rate in Python. The same analyzer accepts deterministic demo events for reproducible
unit tests. A maximum of 100,000 rows prevents unbounded extraction; requests above the limit
fail explicitly. This intentionally simple approach is suitable for learning, not large-scale
production analytics. A future case can compare ClickHouse server-side aggregation and Python
results, with a known fixture and precise rounding rules.

References: [official Python client examples](https://clickhouse.com/integrations/python),
[StockHouse](https://github.com/ClickHouse/stockhouse), and the
[official Docker image documentation](https://github.com/ClickHouse/ClickHouse/blob/master/docker/server/README.md).

The offline API tests do not prove a live ClickHouse connection. A separate integration test
must run against an isolated instance before claiming live verification.
