import pathlib
import re
import pytest

SKILLS = pathlib.Path(__file__).resolve().parent.parent / "skills"

EXPECTED = [
    "using-tripwork", "tripwork-orchestrator", "trip-brief", "destination-research",
    "source-verify", "routing-audit", "accommodation-research", "inter-stop-legs",
    "calendar-check", "seasonal-advisory", "transit-detail", "local-notes", "cost-rollup",
    "itinerary-synthesis", "travel-advisory", "itinerary-gate", "tripwork-export-artifact",
    "export-gate", "tripwork-workspace-shape-preflight", "record-reservation",
]

def _frontmatter(md_text):
    m = re.match(r"^---\n(.*?)\n---\n", md_text, re.DOTALL)
    return m.group(1) if m else None

# Stage skills (everything except the entry skill) must carry a paperwork-style
# Stage Contract table.
STAGE_SKILLS = [n for n in EXPECTED if n != "using-tripwork"]

@pytest.mark.parametrize("name", EXPECTED)
def test_skill_exists_with_frontmatter(name):
    p = SKILLS / name / "SKILL.md"
    assert p.exists(), f"missing skill {name}"
    fm = _frontmatter(p.read_text(encoding="utf-8"))
    assert fm is not None, f"{name} missing frontmatter"
    assert re.search(r"^name:\s*" + re.escape(name) + r"\s*$", fm, re.MULTILINE), f"{name} frontmatter name mismatch"
    assert re.search(r"^description:\s*\S", fm, re.MULTILINE), f"{name} missing description"

@pytest.mark.parametrize("name", STAGE_SKILLS)
def test_stage_skill_has_stage_contract(name):
    text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
    assert "## Stage Contract" in text, f"{name} missing Stage Contract table"
    # Stage Contract must declare the four paperwork fields
    for field in ("Input", "Output", "Stop condition", "Next stage"):
        assert field in text, f"{name} Stage Contract missing '{field}'"

def test_export_gate_runs_on_merged_pois():   # D8: photo checks need post-apply_media pois
    # The gate's photo_has_attribution + no_nondistributable_photo_source checks see a
    # `photo`/`photo_source` only on the MERGED pois (apply_media output). Feeding it the
    # canonical verified-pois.yaml (which never carries photos, per PR6) makes those
    # checks spin. The SKILL must document the media overlay before the gate.
    text = (SKILLS / "export-gate" / "SKILL.md").read_text(encoding="utf-8")
    assert "verified-pois-media" in text
    assert "apply_media" in text or "media_merge" in text

def test_entry_skill_has_iron_rules():
    # The Quick Reference roster was dropped (dup of the Pipeline tree, see
    # test_using_tripwork_no_qr_roster.py) — Iron Rules stays.
    text = (SKILLS / "using-tripwork" / "SKILL.md").read_text(encoding="utf-8")
    assert "## Iron Rules" in text
    assert "Source-Verified-First" in text

def test_iron_rule_skills_state_source_verified_first():
    for name in ["source-verify", "travel-advisory"]:
        text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
        assert "Source-Verified-First" in text, f"{name} must state the iron rule"

def test_export_skill_documents_notion_as_md_paste_not_adapter():
    # 0.20.0: Notion is no longer a tracked adapter/deliverable — the agent pastes the
    # gated md via MCP, so it inherits export-gate hygiene with no separate gate.
    text = (SKILLS / "tripwork-export-artifact" / "SKILL.md").read_text(encoding="utf-8")
    assert "Notion" in text
    assert "not a tracked adapter" in text
    assert "MCP" in text

def test_synthesis_documents_move_from_to():   # G2 — authoring contract must drive the feature
    # G2 added optional row.from/row.to that the renderers turn into an A→B directions chip.
    # The synthesis SKILL must instruct the author to populate them on move rows, else the
    # chip never fires on real data (feature dead-on-arrival).
    text = (SKILLS / "itinerary-synthesis" / "SKILL.md").read_text(encoding="utf-8")
    assert "from" in text and "to" in text
    assert "move" in text and "directions" in text.lower()

def test_source_verify_geocode_uses_name_local():
    # Gate 2 geocode query must use name_local: live Nominatim mis-resolves
    # English descriptor suffixes (e.g. "Togetsukyo Bridge" -> no result while
    # "渡月橋" resolves). Keeps verify consistent with export's name_local usage.
    text = (SKILLS / "source-verify" / "SKILL.md").read_text(encoding="utf-8")
    assert "name_local" in text, "source-verify Gate 2 must geocode by name_local"


