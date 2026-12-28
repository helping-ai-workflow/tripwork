"""當地須知 (#52) on the shipped page, both engines: the user's picks on the design board --
one bar under the ride or meal that opens (K1), four tiles in the phone's second row (H2),
the notes to remember first on their own screen (O2)."""
import io

import pytest
from conftest import DESKTOP, PHONE
from waits import rest

ANDROID = {"width": 360, "height": 780}
NARROW = {"width": 375, "height": 667}


def _notes():
    from tests.local_notes_fixture import local_notes, note
    return local_notes([
        note("T1", title="市區只搭紅色的車", text="顏色不同，能去的地方不同。", claim="rule"),
        note("T2"),
        note("E1", title="桌上那杯熱茶先別喝", text="有些店給客人燙餐具用。", place="meal", claim="tip"),
        note("S1", title="櫃檯先收押金", text="退房時退還。", place="stay", claim="tip"),
        note("B1", title="先裝交通卡 App", text="出發前先加卡。", place="before", claim="app"),
        note("D1", title="插座是三孔的", text="帶轉接頭。", place="general", weight="nice", claim="tip")])


@pytest.fixture(scope="module")
def urls(tmp_path_factory):
    from scripts.render.reader import render_reader
    from tests import reader_fixture as R
    from tests import reservation_fixture as RF
    root, out = tmp_path_factory.mktemp("notes"), {}
    for build in ("check", "publish"):
        p = root / f"{build}.html"
        p.write_text(render_reader(RF.itinerary(), RF.poi_map(), brief=R.brief(), advisory=R.ADVISORY, legs=RF.legs(),
                                   reservations=RF.reservations(), local_notes=_notes(), build=build), encoding="utf-8")
        out[build] = p.as_uri()
    return out


def _go(pg, pid):
    pg.evaluate(f"(r=>{{r.checked=true;r.dispatchEvent(new Event('change',{{bubbles:true}}))}})(document.getElementById('{pid}'))")
    rest(pg)


TILES = """(()=>[...document.querySelectorAll('.page.home .tiles .tile')].map(t=>{const r=t.getBoundingClientRect();
  const k=[...t.children].map(c=>c.getBoundingClientRect()).filter(c=>c.width);
  return {pg:t.htmlFor,text:t.innerText.replace(/\\s+/g,' ').trim(),y:Math.round(r.top),h:Math.round(r.height),
          clip:t.scrollWidth>t.clientWidth+0.5,right:r.right,
          pad:Math.min(Math.min(...k.map(c=>c.left))-r.left,r.right-Math.max(...k.map(c=>c.right)))}}))()"""
TWO_DIGITS = """for(const [p,n] of [['lodging',12],['advisory',14],['notes',32],['checklist',28]])
  document.querySelector(`.tile[for=pg-${p}] small`).firstChild.data=n"""


@pytest.mark.parametrize("vp", [PHONE, NARROW, ANDROID], ids=["390", "375", "360"])
def test_four_tiles_share_the_phones_second_row(browser, urls, vp):
    pg = browser.new_page(viewport=vp)
    pg.goto(urls["check"])
    pg.evaluate(TWO_DIGITS)
    t = {x["pg"]: x for x in pg.evaluate(TILES)}
    low = [t[f"pg-{p}"] for p in ("lodging", "advisory", "notes", "checklist")]
    assert [x["text"] for x in low] == ["住宿 12", "出入境 14", "須知 32", "待辦 28"], (browser.engine, low)
    assert len({x["y"] for x in low}) == 1 and {x["h"] for x in t.values()} == {40}, (browser.engine, t)
    assert not [x for x in low if x["clip"]] and min(x["pad"] for x in low) >= 6, (browser.engine, low)
    assert max(x["right"] for x in low) <= vp["width"] - 13, (browser.engine, low)
    pg.close()


def test_the_desktop_tiles_keep_names_units_and_fit(browser, urls):
    pg = browser.new_page(viewport=DESKTOP)
    pg.goto(urls["check"])
    t = pg.evaluate(TILES)
    assert t[3]["text"].startswith("出入境規定 ") and t[3]["text"].endswith(" 項") and t[4]["text"] == "當地須知 6 件", t
    assert {x["h"] for x in t} == {45} and not [x for x in t if x["clip"]], (browser.engine, t)
    pg.close()


BAR = """d=>[...document.querySelectorAll(`section[data-pg=${d}] .kn`)].map(e=>{const s=e.querySelector('summary'),r=e.getBoundingClientRect();
  return {t:e.querySelector('.kt').innerText,h:s.getBoundingClientRect().height,x:r.left,right:r.right,li:e.querySelectorAll('li').length}})"""


