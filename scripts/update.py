"""Merge one reading of the court feed into snapshots.json.

Usage: python3 update.py RAW_FEED.json SNAPSHOTS.json OUT_SNAPSHOTS.json OUT_META.json [ISO_UTC_TIME] [COURT]

COURT defaults to "sacramento". Every stored reading carries a "court" field;
readings stored before the field existed are tagged "sacramento" on the next run.

RAW_FEED.json  : the JSON text from
                 https://services.saccourt.ca.gov/web-content-manager-api/api/Jury/GetGroupReportingStatus
SNAPSHOTS.json : the tracker's current data/snapshots.json (may be missing or empty)
Writes the merged snapshots (one record per line) and meta.json, and prints CHANGED or UNCHANGED.
A reading identical to the newest stored one for the same week is not stored again;
only meta.json's lastChecked moves.
"""
import json, re, sys, html, datetime, os

raw_p, snap_p, out_p, meta_p = sys.argv[1:5]
now = sys.argv[5] if len(sys.argv) > 5 and sys.argv[5] else datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

court = sys.argv[6] if len(sys.argv) > 6 else "sacramento"
feed = json.load(open(raw_p))

def clean(t):
    t = re.sub(r"<[^>]+>", "", t or "")
    return re.sub(r"\s+", " ", html.unescape(t)).strip()

rows = []
for r in feed.get("instructions") or []:
    groups = [int(x) for x in re.findall(r"\d+", r.get("groupNumbers") or "")]
    if not groups:
        continue
    rows.append({"g": groups, "s": r.get("reportingStatusId"), "tm": r.get("reportingTimeId"),
                 "d": r.get("reportingDate"), "i": clean(r.get("instructions"))})

rec = {"court": court, "t": now, "week": feed.get("serviceBeginDate"), "mod": feed.get("modifiedDate"), "rows": rows}

snaps = []
if os.path.exists(snap_p) and os.path.getsize(snap_p) > 0:
    snaps = json.load(open(snap_p))
for s in snaps:
    s.setdefault("court", "sacramento")

last = next((s for s in reversed(snaps) if s["court"] == court and s["week"] == rec["week"]), None)
changed = not (last and last["rows"] == rec["rows"] and last["mod"] == rec["mod"])
if changed and rows:
    snaps.append(rec)

with open(out_p, "w") as f:
    f.write("[\n" + ",\n".join(json.dumps(s, separators=(",", ":")) for s in snaps) + "\n]\n")
json.dump({"court": court, "lastChecked": now, "lastWeek": rec["week"], "lastModified": rec["mod"],
           "snapshots": len(snaps)}, open(meta_p, "w"))
print("CHANGED" if (changed and rows) else "UNCHANGED", len(snaps))
