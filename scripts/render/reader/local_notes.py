"""當地須知 on the page (#52): a bar where the note is needed, and one screen with all of
them. What is shown where comes from scripts/local_notes.py; this module draws it."""
from scripts.local_notes import GROUP_NAME, notes_for, notes_of, row_mode, rows_away, text_of
from scripts.render.reader.text import esc

STYLE = {"note": "K1", "home": "H2", "list": "O2"}


def style(ctx, k):
    return (getattr(ctx, "ln_style", None) or STYLE)[k]


def plan(ctx):
    """{id(row): notes} -- where each situation's must notes stand: the first time the trip
    meets it, and for a taxi (it costs money every time) the first ride of each day."""
    out, seen, today = {}, set(), None
    for i, r in rows_away({"days": ctx.days}, ctx.legs):
        if i != today:
            today = i
            seen.discard("taxi")
        slot = r.get("slot")
        mode = row_mode(r, ctx.legs) if slot == "move" else None
        place = {"move": "move", "meal": "meal", "visit": "visit", "activity": "visit"}.get(slot)
        if not place or (mode or place) in seen:
            continue
        notes = [n for n in notes_for(ctx.local_notes, place, mode, "must") if id(n) not in seen or mode == "taxi"]
        if notes:
            seen.add(mode or place)
            seen.update(id(n) for n in notes)
            out[id(r)] = notes
    return out


def _host(url):
    from scripts.render.reader.home import _host as host
    return host(url)


def _sources(n):
    srcs = [s for s in n.get("sources") or [] if isinstance(s, dict) and s.get("url")]
    links = "".join(f'<a href="{esc(s["url"])}" target="_blank" rel="noopener">{esc(s.get("site") or _host(s["url"]))}'
                    f'{"・官方" if s.get("official") else ""} ↗</a>' for s in srcs)
    day = max((str(s.get("checked") or "") for s in srcs), default="")
    return f'<p class="lnk">{links}{f"<small>{esc(day)} 查</small>" if day else ""}</p>'


def bar(ctx, row):
    """The notes of one row, under it."""
    notes = ctx.ln_plan.get(id(row)) if getattr(ctx, "ln_plan", None) else None
    if not notes:
        return ""
    k = style(ctx, "note")
    if k == "K2":
        items = "".join(f"<li>{esc(n['title'])}</li>" for n in notes)
        return f'<div class="kn kn2"><span class="ki" aria-hidden="true">!</span><ul>{items}</ul></div>'
    items = "".join(f'<li><b>{esc(n["title"])}</b>{esc(text_of(n))}</li>' for n in notes)
    if k == "K3":
        return (f'<details class="kn kn3"><summary><span class="kp">須知 {len(notes)}</span></summary>'
                f'<ul>{items}</ul></details>')
    more = f'<small>等 {len(notes)} 件</small>' if len(notes) > 1 else ""
    return (f'<details class="kn kn1"><summary><span class="ki" aria-hidden="true">!</span>'
            f'<span class="kt"><b>須知</b>{esc(notes[0]["title"])}</span>{more}<span class="cv"></span></summary>'
            f'<ul>{items}</ul></details>')


def has_screen(ctx):
    return bool(notes_of(ctx.local_notes)) and style(ctx, "home") != "H3"


def count(ctx):
    return len(notes_of(ctx.local_notes))


def _item(n, mark=False):
    chip = '<span class="rk">必看</span>' if mark and n.get("weight") == "must" else ""
    return (f'<details class="ci kni"><summary><span class="tl2">{chip}<b>{esc(n.get("title"))}</b></span>'
            f'<span class="cv"></span></summary><p>{esc(text_of(n))}</p>{_sources(n)}</details>')


def _group(head, notes, mark=False):
    return (f'<div class="ckg"><h3>{esc(head)}</h3><span class="n">{len(notes)}</span>'
            f'{"".join(_item(n, mark) for n in notes)}</div>') if notes else ""


def body(ctx):
    notes = sorted(notes_of(ctx.local_notes), key=lambda n: n.get("weight") != "must")
    by = lambda ns: "".join(_group(name, [n for n in ns if str(n.get("q"))[:1] == g], style(ctx, "list") == "O1")
                            for g, name in GROUP_NAME.items())
    if style(ctx, "list") == "O1":
        return by(notes)
    must = [n for n in notes if n.get("weight") == "must"]
    return _group("一定要知道", must) + by([n for n in notes if n.get("weight") != "must"])


def screen(ctx):
    from scripts.render.reader.home import _sub
    return _sub("notes", "當地須知", body(ctx) or '<p class="empty">這趟沒有查當地須知。</p>')


CSS = """
.kn{--a:var(--visit);font-size:13px;line-height:1.6}
.kn ul{list-style:none;margin:0;padding:0}.kn li{overflow-wrap:anywhere}
.ki{display:inline-grid;place-items:center;flex:none;width:22px;height:22px;border-radius:50%;background:var(--a);color:var(--card);font:700 13px var(--f-round)}
.kn1{margin:2px 0 4px 22px;border:1.5px solid color-mix(in srgb,var(--a) 45%,var(--card));border-radius:12px;background:color-mix(in srgb,var(--a) 7%,var(--card))}
.kn1 summary{position:relative;display:flex;align-items:center;gap:8px;padding:6px 34px 6px 8px;list-style:none;cursor:pointer}
.kn summary::-webkit-details-marker{display:none}
.kt{min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.kt b{color:var(--a);margin-right:6px;font-family:var(--f-round)}
.kn1 summary small{flex:none;margin-left:auto;font-size:12px;color:var(--mut)}
.kn1 ul{padding:0 12px 10px 38px}.kn1 li+li,.kn3 li+li{margin-top:8px}
.kn1 li b,.kn3 li b{display:block;font:700 14px/1.5 var(--f-round)}
.kn2{display:flex;gap:8px;margin:0 0 0 22px;padding:3px 0 5px 13px;border-left:2px dashed var(--move)}.kn2 .ki{width:18px;height:18px;font-size:11px;margin-top:1px}
.kn3{margin:0 0 0 22px;padding:0 0 4px 44px;border-left:2px dashed var(--move)}
.kn3 summary{list-style:none;cursor:pointer}.kp{display:inline-block;font:700 11px/16px var(--f-round);padding:0 8px;border-radius:999px;border:1.5px solid var(--a);color:var(--a)}
.kn3 ul{padding:4px 0 6px}
.tile .u{font-style:normal}
@media (max-width:1023px){.tiles-H1 .tile{flex:1 1 calc(50% - 4px)}
.tiles-H2 .tile:not([for=pg-transport],[for=pg-meals]) .u{display:none}}
.kni .rk{background:#27468c}.kni .lnk small{color:var(--mut);font-size:12px}
"""