@pytest.mark.parametrize("vp", [PHONE, ANDROID, DESKTOP], ids=["390", "360", "desktop"])
def test_a_note_stands_where_it_is_used_and_opens(browser, urls, vp):
    pg = browser.new_page(viewport=vp)
    pg.goto(urls["check"])
    _go(pg, "pg-d1")
    assert [b["t"] for b in pg.evaluate(BAR, "d1")] == ["須知櫃檯先收押金", "須知桌上那杯熱茶先別喝"], browser.engine
    _go(pg, "pg-d2")
    bars = pg.evaluate(BAR, "d2")
    assert len(bars) == 1 and bars[0]["li"] == 2 and bars[0]["h"] == pytest.approx(34, abs=.6), (browser.engine, bars)
    assert bars[0]["x"] >= 0 and bars[0]["right"] <= vp["width"], bars
    prev = "document.querySelector('section[data-pg=d2] .kn').previousElementSibling.innerText"
    assert "計程車" in pg.evaluate(prev)
    li = pg.locator("section[data-pg=d2] .kn li").nth(1)
    assert not li.is_visible()
    pg.locator("section[data-pg=d2] .kn summary").click()
    li.wait_for(state="visible")
    assert "每件加 6 元" in li.inner_text()
    pg.close()


def test_the_bar_centres_its_ink(browser, urls):
    """The mark, 須知 and the first title share the bar's centre: WebKit at the phone's width,
    Chromium at the desktop's (each engine snaps text to its own pixel grid)."""
    from PIL import Image
    dpr = 3
    pg = browser.new_page(viewport=PHONE if browser.engine == "webkit" else DESKTOP, device_scale_factor=dpr)
    pg.goto(urls["check"])
    _go(pg, "pg-d2")
    pg.locator("section[data-pg=d2] .kn").scroll_into_view_if_needed()
    rest(pg)
    box = "s=>{const r=document.querySelector('section[data-pg=d2] .kn '+s).getBoundingClientRect();return [r.x,r.y,r.width,r.height]}"
    bar = pg.evaluate(box, "summary")
    mid = bar[1] + bar[3] / 2
    x, y, w, h = pg.evaluate(box, ".kt")
    im = Image.open(io.BytesIO(pg.screenshot(clip={"x": x, "y": bar[1] + 2, "width": w, "height": bar[3] - 4}))).convert("L")
    rows = [r for r in range(im.height) if any(im.getpixel((c, r)) < 110 for c in range(im.width))]
    ink = bar[1] + 2 + (rows[0] + rows[-1] + 1) / 2 / dpr
    dot = pg.evaluate(box, ".ki")
    assert abs(dot[1] + dot[3] / 2 - mid) <= .6 and abs(ink - mid) <= 1.0, (browser.engine, round(ink - mid, 2))
    pg.close()


@pytest.mark.parametrize("dark", [False, True], ids=["light", "dark"])
@pytest.mark.parametrize("vp", [PHONE, DESKTOP], ids=["phone", "desktop"])
def test_the_screen_lists_what_to_remember_first(browser, urls, vp, dark):
    pg = browser.new_page(viewport=vp)
    pg.goto(urls["check"])
    if dark:
        pg.evaluate("document.getElementById('theme').checked=true")
    pg.locator(".tile[for=pg-notes]").click()
    rest(pg)
    s = pg.locator("section[data-pg=notes]")
    assert s.locator("h2").inner_text() == "當地須知"
    assert s.locator("h3").all_inner_texts()[0] == "一定要知道"
    assert s.locator(".ckg").first.locator(".ci").count() == 5
    from test_reader_card_edges import EDGES
    cards = pg.evaluate(EDGES, "section[data-pg=notes] .ci")
    assert cards and not [c for c in cards if c["left"] < c["min"] - .01 or c["right"] > c["max"] + .01], cards
    s.locator(".ci summary").first.click()
    s.locator(".ci .lnk a").first.wait_for(state="visible")
    if vp is DESKTOP:
        assert pg.locator(".page.home").is_visible()             # an overlay over the calendar
    pg.close()


def test_the_checklist_carries_what_to_do_before_leaving(browser, urls):
    pg = browser.new_page(viewport=PHONE)
    pg.goto(urls["check"])
    _go(pg, "pg-checklist")
    assert "先裝交通卡 App" in pg.locator("section[data-pg=checklist]").inner_text()
    pg.close()


def test_the_screen_swipes_back_home(pw, urls):
    from test_reader_publish import _cur, _drag, _new, _touch
    cr = pw.chromium.launch()
    ctx, pg = _new(cr, ANDROID, urls["publish"], touch=True, errors=[])
    t = _touch(ctx, pg)
    _go(pg, "pg-notes")
    _drag(pg, t, 60, 500, 120, 0)
    assert _cur(pg) == "pg-notes"
    _drag(pg, t, 60, 500, 260, 0)
    assert _cur(pg) == "pg-home"
    ctx.close()
    cr.close()
