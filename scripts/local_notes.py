"""當地須知 (#52): what a traveller has to know on the spot, per trip.

The plugin holds the QUESTIONS only (skills/local-notes/references/questions.md); every trip
researches its own answers into local-notes.yaml. This module decides which question groups
an itinerary has to have answered, judges the file for the gate, and picks and words the
notes for the renderers. Pure functions; the wording marks (據報導 / 不是每家都這樣) are made
here from the recorded sources, so no writer has to remember them.
"""
import datetime

from scripts.verify import is_search_results_page, site_key

# This is a literal because the question list is prose; tests/test_local_notes.py compares
# it with the ids in references/questions.md.
QUESTIONS = ("T1", "T2", "T3", "T4", "T5", "B1", "B2", "B3", "B4", "B5", "E1", "E2", "E3",
             "M1", "M2", "M3", "M4", "S1", "S2", "V1", "V2", "D1", "D2", "D3", "D4", "D5", "D6",
             "N1", "N2", "X1", "X2")
GROUP_NAME = {"T": "搭計程車", "B": "大眾運輸", "E": "餐廳", "M": "付錢", "S": "住宿", "V": "參觀",
              "D": "日常", "N": "這幾天才有的事", "X": "其他"}
ALWAYS = frozenset("MDNX")
MUST_CAP = 12
# found = the traveller has to pack something: only the pre-trip checklist is in time
PACK = ("D6",)
STALE_DAYS = 30
PUBLIC_TRANSPORT = ("rail", "bus", "ferry", "ropeway")
MODES_OF = {"T": ("taxi",), "B": PUBLIC_TRANSPORT}
# a wrong price or rule costs money or a fine: only an official page settles it
OFFICIAL_CLAIMS = frozenset(("price", "rule", "fine", "app"))
P = "local notes "


def _dicts(items):
    return [i for i in items or [] if isinstance(i, dict)]


def row_mode(row, legs=None):
    """A move row's mode; a row that points at legs.yaml takes that leg's."""
    li, items = row.get("leg_index"), (legs or {}).get("legs") or []
    if isinstance(li, int) and not isinstance(li, bool) and 0 <= li < len(items) and isinstance(items[li], dict):
        return items[li].get("mode")
    return row.get("mode")


def rows_away(itinerary, legs=None):
    """[(day index, row)] at the destination: what comes before the first day's first flight,
    and after the flight home, happens at home, where nothing needs explaining. The flight home
    is the last one, when it is on the last day or only moves follow it (it flew overnight)."""
    days = (itinerary or {}).get("days") or []
    rows = [(i, r) for i, d in enumerate(days) for r in _dicts(d.get("rows"))]
    flights = [k for k, (_i, r) in enumerate(rows) if r.get("slot") == "move" and row_mode(r, legs) == "flight"]
    out_at = next((k for k in flights if rows[k][0] == 0), None)
    last = flights[-1] if flights and flights[-1] != out_at else None
    back_at = last if last is not None and (rows[last][0] == len(days) - 1 or all(
        r.get("slot") == "move" for _i, r in rows[last:])) else None
    return rows[(out_at + 1 if out_at is not None else 0):back_at]


def groups_used(itinerary, legs=None):
    """The question groups this itinerary needs answered."""
    used = set(ALWAYS)
    for d in (itinerary or {}).get("days") or []:
        if d.get("lodging"):
            used.add("S")
    for _i, r in rows_away(itinerary, legs):
        slot = r.get("slot")
        if slot == "move":
            mode = row_mode(r, legs)
            used.update(g for g, modes in MODES_OF.items() if mode in modes)
        else:
            used.update({"meal": "E", "lodging": "S", "visit": "V", "activity": "V"}.get(slot, ""))
    return used


def notes_of(doc):
    return _dicts((doc or {}).get("notes"))


def _official_opened(n):
    return any(s.get("official") and s.get("opened") and s.get("url") and not is_search_results_page(s["url"])
               for s in _dicts(n.get("sources")))


def _source_problem(n):
    """Why this note may not say what it says, or None."""
    srcs = _dicts(n.get("sources"))
    opened = any(s.get("opened") for s in srcs)
    if n.get("claim") == "custom":
        if len({site_key(s.get("url") or "") for s in srcs}) < 2:
            return "a custom needs two independent sites"
        return None if opened else "a custom needs at least one source that was opened"
    if n.get("weight") != "must":
        return None
    if n.get("claim") in OFFICIAL_CLAIMS:
        return None if _official_opened(n) else (
            f"a must {n.get('claim')} needs an official page that was opened (else make it nice)")
    return None if opened else "a must note needs at least one source that was opened"


