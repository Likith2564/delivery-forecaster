# Delivery Forecaster

**Will we hit the date, and what should we change if not?** A planning tool for project managers, tested against what
six real software teams went on to deliver.

Most plans divide the work by the average pace. In my test, plans made that way finished on time **61%** of the time.
Dates set at 85% confidence held **83%** of the time.

## What it does
- Gives the chance of hitting a deadline, an even-odds date and a date that is safe to commit to.
- When the plan does not fit, says how far to move the date or how much scope to cut.
- Allows for new work being added each week.
- Warns when forecasts for a team have been unreliable in the past.

## The project management side
A worked example takes one fictional project from start to finish, using a real team's weekly pace:

1. [Charter](docs/1_PROJECT_CHARTER.md): a 9% chance of meeting the requested date, so the work is split into two releases
2. [Risk register](docs/2_RISK_REGISTER.md)
3. [Week 5 status report](docs/3_STATUS_REPORT_WEEK_5.md): off track, with a change request for the sponsor to decide
4. [Closeout](docs/4_CLOSEOUT.md): what happened, including where the forecast was wrong

## How it works
1. Collect every merged pull request from six public GitHub teams: 18,594 items over 99 weeks. Bots are left out.
2. Draw weeks at random from the team's last 12 until the backlog is done. Repeat 5,000 times.
3. Read off the dates: half of the runs finish by the even-odds date, 85% by the commit date.

## Can it be trusted?
I replayed 66 past forecasts. Each one saw only earlier weeks. Settings were chosen on an earlier period and then scored
once on a later one (forecasts starting 16 March to 3 August 2026). Each backlog was six weeks of work at the recent pace.

| Team | Average-pace plan on time | 85% date held |
|---|---|---|
| growthbook | 91% | 100% |
| lightdash | 100% | 100% |
| umami | 64% | 100% |
| openpanel | 55% | 73% |
| plausible | 36% | 64% |
| openreplay | 18% | 64% |
| **All** | **61%** | **83%** |

**The overall 83% hides a split.** The dates were too cautious for three teams and too optimistic for the other three.
The method assumes the next weeks will look like the last 12, so it misses when a team speeds up or slows down.

Other limits:
- The safer dates are also later: 8.2 weeks on average, against 6.5 weeks actually needed.
- There are only 11 forecasts per team, and they overlap. Read the rates as rough.
- A merged pull request is not a standard unit of work. The forecast fits only if planned items are like recent ones.
- Open source teams may not behave like a team inside a company.

## Run it
```
pip install -r requirements.txt
streamlit run app.py
```
`python backtest.py` repeats the replay and `python case_study.py` prints the worked example. `python fetch_data.py`
downloads fresh data and needs the GitHub CLI, signed in. Tests: `pip install pytest`, then `python -m pytest`.

## Data
Merge dates from the public GitHub API for growthbook, lightdash, umami, plausible, openpanel and openreplay. No names,
titles or code are stored. This project is not connected to those teams, and delivery counts do not measure how good a
team is.
