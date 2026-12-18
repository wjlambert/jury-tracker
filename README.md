# Jury tracker

An unofficial, non-commercial public record of which standby juror groups California superior courts call in each week, so people who get a summons can see how likely their group is to be called. It currently tracks the **Sacramento Superior Court**. More courts are planned.

The site is a single static page served by GitHub Pages. All the data is in this repository, open for anyone to check.

## How it works

| Part | What it does |
|---|---|
| Claude scheduled task | Runs on weekdays just after the court posts updates (about 11:07 a.m. and 5:07 p.m. Pacific): reads the court feed, runs `scripts/update.py` and commits the result to `data/`. |
| `.github/workflows/update.yml` | The same update on GitHub's own machines, manual only: the Sacramento court doesn't answer GitHub's machines (tested Dec 18, 2026). Use it to test other courts. |
| `scripts/fetch_feed.py` | Downloads a court's public group reporting feed. Court feed addresses are listed in `COURTS`. |
| `scripts/update.py` | Adds the reading to `data/snapshots.json` unless it's identical to the last stored reading for that court and week, then updates `data/meta.json`. |
| `data/snapshots.json` | The full history: one reading per line, tagged with `court`, the time it was read (`t`, UTC), the service week, the court's own "last updated" date, and every group row (`g` group numbers, `s` court status code, `tm` court time code, `d` report date, `i` the court's instruction text). |
| `data/holidays.json` | Court holidays, used to flag holiday weeks. Add each new year's list from the court's holiday page. |
| `index.html` | The website. It reads the data files in the browser and works out all the statistics. |

## How the statistics are worked out

- A group counts as **called** if the court ever told it to report that week, **released** if it was told its service is complete, and **pending** until the court decides.
- Sacramento's group numbers start with a different digit each week (110s, 210s, 310s…), so groups are compared by their last two digits, their place in the call order (10 = first, 44 = last).
- A **holiday week** is a service week with a court holiday on any weekday.

## Data source

Sacramento: the court's Juror Reporting Instructions page, https://services.saccourt.ca.gov/PublicCourtApplications/Jury/GroupReportingStatus/

This project isn't affiliated with any court. Always follow the instructions on your court's own page.
