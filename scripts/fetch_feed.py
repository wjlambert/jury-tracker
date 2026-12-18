"""Download one court's juror group reporting feed and save it as JSON.

Usage: python3 scripts/fetch_feed.py COURT OUT.json

Exits with an error (so the GitHub Actions run shows as failed and GitHub emails
the repository owner) if the feed can't be read or doesn't look like a valid feed.
"""
import json, sys, time, urllib.request

COURTS = {
    "sacramento": "https://services.saccourt.ca.gov/web-content-manager-api/api/Jury/GetGroupReportingStatus",
}

court, out = sys.argv[1], sys.argv[2]
url = COURTS[court]
req = urllib.request.Request(url, headers={
    "User-Agent": "jury-tracker/1.0 (+https://github.com/wjlambert/jury-tracker; public-interest juror statistics)",
    "Accept": "application/json",
})

last = None
for attempt in range(3):
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            data = json.loads(r.read().decode("utf-8"))
        if not data.get("serviceBeginDate") or not data.get("instructions"):
            raise ValueError("feed is missing serviceBeginDate or instructions")
        json.dump(data, open(out, "w"))
        print(f"{court}: week {data['serviceBeginDate']}, court updated {data.get('modifiedDate')}, {len(data['instructions'])} rows")
        sys.exit(0)
    except Exception as e:
        last = e
        print(f"attempt {attempt + 1} failed: {e}", file=sys.stderr)
        time.sleep(20)
sys.exit(f"could not read the {court} feed: {last}")
