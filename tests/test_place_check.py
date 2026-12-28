"""#53: a place id that opens a building or a road, not the hotel."""
import pytest

from scripts.gate import run_gate
from scripts.orchestration import route_gate_failures
from scripts.place_check import place_kind
from scripts.verify import has_existence_proof
from tests import mech_fixtures as F
from tests.mech_fixtures import rederive_kwargs

PID = "ChIJxxxxxxxxxxxxxxxxxxxxxxx"


@pytest.mark.parametrize("types, kind", [
    (["hotel", "lodging", "point_of_interest", "establishment"], "place"),
    (["premise", "street_address"], "building"), (["subpremise"], "building"),
    (["street_address"], "address"), (["plus_code"], "address"), (["route"], "road"),
    (["neighborhood", "political"], "area"), (["sublocality_level_1", "sublocality", "political"], "area"),
    (["bus_stop", "transit_station", "point_of_interest", "establishment"], "stop"),
    (["tourist_attraction", "route"], "place"), ([], "unknown"), (["geocode"], "unknown")])
def test_place_kind(types, kind):
    assert place_kind(types) == kind


def gate(poi=None, hotel=None):
    pois, acc = F.verified_pois()["pois"], F.accommodations()
    if poi:
        pois[0].update(gmaps_place_id=PID, **({"gmaps_place_check": poi} if poi != "none" else {}))
    if hotel:
        acc["stops"][0]["candidates"][0].update(gmaps_place_id=PID, gmaps_place_check=hotel)
    return run_gate(pois, F.itinerary(), advisory={"items": []}, **rederive_kwargs(accommodations=acc, trip_brief=F.trip_brief()))


def check(kind, has_reviews=True, **over):
    return {"kind": kind, "has_reviews": has_reviews, "as_of": "2026-07-06", **over}


@pytest.mark.parametrize("kind", ["building", "address", "road", "area"])
def test_a_link_to_a_building_fails_at_the_stage_that_wrote_it(kind):
    rep = gate(hotel=check(kind))
    assert {"name": "map_links_open_the_place", "passed": False} in rep["checks"]
    assert route_gate_failures(rep["failures"]) == "tripwork:accommodation-research"
    assert route_gate_failures(gate(poi=check(kind))["failures"]) == "tripwork:source-verify"


def test_a_street_that_is_the_sight_says_so():
    assert gate(poi=check("road", exempt_reason="這條街本身就是景點"))["status"] == "pass"


def test_no_reviews_is_a_warning_and_a_bus_stop_is_exempt():
    rep = gate(hotel=check("place", False))
    assert rep["status"] == "pass" and any("review" in w for w in rep["warnings"])
    assert not any("review" in w for w in gate(poi=check("stop", False)).get("warnings") or [])


def test_an_unchecked_place_id_is_a_notice():
    rep = gate(poi="none")
    assert rep["status"] == "pass" and any("gmaps_place_check" in n for n in rep["notices"])
    assert not any("gmaps_place_check" in n for n in gate().get("notices") or [])


def test_a_buildings_place_id_does_not_prove_the_business_exists():
    assert has_existence_proof({"gmaps_place_id": PID})
    assert not has_existence_proof({"gmaps_place_id": PID, "gmaps_place_check": check("building")})


@pytest.mark.parametrize("kind", ["road", "area"])
def test_a_sight_that_is_a_street_keeps_its_proof_when_exempt(kind):
    poi = {"gmaps_place_id": PID, "gmaps_place_check": check(kind)}
    assert not has_existence_proof(poi)
    poi["gmaps_place_check"]["exempt_reason"] = "這條街本身就是景點"
    assert has_existence_proof(poi)
