"""#52: what a traveller has to know on the spot -- asked by a question list that is the
same for every country, answered per trip, checked by the gate."""
import copy
import datetime
import pathlib
import re

import pytest
import yaml

from scripts import local_notes as L
from scripts.gate import run_gate
from scripts.orchestration import EXPORT_GATE_INPUTS, GATE_INPUTS, route_gate_failures
from scripts.paths import artifact_path, report_path
from scripts.validate_artifact import validate_file
from tests.cli_helpers import run_main
from tests.local_notes_fixture import local_notes, note, src
from tests.mech_fixtures import build_full_trip, build_gate_inputs, rederive_kwargs, write_artifact
from tests.test_next_stage import _next

ROOT = pathlib.Path(__file__).resolve().parent.parent
QUESTION_FILE = ROOT / "skills" / "local-notes" / "references" / "questions.md"


def itin(*rows, lodging=None):
    return {"days": [{"date": "2026-08-01", "rows": list(rows), **({"lodging": lodging} if lodging else {})}]}


TAXI = {"slot": "move", "mode": "taxi", "from": "A", "to": "B"}


# ---- the question list ----

def test_the_question_file_and_the_code_name_the_same_questions():
    text = QUESTION_FILE.read_text(encoding="utf-8")
    assert re.findall(r"^- \*\*([A-Z]\d)\*\*", text, re.M) == list(L.QUESTIONS)


def test_the_question_file_carries_no_answers():
    """Questions travel to every country; an amount or a currency in them is an answer."""
    text = QUESTION_FILE.read_text(encoding="utf-8")
    body = "\n".join(l for l in text.splitlines() if l.startswith("- **"))
    assert not re.search(r"HK\$|NT\$|¥|€|฿|\d+\s*(元|圓|円|歐元|港幣|泰銖)", body)


# ---- which groups a trip has to answer ----

@pytest.mark.parametrize("row, group", [
    (TAXI, "T"), ({"slot": "move", "mode": "rail"}, "B"), ({"slot": "move", "mode": "bus"}, "B"),
    ({"slot": "move", "mode": "ferry"}, "B"), ({"slot": "meal", "poi_id": "x"}, "E"),
    ({"slot": "visit", "poi_id": "x"}, "V"), ({"slot": "lodging", "poi_id": "x"}, "S")])
def test_a_group_is_asked_when_the_itinerary_has_the_action(row, group):
    assert group in L.groups_used(itin(row))
    assert group not in L.groups_used(itin({"slot": "move", "mode": "walk"}))


def test_a_taxi_leg_counts_even_when_the_row_only_points_at_it():
    row = {"slot": "move", "leg_index": 0}
    assert "T" in L.groups_used(itin(row), {"legs": [{"mode": "taxi"}]})


def test_money_daily_dates_and_open_questions_are_always_asked():
    assert L.groups_used(itin()) == {"M", "D", "N", "X"}


# ---- the gate ----

def test_complete_notes_pass():
    assert L.failures(local_notes([note()]), itin(TAXI)) == []


def test_a_taxi_with_an_unanswered_taxi_question_fails():
    doc = local_notes()
    doc["answers"] = [a for a in doc["answers"] if not a["q"].startswith("T")]
    fails = L.failures(doc, itin(TAXI))
    assert len(fails) == 1 and all(q in fails[0] for q in ("T1", "T2", "T5"))
    assert L.failures(doc, itin()) == []                      # no taxi: not asked


def test_found_needs_a_note_and_a_note_needs_found():
    assert any("T2" in f for f in L.failures(local_notes(T2="found"), itin(TAXI)))
    doc = local_notes([note()])
    for a in doc["answers"]:
        if a["q"] == "T2":
            a.update(result="same", searched=["x"])
    assert any("T2" in f for f in L.failures(doc, itin(TAXI)))


@pytest.mark.parametrize("result", ["same", "not_found"])
def test_same_and_not_found_say_what_was_looked_at(result):
    doc = local_notes(M1=result)
    next(a for a in doc["answers"] if a["q"] == "M1")["searched"] = []
    assert any("M1" in f and "searched" in f for f in L.failures(doc, itin()))


