# PERF-01 — Applications and Postings browser measurements

Tester: Aisha
Date: 29 November 2026
Tested commit: 8213450106410c930d56bc97aa6b42d192fe3ca8

## Environment

- macOS 26.6.2, build 25G83
- MacBook Pro, Apple M1, 8 CPU cores, 8 GB RAM
- Java 21.0.12.1
- Google Chrome 158.0.8127.37 (arm64)
- Local Portal: http://127.0.0.1:8080
- Role: Coordinator
- Database: 1,127 applications

See environment.txt, java-version.txt, commit.txt and dataset.txt.

## Method

Chrome DevTools Performance recordings were collected with:
- CPU and network: No throttling
- Browser cache enabled
- Screenshots enabled
- Unchanged window size within each page's measured series
- No filters applied

The collection plan used five warm-up reloads before each
20-run measured series. Practice recordings were excluded.

The populated-list screenshot was visually checked in each trace.
Its expected display timestamp, relative to navigationStart,
was used to estimate visible-list rendering time.

These are screenshot-based estimates, not exact measurements
of interactivity or the rendering of content below the viewport.
Recording duration and heading LCP were not used as list timings.

Nearest-rank p95 was calculated by sorting 20 measurements
and selecting the 19th value.

## Results

| Page | Measured runs | Estimated p95 | Maximum estimate | Threshold | Local result |
| --- | ---: | ---: | ---: | ---: | --- |
| All applications | 20 | 134.939 ms | 135.913 ms | 2,000 ms | Within threshold |
| Postings | 20 | 96.460 ms | 98.458 ms | 2,000 ms | Within threshold |

All 20 traces within each series were distinct and showed
populated list rows.

## Evidence

- applications-run-01.json.gz through applications-run-20.json.gz
- postings-run-01.json.gz through postings-run-20.json.gz
- applications-before-test.png
- Environment, Java, commit and dataset records

Retain any practice trace separately; it is not a measured run.

## Limitations

These results cover the tested Applications and Postings views
on this local Mac, with caching enabled and DevTools recording.

They do not establish a complete PERF-01 pass across every list
page or reference-hardware compliance. The application total
is recorded, but the seed-plus-1,000 preparation history should
also be linked to establish the required workload.

Candidates and Outbox results are pending separate team evidence.
PERF-02 Engine timing and PERF-03 concurrent-user testing are
separate checks and are not covered by these results.