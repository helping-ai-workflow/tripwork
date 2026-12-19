"""A2 (2026-12 health check): the itinerary-synthesis "Transit comfort" rule, which only
the agent applied, is now a gate warning. Placeholder places; every check calls the
shipped run_gate / comfort_warnings."""
from scripts.gate import run_gate
from scripts.transit import CROWDED_MODES, comfort_warnings, has_vulnerable_member

PEAK = {"peak_windows": [{"label": "示意 朝", "start": "07:30", "end": "09:00", "days": ["mon", "tue", "wed", "thu", "fri"]}],
        "walks": [{"poi_id": "far", "station": "示意駅", "mins": 19},
                  {"poi_id": "near", "station": "示意駅", "mins": 8},
                  {"poi_id": "unused", "station": "示意駅", "mins": 30}]}
ELDER = {"members": [{"name": "成員1", "notes": "成人"}, {"name": "成員2", "notes": "長輩、體力不好"}]}
ADULTS = {"members": [{"name": "成員1", "notes": "成人"}, {"name": "成員2", "notes": "成人"}]}


def mv(time, mode="rail"):
    return {"slot": "move", "time": time, "mins": 20, "mode": mode, "from": "示意駅", "to": "示意公園",
            "basis": "estimated", "estimate_method": "示意", "text": "移動"}


def itin(rows, date="2030-01-07"):      # a Monday
    return {"days": [{"date": date, "rows": rows}]}


def stop(pid):
    return {"slot": "visit", "poi_id": pid, "text": "看"}


def test_a_scheduled_long_walk_warns_once_and_names_the_limit():
    w = comfort_warnings(itin([stop("far"), stop("near")]), PEAK, ADULTS, {"far": {"name_display": "遠的公園"}})
    assert len(w) == 1 and "over 15 min" in w[0] and "D1 遠的公園 (19 min from 示意駅)" in w[0]
    assert "near" not in w[0] and "unused" not in w[0]          # under the limit / not scheduled


def test_the_brief_sets_the_walk_limit():
    assert comfort_warnings(itin([stop("near")]), PEAK, {"routing": {"max_walk_mins": 5}}) != []
    assert comfort_warnings(itin([stop("far")]), PEAK, {"routing": {"max_walk_mins": 20}}) == []


def test_a_rush_hour_train_warns_only_with_an_elder_or_child():
    rows = [mv("08:10")]
    assert comfort_warnings(itin(rows), PEAK, ADULTS) == []
    w = comfort_warnings(itin(rows), PEAK, ELDER)
    assert len(w) == 1 and "D1 08:10 示意駅 → 示意公園" in w[0]
    assert has_vulnerable_member({"members": [{"name": "成員3", "notes": "嬰兒推車"}]})


def test_the_peak_rule_skips_walks_taxis_the_weekend_and_off_peak():
    assert set(CROWDED_MODES) == {"rail", "bus"}
    for rows, date in (([mv("08:10", "walk"), mv("08:10", "taxi"), mv("08:10", "drive")], "2030-01-07"),
                       ([mv("08:10")], "2030-01-05"),                 # a Saturday: weekday window
                       ([mv("10:00")], "2030-01-07")):
        assert comfort_warnings(itin(rows, date), PEAK, ELDER) == [], (rows, date)


def test_the_gate_carries_them_as_warnings_not_failures():
    pois = [{"id": "far", "name_display": "遠的公園", "verify_status": "verified"}]
    it = itin([stop("far"), mv("08:10")])
    base = run_gate(pois, it, trip_brief=ELDER)
    with_transit = run_gate(pois, it, trip_brief=ELDER, transit=PEAK)
    assert with_transit["status"] == base["status"] and with_transit["failures"] == base["failures"]
    new = [w for w in with_transit.get("warnings", []) if w not in base.get("warnings", [])]
    assert len(new) == 2 and "遠的公園" in new[0] and "rush-hour" in new[1]
