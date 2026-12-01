# Test strategy

## Risks and scope

We will assess UniPlace against the supplied Requirements and
Engine API contract.

Our highest priorities are unauthorized access to student data,
incorrect application states or limits, invalid offer acceptance,
overbooking, and incorrect allowance calculations.

We will test the Portal through its screens and source code,
and test the Engine through its API. Supporting checks will
cover Settings, notifications and the AI Assistant.

We will preserve the vendor's original code while collecting
evidence. Every reported defect must be reproducible and linked
to a requirement.

## Primary modules (three) and why

| Module | Owner | Reason |
| --- | --- | --- |
| Student applications | Aisha | Application limits, eligibility and state changes affect whether students can obtain placements. |
| Offers and allowance | Areej | Offer deadlines, seat availability and calculations affect placement decisions and payments. |
| Users and security | Lana | Authentication and access control protect accounts and student information. |

We will design at least 10 test cases per module, covering
functional and non-functional requirements through black-box
and white-box techniques.

## Test levels, techniques and tools, and why

### Levels

- Unit tests will check individual Portal rules.
- Integration tests will check services, persistence and
  communication with the Engine.
- System tests will check complete workflows through the Portal.
- Black-box API tests will compare Engine responses with its
  supplied contract.

### Techniques

- Equivalence partitioning will cover valid and invalid inputs.
- Boundary value analysis will check letter lengths, application
  limits, deadlines, file sizes and allowance thresholds.
- Decision tables will cover combinations of eligibility rules.
- State-transition testing will check allowed and forbidden
  application and offer transitions.
- White-box branch testing will examine decisions in the Portal.
- Security testing will check roles, ownership, sessions and CSRF.
- Performance testing will assess the specified response-time
  and concurrent-user requirements.

### Tools

- JUnit and Spring Boot Test for Portal unit and integration tests.
- JaCoCo for measuring service-layer line coverage.
- Python standard-library HTTP/unittest scripts for Aisha's executed Engine API assertions and HTTP submission checks; curl for controlled eligibility probes.
- Postman remains a planned option for API exploration; its execution is not claimed in Aisha's evidence.
- Python standard-library HTTP timing runner for the executed local application-list workload.
- JMeter 5.6.3 for the 50-user PERF-03 workload (tests/performance/portal-load.jmx).
- Python timing script tests/performance/measure_engine.py for PERF-02 Engine timing with separate correctness checks.
- Chrome Performance traces for PERF-01 list pages and the PERF-04 dashboard.
- Browser developer tools for inspecting requests and responses.
- GitHub Issues for defects and GitHub Actions for automated tests.

We will also test the AI Assistant through repeated evaluations,
checking response structure, consistency and resistance to
instructions inside letters. Simulated-provider results will
be distinguished from real-model results.

## Team organisation and Git workflow

Each member will analyse requirements, design and execute tests,
contribute automation, and report defects for her assigned module.

We will use these branches:

- qa/student-application-tests
- qa/offers-allowance
- qa/users-security

Each member will commit through her own account. Changes will
be submitted through pull requests and reviewed by another
member before merging into main.

Each defect issue will include its requirement, description,
reproduction steps, expected and actual results, severity,
priority, category and evidence. It will identify and be assigned
to the member who discovered it.

We will record retained AI-assisted work in docs/ai-usage-log.md,
including how we checked, changed or rejected the output.

API keys, credentials and portal/data will not be committed.


## Changes along the way (date, what changed, why)