def test_preflight_documents_stamp_and_gate():
    text = (SKILLS / "tripwork-workspace-shape-preflight" / "SKILL.md").read_text(encoding="utf-8")
    assert "preflight-completed" in text  # stamp file name
    assert "tripwork-orchestrator" in text          # gates the orchestrator

def test_orchestrator_wires_export_gate_after_export():
    text = (SKILLS / "tripwork-orchestrator" / "SKILL.md").read_text(encoding="utf-8")
    assert "export-gate" in text, "orchestrator must route to export-gate after tripwork-export-artifact"

def test_export_artifact_uses_slug_named_deliverable():
    text = (SKILLS / "tripwork-export-artifact" / "SKILL.md").read_text(encoding="utf-8")
    # D3 renamed the deliverable so it could not clash with synthesis's root
    # itinerary.md; v1.0 removed that intermediate and names every deliverable
    # by the brief's stem through the one path helper.
    assert "scripts/paths.py::deliverable_paths" in text and "<stem>.md" in text, \
        "deliverable names come from the path helper (D3, v1.0)"
    assert "render_day_table" in text, "day table must go through the renderer, not hand-authoring (D5)"

def test_trip_brief_documents_overnight_stops_and_facilities():
    text = (SKILLS / "trip-brief" / "SKILL.md").read_text(encoding="utf-8")
    assert "overnight_stops" in text
    assert "facility_needs" in text

def test_trip_brief_documents_transport():
    text = (SKILLS / "trip-brief" / "SKILL.md").read_text(encoding="utf-8")
    assert "transport" in text

def test_routing_audit_documents_centroid():
    text = (SKILLS / "routing-audit" / "SKILL.md").read_text(encoding="utf-8")
    assert "centroid" in text

def test_source_verify_documents_geocode_degrade():
    text = (SKILLS / "source-verify" / "SKILL.md").read_text(encoding="utf-8")
    assert "resolve_place" in text or "structured" in text
    assert "unverified" in text  # geocode-fail degrades, not rejected

def test_source_verify_documents_geocode_cache():
    text = (SKILLS / "source-verify" / "SKILL.md").read_text(encoding="utf-8")
    assert "geocode-cache" in text

def test_synthesis_documents_lodging_and_coverage():
    text = (SKILLS / "itinerary-synthesis" / "SKILL.md").read_text(encoding="utf-8")
    assert "accommodations" in text
    assert "coverage_gaps" in text

def test_itinerary_gate_documents_lodging_checks():
    text = (SKILLS / "itinerary-gate" / "SKILL.md").read_text(encoding="utf-8")
    assert "overnight_stops_have_lodging" in text
    assert "required_facilities_met" in text

def test_orchestrator_wires_accommodation_research():
    text = (SKILLS / "tripwork-orchestrator" / "SKILL.md").read_text(encoding="utf-8")
    assert "accommodation-research" in text

def test_synthesis_documents_seasonal():
    text = (SKILLS / "itinerary-synthesis" / "SKILL.md").read_text(encoding="utf-8")
    assert "seasonal" in text
    assert "after_dark" in text or "after-dark" in text

def test_orchestrator_wires_seasonal_advisory():
    text = (SKILLS / "tripwork-orchestrator" / "SKILL.md").read_text(encoding="utf-8")
    assert "seasonal-advisory" in text

def test_trip_brief_documents_leg_mode():
    text = (SKILLS / "trip-brief" / "SKILL.md").read_text(encoding="utf-8")
    assert "leg_mode" in text
    assert "max_single_drive_mins" in text

def test_synthesis_documents_legs():
    text = (SKILLS / "itinerary-synthesis" / "SKILL.md").read_text(encoding="utf-8")
    assert "legs.yaml" in text
    assert "last_service" in text or "pass_advice" in text

def test_orchestrator_wires_inter_stop_legs():
    text = (SKILLS / "tripwork-orchestrator" / "SKILL.md").read_text(encoding="utf-8")
    assert "inter-stop-legs" in text

def test_trip_brief_documents_budget():
    text = (SKILLS / "trip-brief" / "SKILL.md").read_text(encoding="utf-8")
    assert "budget" in text
    assert "daily_incidental" in text

