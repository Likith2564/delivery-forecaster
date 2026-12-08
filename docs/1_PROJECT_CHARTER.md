# Project charter: faster help for unauthorized payments

> **Worked example.** PocketPay, its people and its backlog are fictional. The delivery pace is real: it is the weekly
> pace of the public `plausible/analytics` team from 3 August 2026. Run `python case_study.py` to get every forecast
> number used in these documents.

**Date:** 3 August 2026 | **Sponsor:** Head of Customer Operations | **Status:** Approved with a phased scope

## Why
Customers who report a payment they did not make have no way to follow their claim. They contact support again, and
agents track claims in spreadsheets.

## Goal
Customers can report an unauthorized payment in the app and see its status. Agents work from one queue.

**Success measures**, checked 60 days after release 2. Baselines must be measured before release 1.

| Measure | Target |
|---|---|
| Repeat contacts per claim | 30% lower than baseline |
| Claims with a first response within 1 working day | 90% |
| Claims tracked outside the new queue | 0 |

## Scope
- **In:** report form, claim status page, agent queue, notifications, audit log, weekly report.
- **Out:** changes to refund rules, card disputes, automatic fraud decisions.

## The date problem
The sponsor asked for all **93 items by 27 September** (8 weeks). About 2 new items are expected each week.

| Option | What it means | Forecast |
|---|---|---|
| A. Everything by 27 Sep | Accept the request as it is | **9% chance** |
| B. Everything, later | One release with a new date | 50% by 11 Oct, 85% by 25 Oct |
| **C. Two releases (chosen)** | 81 items by 27 Sep, then the rest | 85% chance for release 1 |

Option C keeps the sponsor's date for the work customers need first. It depends on a frozen scope for release 1:
every new request goes to release 2.

## Milestones

| Milestone | Date | Done when |
|---|---|---|
| Scope of release 1 frozen | 7 Aug | Sponsor signs the 81-item list |
| Agent queue ready for trial | 28 Aug | 5 agents complete test claims |
| Mid-point review | 7 Sep | New forecast shared, go or change decision made |
| Release 1 | 27 Sep | Acceptance tests pass, support team trained |
| Release 2 | 25 Oct | Remaining items accepted |

## Who does what
R = does the work, A = accountable, C = consulted, I = informed.

| Work | Project manager | Sponsor | Engineering lead | Support lead | Compliance |
|---|---|---|---|---|---|
| Plan and forecast | A/R | C | C | I | I |
| Scope changes | R | A | C | C | C |
| Build and test | I | I | A/R | C | C |
| Claim wording and audit log | C | I | R | C | A |
| Agent training | C | I | I | A/R | I |
| Release decision | R | A | C | C | C |

## Change control
1. Anyone can raise a request. The project manager logs it and reruns the forecast.
2. New items go to release 2 by default.
3. The sponsor decides on anything that changes release 1 or moves a date.

## Communication

| What | Who | When |
|---|---|---|
| Stand-up | Delivery team | Daily, 15 minutes |
| Status report | Sponsor and leads | Every Monday |
| Risk review | Leads | Every second Wednesday |
| Escalation | Sponsor | Same day if the chance of hitting a date falls below 50% |
