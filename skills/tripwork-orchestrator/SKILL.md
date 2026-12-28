---
name: tripwork-orchestrator
description: Use when a tripwork stage has completed and the next stage must be selected, or when a travel-planning request must be routed into the pipeline.
---

# tripwork Orchestrator

Coordinate the staged pipeline. This skill owns stage transitions; individual stage skills return here to choose the next step.

## Inputs

Pipeline artifacts under `trips/<slug>/data/`, in stage order: `trip-brief.yaml`,
`advisory.yaml`, `candidates.yaml`, `verified-pois.yaml`, `routing.yaml`,
`accommodations.yaml`, `legs.yaml`, `calendar.yaml`, `seasonal.yaml`,
`transit.yaml`, `local-notes.yaml`, `cost.yaml`, `itinerary.yaml`. Deliverables at the top of
`trips/<slug>/`: `<stem>.md` / `<stem>.html` (`scripts/paths.py::deliverable_paths`).
Reports and orchestrator state under `work/<slug>/`: `gate-report.yaml`,
`export-gate-report.yaml`, `stage-state.yaml`.

## Definitions

- **ready** (used by rules 4-15): a `trips/<slug>/data/<artifact>.yaml` that exists, is
  schema-valid, and — for verified-pois — contains ≥ 1 `verify_status: verified` item.
- **stale** (rule 3): at least one `candidates.yaml` candidate id is absent from
  `verified-pois.yaml` `pois[]` (or `candidates.yaml` is newer than `verified-pois.yaml`).
  Re-verify only the missing/changed ids, reusing the geocode cache. Predicate:
  `scripts/orchestration.py::candidates_stale`.
- **input fingerprint** (rule 11): a content hash of an upstream artifact's projected
  fields — `scripts/orchestration.py::input_fingerprint` (CLI:
  `python <plugin>/scripts/tripwork.py fingerprint <slug> <projection>`). The producing
  stage records it as `input_fingerprints["<upstream>.yaml"]` on the derived artifact,
  so staleness reflects real content changes, not incidental file edits/mtimes.
- **report staleness** (rules 13 & 15): unlike rule 11, `gate-report.yaml` /
  `export-gate-report.yaml` staleness is a plain MTIME comparison against every artifact the respective CLI actually opens —
  `scripts/orchestration.py::GATE_INPUTS` / `EXPORT_GATE_INPUTS` — plus, for rule 15,
  every deliverable export_gate.py judges, `scripts/orchestration.py::EXPORT_DELIVERABLES`
  (md AND html; html is compared only once it exists — rule 14 requires only the
  md) — not just the itinerary/deliverable alone. Re-running a gate is cheap, so mtime is
  fine at the report tier. Do NOT extend mtime staleness to the RESEARCH-tier artifacts:
  there a naive mtime rule fires on a substantial fraction of the dependency edges and
  starts a non-terminating re-run cascade. That tier is covered by rule 3's
  `candidates_stale` and rule 11's input fingerprint only; `scripts/orchestration.py::_DEPS`
  / `deps_stale` is a general content-based, fail-open predicate that the router does not
  call (see its docstring).

## Stage Selection

**Run the oracle first.** Execute
`python <plugin>/scripts/tripwork.py next <slug>` and follow
its `next`/`reason` output; the numbered rules below are the SPECIFICATION that
script implements (tests: `tests/test_next_stage.py`). The script does NOT
handle slug binding (rule 0.5) or stop-on-confirmation — those stay with you.
A `next: stop-and-ask` output (rule 0.7's pre-v1.0 layout, or rule 15's non-retryable
branch): halt and ask.
After fixing DATA for a rule-13.5 accommodation-class failure (lodging/facility),
just re-run the oracle — the fixing stage rewrites its own artifact with a newer
mtime than `gate-report.yaml`, and rule 13 (see below) notices that on its own.
Do not delete `gate-report.yaml` by hand.

0. If `work/.preflight-completed` is absent → run `tripwork:tripwork-workspace-shape-preflight` first.
0.5. **Bind `<slug>` first.** A new request must allocate a `<slug>` that does **not**
   already exist under `trips/`; a resumed request must name or confirm exactly one
   existing `trips/<slug>/`. Never apply rules 1-16 across different `trips/<slug>/` dirs.
0.7. **Pre-v1.0 layout -> migrate first.** A trip whose artifacts sit at the top of
   `trips/<slug>/` (no `data/`) stops here (`stop-and-ask`): run
   `python <plugin>/scripts/tripwork.py migrate <slug>` (dry run), then with `--apply`, and resume.
