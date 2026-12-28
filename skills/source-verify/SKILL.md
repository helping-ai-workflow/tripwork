---
name: source-verify
description: Use when candidates.yaml exists and each candidate must be verified before it can enter the itinerary. Produces verified-pois.yaml.
---

# source-verify — Source-Verified-First gate

This is an iron-rule gate. Apply the **Source-Verified-First** discipline to every candidate. Only candidates that pass all three gates get `verify_status: verified` and may flow downstream.

## Gates (logic in `scripts/verify.py::classify_candidate`)

Call `scripts/verify.py::verify_poi(...)` as the one-call entrypoint: it runs
`normalize_and_validate_poi` first (geocode key fix + name_local discipline below),
then delegates to `classify_candidate`. The normalisation step (a) renames legacy
geocode keys `lon`/`long` to `lng`, and (b) **rejects** a POI whose `name_local`
equals its `district` — `name_local` must be the venue's real name, not the area
(this catches the cluster_fallback town-name bug). A rejecting pre-check flips the
result to `rejected` before the gates below run.

Capture a `name_zh` (Chinese gloss) on the POI here; the render layer shows it as
`name_display（name_zh）` so the deliverable stays reader-friendly. **`name_zh` is REQUIRED
when the POI's rendered name (`name_display`, else `name_local`) contains kana
(hiragana/katakana)** — without it the maps-link label renders as bare kana a Chinese reader
cannot read. (`name_display` must be non-empty.) A verified kana-named POI lacking
`name_zh` is rejected by the schema and fails `itinerary-gate` (`referenced_pois_glossed`).
Pure-Han names (e.g. 五稜郭) need no gloss; non-verified POIs are exempt (never rendered).

Gates are evaluated in strict order — Gate 0 fires before Gate 1, Gate 1 before Gate 2, Gate 2 before Gate 3.

0. **Operating** (Gate 0, checked first) — the place must still be open for business. Record a **sourced** `business_status` object — `{status, source_url, as_of}` — where `status` is the Google Places vocabulary (`OPERATIONAL` / `CLOSED_TEMPORARILY` / `CLOSED_PERMANENTLY`). Routes that actually work, in order: (1) **Places API** `businessStatus`, when the consumer has a key — record the API endpoint as `business_status.source_url`; (2) the venue's own recent social post or official page stating current operation, dated — that date is `as_of`; (3) **行前電話確認** (a phone call), recorded as `source_url: tel:<number>` with the call date. Do NOT try to read a Google Maps place card: it renders client-side, so a fetched copy carries no `businessStatus` field. Do NOT infer closure from an official-site 404 — most small restaurants have no official site, only a social page, which does not 404 when they shut. When no route is available, leave the POI `unverified` and put a 「行前電話確認營業」 line in the itinerary checklist; that is the honest outcome, not a defect. `verify_poi` reads it and ENFORCES Gate 0: a CLOSED value -> `rejected`; an **absent / unknown signal -> `unverified` (never a silent `verified`)** — operating is never defaulted to open. A defunct POI with two sources and a geocode would otherwise sail through as `verified`; Gate 0 stops that. **When route (1) is used, the Places API response also carries the place's `place_id` — record it as `gmaps_place_id`** — it is free at that point and lets export append a `&query_place_id=<id>` refinement to the Maps URLs API search link so it resolves the exact place; without it the maps link degrades to a plain name search.
1. **Multi-source** (Gate 1) — >= 2 **independent** sources, at least one in the destination's local language (a Chinese source counts only with its region — `zh-TW`, not a bare `zh`; tag the region a source's page shows). Pass `trip-brief.destination.local_lang` as `classify_candidate(..., local_lang=...)`. **Independent** = different operating entities: a different **site** AND not one merely quoting the other (one aggregator + one official site qualifies; two pages of the same site do not). `classify_candidate` counts distinct sites — the registrable domain from the Public Suffix List, so `www.`, a port and the sub-domains of one site are one source — never raw list length; a search engine's results page counts as no source at all (fetch the page it links to). A Taiwanese traveller's write-up (`lang: zh-TW`) is one source like any other and never replaces the local-language source. Always **keep every traveller write-up in sources** (they carry the practical detail), but write-ups on one blog platform the Public Suffix List does not list (e.g. pixnet.net) count as one site; a gate note naming that site means: add a source from another site. Fewer/wrong language -> `unverified`. This gate precedes geocode so a single-source candidate is never misclassified as `rejected`.