def test_accommodation_research_records_numeric_cost():
    text = (SKILLS / "accommodation-research" / "SKILL.md").read_text(encoding="utf-8")
    assert "numeric `cost`" in text or "`cost` (amount" in text

def test_inter_stop_legs_records_fare():
    text = (SKILLS / "inter-stop-legs" / "SKILL.md").read_text(encoding="utf-8")
    assert "`fare`" in text
    assert "pass" in text  # the trip-level pass option

def test_synthesis_documents_cost_summary():
    text = (SKILLS / "itinerary-synthesis" / "SKILL.md").read_text(encoding="utf-8")
    assert "cost.yaml" in text

def test_orchestrator_wires_cost_rollup():
    text = (SKILLS / "tripwork-orchestrator" / "SKILL.md").read_text(encoding="utf-8")
    assert "cost-rollup" in text

def test_accommodation_research_documents_geocode_cache():
    text = (SKILLS / "accommodation-research" / "SKILL.md").read_text(encoding="utf-8")
    assert "geocode-cache" in text

def test_trip_brief_documents_max_walk_mins():
    text = (SKILLS / "trip-brief" / "SKILL.md").read_text(encoding="utf-8")
    assert "max_walk_mins" in text

def test_synthesis_documents_transit():
    text = (SKILLS / "itinerary-synthesis" / "SKILL.md").read_text(encoding="utf-8")
    assert "transit.yaml" in text
    assert "in_peak" in text or "walk_too_far" in text

def test_orchestrator_wires_transit_detail():
    text = (SKILLS / "tripwork-orchestrator" / "SKILL.md").read_text(encoding="utf-8")
    assert "transit-detail" in text


# ---- Wave 3 (v0.14.0) flow + contract guards ----

def _orch():
    return (SKILLS / "tripwork-orchestrator" / "SKILL.md").read_text(encoding="utf-8")

def test_tw054_orchestrator_namespaces_skill_names():
    text = _orch()
    dirnames = {p.name for p in SKILLS.iterdir() if p.is_dir()}
    bare = [n for n in dirnames if re.search(r"(?<!:)`" + re.escape(n) + r"`", text)]
    assert not bare, f"bare (un-namespaced) skill names in orchestrator: {bare}"

def test_tw053_orchestrator_defines_stale_and_ready():
    text = _orch()
    assert "candidate id" in text and "absent from" in text  # stale predicate
    assert re.search(r"\*\*ready\*\*", text)                  # ready defined once

def test_tw027_slug_binding_before_trip_brief():
    text = _orch()
    bind = text.find("Bind `<slug>`")
    first_rule = text.find("No trip-brief.yaml")
    assert 0 <= bind < first_rule, "slug-binding rule must precede the trip-brief rule"
    tb = (SKILLS / "trip-brief" / "SKILL.md").read_text(encoding="utf-8")
    assert "<yyyy-mm>-<destination>" in tb and "already exists" in tb

def test_tw029_orchestrator_fail_routing_and_terminal():
    text = _orch()
    assert "status==fail" in text and "itinerary-synthesis" in text and "accommodation-research" in text
    assert "newer than gate-report.yaml" in text
    assert "pipeline complete" in text

def test_tw031_halt_list_reception_and_banned_only():
    text = _orch()
    assert re.search(r"reception", text) and re.search(r"late check.?in", text)
    assert "`banned`" in text
    assert "regulation risk" not in text

def test_tw055_orchestrator_readback_rule():
    text = _orch()
    assert "stage-state.yaml" in text and "decision" in text
    assert "before" in text.lower() and "re-ask" in text.lower().replace("re-asking", "re-ask")

def test_tw035_travel_advisory_standalone_no_write():
    text = (SKILLS / "travel-advisory" / "SKILL.md").read_text(encoding="utf-8")
    assert "Standalone" in text and "advisory-adhoc.yaml" in text
    assert _orch().find("stale relative to trip-brief") > 0

def test_tw036_trip_brief_preflight_guard_before_write():
    text = (SKILLS / "trip-brief" / "SKILL.md").read_text(encoding="utf-8")
    guard = text.find("preflight-completed")
    write = text.find("trips/<slug>/data/trip-brief.yaml")
    assert 0 <= guard < write, "preflight guard must precede the first write"
    fm = _frontmatter(text)
    assert "orchestrator has routed" in fm
    assert "when a new travel request arrives" not in fm