@pytest.mark.parametrize("claim", ["price", "rule", "fine", "app"])
@pytest.mark.parametrize("source", [src("https://blog.example/a", official=False),
                                    src("https://transport.gov.example/fare", opened=False),
                                    src("https://www.google.com/search?q=fare")])
def test_a_must_price_or_rule_needs_an_official_page_that_was_opened(claim, source):
    bad = note(claim=claim, sources=[source])
    assert any("note 0" in f and "official" in f for f in L.failures(local_notes([bad]), itin(TAXI)))
    assert L.failures(local_notes([dict(bad, weight="nice")]), itin(TAXI)) == []


def test_a_custom_needs_two_independent_sites_one_of_them_opened():
    one = note("E1", claim="custom", place="meal", sources=[src("https://a.example/1", False), src("https://a.example/2", False)])
    assert any("two" in f for f in L.failures(local_notes([one]), itin()))
    two = dict(one, sources=[src("https://a.example/1", False), src("https://b.example/2", False, opened=False)])
    assert L.failures(local_notes([two]), itin()) == []
    shut = dict(one, sources=[src("https://a.example/1", False, False), src("https://b.example/2", False, False)])
    assert any("opened" in f for f in L.failures(local_notes([shut]), itin()))


def test_a_must_tip_needs_one_opened_page():
    bad = note("X1", claim="tip", place="general", sources=[src("https://a.example/1", False, False)])
    assert any("opened" in f for f in L.failures(local_notes([bad]), itin()))


def test_at_most_twelve_must_notes():
    many = [note(title=f"第 {i} 件") for i in range(13)]
    assert any("13" in f and "12" in f for f in L.failures(local_notes(many), itin(TAXI)))
    assert L.failures(local_notes(many[:12]), itin(TAXI)) == []


def test_note_text_goes_through_the_page_text_checks():
    leaky = note(text="先去(poi-1)再付錢")
    fails = L.failures(local_notes([leaky]), itin(TAXI), pois=[{"id": "poi-1"}])
    assert fails and all(f.startswith("local notes ") for f in fails)


def test_an_unknown_or_repeated_question_fails():
    doc = local_notes()
    doc["answers"].append(dict(doc["answers"][0]))
    assert any("more than once" in f for f in L.failures(doc, itin()))


# ---- wired into run_gate, the CLI, the oracle ----

def _gate(doc, rows=None):
    pois, it = build_gate_inputs()
    if rows:
        it["days"][0]["rows"][0].update(rows)
    return run_gate(pois, it, advisory={"items": []}, local_notes=doc, **rederive_kwargs())


def test_run_gate_reports_the_check():
    good = _gate(local_notes())
    assert good["status"] == "pass", good["failures"]
    assert {"name": "local_notes_complete", "passed": True} in good["checks"]
    doc = local_notes()
    doc["answers"] = [a for a in doc["answers"] if a["q"] != "E2"]
    bad = _gate(doc)
    assert bad["status"] == "fail" and {"name": "local_notes_complete", "passed": False} in bad["checks"]
    assert route_gate_failures(bad["failures"]) == "tripwork:local-notes"


def _cli_gate(tmp_path, mutate):
    t, w = build_full_trip(tmp_path)
    mutate(t)
    r = run_main("scripts.gate", [t, "--work-dir", w])
    return r, yaml.safe_load(report_path(w, "gate-report.yaml").read_text(encoding="utf-8")), t, w


def _move_trip(t, start):
    """The fixture trip ended in the past; an upcoming one ends after today."""
    p = artifact_path(t, "trip-brief.yaml")
    b = yaml.safe_load(p.read_text(encoding="utf-8"))
    b["dates"] = {"start": start.isoformat(), "end": (start + datetime.timedelta(days=1)).isoformat()}
    write_artifact(p, b)


def test_a_trip_still_ahead_without_the_file_fails_and_routes(tmp_path):
    def m(t):
        artifact_path(t, "local-notes.yaml").unlink()
        _move_trip(t, datetime.date.today() + datetime.timedelta(days=20))
    r, rep, _, _ = _cli_gate(tmp_path, m)
    assert r.returncode == 1
    assert any("local-notes.yaml absent" in f for f in rep["failures"])
    assert route_gate_failures(["local-notes.yaml absent — x"]) == "tripwork:local-notes"


