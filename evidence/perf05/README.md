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

## Coordinator Applications — bounded output

Route: /coordinator/applications

Source inspection confirms:
- The controller accepts page, but no client-supplied page size.
- ApplicationService.PAGE_SIZE is fixed at 20.
- pageForCoordinator returns a sublist of at most 20 records.

Verdict: PASS for the inspected route's output-bound check.

Limitation: the service first loads all applications using
findAll(), then filters, sorts and paginates in memory.
This is a separate scalability concern; it does not make
the returned page unbounded.

## Candidates — source-inspected limit

Route: /recruiter/postings/{id}/candidates

RankingService.MAX_CANDIDATES is 500.
The service refuses ranking when more than 500 active
applications exist. The controller catches that refusal
and displays an empty candidate list with an error.

For permitted inputs, the service builds the displayed list
from IDs returned by the Engine.

Conclusion: an explicit input limit exists; missing pagination
alone does not establish an unbounded-list defect here.

Limitations:
- The 500/501 boundary was not executed.
- All matching applications are loaded before the size check.
- Output depends on the Engine response; the service does not
  independently cap the returned list or remove duplicate IDs.

  ## Coordinator Outbox — unbounded results

Issue: https://github.com/aishaSalmii/UniPlace/issues/65
Route: /coordinator/outbox
Test date: 30 November 2026

Browser comparison showed the same leading notifications
for page=0 and page=1.

Source inspection confirms:
- CoordinatorController.outbox accepts page but ignores it.
- It calls the repository overload returning all notifications.
- new PageImpl<>(completeList) does not apply pagination.
- The available Pageable repository overload is not used.

Verdict: FAIL for the inspected Outbox route under PERF-05.
No response-time failure or memory exhaustion is claimed.

Evidence:
- outbox-page-0.png
- outbox-page-1.png
- CoordinatorController.java
- NotificationRepository.java