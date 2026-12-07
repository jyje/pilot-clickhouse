# Plan

- [x] Build a deterministic demonstration dataset and read-only analytics API.
- [x] Create a responsive Vue dashboard with a visible data-source label.
- [ ] Verify a real ClickHouse container, extraction, and SQL against the fixture.
- [x] Capture and review desktop and mobile screenshots.
- [x] Complete automated Python and frontend checks.
- [ ] Create and push the GitHub repository after authentication is available.

Use synthetic data by default. Live mode must report failure if the database cannot be reached;
it must never silently replace live data with a sample.