def test_a_trip_already_over_without_the_file_passes_with_a_notice(tmp_path):
    r, rep, _, _ = _cli_gate(tmp_path, lambda t: artifact_path(t, "local-notes.yaml").unlink())
    assert r.returncode == 0, rep["failures"]
    assert any("local-notes.yaml" in n for n in rep["notices"])


def test_the_oracle_asks_for_notes_before_the_cost_and_does_not_reopen_a_finished_trip(tmp_path):
    t, w = build_full_trip(tmp_path)
    artifact_path(t, "local-notes.yaml").unlink()
    assert _next(t, w)["next"] != "tripwork:local-notes"           # an itinerary is already there
    artifact_path(t, "itinerary.yaml").unlink()
    artifact_path(t, "cost.yaml").unlink()
    out = _next(t, w)
    assert out["next"] == "tripwork:local-notes" and "rule 9.5" in out["reason"]


def test_both_gates_read_the_file():
    assert "local-notes.yaml" in GATE_INPUTS and "local-notes.yaml" in EXPORT_GATE_INPUTS


def test_old_answers_get_a_notice_before_departure():
    brief = {"dates": {"start": "2026-08-20", "end": "2026-08-22"}}
    assert any("30" in n for n in L.notices(local_notes(), brief))
    assert L.notices(local_notes(), {"dates": {"start": "2026-07-20", "end": "2026-07-22"}}) == []


# ---- schema ----

def test_schema(tmp_path):
    def code(doc):
        p = tmp_path / "local-notes.yaml"
        p.write_text(yaml.safe_dump(doc, allow_unicode=True), encoding="utf-8")
        return validate_file(p)[0]
    good = local_notes([note(extras=[{"kind": "luggage", "amount": 6, "currency": "HKD", "per": "件"}], modes=["taxi"])])
    assert code(good) == 0
    for path, value in (("place", "somewhere"), ("claim", "rumour"), ("q", "Z9")):
        bad = copy.deepcopy(good)
        bad["notes"][0][path] = value
        assert code(bad) != 0, path


# ---- what the page prints ----

def test_wording_marks_come_from_the_data():
    unofficial = note(weight="nice", sources=[src("https://blog.example/a", official=False)])
    assert L.text_of(unofficial).startswith("據報導，")
    assert not L.text_of(note()).startswith("據報導")
    custom = note("E1", claim="custom", text="先用熱茶沖洗餐具。")
    assert L.text_of(custom) == "先用熱茶沖洗餐具。不是每家都這樣。"


def test_notes_for_a_row():
    doc = local_notes([note(), note("B2", title="退卡", modes=["rail"]), note("B4", title="別飲食"),
                       note("E2", title="茶位", place="meal", weight="nice"), note("M1", title="現金", place="before")])
    titles = lambda **k: [n["title"] for n in L.notes_for(doc, **k)]
    assert titles(place="move", mode="taxi") == ["後車廂放行李要加錢"]
    assert titles(place="move", mode="rail") == ["退卡", "別飲食"]
    assert titles(place="move", mode="bus") == ["別飲食"]
    assert titles(place="move", mode="walk") == []
    assert titles(place="meal") == ["茶位"] and titles(place="meal", weight="must") == []


# ---- the ride to the airport at home is not abroad ----

FLIGHT = {"slot": "move", "mode": "flight"}


def _round_trip(first=(), last=()):
    return {"days": [{"date": "2026-08-01", "rows": [dict(TAXI, text="家"), FLIGHT, *first]},
                     {"date": "2026-08-02", "rows": [*last, dict(FLIGHT), dict(TAXI, text="回家")]}]}


def test_rides_before_the_first_and_after_the_last_flight_are_at_home():
    assert "T" not in L.groups_used(_round_trip())
    assert "T" in L.groups_used(_round_trip(first=[dict(TAXI)]))
    assert "T" in L.groups_used(_round_trip(last=[dict(TAXI)]))


