"""Itinerary day -> Markdown table.

All free text passes through md_escape so a price like $180 cannot trigger KaTeX
math mode in a markdown preview, and a stray | cannot break the table cell.
Generated link markup ([name](url)) is never escaped — only free text is.
"""
import re
from scripts.cost import parts_line
from scripts.local_notes import GROUP_NAME, checklist_items as notes_checklist, notes_of, text_of
from scripts.render.heading import dates_line, trip_title
from scripts.render.gmaps_links import link_markdown, dir_url, search_url
from scripts.transfer import machine_line, move_facts, transfer_line
from scripts.airport import be_at_airport
from scripts.forecast_text import forecast_line
from scripts import reservation
from scripts.render.centroid import merged_line
from scripts.render.reader.text import md_wd, to_date
from scripts.checklist import checklist_line
from scripts.day_chain import alternative_line
from scripts.render.reader.assets import MODE_ICON
from scripts.verify import official_source_url, site_key

# The emoji standing for each icon the reader draws for a mode (MODE_ICON): Markdown
# cannot carry the reader's SVG icons, so one emoji per icon, and the same mode gets the
# same picture in both (taxi and drive share the reader's car). A literal because an
# icon's look has no shipped emoji to call; test_markdown_labels pins every icon covered.
ICON_EMOJI = {"footprints": "🚶", "train-front": "🚆", "bus": "🚌", "car": "🚗", "ship": "⛴️",
              "plane": "✈️", "cable-car": "🚡"}
MODE_MARK = {mode: ICON_EMOJI[icon] for mode, icon in MODE_ICON.items()}

# Chars with markdown / KaTeX meaning in free text. `|` would also break a table
# cell. Backslash is escaped first so the escapes we add are not re-escaped.
_ESCAPE = ["\\", "`", "*", "_", "<", "|", "$", "[", "]"]

def md_escape(text):
    """Backslash-escape markdown/KaTeX-active chars in free text."""
    out = str(text)
    for ch in _ESCAPE:
        out = out.replace(ch, "\\" + ch)
    return out

def _primary_source_url(poi):
    """verify.official_source_url (never a search results page), else the first url, else None."""
    official = official_source_url(poi)
    if official:
        return official
    sources = poi.get("sources") or []
    return sources[0].get("url") if sources else None

def _safe_url(url):
    """Percent-encode the two chars that would break a markdown link target. (TW-022)"""
    return url.replace(")", "%29").replace(" ", "%20")

def _source_link(poi):
    """'· [官網](url)' for an official source; else the first source under its site's name
    -- as the reader names it -- or its domain (v2.1.0 D7, the user's pick S1)."""
    url = _primary_source_url(poi)
    if not url:
        return None
    if official_source_url(poi) == url:
        label = "官網"
    else:
        src = next((s for s in poi.get("sources") or [] if s.get("url") == url), {})
        label = src.get("site") or site_key(url) or "來源"
    return f"· [{md_escape(label)}]({_safe_url(url)})"


def _poi_cell(poi, text):
    parts = [link_markdown(poi)]
    link = _source_link(poi)
    if link:
        parts.append(link)
    if poi.get("address_local"):                     # v1.1 TW-096: for the taxi driver
        # closed by '·' so a building name at its end does not run into the text
        parts.append(f"· 地址 {md_escape(poi['address_local'])} ·")
    escaped = md_escape(text)
    if escaped:
        parts.append(escaped)
    return " ".join(parts)

def same_place(frm, to, mode=None):
    """A move row that goes nowhere (#27): its two ends are the same place, or it is a
    stay written as `mode: none` (a ticket window inside a station). Its directions link
    would be a zero-length route."""
    return mode == "none" or str(frm).strip() == str(to).strip()