1. No trip-brief.yaml -> run `tripwork:trip-brief`.
1.5. **(rule 1.5)** trip-brief ready, no advisory.yaml -> run `tripwork:travel-advisory`
   (skipped for a survey brief, `mode: survey`: it has no airline or dates).
   A `banned` regulation (e.g. an entry restriction) must surface BEFORE any
   research stage spends work on the destination.
2. No candidates.yaml -> run `tripwork:destination-research`. Also when the brief's `must_do`
   has a topic missing from candidates.yaml's `must_do_searched` (a survey upgraded to a trip):
   research adds candidates for it, and source-verify checks only what is new.
3s. **Survey** (`mode: survey`): once verified-pois is ready, the list page decides — absent or
   older than verified-pois -> run `tripwork:tripwork-export-artifact` (its survey branch); newer ->
   complete. Report the list page's path, `python <plugin>/scripts/tripwork.py table <slug>`
   with its presets (吃的 / 景點), and that saying "排成行程" upgrades the same folder.
3. candidates exist but verified-pois.yaml **stale** (see Definitions) or missing -> run `tripwork:source-verify`.
4. verified-pois **ready**, no routing.yaml -> run `tripwork:routing-audit`.
5. routing ready, no accommodations.yaml -> run `tripwork:accommodation-research`.
6. accommodations ready, no legs.yaml -> run `tripwork:inter-stop-legs`.
7. legs ready, no calendar.yaml -> run `tripwork:calendar-check`.
8. calendar ready, no seasonal.yaml -> run `tripwork:seasonal-advisory`.
9. seasonal ready, no transit.yaml -> run `tripwork:transit-detail`.
9.5. transit ready, no local-notes.yaml -> run `tripwork:local-notes`. A trip that already has an
   itinerary.yaml is not reopened for it (it predates the stage); its next gate asks instead.
10. local-notes ready, no cost.yaml -> run `tripwork:cost-rollup`.
11. cost ready, and advisory.yaml **stale relative to trip-brief.yaml** -> re-run
    `tripwork:travel-advisory`. Staleness is an **input fingerprint** comparison
    (see Definitions): it fires when the brief's current fingerprint differs
    from advisory.yaml's recorded `input_fingerprints["trip-brief.yaml"]` — i.e.
    destination/dates/airline actually changed, not just any edit to the brief (an
    unrelated must_do edit does not re-trigger this stage). **Fallback only:**
    when advisory.yaml carries no recorded fingerprint, rule 11 falls back to comparing file mtimes —
    advisory older than the brief. The itinerary is deliberately NOT the staleness
    anchor: synthesis rewrites it every run and would loop advisory.
12. advisory ready, no itinerary.yaml -> run `tripwork:itinerary-synthesis`.
    (The canonical `itinerary.yaml` is the marker.)
13. itinerary.yaml exists, and no gate-report.yaml **or itinerary.yaml newer than gate-report.yaml**
    -> run `tripwork:itinerary-gate`. gate-report.yaml must actually be
    newer than EVERY artifact `scripts/gate.py::main` reads — `GATE_INPUTS` (verified-pois /
    trip-brief / accommodations / calendar / advisory / legs / routing / cost / local-notes and the rest), not itinerary.yaml
    alone — see **report staleness** in Definitions. A re-verify that only demotes a scheduled
    POI's `verify_status` never touches itinerary.yaml, so an itinerary-only anchor would let
    such a report stand as "complete" though the gate never saw the demotion.
