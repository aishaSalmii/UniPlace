# PERF-05 — Postings list has no enforced result limit

Tester: Aisha
Date: 30 November 2026
Requirement: PERF-05
URL: http://127.0.0.1:8080/postings
Role used: Coordinator
Reviewed commit: See commit.txt

## Expected result
Every list page or endpoint is paginated or has an enforced
maximum number of returned records.

## Actual result
The observed Postings page displayed 24 matching postings
on one page without pagination controls.

Source inspection found no enforced result limit in the
controller, service or repository methods used by this route.

## Reproduction
1. Start the Portal with the existing test dataset.
2. Log in as Coordinator.
3. Open Postings.
4. Leave Skill and Minimum monthly allowance empty.
5. Select Any company and click Search.
6. Scroll to the bottom and inspect the list.
7. Inspect the source path described below.

The observed count can change with the dataset and date.
Twenty-four is the observed count, not an enforced maximum.

## Inspected source path
- PostingController.list:
  GET /postings passes postings.search(...) directly to the model.
  It accepts no pagination parameters and applies no result limit.
- PostingService.search:
  Retrieves visible postings, applies skill/allowance filters
  and collects the results with toList(), without a limit.
- PostingRepository.findVisible and findVisibleForCompany:
  Return List<Posting> from queries without a result limit
  or Pageable argument.

## Evidence
- postings-no-pagination.png
- commit.txt
- Source files at the recorded commit:
  - portal/src/main/java/com/halcyon/uniplace/web/PostingController.java
  - portal/src/main/java/com/halcyon/uniplace/service/PostingService.java
  - portal/src/main/java/com/halcyon/uniplace/repository/PostingRepository.java
  - GitHub issue: https://github.com/aishaSalmii/UniPlace/issues/63



## Verdict and scope
FAIL for the inspected Postings route: no pagination or enforced
result cap was found in its controller/service/repository path.

This finding combines browser observation and source inspection.
It does not demonstrate a response-time failure, memory
exhaustion or behaviour of other list routes.

Applications, Candidates, Outbox and other list endpoints
require separate limit checks.

## Recommended improvement
Apply server-side pagination or an explicit maximum result count.
If page size is configurable by the request, enforce an upper bound.
Add regression checks using more matching records than the limit.