def _move_cell(frm, to, text, poi=None, mode=None):
    """Move row with endpoints: a directions link LEADS the cell (mirrors _poi_cell's
    link-first ordering). When the row ALSO resolves a poi, the poi maps link + official
    source follow — so a bookable poi scheduled on a move row still surfaces its name and
    official link for the export gate's bookable check (no silent evasion). Then the text.
    Labels are escaped free text; generated link targets (dir_url / maps_url) are not. (G2)"""
    mark = MODE_MARK.get(mode)
    lead = f"{mark} " if mark else ""
    if same_place(frm, to, mode):    # #27: no A->A route; a search link for the place
        label = md_escape(frm) if str(frm).strip() == str(to).strip() else f"{md_escape(frm)}→{md_escape(to)}"
        parts = [f"[{lead}{label}]({search_url(to)})"]
    else:
        parts = [f"[{lead}{md_escape(frm)}→{md_escape(to)}]({dir_url(frm, to)})"]
    if poi:
        parts.append(link_markdown(poi))
        link = _source_link(poi)
        if link:
            parts.append(link)
    escaped = md_escape(text)
    if escaped:
        parts.append(escaped)
    return " ".join(parts)

def render_day_table(day, poi_map, legs=None, tickets=None):
    """Render one canonical itinerary.yaml day -> markdown table.

    Args:
        day:      {label, rows:[{time, slot, poi_id, text}]}
        poi_map:  {poi_id: verified-poi dict} for resolving row poi_id -> link.
    """
    lines = [f"### {md_escape(day.get('label', ''))}", "", "| 時段 | 行程 |", "|---|---|"]
    for i, row in enumerate(day.get("rows", [])):
        time = md_escape(row.get("time", ""))
        text = row.get("text", "")
        pid = row.get("poi_id")
        poi = poi_map.get(pid) if pid else None
        frm, to = row.get("from"), row.get("to")
        leg = _leg(row, legs)
        if row.get("slot") == "move" and leg is not None:            # a leg row: its ends and mode
            frm, to = frm or leg.get("from"), to or leg.get("to")
        mode = (leg or {}).get("mode") if leg is not None else row.get("mode")
        if row.get("slot") == "move" and frm and to:
            cell = _move_cell(frm, to, text, poi, mode)   # G2: directions link at cell start
        elif row.get("slot") == "transfer":               # #37: where the traveller waits
            cell = " ".join(x for x in (f"**{md_escape(transfer_line(day.get('rows', []), i))}**",
                                        md_escape(text)) if x)
        elif poi:
            cell = _poi_cell(poi, text)
        else:
            cell = md_escape(text)
        facts = move_facts(row) if row.get("slot") == "move" else []
        if row.get("slot") == "move" and mode == "flight":    # #23: when to be at the airport
            need = be_at_airport(dict(leg or {}, **row))
            facts.append(("到機場", f"{need // 60:02d}:{need % 60:02d} 前" if need is not None
                          else "報到截止時間未查"))
        if facts:                                         # #32 / #22: the platform facts
            cell = f"{cell} · " + "・".join(f"{k} {md_escape(v)}" for k, v in facts)
        tail = (tickets or {}).get(i)
        if tail:
            machine = machine_line(row) if row.get("mode") == "rail" else ""
            cell = f"{cell}（{md_escape(tail)}" + (f"；售票機上選：{md_escape(machine)}" if machine else "") + "）"
        lines.append(f"| {time} | {cell} |")
    return "\n".join(lines) + "\n"


def _leg(row, legs):
    li = row.get("leg_index")
    items = (legs or {}).get("legs") or []
    if isinstance(li, int) and not isinstance(li, bool) and 0 <= li < len(items) and isinstance(items[li], dict):
        return items[li]
    return None


def _move_tail(res, text):
    """A move cell's booking, without the brackets render_day_table adds: the status and the
    first two details (reservation.road_line), less any value the row text already spells
    out -- synthesis once copied trains and seats into it (R2). '' adds nothing."""
    line = reservation.road_line(res)
    if not line:
        return ""
    label, values = line
    return "・".join(([label] if label else []) + [v for v in values if not _spelled_out(v, text)])


def _spelled_out(value, text):
    """value appears in text as a whole: a value that starts or ends in a Latin letter or digit
    must not sit inside a longer token there (「2A」 is not in 「12A」, 「10」 not in 「2190」)."""
    lead = r"(?<![0-9A-Za-z])" if re.match(r"[0-9A-Za-z]", value) else ""
    tail = r"(?![0-9A-Za-z])" if re.search(r"[0-9A-Za-z]$", value) else ""
    return re.search(lead + re.escape(value) + tail, text) is not None


def _amount(n):
    """Format a cost number with thousands separators. Integral values (5000 or
    5000.0) render without a decimal point; anything else keeps its fraction."""
    if float(n) == int(n):
        return f"{int(n):,}"
    return f"{n:,}"


