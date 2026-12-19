"""Intra-city transit comfort checks — pure functions. Mirrors the
calendar.py / season.py / legs.py style; reuses hours.to_minutes for HH:MM compares.
"""
from scripts.hours import to_minutes


WEEKDAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")


def in_peak(hhmm, peak_windows, date=None, area=None):
    """True if `hhmm` falls within any peak window (inclusive of both ends).

    peak_windows: [{"start": "HH:MM", "end": "HH:MM", "days": [...], "areas": [...], ...}].
    A window may be scoped (TW-093): `days` (mon..sun) and `areas` (the area names it
    covers; one matches when either name contains the other). A scope only excludes
    when the caller says where and when: with no `date` / `area` given the window
    cannot be ruled out, so it applies as an unscoped one does.
    """
    t = to_minutes(hhmm)
    for w in peak_windows:
        if not to_minutes(w["start"]) <= t <= to_minutes(w["end"]):
            continue
        if date is not None and w.get("days") and WEEKDAYS[date.weekday()] not in w["days"]:
            continue
        if area and w.get("areas") and not any(a in area or area in a for a in w["areas"]):
            continue
        return True
    return False


def walk_too_far(mins, max_walk_mins=15):
    """True if a station-to-POI walk exceeds the comfortable maximum (elderly/luggage)."""
    return mins > max_walk_mins


# A member note naming one of these marks a group the rush hour is hard on (the
# itinerary-synthesis "Transit comfort" rule: elders / children). trip-brief members
# carry only free-text `notes`, so this is a word list, not a field.
VULNERABLE_WORDS = ("長輩", "老人", "年長", "高齡", "長者", "小孩", "兒童", "孩童", "幼兒", "嬰",
                    "推車", "輪椅", "elder", "senior", "child", "kid", "infant", "baby", "stroller",
                    "wheelchair")


# itinerary.schema.json move modes a rush hour crowds
CROWDED_MODES = ("rail", "bus")


def has_vulnerable_member(trip_brief):
    """True if a member's notes (or name) names an elder, a child or a pram / wheelchair."""
    for m in (trip_brief or {}).get("members") or []:
        text = f"{m.get('name') or ''} {m.get('notes') or ''}".lower()
        if any(w in text for w in VULNERABLE_WORDS):
            return True
    return False


def comfort_warnings(itinerary, transit, trip_brief, by_id=None):
    """The itinerary-synthesis "Transit comfort" rule, mechanised for the gate (A2): warnings
    only, never a failure.

    - a walk in transit.yaml `walks` longer than trip-brief routing.max_walk_mins (15),
      for a POI the itinerary schedules (a candidate left out is not walked);
    - with an elder / child / pram in the group, a rail or bus move row (`slot: move`,
      CROWDED_MODES: the crush is on the train and the bus, not on a walk, a taxi or a
      car) whose time falls in a peak window for that day and for the area its from / to
      name.
    """
    import datetime
    from scripts.gate import summary_notice

    transit = transit or {}
    by_id = by_id or {}
    days = itinerary.get("days") or []
    scheduled = {}
    for n, day in enumerate(days, 1):
        for r in day.get("rows") or []:
            if isinstance(r, dict) and r.get("poi_id"):
                scheduled.setdefault(r["poi_id"], n)
    limit = ((trip_brief or {}).get("routing") or {}).get("max_walk_mins") or 15
    long_walks = []
    for w in transit.get("walks") or []:
        pid = w.get("poi_id")
        if pid in scheduled and isinstance(w.get("mins"), (int, float)) and walk_too_far(w["mins"], limit):
            name = (by_id.get(pid) or {}).get("name_display") or pid
            long_walks.append(f"D{scheduled[pid]} {name} ({w['mins']} min from {w.get('station')})")
    out = summary_notice(f"scheduled walks over {limit} min", long_walks,
                         "suggest a taxi from the station or note the walk in the day row")

    windows = transit.get("peak_windows") or []
    if windows and has_vulnerable_member(trip_brief):
        peak = []
        for n, day in enumerate(days, 1):
            try:
                date = datetime.date.fromisoformat(str(day.get("date")))
            except ValueError:
                date = None
            for r in day.get("rows") or []:
                if not (isinstance(r, dict) and r.get("slot") == "move" and r.get("mode") in CROWDED_MODES):
                    continue
                t = str(r.get("time") or "")[:5]
                if len(t) != 5 or t[2] != ":":
                    continue
                area = f"{r.get('from') or ''} {r.get('to') or ''}".strip()
                if in_peak(t, windows, date=date, area=area or None):
                    peak.append(f"D{n} {t} {r.get('from') or '?'} → {r.get('to') or '?'}")
        out += summary_notice("moves in a rush-hour window with an elder or child in the group", peak,
                              "shift off-peak or say in the row how to ride it (early, lift, seats)")
    return out
