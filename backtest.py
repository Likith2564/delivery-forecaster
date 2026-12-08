"""Would these forecasts have been right? Replay the past and compare with what happened.

Usage: python backtest.py

From each past week, only earlier weeks are used to forecast a backlog. The backlog is what the
team would finish in 6 weeks at its recent average pace. Settings are chosen on the first part of
the timeline and scored once on the later part.
"""
import json

import numpy as np

from forecast import ROOT, simulate, weekly_counts, weeks_at

PLAN_WEEKS, FOLLOW_UP, STEP = 6, 16, 2
OPTIONS = [(window, block) for window in (8, 12, 26) for block in (1, 4)]
TARGET = 0.85


def replay(series, origins, window, block):
    rows = []
    for t in origins:
        past, future = series[t - window:t], series[t:t + FOLLOW_UP]
        backlog = int(round(past.mean() * PLAN_WEEKS))
        if backlog < 1:
            continue
        reached = np.flatnonzero(future.cumsum() >= backlog)
        actual = int(reached[0]) + 1 if len(reached) else FOLLOW_UP + 1
        weeks = simulate(past, backlog, runs=2000, seed=t, block=block)
        rows.append((actual, weeks_at(weeks, 0.5), weeks_at(weeks, TARGET)))
    return rows


def hit_rates(rows):
    actual, p50, p85 = np.array(rows).T
    return {"forecasts": len(rows), "average_plan": float((actual <= PLAN_WEEKS).mean()),
            "p50": float((actual <= p50).mean()), "p85": float((actual <= p85).mean()),
            "p85_weeks": float(p85.mean()), "actual_weeks": float(np.minimum(actual, FOLLOW_UP + 1).mean())}


def main():
    table = weekly_counts()
    first, last = max(w for w, _ in OPTIONS), len(table) - FOLLOW_UP
    middle = (first + last) // 2
    # Leave a gap so no outcome used for choosing settings overlaps the scoring period.
    tune, score = range(first, middle - FOLLOW_UP // 2, STEP), range(middle + FOLLOW_UP // 2, last + 1, STEP)
    tuning = {}
    for window, block in OPTIONS:
        rows = [r for team in table for r in replay(table[team].to_numpy(), tune, window, block)]
        tuning[f"{window} weeks, blocks of {block}"] = hit_rates(rows)
    # Closest to 85% wins. Ties go to the shorter forecast.
    best = min(OPTIONS, key=lambda o: (round(abs(tuning[f"{o[0]} weeks, blocks of {o[1]}"]["p85"] - TARGET), 2),
                                       tuning[f"{o[0]} weeks, blocks of {o[1]}"]["p85_weeks"]))
    teams = {team: replay(table[team].to_numpy(), score, *best) for team in table}
    result = {"window": best[0], "block": best[1], "tuning": tuning,
              "score_period": [str(table.index[score[0]].date()), str(table.index[score[-1]].date())],
              "all": hit_rates([r for rows in teams.values() for r in rows]),
              "teams": {team: hit_rates(rows) for team, rows in teams.items()}}
    (ROOT / "output").mkdir(exist_ok=True)
    (ROOT / "output" / "backtest.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