def test_tw026_synthesis_rechecks_missed_last_service():
    text = (SKILLS / "itinerary-synthesis" / "SKILL.md").read_text(encoding="utf-8")
    # the blanket prohibition must be gone for missed_last_service; re-check instructed
    assert "MUST be re-checked here" in text
    assert "classify_leg" in text or "misses_last_service" in text

def test_tw037_using_tripwork_pipeline_full_order():
    text = (SKILLS / "using-tripwork" / "SKILL.md").read_text(encoding="utf-8")
    block = re.search(r"```\n(.*?)```", text, re.DOTALL).group(1)
    order = ["trip-brief", "travel-advisory", "destination-research", "source-verify",
             "routing-audit", "accommodation-research", "inter-stop-legs",
             "calendar-check", "seasonal-advisory", "transit-detail", "local-notes", "cost-rollup",
             "itinerary-synthesis", "itinerary-gate", "tripwork-export-artifact", "export-gate"]
    positions = [block.find(n) for n in order]
    assert all(p >= 0 for p in positions), f"missing stages: {[n for n,p in zip(order,positions) if p<0]}"
    assert positions == sorted(positions), "using-tripwork pipeline order diverges from orchestrator"

def test_d4_advisory_runs_before_research():
    text = _orch()
    adv = text.find("rule 1.5")
    research = text.find("No candidates.yaml")
    assert 0 <= adv < research, "advisory (rule 1.5) must precede destination-research"

def test_d3_pipeline_marker_is_canonical_yaml():
    text = _orch()
    assert "no itinerary.yaml" in text or "No itinerary.yaml" in text
    assert "itinerary.yaml newer than gate-report.yaml" in text


# ---- Wave 4 (v0.15.0) research-discipline + adapter prose guards ----

