"""#52: a taxi ride costs more than its meter -- the cost lists meter, luggage and tolls apart."""
from scripts.cost import taxi_failures, taxi_warnings
from scripts.gate import run_gate
from scripts.orchestration import route_gate_failures
from scripts.render.markdown import render_markdown_page
from tests.local_notes_fixture import local_notes, note
from tests.mech_fixtures import build_gate_inputs, rederive_kwargs

EXTRAS = [{"kind": "luggage", "amount": 6, "currency": "HKD", "per": "件"},
          {"kind": "toll", "amount": 25, "currency": "HKD", "per": "趟"}]


def item(parts=None, amount=231, **over):
    parts = parts if parts is not None else [
        {"kind": "meter", "label": "跳錶", "amount": 200}, {"kind": "luggage", "label": "行李 1 件", "amount": 6},
        {"kind": "toll", "label": "隧道", "amount": 25}]
    return {"category": "transport", "label": "機場到旅館計程車", "amount": amount, "mode": "taxi", "parts": parts, **over}


def cost(*items):
    return {"currency": "HKD", "as_of": "2026-07-06", "line_items": list(items),
            "total": sum(i["amount"] for i in items)}


NOTES = local_notes([note(extras=EXTRAS)])


def test_a_split_ride_passes():
    assert taxi_failures(cost(item()), NOTES) == []


def test_a_ride_with_no_split_fails():
    assert taxi_failures(cost(item(parts=[])), NOTES)
    unmarked = {"category": "transport", "label": "計程車", "amount": 200}
    assert taxi_failures(cost(unmarked), NOTES)
    assert taxi_failures(cost(unmarked), None) == []           # a trip older than the notes


def test_the_parts_add_up():
    assert any("231" in f and "300" in f for f in taxi_failures(cost(item(amount=300)), NOTES))


def test_a_ride_has_a_meter_or_a_fixed_fare():
    only = [{"kind": "luggage", "label": "行李", "amount": 6}]
    assert any("meter" in f for f in taxi_failures(cost(item(parts=only, amount=6)), None))


def test_every_extra_the_notes_found_is_counted_or_said_to_be_zero():
    no_toll = item()["parts"][:2]
    assert any("toll" in f for f in taxi_failures(cost(item(parts=no_toll, amount=206)), NOTES))
    zero = no_toll + [{"kind": "toll", "label": "隧道", "amount": 0}]
    assert any("toll" in f for f in taxi_failures(cost(item(parts=zero, amount=206)), NOTES))
    zero[2]["note"] = "不過海"
    assert taxi_failures(cost(item(parts=zero, amount=206)), NOTES) == []


def test_the_gate_runs_it_and_sends_it_back_to_cost_rollup():
    pois, it = build_gate_inputs()
    rep = run_gate(pois, it, advisory={"items": []}, local_notes=NOTES,
                   **rederive_kwargs(cost=cost(item(parts=[]))))
    assert {"name": "taxi_costs_split", "passed": False} in rep["checks"]
    assert route_gate_failures([f for f in rep["failures"] if f.startswith("cost ")]) == "tripwork:cost-rollup"


def test_rides_missing_from_the_cost_are_a_warning():
    ride = {"slot": "move", "mode": "taxi", "from": "A", "to": "B"}
    trip = {"days": [{"date": "2026-08-01", "rows": [ride, dict(ride), dict(ride)]}]}
    assert "3" in taxi_warnings(cost(item()), trip)[0]
    assert taxi_warnings(cost(item(rides=3)), trip) == []


def test_the_markdown_page_shows_the_split():
    pois, it = build_gate_inputs()
    page = render_markdown_page(it, {p["id"]: p for p in pois}, cost(item()))
    assert "跳錶 200、行李 1 件 6、隧道 25" in page


def test_a_ride_at_home_owes_no_local_extras_and_covers_no_ride_abroad():
    home = item(parts=[{"kind": "meter", "label": "跳錶", "amount": 266}], amount=266, at_home=True)
    assert taxi_failures(cost(home), NOTES) == []
    assert taxi_failures(cost(dict(home, amount=300)), NOTES)          # its parts still add up
    trip = {"days": [{"date": "2026-08-01", "rows": [{"slot": "move", "mode": "taxi"}]}]}
    assert taxi_warnings(cost(home), trip)
    assert taxi_warnings(cost(home, item()), trip) == []


def test_the_schema_takes_a_ride_at_home():
    import json
    import pathlib
    import jsonschema
    schema = json.loads((pathlib.Path(__file__).parent.parent / "schemas/cost.schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(item(at_home=True), schema["properties"]["line_items"]["items"])
