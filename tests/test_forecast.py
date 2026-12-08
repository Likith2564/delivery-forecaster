import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from backtest import replay  # noqa: E402
from forecast import MAX_WEEKS, chance_by, safe_backlog, simulate, weekly_counts, weeks_at  # noqa: E402


def test_steady_team_has_one_answer():
    weeks = simulate([5] * 12, 20)
    assert set(weeks) == {4}
    assert (chance_by(weeks, 3), chance_by(weeks, 4)) == (0, 1)


def test_growth_delays_and_can_prevent_finishing():
    assert set(simulate([5] * 12, 20, growth=0.05)) == {5}  # 5 weeks: 25 done, 25 in scope
    assert set(simulate([1] * 12, 20, growth=0.10)) == {MAX_WEEKS + 1}


def test_matches_exact_probability():
    # Each week delivers 0 or 1 with equal odds. Finishing 2 items within 3 weeks: 4 of 8 outcomes.
    assert chance_by(simulate([0, 1], 2, runs=40000), 3) == pytest.approx(0.5, abs=0.01)


def test_blocks_keep_slow_spells_together():
    history = [0] * 6 + [10] * 6
    spread = lambda block: np.std(simulate(history, 40, block=block))
    assert spread(4) > spread(1)


def test_confidence_level_is_reached():
    weeks = simulate([1, 3, 8, 2, 5], 30)
    n = weeks_at(weeks, 0.85)
    assert chance_by(weeks, n) >= 0.85 > chance_by(weeks, n - 1)


def test_safe_backlog_is_the_limit():
    history = [1, 3, 8, 2, 5]
    n = safe_backlog(history, 8)
    assert chance_by(simulate(history, n), 8) >= 0.85 > chance_by(simulate(history, n + 1), 8)
    assert safe_backlog([0, 0, 0], 8) == 0


def test_empty_weeks_count_as_zero(tmp_path):
    path = tmp_path / "x.csv"
    path.write_text("team,number,opened,merged\na,1,2026-01-01,2026-01-05\na,2,2026-01-01,2026-01-25\n")
    assert weekly_counts(path)["a"].tolist() == [1, 0, 1]  # Sunday belongs to the week that began on Monday


def test_replay_never_sees_the_future():
    past = np.array([4] * 12)
    good, bad = (replay(np.concatenate([past, [f] * 16]), [12], 12, 1)[0] for f in (8, 0))
    assert good[1:] == bad[1:] == (6, 6)
    assert (good[0], bad[0]) == (3, 17)


@pytest.mark.parametrize("args", [([1, 2], 0), ([], 5), ([1, 2], 5, -0.1)])
def test_bad_input_is_rejected(args):
    with pytest.raises(ValueError):
        simulate(*args)


def test_worked_example_matches_the_documents():
    from case_study import build
    result = build()
    start, review, actual = result["start"], result["review"], result["actual"]
    assert (round(start["chance_all_by_deadline"], 2), start["release_1_items"]) == (0.09, 81)
    assert (start["all_p50"], start["all_p85"]) == ("2026-10-11", "2026-10-25")
    assert (review["done"], review["release_1_left"], review["items_to_move"]) == (40, 41, 20)
    assert (round(review["release_1_chance"], 2), review["release_1_p85"]) == (0.02, "2026-10-18")
    assert (review["all_p50"], review["all_p85"]) == ("2026-11-08", "2026-11-22")
    assert actual == {"reduced_release_1": "2026-09-13", "original_release_1": "2026-09-27", "all": "2026-10-11"}