def _skill(name):
    return (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")

def test_tw024_websearch_unavailable_halts():
    # TW-064 rebound the halt condition from one tool's availability to "every
    # route [in the source ladder] unavailable" and reworded the no-substitute
    # clause accordingly; this guard now checks the current wording of the same
    # discipline (WebSearch still named, HALT still the outcome, model recall
    # still barred as a stand-in for a fetched source).
    t = _skill("using-tripwork")
    assert "WebSearch" in t and "HALT" in t and "model recall is never a source" in t

def test_tw025_notion_is_gated_md_paste_not_adapter():
    # 0.20.0: Notion is no longer a post-gate write-back adapter. The itinerary reaches
    # Notion by pasting the already-gated md via MCP — no page-id bookkeeping, no adapter.
    t = _skill("tripwork-export-artifact")
    assert "gated" in t and "Notion" in t and "MCP" in t
    assert ".notion-page-id" not in t   # the old adapter bookkeeping is gone

def test_tw032_independent_and_conflict_defined():
    t = _skill("source-verify")
    assert "registrable domain" in t and "material factual disagreement" in t   # v2.0.0: was "root domain"

def test_tw033_hours_recency_as_of():
    t = _skill("source-verify")
    assert "hours.as_of" in t and ("12 months" in t or "recency" in t.lower())

def test_tw072_centroid_fallback_subsumed_by_gate_0():
    """Migrated from test_tw051_centroid_existence_proof (v0.34.0 Task 6 fix
    round 1, I1). The old assert (`"existence proof" in t and "official" in
    t`) stopped meaning anything the moment the SKILL's sentence changed from
    REQUIRING an existence proof to REVOKING that requirement ("needs no
    existence proof beyond Gate 0") -- the phrase "existence proof" is
    supplied by the negation, and "official" by unrelated lines elsewhere in
    the doc, so the guard could no longer tell "requires the proof" apart
    from "retires the requirement". Both satisfied the old assert. This
    checks the actual current claim instead: the fallback is subsumed by
    Gate 0's sourced business_status, not a separate existence check."""
    t = _skill("accommodation-research")
    assert "existence proof beyond Gate 0" in t
    assert "subsumed" in t
    assert "business_status" in t

def test_tw052_calendar_trip_year_provisional():
    t = _skill("calendar-check")
    assert "trip year" in t and "provisional" in t

def test_tw057_cache_invalidation_on_reverify():
    t = _skill("source-verify")
    assert "cache_key" in t and "re-verif" in t.lower()

def test_tw058_gate3_district_centroid():
    t = _skill("source-verify")
    assert "claimed district once" in t and "in_region" in t

def test_tw061_calendar_no_same_rigor():
    t = _skill("calendar-check")
    assert "same rigor" not in t
    assert "corroborating source" in t

def test_tw039_trip_brief_cache_lifecycle():
    t = _skill("trip-brief")
    assert "geocode-cache" in t and "destination or dates" in t and "rebuildable" in t


# ---- v0.29.0 mechanized-invocation guards ----

_VALIDATOR_SKILLS = ["trip-brief", "destination-research", "source-verify",
                     "routing-audit", "accommodation-research", "inter-stop-legs",
                     "calendar-check", "seasonal-advisory", "transit-detail", "local-notes",
                     "cost-rollup", "travel-advisory", "itinerary-synthesis"]

def test_stage_skills_cite_validator_cli():
    missing = [n for n in _VALIDATOR_SKILLS
               if "tripwork.py validate" not in _skill(n)]
    assert not missing, f"skills missing the validator CLI line: {missing}"

def test_gate_skills_cite_gate_clis():
    assert "tripwork.py gate" in _skill("itinerary-gate")
    assert "tripwork.py export-gate" in _skill("export-gate")

def test_orchestrator_cites_next_stage_cli():
    assert "tripwork.py next" in _orch()

def test_iron_rule_halts_on_provenance_not_on_a_tool_name():
    """TW-064: the rule's target is model memory, not a vendor tool.

    Dogfood 2026-08-07T09:57 measured 'tool type web_search_20250305 is not
    supported for this model'. Under the tool-bound wording every research stage
    halts, which makes the plugin unusable rather than careful.
    """
    body = (SKILLS / "using-tripwork" / "SKILL.md").read_text(encoding="utf-8")
    # The rewrite also renames the row from "No search, no fact" to "No unsourced
    # fact" (the old name still reads as tool-bound, which is exactly the defect
    # being fixed) — locate the row by its new name, not the one being replaced.
    rule = [ln for ln in body.splitlines() if "No unsourced fact" in ln]
    assert rule, "iron rule row not found"
    row = rule[0]
    assert "WebFetch" in row, "the ladder's second rung must be named in the rule"
    assert not re.search(r"If the `WebSearch` tool is unavailable", row), \
        "halt must not be bound to one tool's availability"
    assert "every route" in row or "all routes" in row, \
        "HALT fires only when EVERY route is unavailable"


def test_every_websearch_skill_points_at_the_ladder():
    """Dynamically enumerated so a new research skill is covered automatically."""
    offenders = []
    for path in sorted(SKILLS.glob("*/SKILL.md")):
        body = path.read_text(encoding="utf-8")
        if "WebSearch" not in body:
            continue
        if path.parent.name == "using-tripwork":
            continue
        if "source ladder" not in body:
            offenders.append(str(path))
    assert offenders == [], f"skills naming WebSearch without a ladder pointer: {offenders}"


def test_source_verify_names_an_achievable_operating_source():
    """TW-063: SKILL.md:30 pointed Gate 0 at a Google Maps card the plugin cannot
    open, and named no path that works. The dogfood agent measured both stated
    routes as dead and fell back to typing OPERATIONAL — the rule produced the
    behaviour it forbade."""
    p = SKILLS / "source-verify" / "SKILL.md"
    body = p.read_text(encoding="utf-8")
    assert "Places API" in body, "must name the route that actually works"
    assert "business_status.source_url" in body, "must say what to record"
    assert "行前電話" in body or "phone" in body.lower(), \
        "must name the keyless fallback for consumers with no API key"


def test_home_leg_ownership_is_stated_on_both_sides():
    """The defect report's proposed assertion ('inter-stop-legs contains
    cost-rollup, cost-rollup contains home') is vacuous both ways at HEAD:
    inter-stop-legs:37 already says cost-rollup, and cost-rollup:33,60 already
    contain 'home' inside home_currency. These tokens do not exist at HEAD."""
    legs = open(f"{SKILLS}/inter-stop-legs/SKILL.md", encoding="utf-8").read()
    cost = open(f"{SKILLS}/cost-rollup/SKILL.md", encoding="utf-8").read()
    assert "home_origin" in legs
    assert "kind: home" in legs
    assert "kind: home" in cost


def test_itinerary_synthesis_input_contract_reflects_home_legs():
    """TW-065 fix-round-1: the Input row claimed legs.yaml is 'empty list if
    single-base' — false since a single-base trip carrying home_origin/
    home_return now legitimately writes a non-empty legs.yaml (a kind: home
    leg). The contract must name the home-endpoint condition, not just
    single-base vs multi-base."""
    text = (SKILLS / "itinerary-synthesis" / "SKILL.md").read_text(encoding="utf-8")
    assert "empty list if single-base" not in text, \
        "Input row still claims legs.yaml is empty for every single-base trip"
    assert "home endpoint" in text, \
        "Input row must name the home-endpoint condition that keeps legs.yaml non-empty"


def test_itinerary_synthesis_renders_home_legs_on_day_one_and_last_day():
    """TW-069 fix round 1, Important 1: prose alone is not a mechanism (the
    reviewer proved the Step 5b render test was green at a3e26f6, unmodified by
    this task). This test only pins the SKILL.md prose contract; the mechanical
    enforcement is scripts/gate.py::_home_legs_rendered_failures + the
    home_legs_rendered check (tests/test_gate.py), not this file. Task 1 already
    wired legs into run_gate (rederive_legs re-derives every leg's classify_leg
    verdict, home legs included — 4 hits for `legs` in scripts/gate.py at this
    branch's HEAD) and cost-rollup already sums a home leg's fare; the Inter-city
    moves section must say where each half of a `kind: home` leg goes, that its
    endpoints trace back to trip-brief, and that leg_index is what the gate
    checks."""
    text = (SKILLS / "itinerary-synthesis" / "SKILL.md").read_text(encoding="utf-8")
    assert "kind: home" in text
    assert "day 1" in text
    assert "last day" in text
    assert "home_origin" in text and "home_return" in text
    assert "leg_index" in text


def test_orchestrator_rule11_describes_fingerprint_not_mtime():
    """C2: TW-067 (task 7) replaced rule 11's implementation with a content
    fingerprint comparison, but left the rule-book prose agents actually read
    describing the OLD mtime mechanism ('advisory.yaml stale relative to
    trip-brief.yaml (advisory older than the brief)'). For a trip carrying a
    fingerprint that sentence is false: rewriting the advisory no longer
    clears rule 11 by making it newer, and `input_fingerprints` appeared
    nowhere in the skill. Pin the fix: rule 11's own text must name the
    fingerprint mechanism, and the Definitions section must say where the
    fingerprint comes from; mtime survives only as the documented fallback for
    an advisory with no recorded fingerprint, not as rule 11's definition.
    """
    text = (SKILLS / "tripwork-orchestrator" / "SKILL.md").read_text(encoding="utf-8")
    assert "input_fingerprints" in text, \
        "Definitions must name where the fingerprint comes from"

    start = text.index("11. cost ready")
    end = text.index("12. advisory ready")
    rule11 = text[start:end]
    assert "fingerprint" in rule11, \
        "rule 11 must describe the fingerprint comparison, not just mtime"
    assert "fallback" in rule11.lower(), \
        "rule 11 must say mtime is used only when no fingerprint was recorded"


def test_orchestrator_definitions_name_fingerprint_source():
    text = (SKILLS / "tripwork-orchestrator" / "SKILL.md").read_text(encoding="utf-8")
    defs_start = text.index("## Definitions")
    defs_end = text.index("## Stage Selection")
    definitions = text[defs_start:defs_end]
    assert "input_fingerprint" in definitions, \
        "Definitions section must name scripts/orchestration.py::input_fingerprint"
    assert "input_fingerprint.py" in definitions or "orchestration.py" in definitions, \
        "Definitions section must point at where the fingerprint is computed"


def test_export_artifact_owns_the_photo_adapter():
    """grep -rn photo_adapter skills/ returned zero at HEAD: an entire producing
    stage with a script, a schema, three gates and an e2e test, and no owner."""
    # NOTE: the module-level constant in this file is `SKILLS` (a pathlib.Path at
    # tests/test_skills_structure.py:5), NOT `SKILLS_DIR`. An earlier draft wrote
    # SKILLS_DIR and would have raised NameError — the same brief defect Part 1 hit
    # three times. Reuse the existing constant; never declare a second one.
    body = (SKILLS / "tripwork-export-artifact" / "SKILL.md").read_text(encoding="utf-8")
    assert "scripts/photo_adapter.py" in body
    assert "preferences.photos" in body
    assert "ONLY writer" in body or "only writer" in body
