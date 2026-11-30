# PERF-02 — Local Engine timing

Tester: Aisha
Date: 29 November 2026

## Method
Five warm-up requests followed by 100 measured requests per
endpoint. Ranking requests contain 200 candidates and 10 seats.

Requests are sequential, using a new HTTP connection each time.
Timing includes connection establishment, request transmission
and complete response-body receipt. Parsing, validation and
evidence writing are excluded.

Nearest-rank p95 is the 95th sorted measurement out of 100.
Warm-ups are excluded. No unsuccessful measured attempts were
removed.

## Results

| Endpoint | Samples | p95 ms | Maximum ms | Limit ms | Timing | Incorrect responses |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| Eligibility | 100 | 1.255583 | 1.764833 | 200 | PASS | 0 |
| Match | 100 | 1.136875 | 2.144708 | 200 | PASS | 0 |
| Rank, 200 candidates | 100 | 54.525083 | 55.631542 | 500 | PASS | 100 |

No transport errors occurred.

## Ranking correctness
All 100 measured ranking responses failed the script's correctness
check. Inspection of the first measured response confirmed HTTP 200
and the correct ranked order, but aboveCut contained IDs 1–11
instead of IDs 1–10 for 10 seats.

This supports existing issue #16. It is a functional cutoff defect,
not a measured response-time threshold failure.

## Evidence
- metadata.json: tested commit, platform and file hashes
- requests.json: request bodies
- timings.csv: individual measurements
- responses.jsonl: raw responses and validation outcomes
- summary.json: calculated results

## Scope
The timing thresholds were met for these fixed workloads on the
local machine. This does not establish correctness of ranking,
concurrent-user performance or performance across every possible
request. The separate three-sample pilot is not part of these totals.