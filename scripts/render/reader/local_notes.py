"""當地須知 on the page (#52): a bar where the note is needed, and one screen with all of
them. What is shown where comes from scripts/local_notes.py; this module draws it."""
from scripts.local_notes import GROUP_NAME, notes_for, notes_of, row_mode, rows_away, text_of
from scripts.render.reader.text import esc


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
        place = {"move": "move", "meal": "meal", "visit": "visit", "activity": "visit",
                 "lodging": "stay"}.get(slot)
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
    items = "".join(f'<li><b>{esc(n["title"])}</b>{esc(text_of(n))}</li>' for n in notes)
    more = f'<small>等 {len(notes)} 件</small>' if len(notes) > 1 else ""
    return (f'<details class="kn"><summary><span class="ki" aria-hidden="true">!</span>'
            f'<span class="kt"><b>須知</b><i>{esc(notes[0]["title"])}</i></span>{more}<span class="cv"></span></summary>'
            f'<ul>{items}</ul></details>')


def count(ctx):
    return len(notes_of(ctx.local_notes))


def _item(n):
    return (f'<details class="ci"><summary><span class="tl2"><b>{esc(n.get("title"))}</b></span>'
            f'<span class="cv"></span></summary><p>{esc(text_of(n))}</p>{_sources(n)}</details>')


def _group(head, notes):
    return (f'<div class="ckg"><h3>{esc(head)}</h3><span class="n">{len(notes)}</span>'
            f'{"".join(_item(n) for n in notes)}</div>') if notes else ""


def body(ctx):
    """The must notes first, whatever their subject; the rest by subject."""
    notes = notes_of(ctx.local_notes)
    rest = [n for n in notes if n.get("weight") != "must"]
    return (_group("一定要知道", [n for n in notes if n.get("weight") == "must"])
            + "".join(_group(name, [n for n in rest if str(n.get("q"))[:1] == g]) for g, name in GROUP_NAME.items()))


def screen(ctx):
    from scripts.render.reader.home import _sub
    return _sub("notes", "當地須知", body(ctx))


CSS = """
.kn{--a:var(--visit);margin:2px 0 4px 22px;font-size:13px;line-height:1.6;border:1.5px solid color-mix(in srgb,var(--a) 45%,var(--card));border-radius:12px;background:color-mix(in srgb,var(--a) 7%,var(--card))}
.kn summary{position:relative;display:flex;align-items:center;gap:8px;padding:6px 34px 6px 8px;list-style:none;cursor:pointer}
.kn summary::-webkit-details-marker{display:none}
.ki{display:inline-grid;place-items:center;flex:none;width:22px;height:22px;border-radius:50%;background:var(--a);color:var(--card);font:700 13px var(--f-round)}
/* the bundled face alone sets the line, so the words sit alike whatever system font the title gets */
.kt{font-family:var(--f-round);min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.kt b{color:var(--a);margin-right:6px}.kt i{font:normal 13px/0 var(--f-body)}
.kn summary small{flex:none;margin-left:auto;font-size:12px;color:var(--mut)}
.kn ul{list-style:none;margin:0;padding:0 12px 10px 38px}.kn li{overflow-wrap:anywhere}.kn li+li{margin-top:8px}
.kn li b{display:block;font:700 14px/1.5 var(--f-round)}
.tile .u{font-style:normal}
/* WebKit (the iPhone) sets the words 1.3 px low; four tiles in the phone's second row: their counts go without the unit */
@media (max-width:1023px){.kt{position:relative;top:-.7px}.tiles.six .tile:not([for=pg-transport],[for=pg-meals]) .u{display:none}}
@media (max-width:374px){.tiles.six{column-gap:5px}.tiles.six .tile:not([for=pg-transport],[for=pg-meals]){gap:2px;padding:0 4px 2px}
.tiles.six .tile:not([for=pg-transport],[for=pg-meals]) .lu{width:16px;height:16px}}
.page.sub .ci .lnk small{color:var(--mut);font-size:12px}
"""
