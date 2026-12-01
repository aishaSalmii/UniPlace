# PERF-01 — Candidates and Outbox

Tester: Areeg
Test date: 29 November 2026 (Candidates), 30 November and 1 December 2026 (Outbox)
Tested commit: 8213450106410c930d56bc97aa6b42d192fe3ca8 (main), Portal built from source with `.\start.cmd` (no `--reset`)
Environment: See environment.txt (Windows 11 26H2, Chrome 158.0.8127.88, Temurin Java 21.0.13, Windows display scaling 150% = DPR 1.5)

## Dataset
Application total: 1116 (116 seed + 1,000 generated)
Evidence that seed data plus 1,000 additional applications is present: applications-total-before.png (116), generate-1000.png ("Generated 1000 applications, 100 students, 20 postings and 1000 notifications", 29 Nov 2026 19:06), applications-total-after.png (1116). Generate was used once only.

## Candidates
Role: Recruiter, recruiter.qtech (QTech Solutions)
Posting ID: 19 ("Generated Internship 19")
URL: http://127.0.0.1:8080/recruiter/postings/19/candidates
Candidate count: 32 (last rank; the ranking lists Submitted and Shortlisted applications only)
Filters/page: none; the page has no filters and no pagination
Warm-ups completed: 5 reloads before run 01
Measured recordings collected: 20 (candidates-run-01 to -20), 29 Nov 2026 19:25–20:08 (UTC+3)

## Outbox
Role: Coordinator
URL: http://127.0.0.1:8080/coordinator/outbox
Record count: 1167 before run 02 (30 Nov 2026 15:32) and 1167 after run 20 (30 Nov 2026, after 15:51). Not counted immediately before the re-recorded run 01 (1 Dec 2026 18:31); ⚠ 1167 when checked again on 1 Dec 2026 at about 19:10. Counted in the Console with document.querySelectorAll('table tr:has(td)').length (data rows only; the header row is excluded).
Filters/page: none; one page with all records (no pagination: CoordinatorController.outbox() loads every notification and ignores ?page)
Warm-ups completed: 5 reloads before the runs on 30 Nov, and 5 again before the re-recorded run 01 on 1 Dec
Measured recordings collected: 20 (outbox-run-01 to -20). Runs 02–20: 30 Nov 2026 15:41–15:51; run 01: 1 Dec 2026 18:31 (UTC+3), see Errors or limitations.

## Conditions
CPU: No throttling
Network: No throttling
Browser cache: Enabled
Screenshots: Enabled
Browser zoom/window size: zoom 100%, DPR 1.5. Viewport per run read from each trace (viewport-and-times.txt, times in UTC):
- Candidates: DevTools docked to the right. Runs 01–02 and 06–20: 225 x 876 CSS px. Runs 03–05: 749 x 876 CSS px (the docked DevTools panel width changed during these three runs).
- Outbox: DevTools undocked, Chrome page window maximised. All 20 runs: 1920 x 878 CSS px.
Dataset changes during measurement: none observed. The Outbox count was 1167 before and after runs 02–20. Between sessions, the Portal's scheduler added offer reminder and offer-expired notifications (29–30 Nov); the last pending offers expired on 30 Nov at 15:14, before the Outbox runs.

## Results
Timing analysis and p95: Pending trace verification.
Errors or limitations:
- Candidates runs were recorded with DevTools docked, so the page was much narrower than a desktop view (225 px; 749 px for runs 03–05). Kept with this documentation as agreed with Aisha; the two sizes may need to be analysed separately.
- Outbox run 01 was first recorded at 957 x 876 (before the window was maximised). That trace is kept as outbox-practice-halfwidth-01.json.gz, and run 01 was re-recorded on 1 Dec at 1920 x 878, a day after runs 02–20.
- No run redirected to the login page or showed an error.
- Both lists render every record on one page (no pagination); relevant to PERF-05, to be checked separately.
- All measurements on one laptop; results may differ on other hardware.

## Evidence files
commit.txt, java-version.txt, environment.txt, viewport-and-times.txt, viewport_check.py (prints viewport and start time of each trace),
applications-total-before.png, generate-1000.png, applications-total-after.png, candidates-before-test.png, outbox-before-test.png,
candidates-run-01..20.json.gz, outbox-run-01..20.json.gz, practice traces (not measured): outbox-practice-narrow-01.json.gz, outbox-practice-halfwidth-01.json.gz.

Prepared with AI assistance (Claude) for the step instructions, the README wording and viewport_check.py; all runs, counts and screenshots by Areeg.