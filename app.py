"""Delivery planning dashboard. Usage: streamlit run app.py"""
import json
from datetime import timedelta

import altair as alt
import pandas as pd
import streamlit as st

from forecast import MAX_WEEKS, ROOT, chance_by, safe_backlog, simulate, weekly_counts, weeks_at

BLUE = "#2a78d6"
st.set_page_config(page_title="Delivery Forecaster", layout="wide")


@st.cache_data
def load():
    return weekly_counts(), json.loads((ROOT / "output" / "backtest.json").read_text(encoding="utf-8"))


table, test = load()
window, block = test["window"], test["block"]
# Smaller figures so full dates fit in four columns.
st.html("<style>[data-testid=stMetricValue] {font-size: 1.5rem}</style>")
st.title("Delivery Forecaster")
st.caption("Will we hit the date? Forecasts from real weekly delivery by public software teams on GitHub.")
plan, proof = st.tabs(["Plan a release", "Can I trust it?"])

with plan:
    a, b, c, d = st.columns(4)
    team = a.selectbox("Team", list(table.columns))
    history = table[team].to_numpy()[-window:]
    start = (table.index[-1] + timedelta(days=7)).date()
    backlog = b.number_input("Items to deliver", 1, 5000, max(1, round(history.mean() * 8)), key=f"items-{team}")
    deadline = c.date_input("Deadline", start + timedelta(weeks=8, days=-1), min_value=start + timedelta(days=6),
                            max_value=start + timedelta(weeks=52))
    growth = d.slider("New items added per week", 0, 10, 2, format="%d%%",
                      help="Share of the starting backlog. Plans rarely stay the same size.") / 100
    deadline_weeks = ((deadline - start).days + 1) // 7
    weeks = simulate(history, backlog, growth, block=block)
    chance = chance_by(weeks, deadline_weeks)

    def when(confidence):
        n = weeks_at(weeks, confidence)
        return f"{start + timedelta(weeks=n, days=-1):%d %b %Y}" if n <= MAX_WEEKS else "Over 2 years"

    status = "On track" if chance >= 0.85 else "At risk" if chance >= 0.5 else "Off track"
    for column, label, value, tip in zip(
            st.columns(4), ("Status", "Chance of hitting date", "Even-odds date", "Date to commit to"),
            (status, f"{chance:.0%}", when(0.5), when(0.85)),
            ("On track: 85% or more. At risk: 50% to 84%. Off track: under 50%.", "Share of simulations done in time.",
             "Half of simulations finish by this date.", "85% of simulations finish by this date.")):
        column.metric(label, value, help=tip)

    if chance < 0.85:
        fit = safe_backlog(history, deadline_weeks, growth=growth, block=block)
        st.warning(f"To be 85% confident, either move the date to **{when(0.85)}** or start with about "
                   f"**{fit} items** instead of {backlog}.")
    else:
        st.success("The plan fits the team's recent pace. Keep watching for new scope.")

    record = test["teams"][team]
    if record["p85"] < 0.8:
        st.info(f"Add a buffer for this team. In the replay, its 85% dates held only {record['p85']:.0%} of the time "
                f"({record['forecasts']} overlapping forecasts).")

    horizon = min(MAX_WEEKS, max(deadline_weeks, weeks_at(weeks, 0.95)) + 2)
    curve = pd.DataFrame({"date": [pd.Timestamp(start) + timedelta(weeks=w, days=-1) for w in range(1, horizon + 1)],
                          "chance": [chance_by(weeks, w) for w in range(1, horizon + 1)]})
    st.subheader("Chance of being finished by each date")
    line = alt.Chart(curve).mark_line(color=BLUE, strokeWidth=2, point=alt.OverlayMarkDef(color=BLUE, size=50)).encode(
        x=alt.X("date:T", title=None), y=alt.Y("chance:Q", title="Chance finished", axis=alt.Axis(format="%"),
                                              scale=alt.Scale(domain=[0, 1])),
        tooltip=[alt.Tooltip("date:T", title="By"), alt.Tooltip("chance:Q", title="Chance", format=".0%")])
    rule = alt.Chart(pd.DataFrame({"date": [pd.Timestamp(deadline)], "label": ["Deadline"]})).encode(x="date:T")
    st.altair_chart((line + rule.mark_rule(color="#898781", strokeDash=[4, 4])
                     + rule.mark_text(align="left", dx=5, y=8, color="#898781").encode(text="label")), width="stretch")

    st.subheader("Recent weekly delivery")
    recent = pd.DataFrame({"week": table.index[-window:].strftime("%d %b"), "items": history})
    st.altair_chart(alt.Chart(recent).mark_bar(color=BLUE, cornerRadiusEnd=4, size=18).encode(
        x=alt.X("week:N", title="Week starting", sort=None, axis=alt.Axis(labelAngle=0)), y=alt.Y("items:Q", title="Items merged"),
        tooltip=[alt.Tooltip("week:N", title="Week of"), alt.Tooltip("items:Q", title="Items")]).properties(height=220),
        width="stretch")
    st.caption("An item is one merged pull request. Items differ in size, so this works only when the planned work "
               "is similar to recent work.")

with proof:
    overall = test["all"]
    st.write(f"I replayed {overall['forecasts']} past forecasts across {len(test['teams'])} teams, using only what was "
             "known at the time, and checked what really happened.")
    for column, label, key in zip(st.columns(3), ("Average-pace plan", "Even-odds date", "85% date"),
                                  ("average_plan", "p50", "p85")):
        column.metric(f"{label}: finished in time", f"{overall[key]:.0%}")
    st.dataframe([{"Team": t, "Forecasts": r["forecasts"], "Average-pace plan": f"{r['average_plan']:.0%}",
                   "85% date": f"{r['p85']:.0%}"} for t, r in test["teams"].items()], hide_index=True, width="stretch")
    st.info("The overall rate hides a split. The 85% date was too cautious for some teams and too optimistic for "
            "others, so check the team's own row before making a promise.")
    st.caption("Forecasts two weeks apart overlap, so they are not independent tests. Treat these as rough rates.")
