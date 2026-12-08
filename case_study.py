"""Every forecast number used in the worked example in docs/. Usage: python case_study.py

The project is fictional. The weekly pace is the real pace of plausible/analytics from 3 Aug 2026.
Each forecast uses only the 12 weeks before its date.
"""
import json
from datetime import date, timedelta

import numpy as np

from forecast import ROOT, chance_by, safe_backlog, simulate, weekly_counts, weeks_at

TEAM, START, WINDOW = "plausible/analytics", date(2026, 8, 3), 12
REQUESTED, NEW_PER_WEEK, DEADLINE, REVIEW = 93, 2, 8, 5


def end_of(week):
    return str(START + timedelta(weeks=week, days=-1))


def first_week(delivered, scope):
    return int(np.flatnonzero(delivered.cumsum() >= scope)[0]) + 1


def build():
    series = weekly_counts()[TEAM]
    at = series.index.get_loc(str(START))
    pace = series.to_numpy()
    before, after = pace[at - WINDOW:at], pace[at:]

    whole = simulate(before, REQUESTED, NEW_PER_WEEK / REQUESTED)
    release_1 = safe_backlog(before, DEADLINE)

    # Week 5 review: release 1 is frozen, so only the undelivered part is forecast again.
    done = int(after[:REVIEW].sum())
    left, weeks_left = release_1 - done, DEADLINE - REVIEW
    latest = pace[at + REVIEW - WINDOW:at + REVIEW]
    again = simulate(latest, left)
    keep = safe_backlog(latest, weeks_left)
    total_left = REQUESTED + NEW_PER_WEEK * REVIEW - done
    whole_again = simulate(latest, total_left, NEW_PER_WEEK / total_left)

    weeks = np.arange(1, len(after) + 1)
    return {
        "pace_before": before.tolist(), "pace_after": after[:12].tolist(),
        "start": {"chance_all_by_deadline": chance_by(whole, DEADLINE), "deadline": end_of(DEADLINE),
                  "all_p50": end_of(weeks_at(whole, 0.5)), "all_p85": end_of(weeks_at(whole, 0.85)),
                  "release_1_items": release_1},
        "review": {"date": end_of(REVIEW), "done": done, "release_1_left": left,
                   "release_1_chance": chance_by(again, weeks_left),
                   "release_1_p85": end_of(REVIEW + weeks_at(again, 0.85)),
                   "items_that_fit": keep, "items_to_move": left - keep,
                   "all_left": total_left, "all_p50": end_of(REVIEW + weeks_at(whole_again, 0.5)),
                   "all_p85": end_of(REVIEW + weeks_at(whole_again, 0.85))},
        "actual": {"reduced_release_1": end_of(first_week(after, done + keep)),
                   "original_release_1": end_of(first_week(after, release_1)),
                   "all": end_of(first_week(after, REQUESTED + NEW_PER_WEEK * weeks))},
    }


if __name__ == "__main__":
    result = build()
    (ROOT / "output").mkdir(exist_ok=True)
    (ROOT / "output" / "case_study.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(json.dumps(result, indent=1))