| Date | What changed | Why |
| --- | --- | --- |
| 13 November 2026 | Created the initial strategy and assigned three primary modules. | Establish responsibilities and prioritize testing risks. |
| 14 November 2026 | Executed Student Applications Portal integration and Engine API suites. | Establish reproducible results against application rules and the Engine contract. |
| 15 November 2026 | Executed the first Offers and Allowance JUnit (O01–O08) and Engine (E01–E18) checks; merged strategy PR #2. | Start offer and allowance evidence against OFF-01 to OFF-05. |
| 16 November 2026 | Added synchronized concurrency and state-transition checks; executed pagination, input-retention and local HTTP timing checks. | Investigate race conditions and service paths beyond the original suite; record hardware and scope limitations. |
| 19 November 2026 | Added authenticated concurrent HTTP submission checks and a clean GOOD fixture for limit tests. | Confirm duplicate persistence through HTTP and reduce ambiguity from existing application history. |
| 22 November 2026 | Investigated eligibility mismatch (#36); temporarily lowered default GPA for isolated PROBATION boundary testing, then restored 2.00. | Separate eligibility failure from limit enforcement; 1→2 passed and 2→3 failed (#6). |
| 22 November 2026 | Verified historical CI at commit 278e123: 223 Portal tests, 213 passed, 8 failures, 2 errors; service line coverage 72.90%. | Preserve the historical execution separately from later combined results. |
| 25 November 2026 | Executed Posting ID 26 pagination: Next cleared the filter and changed 50 filtered results into 1,127 unfiltered results (#29). | Complete the previously untested Posting-filter pagination check. |
| 26–27 November 2026 | Extended Offers and Allowance testing to deadline boundaries, last-seat concurrency, calendar calculations, agreement recalculation and notifications; added mocked and fake-provider AI checks. | Address gaps in the initial design and preserve phase-two evidence separately pending PR review and merge. |
| 27 November 2026 | Completed Users and Security test design with 13 test cases, added automated regression tests for password validation, authorization and CSRF protection, and merged the changes through PRs #37 and #41. | Document confirmed security defects, improve regression coverage and keep the test evidence linked to requirements. |
| 27 November 2026 | Merged Student Applications PR #17 and executed the combined Portal suite at commit a6921de: 236 tests, 217 passed, 17 failures, 2 errors and 0 skipped. Service line coverage was 74.16%. | Verify the merged contributions and preserve reports, coverage and the tested commit in evidence/combined-2026-11-27/. |
| 28 November 2026 | Merged PRs #50 and #58 (Offers and Allowance phase two) and executed the combined Portal suite at commit f1082d7: 267 tests, 234 passed, 31 failures, 2 errors, 0 skipped. Service line coverage 77.24% (801 of 1,037 lines). | Include the phase-two tests in one full run; this run supersedes the 236-test run. Evidence: evidence/combined-2026-11-28/. |
| 29 November 2026 | Replaced sequential HTTP timing with Chrome rendered-page traces for Applications and Postings (PR #60); measured Engine eligibility, match and 200-candidate ranking with 100 samples each and separate correctness checks. | PERF-01 concerns rendering, not HTTP body time; PERF-02 timing must not hide wrong answers (ranking cutoff failed, #16). Evidence: evidence/performance-final/, evidence/perf02-20261129T203506291637Z/. |
| 30 November 2026 | Merged Engine timing (PR #61) and dashboard timing (PR #62); inspected list routes for PERF-05 and recorded the Postings page without a limit (#63). | Measure PERF-04 and check that no list is unbounded. |
| 30 November–1 December 2026 | Recorded Candidates and Outbox traces (Areeg); kept the two Candidates viewport groups and the two Outbox date scopes as separate series; re-recorded Outbox run 01 on 1 December. Merged as PR #67. | Pooling traces with different viewports or dates would give a misleading p95. |
| 1 December 2026 | Merged list-bound findings #63 and #65 (PR #64) and the 50-user JMeter workload (PR #66): 3,304 requests, 0 errors, maximum 1,520 ms, 50 applications from 50 distinct students. | Provide PERF-03 and PERF-05 evidence; the sustained 300 s at 50 active users is reported as not fully confirmed (295.8 s with all threads active). |
| 1 December 2026 | Consolidated all 71 cases into docs/test-cases.md; corrected USR-TC-11 and USR-TC-12 to SEC-02 (CSRF); completed the final report and presentation. | One test-case list in the template's columns, consistent with the report and GitHub Issues. |

We record dated changes together with the evidence or feedback
that justified them.

## Current execution limitations

- Full Portal run (28 November, commit f1082d7): 267 tests, 234 passed, 31 failures, 2 errors. Service-layer line coverage is 77.24%, above the 70% target, but MAINT-01 also requires a passing suite, so MAINT-01 is not met. Coverage includes vendor and team tests.
- PERF-01 is partial: Applications and Postings meet 2 s at p95; Outbox is 2,069 ms over 19 same-date runs (549 ms over 20 runs on two dates); Candidates rows fall below the captured viewport.
- PERF-02 timing passes locally, but every measured ranking response had a wrong cutoff (#16).
- PERF-03 met its error and 3 s targets; 50 active threads were sustained for 295.8 s, just under the 300 s named in the requirement.
- PERF-04 has no numeric oracle and remains inconclusive; PERF-05 fails for Postings (#63) and the Coordinator Outbox (#65).
- No host was limited to the reference laptop (4 cores, 8 GB); the load test ran on Java 25 rather than 17 or 21.
- AI Assistant evidence is mocked-client, simulated-provider and local fake-provider only. Real-model evaluation (O-25: AI-04, AI-09) was not executed because credentials were unavailable.
- Student Applications: real browser double-clicks and real-network timeouts were not tested; the separate missing-CSRF HTTP 405 observation is inconclusive.
- The Settings-CSRF regression fails at its HTTP assertion (302 instead of 403, #46); its later unchanged-setting assertion is not reached.
