"""Forecast when a backlog will be finished, by replaying a team's recent weeks.

Each simulation draws past weeks at random until the backlog is done. Thousands of
simulations give a range of finish dates with a chance attached to each.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
MAX_WEEKS = 104


def weekly_counts(path=ROOT / "data" / "merged_prs.csv"):
    """One row per week, one column per team. Weeks with nothing delivered count as 0."""
    items = pd.read_csv(path, parse_dates=["merged"])
    week = items["merged"] - pd.to_timedelta(items["merged"].dt.dayofweek, unit="D")
    table = items.groupby([week, "team"]).size().unstack(fill_value=0)
    return table.reindex(pd.date_range(table.index.min(), table.index.max(), freq="7D"), fill_value=0)


def simulate(history, backlog, growth=0.0, runs=5000, seed=0, block=1):
    """Weeks needed in each simulation. MAX_WEEKS + 1 means not finished within MAX_WEEKS.

    growth: new items added each week, as a share of the starting backlog.
    block: draw this many consecutive past weeks at a time, so slow spells stay together.
    """
    history = np.asarray(history)
    if backlog <= 0 or len(history) < block or growth < 0:
        raise ValueError("Need a positive backlog, enough history and growth of 0 or more.")
    rng = np.random.default_rng(seed)
    starts = rng.integers(0, len(history) - block + 1, size=(runs, -(-MAX_WEEKS // block)))
    picks = (starts[:, :, None] + np.arange(block)).reshape(runs, -1)[:, :MAX_WEEKS]
    done = history[picks].cumsum(axis=1)
    scope = backlog * (1 + growth * np.arange(1, MAX_WEEKS + 1))
    finished = done >= scope
    return np.where(finished.any(axis=1), finished.argmax(axis=1) + 1, MAX_WEEKS + 1)


def weeks_at(weeks, confidence):
    """Smallest number of weeks that covers this share of simulations."""
    return int(np.quantile(weeks, confidence, method="higher"))


def chance_by(weeks, deadline_weeks):
    return float((weeks <= deadline_weeks).mean())


def safe_backlog(history, deadline_weeks, confidence=0.85, growth=0.0, seed=0, block=1):
    """Largest starting backlog that still finishes by the deadline at this confidence (0 if none)."""
    low, high = 0, int(np.max(history) * deadline_weeks) + 1
    while high - low > 1:
        middle = (low + high) // 2
        ok = chance_by(simulate(history, middle, growth, seed=seed, block=block), deadline_weeks) >= confidence
        low, high = (middle, high) if ok else (low, middle)
    return low
