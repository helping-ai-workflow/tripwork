"""What a map link opens (#53). A name + address search on Google Maps can return the
building, the address, the road or the district instead of the hotel: the link then opens a
place with no reviews. The consumer's Places lookup asks for `types` and `userRatingCount`,
and records this plugin's own verdict (`gmaps_place_check`), not Google's data -- its terms
let only the place id be kept.
"""
BUILDING = {"premise", "subpremise"}
ADDRESS = {"street_address", "street_number", "plus_code", "intersection", "post_box", "floor", "room"}
ROAD = {"route"}
AREA = {"political", "country", "locality", "neighborhood", "colloquial_area", "archipelago", "continent",
        "postal_code", "postal_town", "postal_code_prefix", "postal_code_suffix"}
STOP = {"bus_stop", "bus_station", "transit_station", "transit_stop", "train_station", "subway_station",
        "light_rail_station", "tram_stop", "ferry_terminal", "taxi_stand"}
WRONG = ("building", "address", "road", "area")
# searchText's `includedType` (with `strictTypeFiltering: true`) for the second search
SEARCH_TYPE = {"lodging": "lodging", "meal": "restaurant"}


def _is_area(t):
    return t in AREA or t.startswith(("administrative_area_level_", "sublocality"))


def place_kind(types):
    """place / stop / building / address / road / area / unknown, from a Places `types` list."""
    ts = [t for t in types or [] if t != "geocode"]
    if any(t in STOP for t in ts):
        return "stop"
    if any(t not in BUILDING | ADDRESS | ROAD and not _is_area(t) for t in ts):
        return "place"
    for kind, names in (("building", BUILDING), ("address", ADDRESS), ("road", ROAD)):
        if any(t in names for t in ts):
            return kind
    return "area" if ts else "unknown"


def _checked(by_id, referenced):
    for pid in sorted(referenced):
        p = by_id.get(pid) or {}
        if p.get("gmaps_place_id"):
            yield pid, p.get("gmaps_place_check") if isinstance(p.get("gmaps_place_check"), dict) else None


def place_failures(by_id, poi_ids, referenced):
    """A scheduled place whose map link opens a building, address, road or district. The
    prefix names the file, so scripts/orchestration.py routes it to its writer."""
    out = []
    for pid, c in _checked(by_id, referenced):
        if c and c.get("kind") in WRONG and not c.get("exempt_reason"):
            who = "POI" if pid in poi_ids else "lodging"
            out.append(f"{who} map link opens the wrong thing: '{pid}' is a {c['kind']} on Google Maps -- "
                       "search again limited to its type")
    return out


def place_warnings(by_id, referenced):
    from scripts.gate import summary_notice
    bare = [pid for pid, c in _checked(by_id, referenced)
            if c and c.get("has_reviews") is False and c.get("kind") != "stop" and not c.get("exempt_reason")]
    return summary_notice("map links open a place with no reviews at all", bare,
                          "likely the wrong record: look for the one with reviews")


def place_notices(by_id, referenced):
    from scripts.gate import summary_notice
    return summary_notice("map place ids have no gmaps_place_check",
                          [pid for pid, c in _checked(by_id, referenced) if c is None],
                          "look the place up again asking for types and userRatingCount")
