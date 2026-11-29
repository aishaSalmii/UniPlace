"""PERF-02: local Engine timing with separate correctness checks."""

import argparse
import csv
import hashlib
import http.client
import json
import math
import platform
import subprocess
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def git_commit():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=ROOT,
            text=True,
        ).strip()
    except Exception:
        return "unknown"


def file_hash(path):
    if not path.exists():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def post(endpoint, payload):
    """Measure connection, request and full response-body receipt."""
    connection = http.client.HTTPConnection(
        "127.0.0.1", 8081, timeout=10
    )
    body = json.dumps(payload).encode("utf-8")
    status = None
    raw = ""
    error = None

    started = time.perf_counter_ns()
    try:
        connection.request(
            "POST",
            "/api/v1/" + endpoint,
            body=body,
            headers={"Content-Type": "application/json"},
        )
        response = connection.getresponse()
        status = response.status
        raw = response.read().decode("utf-8", errors="replace")
    except Exception as exception:
        error = f"{type(exception).__name__}: {exception}"

    elapsed_ms = (time.perf_counter_ns() - started) / 1_000_000
    connection.close()

    return status, raw, error, elapsed_ms


def validate(endpoint, status, raw, transport_error):
    if transport_error:
        return False, transport_error
    if status != 200:
        return False, f"Expected HTTP 200, received {status}"

    try:
        result = json.loads(raw)
    except json.JSONDecodeError:
        return False, "Response is not valid JSON"

    if not isinstance(result, dict):
        return False, "Expected a JSON object"

    if endpoint == "eligibility":
        correct = (
            result.get("eligible") is True
            and result.get("reasons") == []
        )
        explanation = "Expected eligible=true and reasons=[]"

    elif endpoint == "match":
        score = result.get("score")
        correct = (
            isinstance(score, (int, float))
            and not isinstance(score, bool)
            and score == 100
        )
        explanation = "Expected score=100"

    else:
        expected = list(range(1, 201))
        correct = (
            result.get("ranked") == expected
            and result.get("aboveCut") == expected[:10]
        )
        explanation = "Expected ranked IDs 1–200 and aboveCut IDs 1–10"

    return correct, "" if correct else explanation


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--samples", type=int, default=100)
    parser.add_argument("--warmups", type=int, default=5)
    args = parser.parse_args()

    if args.samples < 1 or args.warmups < 0:
        parser.error("samples must be positive; warmups cannot be negative")

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output = ROOT / "evidence" / f"perf02-{stamp}"
    output.mkdir(parents=True)

    eligibility = {
        "gpa": 3,
        "creditsCompleted": 60,
        "standing": "GOOD",
        "priorInternships": 0,
        "minGpa": 2,
        "minCredits": 45,
        "asOf": "2026-11-12",
        "documents": [
            {
                "type": "CV",
                "sizeBytes": 100000,
                "mimeType": "application/pdf",
            },
            {
                "type": "TRANSCRIPT",
                "sizeBytes": 200000,
                "mimeType": "application/pdf",
                "issueDate": "2026-10-13",
            },
        ],
    }

    match = {
        "studentSkills": ["Java", "SQL"],
        "requiredSkills": ["Java"],
        "niceToHaveSkills": ["SQL"],
    }

    # Equal scores/GPAs; earlier submission determines the order.
    # Reverse input prevents an already-sorted fixture.
    start = datetime(2026, 11, 12, 9, tzinfo=timezone.utc)
    candidates = [
        {
            "applicationId": identifier,
            "score": 80,
            "gpa": 3,
            "submittedAt": (
                start + timedelta(seconds=identifier)
            ).isoformat(),
        }
        for identifier in range(200, 0, -1)
    ]

    workloads = {
        "eligibility": (eligibility, 200),
        "match": (match, 200),
        "rank": ({"seats": 10, "candidates": candidates}, 500),
    }

    metadata = {
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "tested_commit": git_commit(),
        "engine_jar_sha256": file_hash(
            ROOT / "engine" / "uniplace-engine.jar"
        ),
        "script_sha256": file_hash(Path(__file__)),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "samples_per_endpoint": args.samples,
        "warmups_per_endpoint": args.warmups,
        "base_url": "http://127.0.0.1:8081/api/v1",
        "connection_policy": "New HTTP connection for every request",
        "timing_scope": (
            "Connection establishment, request and complete body receipt; "
            "excludes JSON parsing, validation and evidence writing"
        ),
        "percentile_method": "Nearest rank: sorted[ceil(0.95*n)-1]",
        "scope": (
            "Sequential local requests; fixed valid workloads. "
            "Not a concurrent-user or exhaustive workload test."
        ),
    }

    (output / "metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    (output / "requests.json").write_text(
        json.dumps(
            {name: payload for name, (payload, _) in workloads.items()},
            indent=2,
        ),
        encoding="utf-8",
    )

    summary = {}

    with (
        (output / "responses.jsonl").open("w", encoding="utf-8") as raw_file,
        (output / "timings.csv").open(
            "w", newline="", encoding="utf-8"
        ) as csv_file,
    ):
        writer = csv.writer(csv_file)
        writer.writerow([
            "endpoint", "phase", "run", "elapsed_ms",
            "http_status", "correct_response", "problem",
        ])

        for endpoint, (payload, limit_ms) in workloads.items():
            measured_times = []
            transport_errors = 0
            incorrect_responses = 0
            warmup_problems = 0

            for phase, count in (
                ("warmup", args.warmups),
                ("measured", args.samples),
            ):
                for run in range(1, count + 1):
                    timestamp = datetime.now(timezone.utc).isoformat()
                    status, raw, error, elapsed = post(endpoint, payload)
                    correct, problem = validate(
                        endpoint, status, raw, error
                    )

                    writer.writerow([
                        endpoint, phase, run, f"{elapsed:.6f}",
                        status, correct, problem,
                    ])
                    raw_file.write(json.dumps({
                        "timestamp_utc": timestamp,
                        "endpoint": endpoint,
                        "phase": phase,
                        "run": run,
                        "http_status": status,
                        "elapsed_ms": elapsed,
                        "transport_error": error,
                        "correct_response": correct,
                        "problem": problem,
                        "response_body": raw,
                    }) + "\n")

                    if phase == "measured":
                        measured_times.append(elapsed)
                        transport_errors += int(error is not None)
                        incorrect_responses += int(not correct)
                    elif not correct:
                        warmup_problems += 1

            # No failed or slow attempts are silently excluded.
            ordered = sorted(measured_times)
            p95 = ordered[math.ceil(0.95 * len(ordered)) - 1]
            timing_verdict = (
                "INCONCLUSIVE" if transport_errors
                else "PASS" if p95 <= limit_ms
                else "FAIL"
            )

            summary[endpoint] = {
                "samples": len(ordered),
                "threshold_ms": limit_ms,
                "p95_ms": p95,
                "maximum_ms": max(ordered),
                "transport_errors": transport_errors,
                "incorrect_responses": incorrect_responses,
                "warmup_problems": warmup_problems,
                "timing_verdict": timing_verdict,
                "correctness_verdict": (
                    "PASS" if incorrect_responses == 0 else "FAIL"
                ),
            }

            print(
                f"{endpoint}: p95={p95:.3f} ms; "
                f"limit={limit_ms} ms; timing={timing_verdict}; "
                f"incorrect responses={incorrect_responses}"
            )

    (output / "summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    print(f"\nEvidence saved to: {output}")

    return 0 if all(
        item["timing_verdict"] == "PASS"
        and item["correctness_verdict"] == "PASS"
        for item in summary.values()
    ) else 1


if __name__ == "__main__":
    raise SystemExit(main())