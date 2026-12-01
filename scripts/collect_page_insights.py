#!/usr/bin/env python3
"""Collect NHIP TIN 24H Page insights (read-only) and append one JSON line
to data/page_insights_weekly.jsonl.

Usage:
    python3 scripts/collect_page_insights.py --page-id PAGE_ID [--time-range LAST_28D]

- Calls /opt/hatch/bin/facebook-cli (stdlib subprocess only).
- One run = one JSONL record with timestamp Asia/Ho_Chi_Minh.
- Never publishes, messages, or changes anything on the Page.
- Metric note: facebook-cli returns "value": null with
  availability="available" and rendered_text "0" / "0 vs 0 in prior period"
  for a brand-new Page. The stored "value" is the number parsed from the
  leading integer of rendered_text; the raw "raw_value" and "rendered_text"
  are kept alongside so nothing is hidden.
"""

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

SKILL_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = SKILL_DIR / "data"
JSONL_PATH = DATA_DIR / "page_insights_weekly.jsonl"
FACEBOOK_CLI = "/opt/hatch/bin/facebook-cli"
TZ = ZoneInfo("Asia/Ho_Chi_Minh")

METRICS = [
    "follower_count",
    "views",
    "unique_viewers",
    "engagement_including_clicks",
    "profile_visits",
    "new_followers",
    "unfollowers",
]

POST_FIELDS = "views,unique_viewers,engagements,engagements_including_clicks,clicks,link_clicks,saves"


def run_cli(args):
    result = subprocess.run(
        [FACEBOOK_CLI, *args],
        capture_output=True,
        text=True,
        timeout=120,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"facebook-cli {' '.join(args)} failed (exit {result.returncode}): "
            f"{result.stderr.strip() or result.stdout.strip()}"
        )
    return json.loads(result.stdout)


def parse_value(metric):
    """Return (value, raw_value). raw_value is the API's own field (may be
    null); value is the number read from rendered_text's leading integer."""
    raw = metric.get("value")
    if isinstance(raw, (int, float)):
        return raw, raw
    rendered = metric.get("rendered_text") or ""
    match = re.match(r"\s*(-?\d+)", rendered)
    if match:
        return int(match.group(1)), raw
    return None, raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--page-id", required=True)
    parser.add_argument("--time-range", default="LAST_28D",
                        choices=["LAST_7D", "LAST_14D", "LAST_28D", "LAST_90D"])
    args = parser.parse_args()

    now = datetime.now(TZ)

    insights = run_cli([
        "pages", "account-insights",
        "--page-id", args.page_id,
        "--time-range", args.time_range,
        "--metrics", ",".join(METRICS),
    ])
    posts = run_cli([
        "pages", "posts", "list",
        "--page-id", args.page_id,
        "--time-range", args.time_range,
        "--fields", POST_FIELDS,
        "--limit", "10",
    ])

    metrics = {}
    for m in insights.get("results", [{}])[0].get("metrics", []):
        value, raw = parse_value(m)
        metrics[m.get("field")] = {
            "value": value,
            "raw_value": raw,
            "rendered_text": m.get("rendered_text"),
            "availability": m.get("availability"),
            "period": m.get("period"),
        }
    for name in METRICS:
        if name not in metrics:
            metrics[name] = {
                "value": None,
                "raw_value": None,
                "rendered_text": None,
                "availability": "not_returned",
                "period": None,
                "note": "Metric was requested but not returned by facebook-cli; "
                        "value unknown, NOT zero.",
            }

    record = {
        "collected_at": now.isoformat(timespec="seconds"),
        "collected_at_tz": "Asia/Ho_Chi_Minh",
        "page_id": args.page_id,
        "page_name": "NHỊP TIN 24H",
        "time_range": args.time_range,
        "insights_time_range": insights.get("insights_time_range"),
        "insights_as_of": insights.get("as_of"),
        "metrics": metrics,
        "field_failures": insights.get("field_failures", []),
        "item_failures": insights.get("item_failures", []),
        "published_posts_count": len(posts.get("results", [])),
        "posts_as_of": posts.get("as_of"),
        "posts_cursor": posts.get("cursor"),
        "source": "facebook-cli pages account-insights + pages posts list (read-only)",
    }

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(JSONL_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

    print(json.dumps(record, ensure_ascii=False, indent=2))
    print(f"Appended 1 record to {JSONL_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
