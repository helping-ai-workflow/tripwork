"""Trip-cost aggregation — pure, currency-agnostic. The cost-rollup skill converts
all amounts to one primary currency before calling these functions. Mirrors the
pure-function style of legs.py / facilities.py.
"""

def sum_costs(line_items):
    """Sum same-currency line items.

    line_items: [{"category": str, "amount": number}, ...].
    Returns {"by_category": {category: subtotal}, "total": grand_total}.
    """
    by_category = {}
    for item in line_items:
        cat = item.get("category", "other")
        amount = item.get("amount")
        if not isinstance(amount, (int, float)) or isinstance(amount, bool):
            raise ValueError(
                f"line item '{item.get('label') or cat}' has no numeric 'amount' "
                "(record unknown costs as an explicit estimate or exclude with an "
                "estimate_note — never silently zero them)")
        by_category[cat] = by_category.get(cat, 0) + amount
    return {"by_category": by_category, "total": sum(by_category.values())}


def lodging_line_amount(cost, nights, rooms=1):
    """Total cost of one stop's lodging, multiplying the per-room `amount` by rooms
    (and by nights when the basis is per_night). (P6)

    `cost` is an accommodations cost dict ``{amount, basis}`` whose `amount` is the
    price PER ROOM. basis ``per_night`` -> amount × nights × rooms; basis ``total``
    -> amount × rooms (a per-room total for the whole stay). `rooms` defaults to 1.
    cost-rollup builds the lodging line item with this before handing it to sum_costs.
    """
    amount = cost.get("amount")
    if not isinstance(amount, (int, float)) or isinstance(amount, bool):
        raise ValueError(
            "lodging cost has no numeric 'amount' (record an explicit estimate; "
            "never silently zero a room cost)")
    rooms = rooms or 1
    if cost.get("basis", "per_night") == "per_night":
        return amount * nights * rooms
    return amount * rooms  # basis == "total": per-room total for the whole stay


def incidental_total(daily_amount, days):
    """The user-supplied daily incidental allowance times the number of days."""
    return daily_amount * days


def pass_break_even(individual_fares, pass_price, travellers=1):
    """Compare buying a pass vs paying each covered leg fare individually.

    individual_fares: list of numbers (the per-person fares of the legs the pass covers).
    pass_price: the per-person pass price. travellers: head count (default 1) — both
    sides scale by it so the returned `individual_total` / `pass_price` / `saving` are
    GROUP totals (what cost-rollup adds to the trip total). The `use_pass` decision is
    head-count-invariant (both sides scale equally) but the magnitudes are not — a
    multi-traveller trip was previously under-counted by the head count. (F2, P6-twin)

    Returns {"individual_total", "pass_price", "use_pass", "saving"} where use_pass is
    True only when the pass is strictly cheaper, and saving is the absolute difference.
    """
    travellers = travellers or 1
    individual_total = sum(individual_fares) * travellers
    group_pass_price = pass_price * travellers
    use_pass = group_pass_price < individual_total
    saving = abs(individual_total - group_pass_price)
    return {"individual_total": individual_total, "pass_price": group_pass_price,
            "use_pass": use_pass, "saving": saving}


def over_budget(total, budget_amount):
    """True if the estimated total exceeds the budget (strict)."""
    return total > budget_amount


_TAXI_WORDS = ("計程車", "的士", "taxi")


def _num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else 0


def taxi_items(cost):
    return [(i, li) for i, li in enumerate((cost or {}).get("line_items") or [])
            if isinstance(li, dict) and li.get("mode") == "taxi"]


def taxi_failures(cost, local_notes=None):
    """#52: a taxi ride's cost lists its meter (or fixed fare) and every extra apart, and the
    parts add up. An extra local-notes.yaml found for this trip has its own part; 0 is a
    fine amount when `note` says why. Items are named by index, never by label: these lines
    are routed by substring (scripts/orchestration.py::_ROUTES)."""
    from scripts.local_notes import extras
    out, abroad = [], sorted(extras(local_notes))
    if local_notes is not None:             # a trip older than the notes keeps its plain items
        for i, li in enumerate((cost or {}).get("line_items") or []):
            if isinstance(li, dict) and li.get("mode") != "taxi" and any(
                    w in str(li.get("label") or "").lower() for w in _TAXI_WORDS):
                out.append(f"cost taxi item {i} is not marked mode: taxi with its parts")
    for i, li in taxi_items(cost):
        parts = [p for p in li.get("parts") or [] if isinstance(p, dict)]
        kinds = {p.get("kind"): p for p in parts}
        if not parts:
            out.append(f"cost taxi item {i} lists no parts (meter, luggage, tolls ...)")
            continue
        total = sum(_num(p.get("amount")) for p in parts)
        if abs(total - _num(li.get("amount"))) > 0.01:
            out.append(f"cost taxi item {i} amount {li.get('amount')} but its parts add up to {total}")
        if not {"meter", "fixed"} & set(kinds):
            out.append(f"cost taxi item {i} has no meter or fixed part")
        for k in [] if li.get("at_home") else abroad:      # at home the notes do not apply
            if k not in kinds:
                out.append(f"cost taxi item {i} leaves out {k}, which the local research says is charged")
            elif not _num(kinds[k].get("amount")) and not kinds[k].get("note"):
                out.append(f"cost taxi item {i} counts {k} as 0 without a note saying why")
    return out


def taxi_warnings(cost, itinerary, legs=None):
    """Taxi rides at the destination the estimate leaves out."""
    from scripts.local_notes import row_mode, rows_away
    if cost is None:
        return []
    rides = sum(1 for _d, r in rows_away(itinerary, legs)
                if r.get("slot") == "move" and row_mode(r, legs) == "taxi")
    counted = sum(li.get("rides") or 1 for _i, li in taxi_items(cost) if not li.get("at_home"))
    return [f"{rides} taxi rides in the itinerary, {counted} in the cost estimate -- add the rest, "
            "split into meter and extras"] if rides > counted else []


def parts_line(item):
    """'跳錶 200、行李 1 件 6' -- a taxi item's split, for the pages; '' without one."""
    parts = [p for p in item.get("parts") or [] if isinstance(p, dict)]
    return "、".join(f"{p.get('label')} {_num(p.get('amount')):,g}" for p in parts)