13.5. **gate-report.yaml status==fail** -> route by failure class, invalidating the stale
    gate-report (and the artifact being regenerated). A re-derivation failure names a field
    only its PRODUCING stage can write — synthesis cannot add `km` to a routing hop, and it
    cannot add `hours.close` to a POI — so every class routes to the stage that owns the
    file. The executable form is `_ROUTES` in `scripts/orchestration.py`, matched in this
    order (`tests/test_deps_table.py::test_rule_13_5_targets_match_the_routes_table` pins
    this list against it):

    | # | Failure class | Route to |
    |---|---|---|
    | 1 | chosen / required-facility lodging failures, and `rederive_lodging`'s `accommodations stop …` / `accommodations.yaml absent`; `lodging area label missing:` / `lodging source record incomplete:` / `lodging map link opens …` | `tripwork:accommodation-research` |
    | 2 | `legs[…]` re-derivation failures, `legs.yaml absent`, `legs official source …` | `tripwork:inter-stop-legs` |
    | 3 | `routing hop …` re-derivation failures, `routing.yaml absent` | `tripwork:routing-audit` |
    | 4 | `local notes …` (an unanswered question, an unsourced `must`, more than 12), `local-notes.yaml absent` | `tripwork:local-notes` |
    | 5 | `cost.total` / `cost.by_category` mismatches, `cost.yaml absent`, `cost taxi item …` | `tripwork:cost-rollup` |
    | 6 | `advisory official source …` (an official source that is a search results page) | `tripwork:travel-advisory` |
    | 7 | `calendar official source …` | `tripwork:calendar-check` |
    | 8 | `seasonal official source …` | `tripwork:seasonal-advisory` |
    | 9 | a scheduled POI `carries neither hours.close nor hours.no_fixed_close`; `POI source record incomplete:` / `POI map link opens …` | `tripwork:source-verify` |
    | 10 | `trip-brief name invalid:` / `trip-brief headline invalid:` | `tripwork:trip-brief` |
    | 11 | `reservation …` — a booking in `reservations.yaml` that matches no row, several rows, or a row another booking already holds | `tripwork:record-reservation` |
    | 12 | AI-tone hits; the v1.0 reader-data classes synthesis writes (`day chain broken:`, `chain node without poi:`, `move record incomplete:`, `move rederive …`, `legacy …`, `alternative invalid:`, `day theme invalid:`, `checklist item invalid:`, `booking not in checklist:`) | `tripwork:itinerary-synthesis` |
    | — | everything else (no-meal / unknown-POI / non-verified / geocode / closed-day / must_do / advisory-surface / no-resolved-lodging / unrendered home leg / missing `closing_status`) | `tripwork:itinerary-synthesis` |

    Row 9 is **not** a synthesis defect even though the gate reads it off an itinerary row:
    `hours` lives in `verified-pois.yaml` and only source-verify writes that file. Routing it
    to synthesis made the loop non-terminating — synthesis rewrites the itinerary, the same
    rows re-fail, forever. It sits LAST among the producing-stage rows because
    `verified-pois.yaml` is an upstream of routing / accommodations / legs / cost in `_DEPS`,
    so re-running it invalidates all four; fix the cheaper downstream classes first.

    Then re-run rule 13.
14. gate-report status==pass, no trips/<slug>/<stem>.md -> run `tripwork:tripwork-export-artifact`.
15. export deliverable (md) exists, and no export-gate-report.yaml **or any of
    `EXPORT_DELIVERABLES`** (md — required by rule 14; html, compared only once it exists)
    **or any of `EXPORT_GATE_INPUTS`** (itinerary / verified-pois / accommodations /
    verified-pois-media / trip-brief / local-notes) **is newer than export-gate-report.yaml** -> run
    `tripwork:export-gate` — see **report staleness** in Definitions.
    On `export-gate-report` status==fail, branch on `retryable`:
    - **retryable==true** (a defect in the source text — naked `$`, a kana run without
      its reading, internal jargon) -> return to `tripwork:itinerary-synthesis` to fix that
      text in the artifact, then gate and export again; never edit the rendered deliverable
      (`export` is a fixed program and would write the defect back). The export-gate keeps
      the previous report: the same failures twice in a row come back as
      `retryable: false` + `repeat_of_previous: true` -> STOP and ask (likely a plugin
      render defect — say so, so the user can report it).
    - **retryable==false** (an upstream DATA defect re-render cannot fix — a photo with no
      attribution, a bookable POI with no official source) -> **STOP and ask the user to fix
      the data** (add the attribution / mark the official source), then re-verify. Do NOT
      loop tripwork-export-artifact on it.
    A non-distributable label is NOT a fail (see rule 16), so it never triggers this loop.
16. **export-gate-report status==pass -> pipeline complete.** Report the deliverables
    (`trips/<slug>/<stem>.md`, `<stem>.html`, maps links, optional Notion) and stop. If the
    report also carries `distributable: false` (a personal / google-photo variant), report
    it as **complete — non-distributable (勿散布)**: a terminal state, NOT something to
    re-export or "fix".

After each stage completes, re-invoke this skill to pick the next stage.

## Bookings the traveller reports

Whenever the traveller shares a booking confirmation or says something is booked, still to
book, or left to them — before or after export — run `tripwork:record-reservation`, then
re-enter Stage Selection (the itinerary gate re-runs because `reservations.yaml` is one of
its inputs, and export follows). It is the only stage that writes `reservations.yaml`;
never hand-write a booking into the itinerary or its checklist.

## Stop-on-Confirmation

