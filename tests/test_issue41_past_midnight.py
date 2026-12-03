"""#41: a day whose last stops run past midnight. The reader compared minutes after
midnight, so 23:58 + 10 min against a 00:08 stop read 1448 vs 8 and flagged 「時間偏緊」.
Made-up places; the shipped reader and transfer helpers are called."""
import copy

from bs4 import BeautifulSoup

from scripts.render.reader import render_reader
from scripts.transfer import bare_joins, wait_mins
from tests.reader_fixture import _mv, itinerary, poi_map, reader_kwargs


def _late_day(late_time="00:08"):
    itin = itinerary()
    pm = copy.deepcopy(poi_map())
    a, b = "hak-asaichi", "hak-goryokaku"
    pm[a]["hours"] = dict(pm[a].get("hours") or {}, typical_visit_mins=40)
    rows = [_mv("walk", 0.5, 8),
            {"slot": "visit", "time": "23:18", "poi_id": a, "text": "夜間散步"},
            dict(_mv("taxi", 3, 10), time="23:58"),
            {"slot": "meal", "time": late_time, "poi_id": b, "text": "深夜甜點"},
            _mv("walk", 0.5, 8)]
    itin["days"][1]["rows"] = rows
    itin["days"][1].pop("alternatives", None)
    return itin, pm


def _day2(itin, pm):
    html = render_reader(itin, pm, **reader_kwargs())
    return BeautifulSoup(html, "html.parser").select_one('section[data-pg="d2"] .list')


def test_an_on_time_arrival_after_midnight_is_not_tight():
    d = _day2(*_late_day())
    assert not d.select(".tight"), d.select_one(".tight")


def test_a_real_late_arrival_after_midnight_is_still_tight():
    d = _day2(*_late_day("00:02"))                  # leaves 23:58, 10 min -> 00:08, after 00:02
    assert "預計 00:08 才到" in d.select_one(".tight").get_text()


def test_an_earlier_time_the_same_evening_is_not_taken_for_tomorrow():
    itin, pm = _late_day("23:40")                   # before the 23:58 departure: a real squeeze
    assert _day2(itin, pm).select_one(".tight")


def test_a_wait_across_midnight_is_counted_forward():
    rows = [dict(_mv("rail", 10, 20), time="23:50"), {"slot": "transfer", "place": "示意駅", "text": "等"},
            dict(_mv("rail", 10, 20), time="00:25")]
    assert wait_mins(rows, 1) == 15
    it = {"days": [{"date": "2030-01-02", "rows": [rows[0], rows[2]]}]}
    assert [g for *_x, g in bare_joins(it)] == [15]


def test_a_flight_after_midnight_is_judged_on_the_same_night():
    from scripts.airport import check_in_failures
    day = lambda drive_at, mins: {"days": [{"date": "2030-01-02", "rows": [
        dict(_mv("drive", 40, mins), time=drive_at),
        dict(_mv("flight", 2000, 200), time="01:30", check_in_close_mins=60)]}]}
    assert check_in_failures(day("23:00", 30)) == []                 # 23:30, needed by 23:30
    f = check_in_failures(day("23:00", 45))                           # 23:45 > 23:30
    assert len(f) == 1 and "23:45" in f[0] and "23:30" in f[0]
