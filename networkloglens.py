"""Pair timestamped link state changes into observed outage intervals."""
from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

EVENT = re.compile(
    r"^(?P<stamp>\S+)\s+(?P<host>\S+)\s+"
    r"(?:%LINK-\d+-UPDOWN:\s+)?Interface\s+(?P<port>[^,\s]+),?\s+"
    r"(?:changed state to|is)\s+(?P<state>up|down)\s*$", re.I
)


def parse(line):
    match = EVENT.fullmatch(line.strip())
    if not match:
        return None
    stamp, host, port, state = match.groups()
    try:
        when = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        if when.tzinfo is None:
            return None
        return when.astimezone(timezone.utc), host, port, state.lower()
    except (ValueError, OverflowError):
        return None


def analyze(lines):
    events, skipped = [], []
    for n, line in enumerate(lines, 1):
        if not line.strip():
            continue
        event = parse(line)
        if event is None:
            skipped.append(n)
        else:
            events.append(event)
    open_links = {}
    intervals = []
    duplicates = unmatched = 0
    for stamp, host, port, state in sorted(events, key=lambda e: e[0]):
        key = (host, port)
        if state == "down":
            if key in open_links:
                duplicates += 1
                continue
            entry = dict(host=host, port=port, start=stamp.isoformat(), end=None, seconds=None)
            intervals.append(entry)
            open_links[key] = (stamp, entry)
        elif key in open_links:
            start, entry = open_links.pop(key)
            entry.update(end=stamp.isoformat(), seconds=(stamp - start).total_seconds())
        else:
            unmatched += 1
    return dict(events=len(events), skipped_lines=skipped, repeated_down=duplicates,
                unmatched_up=unmatched, intervals=intervals)


def render(result):
    rows = [f"{result['events']} events | {len(result['skipped_lines'])} skipped | "
            f"{result['repeated_down']} repeated down | {result['unmatched_up']} unmatched up"]
    for row in result["intervals"]:
        end = row["end"] or "no recovery observed"
        seconds = "" if row["seconds"] is None else f" ({row['seconds']} s)"
        rows.append(f"{row['host']} {row['port']}  {row['start']} -> {end}{seconds}")
    if result["skipped_lines"]:
        rows.append("Skipped line numbers: " + ", ".join(map(str, result["skipped_lines"])))
    return "\n".join(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--strict", action="store_true", help="Exit 1 for skipped lines or no events")
    args = parser.parse_args()
    try:
        with args.log.open(encoding="utf-8-sig") as stream:
            result = analyze(stream)
        print(json.dumps(result, indent=2) if args.json else render(result))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    return int(args.strict and (not result["events"] or bool(result["skipped_lines"])))


if __name__ == "__main__":
    raise SystemExit(main())