Halt and ask the user when a stage reports any row below. This table is the complete
list (`scripts/orchestration.py::STOP_FLAGS`); a stage skill's own Stop condition names
the same flags.

| Stage | Flag | Halt when |
|---|---|---|
| `tripwork:trip-brief` | `headline_pick` | six KUSO headline candidates are ready and the user must pick one or write their own |
| `tripwork:travel-advisory` | `banned_item` | a regulation is tagged `banned` (restricted/info are surfaced, not halted) |
| `tripwork:source-verify` | `cross_source_conflict` | independent sources materially disagree (hours, closed day, address) |
| `tripwork:source-verify` | `must_do_unverified` | a `must_do` item fails verification |
| `tripwork:source-verify` | `scheduled_poi_downgrade` | a re-run would take a POI the itinerary uses from `verified` to anything else (the driver exits 3 and writes nothing) |
| `tripwork:routing-audit` | `far_hop` | a hop is flagged `far` |
| `tripwork:routing-audit` | `implausible_hop` | a hop is flagged `implausible` |
| `tripwork:accommodation-research` | `unfilled_overnight_stop` | an overnight stop needs a lodging pick |
| `tripwork:accommodation-research` | `missing_required_facility` | a lodging lacks a required facility |
| `tripwork:accommodation-research` | `lodging_outside_stop` | a lodging geocodes outside its stop district |
| `tripwork:accommodation-research` | `arrival_after_reception_close` | arrival is after reception close with no late check-in |
| `tripwork:inter-stop-legs` | `drive_too_long` | a single-day drive is over the maximum |
| `tripwork:inter-stop-legs` | `missed_last_service` | a planned same-day departure is after the last train/bus |
| `tripwork:calendar-check` | `holiday_blocks_must_do` | a `closures: true` holiday falls on the only feasible day for a `must_do` |
| `tripwork:seasonal-advisory` | `blocking_hazard` | a `blocking` seasonal hazard makes a leg/stop infeasible |
| `tripwork:cost-rollup` | `over_budget` | the estimated total exceeds a set budget |
| `tripwork:itinerary-synthesis` | `must_do_uncovered` | a `must_do` theme has no verified POI to cover it |
| `tripwork:itinerary-synthesis` | `must_do_closed_every_day` | a `must_do` POI is closed on every feasible trip day |
| `tripwork:itinerary-synthesis` | `must_do_after_last_call` | a `must_do` POI cannot fit before its last order/entry on any feasible slot |
| `tripwork:itinerary-synthesis` | `lead_time_missed` | a booking lead time is missed (`scripts/booking.py::lead_time_missed`) |
| `tripwork:itinerary-synthesis` | `missed_last_service` | the re-check of a travel-day move at its now-known departure misses the last service |
| `tripwork:itinerary-synthesis` | `check_in_missed` | the trip to the airport, at the upper end of its estimate, arrives after the time to be at the airport for a flight |
| `tripwork:itinerary-synthesis` | `day_title_pick` | six title candidates a day are written and the user picks them (and may change the headline) in the title picker |
| `tripwork:record-reservation` | `booked_place_dropped` | a booking in `reservations.yaml` matches no row of the re-planned trip — the traveller decides: put it back, or cancel the booking |
| `tripwork:export-gate` | `nonretryable_export_fail` | export-gate fails with `retryable: false` — rule 15's `stop-and-ask` |

**Read-back before re-asking.** Before halting on any of the above, consult
`work/<slug>/stage-state.yaml` (schema: `schemas/stage-state.schema.json`): skip any
confirmation whose `(stage, flag, subject)` tuple already carries a recorded `decision`.
Record every new decision there before continuing, with the table's `flag` verbatim —
the read-back matches exactly, so a different spelling of the same halt is never found
and the user gets asked again. A decision the table does not list (a naming fix, a
preference) may use its own flag.

## Stage Contract

| Field | Value |
|---|---|
| Input | Any of the `trips/<slug>/data/*.yaml` living docs + `work/<slug>/stage-state.yaml`. |
| Output | Selects and invokes the next stage skill. Writes only `stage-state.yaml`. |
| Stop condition | A stage reports a confirmation flag → halt, record, ask user. |
| Next stage | Whichever stage the selection rules pick; re-invoked after each stage. |

## Common Mistakes

| Mistake | Fix |
|---|---|
| A stage skill jumps to the next stage itself | Only the orchestrator transitions stages; stage skills return here. |
| Advancing past a `far` hop or conflict without asking | Stop-on-confirmation is mandatory; record the decision first. |
