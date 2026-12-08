#!/usr/bin/env python3
"""순천하늘향기교회 목회일정 — 공개 구글 캘린더(ICS) → data/ministry-calendar.json

API 키 없이 공개 캘린더의 ICS 피드를 읽어, 홈페이지가 바로 읽을 수 있는 JSON 으로 저장한다.
GitHub Actions(.github/workflows/ministry-calendar.yml)가 20분마다 실행한다.

사용법:
    python3 scripts/calendar_to_json.py            # 내려받아 저장
    python3 scripts/calendar_to_json.py --file x.ics
"""
import json
import re
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

CAL_ID = "9ff416c82779492bf50700081da7dce7813c9351668c2d3529ed6fef96018df3@group.calendar.google.com"
FEED = "https://calendar.google.com/calendar/ical/" + urllib.parse.quote(CAL_ID, safe="") + "/public/basic.ics"
OUT = "data/ministry-calendar.json"
KST = timezone(timedelta(hours=9))
DAYS = 150


def unfold(text):
    return text.replace("\r\n", "\n").replace("\r", "\n").replace("\n ", "").replace("\n\t", "")


def unescape(v):
    return (v.replace("\\n", "\n").replace("\\N", "\n")
             .replace("\\,", ",").replace("\\;", ";").replace("\\\\", "\\"))


def parse_time(head, val):
    """(datetime, all_day) 또는 None"""
    val = val.strip()
    if "VALUE=DATE" in head or re.fullmatch(r"\d{8}", val):
        return datetime.strptime(val, "%Y%m%d").replace(tzinfo=KST), True
    m = re.fullmatch(r"(\d{4})(\d{2})(\d{2})T(\d{2})(\d{2})(\d{2})(Z?)", val)
    if not m:
        return None
    dt = datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)),
                  int(m.group(4)), int(m.group(5)), int(m.group(6)),
                  tzinfo=timezone.utc if m.group(7) == "Z" else KST)
    return dt.astimezone(KST), False


def parse_ics(text, days=DAYS):
    now = datetime.now(KST)
    limit = now + timedelta(days=days)
    events, cur = [], None
    for line in unfold(text).split("\n"):
        if line == "BEGIN:VEVENT":
            cur = {}
            continue
        if line == "END:VEVENT":
            if cur:
                events.append(cur)
            cur = None
            continue
        if cur is None or ":" not in line:
            continue
        head, val = line.split(":", 1)
        head_u = head.upper()
        if head_u.startswith("DTSTART"):
            cur["start"] = parse_time(head_u, val)
        elif head_u.startswith("DTEND"):
            cur["end"] = parse_time(head_u, val)
        elif head_u == "SUMMARY":
            cur["summary"] = unescape(val)
        elif head_u == "LOCATION":
            cur["location"] = unescape(val)
        elif head_u == "DESCRIPTION":
            cur["description"] = unescape(val)
        elif head_u == "UID":
            cur["uid"] = val
        elif head_u == "STATUS":
            cur["status"] = val.upper()

    out = []
    for ev in events:
        if ev.get("status") == "CANCELLED" or not ev.get("start"):
            continue
        start, all_day = ev["start"]
        if ev.get("end"):
            end, _ = ev["end"]
        else:
            end = start + timedelta(days=1) if all_day else start
        if end < now or start > limit:
            continue
        out.append({
            "id": ev.get("uid", ""),
            "title": ev.get("summary", ""),
            "start": start.date().isoformat() if all_day else start.isoformat(),
            "end": end.date().isoformat() if all_day else end.isoformat(),
            "allDay": all_day,
            "location": ev.get("location", ""),
            "description": ev.get("description", "").strip().split("\n")[0][:200],
        })
    out.sort(key=lambda e: e["start"])
    return out[:60]


def main():
    if "--file" in sys.argv:
        text = open(sys.argv[sys.argv.index("--file") + 1], encoding="utf-8").read()
    else:
        req = urllib.request.Request(FEED, headers={"User-Agent": "schfch.kr calendar sync"})
        with urllib.request.urlopen(req, timeout=30) as r:
            text = r.read().decode("utf-8")

    events = parse_ics(text)
    updated = datetime.now(KST).strftime("%Y-%m-%d %H:%M")
    try:  # 일정이 그대로면 갱신 시각도 그대로 둔다(불필요한 커밋 방지)
        prev = json.load(open(OUT, encoding="utf-8"))
        if prev.get("events") == events:
            updated = prev.get("updated", updated)
    except Exception:
        pass

    payload = {
        "ok": True,
        "calendar": "순천하늘향기교회 목회일정",
        "calendarId": CAL_ID,
        "updated": updated,
        "events": events,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"{OUT}: {len(payload['events'])} events")


if __name__ == "__main__":
    main()