**Source `official` flag.** When a source is the POI's own official site / official booking page, mark that source `official: true`. export-gate requires a bookable POI's row to carry its official link, and the renderer labels it `官網` (any other source goes by its site's name) — without the flag the official page is shown as just another site and the bookable check has nothing to match.
2. **Geocode** (Gate 2) — resolve the place with `scripts/geocode.py::resolve_place` (structured Nominatim query first, then free-text fallbacks; <= 1 req/s, set User-Agent). **Query by `name_local`** (the destination-language name recorded on the candidate), not an English display name — live Nominatim mis-resolves English descriptor suffixes (e.g. `"Togetsukyo Bridge"` returns nothing while `渡月橋` resolves). Append the district/city for disambiguation but keep the core name local. **Pass `name_roman` as `resolve_place(..., name_roman=...)`** so a famous CJK landmark the street-slot query misses (日月潭文武廟, 九族文化村, 向山遊客中心 …) still resolves first-pass via its English / bare-core name instead of degrading to `unverified`. This matches export's `name_local`-based maps links. **Record `geocode.geocode_source` on every POI, not only the centroid-fallback ones.** Omitting it fails verification: `verify_poi` cannot tell "nobody recorded where this coordinate came from" apart from "this coordinate is a district centroid" without the field, so an absent `geocode_source` is itself `unverified`.

**`cluster_fallback` geocode.** When Nominatim cannot resolve a POI, the default outcome is D7 (`unverified`). You may instead record the cluster (district) centroid with `geocode.geocode_source: cluster_fallback`; `verify_poi` accepts it like any other recorded `geocode_source`, with no proof beyond Gate 0 — the sourced `business_status` Gate 0 already requires is the evidence that the venue exists. That evidence proves the place EXISTS, not where it is: the coordinate is still the district midpoint. **So when you record a `cluster_fallback` geocode, tell the user** — name the POI and state that its coordinate is the district centroid, not the venue's own position, so anything distance- or walk-time-sensitive gets checked by hand. The deliverable repeats this for every scheduled one (`scripts/render/centroid.py` adds a 出發前檢查清單 line), but not every verified POI gets scheduled — tell the user when you record it. Never describe a `cluster_fallback` POI's location as verified; the gate passing it is not that disclosure.

**Name-match confirmation:** pass the resolved place's `display_name` back as `verify_poi(..., resolved_name=...)` — if it does not correspond to the queried venue (a renamed nearby place / name drift, e.g. querying 星月大地 but Nominatim returns 星月驛站) the POI is `conflicting` ('name mismatch'), never `verified`. When Nominatim resolves coordinates but the result carries no name to compare against (a coordinate-only hit), pass `scripts/verify.py::NO_RESOLVED_NAME` as `resolved_name` — it records "the lookup ran and found nothing to compare", and Gate 2b treats that as a PASS, distinct from omitting the argument (which means the lookup never ran, and is `unverified`). **D7:** a real place Nominatim cannot resolve degrades to `unverified` (recorded for manual confirmation) — never silently `rejected`. Pass a per-trip cache (`work/<slug>/geocode-cache/geocode.json` via `scripts/geocode_cache.py`) as `resolve_place(..., cache=cache)` — load it once at the start and save it at the end so re-runs skip already-resolved and known-miss lookups.
3. **Region match + cross-source conflict** (Gate 3) — evaluated only after Gates 1 & 2 pass. A **conflict** is a *material factual disagreement* between independent sources — opening hours, closed day, or address differ in a way that changes the plan (a rating is never compared: it is recorded in `rating`, not judged). Signal it via `conflict_detected=True`; on conflict -> `conflicting` + `conflict_note`, and **stop and ask the user** which source to trust. For the region check, resolve each **claimed district once** via `scripts/geocode.py::resolve_place(district, city, country)` using the same per-trip cache (the candidate's `district_query` instead, when the readable `claimed_district` does not geocode to the place; a result whose name does not contain the district — `scripts/source_verify_run.py::district_key` — is refused and the region stays unconfirmed), record the district centroid (e.g. under `work/<slug>/`), and judge the POI with `scripts/geocode.py::in_claimed`: inside the radius (`scripts/geocode.py::in_region`, 5 km by default, overridable via `trip-brief.routing.region_radius_km`), **or** — when the POI's own Nominatim address parts name the claimed district (`scripts/source_verify_run.py::named_in`, OSM's own boundaries, any country) — within `REGION_CAP_KM` (30 km) of the district's centre (#29: a zoo on the edge of a large city written as just the city's name passes; a namesake in another town, or anything past 30 km in a huge or island-spanning unit, does not). Write `claimed_district` in the local language so its name can match. A POI outside -> `conflicting`, record `conflict_note` (suggest a finer `claimed_district` / `district_query`).

## Record source names, an intro, and booking openings (v1.0 reader)

- Every source keeps `site` / `note` (and `site_local` when not Chinese) from candidates;
  where research left them out, add them in `candidates.yaml` and re-run the driver. `itinerary-gate`'s `sources_complete` fails a
  referenced POI whose source lacks them and routes back here.
- `intro` — one sourced paragraph the reader shows under the stop, with `intro_source`
  (the URL it came from). No source, no intro: leave both absent, never paraphrase memory.
- `address_local` — the street address in the local language as the venue's official source
  writes it (building and floor allowed), with `address_source` (that URL); the reader shows it
  under the local name with a big-print sheet for a taxi driver. Never from Google Places (its
  terms forbid storing `formattedAddress`); no official source, no address.
- `booking.opens_at` — when reservations open (`YYYY-MM-DD` or `YYYY-MM-DD HH:MM`) with
  `booking.opens_at_source`. synthesis turns it into a hard-dated 預約 checklist item.
- Record `intro` / `intro_source` / `booking` / `address_local` / `address_source` on the
  candidate in `candidates.yaml`: `source_verify_run.py` rebuilds verified-pois from candidates
  on every run and carries these through, so a later re-verify keeps them. Added only to verified-pois, they are wiped.

## Places inside buildings, airports, and how a restaurant works

- **Inside a building (#35).** A shop in a department store, station, airport terminal or
  underground mall records `inside: <the building's poi_id>` and `floor` (with `floor_source`)
  on its candidate. The driver gives it the building's coordinate and `geocode_source` (so a
  building that is itself approximate keeps its shops approximate), and — when the shop has no
  `address_local` — the building's address plus the floor. The building must be verified in
  the same run. **Never for a shopping street**: its shops have their own addresses.
- **Side of airport security (#33).** An airport shop records `security_zone`: `landside`
  (before security) or `airside` (after), with `security_zone_source`; `unknown` when no source
  says — never assume landside. The same chain's two shops on either side are two POIs.
- **How a restaurant works (#30).** For a restaurant the itinerary schedules, record `dining`
  items the place's own site, its official social account or a review page states, each with
  `source_url`: `order` (table / counter / ticket_machine), `pay` (before / after), `payment`
  (cash / card / ic / qr; `[cash]` alone = 只收現金), `self_service` (clear your own tray),
  `queue` (ticket / line / no_reservation). Leave out what no source says — never infer it from
  the country or the kind of shop — and never copy Google Places payment data (only
  `gmaps_place_id` may be stored).

**A `gmaps_place_id` must open the place, not its building (#53).** A Places text search on a name
plus address can return the building, the address, the road or the district: the link then opens a
page with no reviews. Ask for `places.id`, `places.displayName`, `places.types` and
`places.userRatingCount`, and pass `types` to `scripts/place_check.py::place_kind`:
- `building` / `address` / `road` / `area` → do not use that id. Search again with
  `includedType` (`lodging` for a hotel, `restaurant` for a meal — `SEARCH_TYPE`) and
  `strictTypeFiltering: true`; if still nothing, leave `gmaps_place_id` out (a name search link is
  better than a wrong pin).
- No reviews at all on a hotel, restaurant, sight or shop → likely a duplicate record: look for the
  one with reviews. A bus stop has none by nature.

Record the verdict, never Google's data: `gmaps_place_check: {kind, has_reviews, as_of}`. A sight
that is itself a street or an area adds `exempt_reason`. The gate fails a scheduled place whose id
opens the wrong thing, warns on one with no reviews and lists ids never checked.

**An address seen on Google Maps is a lead, never the source (#36).** Google's terms let
only `gmaps_place_id` be kept from Places, so never copy its address, phone or hours into a
record. Use what Google shows to find the same address on a non-Google page — the venue's
own site or social account, a listing such as 食べログ — and record that page as
`address_source`. With no such page, leave `address_local` empty: the reader's 給司機看 then
shows the local name and area and points at 導航, which opens Google Maps itself.

## Record closure days + hours

While verifying opening hours, record each POI's `closed_days` (the per-POI closure axis consumed by synthesis via `scripts/trip_calendar.py::poi_closed_on`). Values: weekday names (`tuesday`) for fixed weekly closures, ISO dates (`2026-05-25`) for one-off closures, or the token `public_holiday` when a place shuts on any public holiday. Closures come from the same cross-source hours check — a POI's stated regular closing day (e.g. a palace closed Tuesdays, a small shop closed on holidays) belongs here, not invented.

Also record the intra-day `hours` object (consumed by synthesis via `scripts/hours.py::closing_status`): `open` (the opening time, from the same source — lists show it), `close`, and where applicable `last_order` (restaurant L.O.) / `last_entry` (sight last admission), plus `typical_visit_mins` (how long a visit needs). These come from the same verified sources — never guess a closing time. **Recency:** hours / `closed_days` must come from the official page or a source dated within the last 12 months; record `hours.as_of` (the date the hours were stated) so stale opening times can be re-checked rather than silently driving minute-level scheduling.

A place with genuinely no closing time — an open-air beach, lake, park or old street — records `hours.no_fixed_close: true` rather than omitting `close`. An omission means "nobody checked"; the flag means "checked, there is none". The gate cannot tell those apart without it. This is a sourced CLAIM, not a fallback for an incomplete lookup: an eatery or any business with a plausible closing time that simply wasn't recorded is a **data gap**, not a `no_fixed_close` candidate — stamping the flag there would launder "nobody finished checking" into "checked, there is none". Go back and find the hours, or leave `close` absent and let the gate flag it.

**Cache invalidation on re-verify.** When the user manually confirms a place or asks to re-verify, delete that POI's `cache_key` entry from `work/<slug>/geocode-cache/geocode.json` and re-run with `--regeocode` (a plain re-run keeps a `verified` POI's coordinate while its lookup strings are unchanged) — otherwise a cached miss (D7 negative cache) permanently suppresses the re-query.

**A re-run never quietly downgrades (#25).** A fresh container has no geocode cache, so a
re-run used to lose verified POIs. The driver now keeps a `verified` POI's coordinate while
its lookup strings are unchanged (a lookup key a later version added, such as `address`,
does not count as a change), keeps the previous region verdict when no district centre can
be had this time, and keeps a previous `business_status` / `booking` / `name_roman` that the
candidate does not state (the run lists them as "kept from the previous run"). To add
candidates mid-trip, verify only them: `tripwork.py verify <slug> --only <id> ...` leaves every
other record as the last run wrote it. **Stop and ask:** when a POI the itinerary uses (a stop,
a lodging or an alternative) would lose `verified`, the run exits 3, lists each one with its
reason and leaves `verified-pois.yaml` unchanged. Show the list to the user; re-run with
`--allow-downgrade` only when they agree to the downgrade.

## Output

Produce the artifact with `python <plugin>/scripts/tripwork.py verify <slug>` (add `--official-domain <suffix>` for a venue domain this trip needs flagged). It paces requests per REQUEST, not per candidate: `resolve_place`'s multi-tier fallback (`scripts/geocode.py`) can issue up to five lookups on one hard-to-resolve candidate, and each is spaced by the `pace` callback the driver passes in, so a whole `candidates.yaml` cannot burst past Nominatim's <= 1 req/s policy. A cache hit issues no request and costs no delay. For a candidate with `address_local` it also looks up the address (`scripts/geocode.py::address_point`) and keeps what `scripts/geocode.py::pick_point` returns: the name hit when it lies near the address, else the address point (`geocode_source: nominatim_address`, approximate, disclosed in the deliverable). Each name lookup counts only when its name matches and, for a bare-name query, it lies in the claimed district; in Taiwan, with no name lookup accepted, the road point in the district (`nominatim_road`) or its 村里's centre (`village_centroid`) stands in, approximate and disclosed the same way. It also owns the district centroids, and — decisively — it always forwards `resolved_name` and `local_lang`. Gate 1b silently no-ops when `local_lang` is absent, so a hand-written driver that omits it produces a green artifact with one fewer gate and nothing anywhere says so. (Gate 2b refuses outright rather than skipping.) Downstream stages read ONLY `verify_status: verified`. Never silently drop a candidate — `rejected`/`conflicting`/`unverified` stay recorded with their reason. **Every non-`verified` POI must carry a non-empty `status_reason`** (the schema enforces this; `verified` POIs instead require `geocode` + >= 2 sources). A non-`verified` POI may omit `geocode` and carry a single source — that is how a Nominatim miss (D7) or single-source candidate is recorded without fabricating coordinates or padding a second source. If a `must_do` item fails, stop and tell the user explicitly.

Then validate it: `python <plugin>/scripts/tripwork.py validate <slug> verified-pois`
(exit 0 required before returning). Return to `tripwork:tripwork-orchestrator`.

## Stage Contract

| Field | Value |
|---|---|
| Input | `trips/<slug>/data/candidates.yaml` + `trips/<slug>/data/trip-brief.yaml`. |
| Output | `trips/<slug>/data/verified-pois.yaml` with per-POI `verify_status` + reasons. |
| Stop condition | Cross-source conflict (`cross_source_conflict`), or a `must_do` item fails verification (`must_do_unverified`), or a re-run would downgrade a POI the itinerary uses (`scheduled_poi_downgrade`, exit 3) → ask user. |
| Next stage | `tripwork:tripwork-orchestrator`. |

## Red Flags

- Marking a single-source or no-geocode POI `verified` — see Gate 1 / Gate 2.
- Assuming a POI's region from its name instead of geocoding — see Gate 3.
- Silently dropping an unverified/rejected/conflicting candidate — see Output.