def failures(doc, itinerary, legs=None, pois=()):
    """What keeps local-notes.yaml from being used. Every line starts with P, which
    scripts/orchestration.py::_ROUTES sends to tripwork:local-notes."""
    from scripts.text_hygiene import ai_tone_failures, jargon_failures, kana_gloss_failures
    out, result = [], {}
    for a in _dicts((doc or {}).get("answers")):
        q = a.get("q")
        if q in result:
            out.append(P + f"answer {q} more than once")
        result[q] = a.get("result")
        if a.get("result") in ("same", "not_found") and not a.get("searched"):
            out.append(P + f"answer {q} is {a['result']} but `searched` does not say what was looked at")
    used = groups_used(itinerary, legs)
    missing = [q for q in QUESTIONS if q[0] in used and q not in result]
    if missing:
        out.append(P + f"unanswered questions this itinerary needs: {', '.join(missing)}")
    notes = notes_of(doc)
    noted = {n.get("q") for n in notes}
    for q, r in result.items():
        if r == "found" and q not in noted:
            out.append(P + f"answer {q} is found but no note carries it")
    for i, n in enumerate(notes):
        if result.get(n.get("q")) != "found":
            out.append(P + f"note {i} answers {n.get('q')}, whose answer is not found")
        problem = _source_problem(n)
        if problem:
            out.append(P + f"note {i} ({n.get('q')}): {problem}")
    for q in PACK:
        if result.get(q) == "found" and not any(
                n.get("q") == q and n.get("place") == "before" and n.get("weight") == "must" for n in notes):
            out.append(P + f"answer {q} is found, so what to pack needs a must note at place before (the pre-trip checklist)")
    must = sum(1 for n in notes if n.get("weight") == "must")
    if must > MUST_CAP:
        out.append(P + f"{must} must notes, at most {MUST_CAP}: keep the ones that cost most or are illegal")
    text = "\n".join(str(n.get(k) or "") for n in notes for k in ("title", "text"))
    out += [P + f"text: {m}" for m in
            jargon_failures(text, list(pois)) + kana_gloss_failures(text) + ai_tone_failures(text)]
    return out


def _date(v):
    try:
        return datetime.date.fromisoformat(str(v))
    except ValueError:
        return None


def absent(brief, today=None):
    """(failures, notices) for a trip with no local-notes.yaml: a trip already over is not
    worth researching again; any other one is."""
    end = _date(((brief or {}).get("dates") or {}).get("end"))
    if end and end < (today or datetime.date.today()):
        return [], ["local-notes.yaml absent: the trip is over, so 當地須知 was not checked"]
    return ["local-notes.yaml absent — 當地須知 (taxi extras, tickets, table customs ...) was never researched"], []


def notices(doc, brief):
    """Prices, tickets and closures move: answers older than STALE_DAYS at departure."""
    start = _date(((brief or {}).get("dates") or {}).get("start"))
    old = [a.get("q") for a in _dicts((doc or {}).get("answers"))
           if start and _date(a.get("checked")) and (start - _date(a["checked"])).days > STALE_DAYS]
    return [f"{len(old)} local notes answers will be more than {STALE_DAYS} days old at departure "
            f"-- check {', '.join(q for q in old if q[0] in 'NTB') or 'them'} again in the last month"] if old else []


def notes_for(doc, place, mode=None, weight=None):
    """The notes shown at one place, must first. On a move the note's question group has to
    fit the mode (a taxi note on a taxi), and its own `modes` when it names any."""
    out = []
    for n in notes_of(doc):
        if n.get("place") != place or (weight and n.get("weight") != weight):
            continue
        if place == "move":
            fits = n.get("modes") or MODES_OF.get(str(n.get("q"))[:1]) or MODES_OF["T"] + PUBLIC_TRANSPORT
            if mode not in fits:
                continue
        out.append(n)
    return sorted(out, key=lambda n: n.get("weight") != "must")


def text_of(n):
    """The note's sentence with the mark its sources call for."""
    text = str(n.get("text") or "")
    if n.get("claim") == "custom":
        return text + "不是每家都這樣。"
    if n.get("claim") in OFFICIAL_CLAIMS and not _official_opened(n):
        return "據報導，" + text
    return text


def extras(doc):
    """{kind: extra} -- what a taxi charges besides its meter, from the notes."""
    return {e["kind"]: e for n in notes_of(doc) for e in _dicts(n.get("extras")) if e.get("kind")}


def checklist_items(doc):
    """The must notes to act on before leaving, as pre-trip checklist items."""
    out = []
    for n in notes_for(doc, "before", weight="must"):
        links = [{"label": s.get("site") or site_key(s["url"]) or "來源", "url": s["url"]}
                 for s in _dicts(n.get("sources")) if s.get("url")]
        out.append({"kind": "出發前確認", "task": n.get("title"), "detail": text_of(n), "links": links})
    return out
