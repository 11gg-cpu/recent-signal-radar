#!/usr/bin/env python3
"""Validate, score, and summarize a recent-signal evidence ledger."""
from __future__ import annotations
import argparse, json, math
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlparse

SOURCE_WEIGHT = {"official": 1.0, "data": .95, "repository": .9, "independent": .8, "community": .65, "social": .55}

def parse_day(value: str) -> date:
    return datetime.strptime(value, "%Y-%m-%d").date()

def score(item: dict, today: date) -> float:
    age = max(0, (today - parse_day(item["date"])).days)
    recency = max(0.0, 1 - age / 90)
    relevance = min(5, max(1, float(item.get("relevance", 3)))) / 5
    credibility = SOURCE_WEIGHT.get(str(item.get("source_type", "community")).lower(), .5)
    engagement = math.log1p(max(0, float(item.get("engagement", 0)))) / math.log(10001)
    diversity = 1.0 if item.get("independent_confirmation") else .45
    return round(100 * (.30*recency + .30*relevance + .20*credibility + .10*min(1, engagement) + .10*diversity), 1)

def validate(items: list[dict]) -> list[str]:
    errors = []
    for index, item in enumerate(items, 1):
        for key in ("title", "url", "date", "source_type", "claim"):
            if not item.get(key): errors.append(f"item {index}: missing {key}")
        try: parse_day(str(item.get("date", "")))
        except ValueError: errors.append(f"item {index}: date must be YYYY-MM-DD")
        parsed = urlparse(str(item.get("url", "")))
        if parsed.scheme not in {"http", "https"} or not parsed.netloc: errors.append(f"item {index}: invalid http(s) URL")
    return errors

def markdown(items: list[dict]) -> str:
    rows = ["# Signal Triage", "", "| Score | Date | Type | Signal |", "|---:|---|---|---|"]
    for item in items:
        title = str(item["title"]).replace("|", "\\|")
        rows.append(f'| {item["score"]:.1f} | {item["date"]} | {item["source_type"]} | [{title}]({item["url"]}) |')
    return "\n".join(rows + ["", "> Scores prioritize review; they do not replace source judgment.", ""])

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("ledger", type=Path); parser.add_argument("--today", default=date.today().isoformat())
    parser.add_argument("--output", type=Path); parser.add_argument("--json-output", type=Path)
    args = parser.parse_args(); data = json.loads(args.ledger.read_text(encoding="utf-8"))
    items = data.get("signals", data) if isinstance(data, dict) else data
    if not isinstance(items, list): raise SystemExit("ledger must be a list or an object with a signals list")
    errors = validate(items)
    if errors: raise SystemExit("\n".join(errors))
    ranked = sorted(({**x, "score": score(x, parse_day(args.today))} for x in items), key=lambda x: x["score"], reverse=True)
    report = markdown(ranked)
    if args.output: args.output.write_text(report, encoding="utf-8")
    else: print(report)
    if args.json_output: args.json_output.write_text(json.dumps(ranked, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    return 0

if __name__ == "__main__": raise SystemExit(main())