def test_a_trip_with_one_flight_or_none_keeps_every_other_row():
    one = {"days": [{"date": "2026-08-01", "rows": [dict(TAXI), dict(FLIGHT)]}, {"date": "2026-08-02", "rows": [dict(TAXI, text="當地")]}]}
    assert [r.get("text") for _d, r in L.rows_away(one) if r["mode"] == "taxi"] == ["當地"]
    back = {"days": [{"date": "2026-08-01", "rows": [dict(TAXI)]}, {"date": "2026-08-02", "rows": [dict(FLIGHT), dict(TAXI, text="家")]}]}
    assert [r.get("text") for _d, r in L.rows_away(back) if r["mode"] == "taxi"] == [None]


def test_the_page_marks_the_first_taxi_abroad_not_the_one_at_home():
    from types import SimpleNamespace
    from scripts.render.reader.local_notes import plan
    trip = _round_trip(first=[dict(TAXI, text="當地"), dict(TAXI, text="第二趟")])
    ctx = SimpleNamespace(days=trip["days"], legs=None, local_notes=local_notes([note()]))
    marked = plan(ctx)
    assert [r.get("text") for d in trip["days"] for r in d["rows"] if id(r) in marked] == ["當地"]


def test_a_must_for_before_departure_joins_the_checklist():
    n = note("B1", title="先裝交通卡 App", text="出發前先加卡。", place="before", claim="app")
    nice = dict(n, title="可有可無", weight="nice")
    items = L.checklist_items(local_notes([n, nice, note()]))
    assert [i["task"] for i in items] == ["先裝交通卡 App"]
    assert items[0]["kind"] == "出發前確認" and items[0]["detail"] == "出發前先加卡。"
    assert items[0]["links"] == [{"label": "示意來源", "url": "https://transport.gov.example/fare"}]


def test_a_must_about_the_lodging_stands_at_the_first_check_in():
    from types import SimpleNamespace
    from scripts.render.reader.local_notes import plan
    days = [{"date": d, "rows": [{"slot": "lodging", "poi_id": "h"}]} for d in ("2026-08-01", "2026-08-02")]
    ctx = SimpleNamespace(days=days, legs=None, local_notes=local_notes([note("S1", title="押金", place="stay", claim="tip")]))
    assert [i for i, d in enumerate(days) for r in d["rows"] if id(r) in plan(ctx)] == [0]


def test_a_taxi_note_comes_back_every_day_on_the_first_ride_only():
    from types import SimpleNamespace
    from scripts.render.reader.local_notes import plan
    days = [{"date": d, "rows": [dict(TAXI), dict(TAXI)]} for d in ("2026-08-01", "2026-08-02")]
    marked = plan(SimpleNamespace(days=days, legs=None, local_notes=local_notes([note()])))
    assert [[id(r) in marked for r in d["rows"]] for d in days] == [[True, False], [True, False]]


def test_an_overnight_flight_home_leaves_the_last_days_taxi_at_home():
    days = [{"date": "2026-08-01", "rows": [dict(FLIGHT), dict(TAXI, text="當地")]},
            {"date": "2026-08-02", "rows": [{"slot": "visit"}, dict(FLIGHT)]},
            {"date": "2026-08-03", "rows": [dict(TAXI, text="家")]}]
    taxis = lambda: [r["text"] for _d, r in L.rows_away({"days": days}) if r.get("mode") == "taxi"]
    assert taxis() == ["當地"]
    days[2]["rows"].append({"slot": "visit"})          # a flight between two places abroad
    assert taxis() == ["當地", "家"]


def test_a_different_plug_has_to_reach_the_checklist():
    """A traveller bought an adapter on the spot: the page knew about the plug, the checklist did not."""
    trip = {"days": []}
    plug = note("D6", title="帶英式三孔轉接頭", text="當地插座是三孔方腳，扁插插不進去。", place="before", claim="tip")
    assert "D6" in L.QUESTIONS and any("D6" in f for f in L.failures(dict(local_notes(), answers=[]), trip))
    assert L.failures(local_notes([plug]), trip) == []
    assert [i["task"] for i in L.checklist_items(local_notes([plug]))] == ["帶英式三孔轉接頭"]
    for wrong in (dict(plug, weight="nice"), dict(plug, place="general")):
        assert any("D6" in f and "checklist" in f for f in L.failures(local_notes([wrong]), trip)), wrong