def local_notes_lines(doc):
    """#52: every note as a bullet, the ones to remember first, then the rest by subject."""
    must = [n for n in notes_of(doc) if n.get("weight") == "must"]
    rest = [n for n in notes_of(doc) if n.get("weight") != "must"]
    line = lambda n: f"- **{md_escape(n.get('title', ''))}**：{md_escape(text_of(n))}"
    out = [line(n) for n in must]
    for g, name in GROUP_NAME.items():
        mine = [n for n in rest if str(n.get("q"))[:1] == g]
        if mine:
            out += ["", f"**{name}**", "", *map(line, mine)]
    return out


def render_markdown_page(itin, poi_map, cost=None, brief=None, legs=None, reservations=None,
                         forecast=None, local_notes=None):
    """Canonical itinerary.yaml -> the full markdown deliverable page.

    HTML has render_html_page; until now markdown's
    highest-level function was render_day_table, so every consumer hand-assembled
    the 費用估算 / 備案 / 出發前檢查清單 sections around the day tables. A full
    re-render then silently dropped them, and export-gate had no way to tell the
    file was not reproducible from itinerary.yaml. This is the page-level
    entrypoint: a pure function of {itin, poi_map, cost} that emits every section
    exactly when its data exists, never a template with holes for a human to fill.

    Section order (each omitted entirely when its data is absent):
      # {title}
      per day: render_day_table(...) (a ticket's reservation at its cell end) + "**宿**：" lodging line
        (its stay's reservation at the end; only when
        day["lodging"] resolves in poi_map — never falls back to the raw id;
        see the docstring warning below)
      ## 交通 / ## 餐廳       (reservations.yaml, bullet lists -- no ### and no table:
                               export_gate counts ### as days and reads | rows in them)
      ## 備案 / Contingency  (itin["contingency"])
      ## 出發前檢查清單       (reservation.visible_checklist, then ONE merged line for
                               every approximately-placed place)
      ## 當地須知              (local-notes.yaml, when given: must first, by place)
      ## 費用估算（估算非報價） (cost, when given; a taxi item with its split)

    The lodging line must never fall back to the raw id when it does not resolve —
    a hand-rolled consumer renderer once did `if not poi: return f"**宿**：{lid}"`,
    leaking an internal POI id into user-facing text (exactly the class
    scripts/text_hygiene.py::jargon_failures exists to catch).

    Deliberately NOT emitted, unlike render_html_page: the overview table, the
    emoji legend, and the footer. Omitting the overview table is not just a style
    choice — export_gate._find_rows treats every markdown line starting with '|'
    as a scheduled row, so an overview table would inject phantom rows into the
    gate's view of the deliverable.

    Args:
        itin:    Canonical itinerary dict — {title, days, contingency, checklist}.
        poi_map: {poi_id: poi_dict}, resolving row poi_id AND day.lodging.
        cost:    Optional canonical cost dict ({currency, as_of, total, line_items}).
        brief:   trip-brief; its headline + dates line head the page (spec §4.5,
                 itinerary.title retired -- read only without a brief).
    """
    lines = [f"# {md_escape(trip_title(brief, itin))}", ""]
    sub = dates_line(brief, itin) if brief else ""
    if sub:
        lines += [md_escape(sub), ""]

    def res_of(d, r=None):
        p = reservation.pair_for(itin, legs, reservations, poi_map, d, r)
        return reservation.summary(p["res"], p["kind"]) if p else ""

    def move_of(d, r, row):
        p = reservation.pair_for(itin, legs, reservations, poi_map, d, r)
        return _move_tail(p["res"], row.get("text") or "") if p else ""

    for d, day in enumerate(itin.get("days", [])):
        # a ticket (a visit / activity stop) carries its reservation in its own cell, a move
        # its status and first two details (the reader's 移動列 rule); meals have their own
        # section below, so their cells stay as they are
        tickets = {r: res_of(d, r) if row.get("slot") in ("visit", "activity") else move_of(d, r, row)
                   for r, row in enumerate(day.get("rows", []))
                   if isinstance(row, dict) and row.get("slot") in ("visit", "activity", "move")}
        lines.append(render_day_table(day, poi_map, legs, tickets).rstrip())
        lines.append("")
        weather = forecast_line(forecast, day.get("date"))      # #31: the week-before forecast
        if weather:
            lines += [f"**天氣**：{md_escape(weather)}", ""]
        poi = poi_map.get(day.get("lodging"))
        if poi:
            stay = res_of(d)
            lines.append(f"**宿**：{_poi_cell(poi, '')}" + (f"（{md_escape(stay)}）" if stay else ""))
            lines.append("")

    for kind, head in (("move", "交通"), ("meal", "餐廳")):
        rows = reservation.reservation_rows(itin, legs, reservations, poi_map, kind)
        if not rows:
            continue
        lines += [f"## {head}", ""]
        last = None
        for e in rows:
            if e["date"] != last:
                lines.append(f"- **{md_escape(md_wd(to_date(e['date'])))}**")
                last = e["date"]
            det = "；".join(f"{k} {v}" for k, v in e["details"])
            title = e["title"].rstrip("。") if e["sub"] else e["title"]       # never 「。，」
            head = f"{e['time'] + ' ' if e['time'] else ''}{title}" + (f"，{e['sub']}" if e["sub"] else "")
            lines.append(f"  - {md_escape(head)}：**{reservation.LABEL.get(e['status'], '')}**"
                         + (f"（{md_escape(det)}）" if det else ""))
        lines.append("")

    cancel = reservation.to_cancel(reservations)
    if cancel:                                            # #26: given up, still to cancel
        lines += ["## 要取消的訂位", ""]
        for r in cancel:
            det = "；".join(f"{k} {v}" for k, v in reservation.detail_pairs(r, reservation.kind_of(r)))
            extra = [x for x in (f"{r['cancel_by']} 前取消" if r.get("cancel_by") else "",
                                 r.get("cancel_how") or "", det) if x]
            lines.append(f"- {md_escape(md_wd(to_date(r['date'])))} {md_escape(reservation.what(r, poi_map))}"
                         + (f"：{md_escape('；'.join(extra))}" if extra else ""))
        lines.append("")

    contingency = itin.get("contingency") or []
    alternatives = [(d.get("date", ""), a) for d in itin.get("days", [])
                    for a in d.get("alternatives") or []]
    if contingency or alternatives:
        lines.append("## 備案 / Contingency")
        lines.append("")
        for c in contingency:
            trigger = md_escape(c.get("trigger", ""))
            fallback = md_escape(c.get("fallback", ""))
            note = c.get("note")
            note_part = f"（{md_escape(note)}）" if note else ""
            lines.append(f"- **{trigger}**{note_part}：{fallback}")
        for date, a in alternatives:
            lines.append(f"- {md_escape(date)} {md_escape(alternative_line(a))}")
        lines.append("")

    checklist = reservation.visible_checklist(itin, legs, reservations, poi_map) + notes_checklist(local_notes)
    centroid = merged_line(itin, poi_map)
    if centroid:
        checklist.append(centroid)
    if checklist:
        lines.append("## 出發前檢查清單")
        lines.append("")
        for item in checklist:
            lines.append(f"- {md_escape(checklist_line(item))}")
        lines.append("")

    notes = local_notes_lines(local_notes)
    if notes:
        lines += ["## 當地須知", "", *notes, ""]

    if cost:
        lines.append("## 費用估算（估算非報價）")
        lines.append("")
        lines.append(f"| 項目 | 明細 | 金額 ({md_escape(cost.get('currency', ''))}) |")
        lines.append("|---|---|---|")
        for item in cost.get("line_items", []):
            category = md_escape(item.get("category", ""))
            label = md_escape(item.get("label", ""))
            split = parts_line(item)
            if split:
                label += f"（{md_escape(split)}）"
            lines.append(f"| {category} | {label} | {_amount(item.get('amount', 0))} |")
        lines.append(f"| **合計** | | **{_amount(cost.get('total', 0))}** |")
        lines.append("")
        lines.append(f"_as\\_of {md_escape(cost.get('as_of', ''))}。估算值非報價。_")

    # rstrip + single trailing "\n": several branches above can end on a blank
    # "" section-separator (e.g. when cost is absent), which "\n".join already
    # renders as a trailing newline of its own — normalising here is what keeps
    # the page ending in exactly one "\n" regardless of which sections fired.
    return "\n".join(lines).rstrip("\n") + "\n"
