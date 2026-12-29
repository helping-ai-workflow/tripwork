# Changelog

## 3.3.1 — the 已訂 label sits on its line whatever the system font

### Fixed

- **A booked move's 已訂 / 未訂 label and its icon** centre on 「飛機 190 分」 on every machine. The
  line's height followed the system font, so the label was 0.01 px off on one machine and 1.17 px on
  another; the bundled face alone sets it now, within 1 px in both engines.

Tests: 2543 passed with the corpus and a consumer workspace present; the label's test runs on three
system fonts in both engines, each within 1 px.

## 3.3.0 — 當地須知: what a traveller only finds out on the spot

### Added

- **`local-notes` stage** (#52), between `transit-detail` and `cost-rollup`: one question list for
  every country (`skills/local-notes/references/questions.md`, 31 questions), answered per trip in
  `local-notes.yaml`. The plugin ships no answers. Taxi, public transport, meal, lodging and visit
  questions are needed when the itinerary has that action; money, daily life, changes around the
  dates and two open questions always. Each ends as `found`, `same` or `not_found`.
- The itinerary gate checks it (`local_notes_complete`): unanswered questions, a `must` price /
  rule / fine / app without an opened official page, a custom without two independent sites, more
  than 12 `must`, a plug that differs from home without a packing note for the pre-trip
  checklist. Answers older than 30 days at departure are a notice.
- **Taxi costs split** (#52): a taxi's cost item has `mode: taxi` and `parts` (meter or fixed fare,
  luggage, tolls, booking ...). The parts add up, and every extra the notes found is counted or 0
  with a reason (`taxi_costs_split`). Taxi rides missing from the estimate are a warning.
- **What a map link opens** (#53): `gmaps_place_check` records whether a place id opens the place or
  its building, address, road or district. The latter fails the gate
  (`map_links_open_the_place`); a place with no reviews is a warning, a bus stop is exempt.
- **On the page:** a 須知 bar under the ride, meal, visit or check-in that needs it (each once per
  trip, a taxi's on the first ride of every day; never on the rides at home, before the first
  flight or after the last); a 當地須知 tile and screen with the notes to remember first;
  what to do before leaving also joins the pre-trip checklist. The markdown has a 當地須知 section.

### Migration

- A finished trip is not reopened. The next time an upcoming trip is gated, it is sent to
  `local-notes` first; a trip already over only gets a notice.
- A place id with no `gmaps_place_check` is a notice; look it up again asking for `types` and
  `userRatingCount`.

### Tests

- `tests/test_e2e_v330_local_notes.py` takes one trip with all three defects through the gate,
  export and export-gate; `tests_browser/test_reader_local_notes.py` checks the page in both engines.

Tests: 2543 passed with the corpus and a consumer workspace present; CI has no workspace and skips
the check that needs one. The browser suite runs apart.

## 3.2.1 — opening a stop always gets there, and the calendar never stays half open

### Fixed

- **A tapped stop no longer throws the list back to its top** (phone). The reader settles a
  scroll that rests between "calendar open" and "calendar folded". A jump to a stop that stalled
  for more than 140 ms looked the same and was scrolled back to 0. The settle now leaves a jump
  alone until it has arrived.
- **A finger that rests mid-fold, then lifts, no longer leaves the calendar half open.** The
  settle now looks again when the last finger lifts. A flick keeps its momentum.
- `scripts/publish.py` runs wrangler at an exact version (3.114.17) and refuses a tool with a
  floating one.
- The package ships `scripts.render.publish`; it was missing from `pyproject.toml`.

### Added

- `itinerary-gate` reminders, never blocking: a scheduled stop farther from its station than the
  trip's walking limit, and a weekday rush-hour train or bus when an elder or a child travels.
- The survey table groups the newer categories (cha chaan teng, dim sum, roast meat; event,
  ferry, night view, ski, transport experience).

### Tests

- The browser tests of the publish build, the photo layer and scrolling wait on the page's state
  instead of a fixed time (`tests_browser/waits.py`). CI pins Playwright and the pixel tests'
  body font.

### Migration

- None. Re-export and publish a trip to give its page the two phone fixes.

Tests: 2452 passed, 2 skipped in CI (the two consumer-workspace checks skip there); with the consumer workspace, 2454 passed and the privacy check passes.

## 3.2.0 — where to change trains, when to be at the airport, and a re-verify that keeps what it verified

From the 2026-11-18 review of a consumer trip's issues (#22–#39); every visual choice was
picked on a design board.

### Added

- **Transfer points** (#37): a `slot: transfer` row names the station or stop between two
  moves, its platform and what to do there; the reader draws it as a dot on the move line
  with the wait (「等 28 分」). The gate lists bare joins of two moves in one notice and warns
  on a wait over 15 minutes with no transfer point (gate-report `warnings`, new).
- **Move rows show their words** (#32): the row's text and its platform facts —
  `board_at` / `route` / `alight_at` / `pay` / `next_service` — open under the move, with
  the operator's official English names (`*_en`, #22) and a 「售票機上選」 line for a
  booked rail move.
- **When to be at the airport** (#23): flights record `check_in_close_mins` (never a
  default) or the published `arrive_by_mins`; the move there is checked at the upper end of
  its estimate (`mins_max`). A miss fails `check-in missed:` and stops to ask
  (`check_in_missed`).
- **Side of airport security** (#33): `security_zone` on airport shops; an airside shop
  before the security transfer, or a landside one after it, fails the gate.
- **Venue notices** (#34): `venue_notices` records each station, airport or building's own
  news page looked at within 30 days of departure; a closure that changes a move needs its
  `detour`.
- **Places inside a building** (#35): `inside` / `floor` give a shop its building's
  coordinate (and approximateness) and, lacking its own, its address plus floor.
- **Bookings to cancel** (#26): `status: cancel` / `cancelled`, `cancel_by`, `cancel_how`;
  shown at the top of the day and as a checklist line; a notice once past `cancel_by`.
- **How a restaurant works** (#30): a sourced `dining` record, shown as a 用餐 row; cash-only
  places join a 準備現金 line.
- **Week-before forecast** (#31): `tripwork.py forecast <slug> [--jma DATE=OFFICE/POINT]`
  writes `data/forecast.yaml` — JMA's weekly forecast, else a marked model forecast, at
  most 7 days ahead. The reader puts it in the 地圖 row (no height of its own) and marks it
  預報已過時 past 48 hours; the md adds a 天氣 line per day.
- **Frozen publish pages** (#24): `publish/codes.yaml`; `publish --new-code` keeps the
  current page frozen, `--freeze CODE` adopts one on disk, `--retire CODE` takes one off.
  `deploy` uploads every kept page byte for byte and checks each frozen page's sha256
  before and online after.
- **Day maps** (#38): an end of the day over 10 km and 3× the stops' spread away is an
  arrow at the overview's edge (「旅館 約 49 km」); stops are numbered and joined; dots on
  one spot fan out round a dashed ring, or a solid ring named after their building; a
  close-up shows the day's other stops, dimmed.
- `verify --only ID…` verifies just the named candidates (#25).

### Changed

- **A re-verify never quietly downgrades** (#25): a coordinate stays while its lookup is
  unchanged (keys a later version added do not count), the previous region verdict stands
  when no centre can be had, and `business_status` / `booking` / `name_roman` the candidate
  omits are kept. A POI the itinerary uses that would lose `verified` stops the run (exit 3,
  `scheduled_poi_downgrade`) unless `--allow-downgrade`.
- **Region check by address** (#29): a POI whose own address parts name the claimed
  district is in it up to 30 km from the centre; otherwise the 5 km radius, as before.
- **`deploy` stops on a locked page `codes.yaml` does not list** (#24) instead of deleting
  it online.
- Notices of one kind are one line (#36 #37 …); a place with no street address keeps a
  給司機看 sheet of its local name and area that points at 導航 (#36).
- A name already ending in a bracket takes `name_zh` inside it (#28); a move that goes
  nowhere gets a search link, not an A→A route (#27).
- The 給司機看 sheet hides the theme button (#39).
- Every page's body font stack names "Noto Sans CJK TC" (Linux and Android's name).

### Migration

- None required. To keep an already-shared page while publishing a new one, register it
  first: `tripwork.py publish <slug> --freeze <code>`.

Tests: 2427 passed with the consumer workspace (privacy check included; in CI the two workspace checks skip). Browser suite in a
cloud container: 652 passed, 1 failed — `test_the_move_label_sits_on_its_line[webkit]`'s
icon-to-ink check measures 1.07 px against 1.0 there, identically on 3.1.2 (no PingFang in the
container; Noto's CJK ink sits differently from the font the baseline was measured with).

## 3.1.2 — the phone home gives 旅程與費用 its room back

### Fixed

- **旅程與費用 no longer gets squeezed off the phone home.** Since 交通 and 餐廳 joined the tiles, a
  trip with several stays showed only part of its stay list and no total on an iPhone 14, two rows
  on a 750 px screen and only the card's title on an iPhone SE. Three changes, each picked on the
  design board:
  - **The month card draws only the weeks that hold trip days**, as the day pages' small calendar
    already does (`month_calendar._cells` marks the other weeks; the phone hides them, the desktop
    keeps its whole month). On the board's 8-day trip the card went from 348 to 164 px.
  - **The five tiles are two rows of 40 px bars**: 交通 and 餐廳 first, half the width each, so a long
    「24 餐・12 待訂」 fits; then 住宿, 出入境 and 待辦, each as wide as its words. The phone's tiles
    say 出入境 / 待辦 so two-digit counts still fit at 375 px; their screens and the desktop keep
    出入境規定 / 行前清單. Icon, name and count centre on the bar within 0.7 px (WebKit).
  - **The stay list keeps a floor**: with three stays or more it scrolls inside the card down to
    86 px (two rows and the fade of a third), and the total stays on screen; below that the home
    scrolls instead of squeezing it further.
- **A week of seven trip days no longer collapses** on the phone's month card: its row fell to the
  stamp's 34 px and the rings touched. Every week row keeps 46 px.

### Migration

- None: update the plugin and re-export.

Tests: 2338 passed, 2 skipped in CI (the two consumer-workspace checks skip there); with the consumer workspace, 2340 passed and the privacy check passes. Browser suite: 653 tests (Chromium and WebKit), 42 of them new (`tests_browser/test_reader_home_squeeze.py`); `test_the_pill_sits_on_its_names_ink[webkit]` fails about one run in six on 3.1.1 too (its day-page half can measure mid-scroll) and passes on rerun.

## 3.1.1 — a booked move shows its train and seats on the day

### Fixed

- **The 移動列 shows its booking.** 3.1.0 brought bookings to the stop cards, the 住宿 / 交通 /
  餐廳 screens and the checklist, but not to the day's moves: a booked train read only 「電車 45
  分（20 km）」, and the family had to go back to 交通 to find the train and the seats. Now a
  booked or to-book move adds a small 已訂 / 還要訂 label to its line and the first two details
  of the booking on the lines below (the second, usually the seats, in bold); a move marked 不用訂
  shows its details without a label; any other move stays the one line it was
  (`scripts/reservation.py::road_line`, the one rule both outputs call). The booking number never
  shows there. The label is 17 px tall inside the line's 20.8 px and centres on its ink (WebKit).
- **The md day table** carries the same: a move cell ends with 「（已訂・…・…）」, or the details
  alone for 不用訂. A value the row's text already spells out is not repeated.
- **The md 交通 list** no longer reads 「。，」 when a move's text ends in 「。」.

### Changed

- `record-reservation`: the first two details are the ones shown on the day, so they go first
  (車次 / 航班, then 座位).
- `itinerary-synthesis`: a move with a booked or to-book reservation does not copy the booking's
  details into its row text; the move row shows them, and a copy goes stale when the booking
  changes.

### Migration

- None: update the plugin and re-export. A trip whose move texts already carry the train or the
  seats keeps them; the md table skips any detail its text spells out word for word.

Tests: 2338 passed, 2 skipped in CI (the two consumer-workspace checks skip there); with the consumer workspace, 2340 passed and the privacy check passes. Browser suite: 611 passed (Chromium and WebKit).

## 3.1.0 — bookings in the reader: 交通 and 餐廳 screens, booking status, masked numbers

### Added

- **`reservations.yaml`, the traveller's own bookings** (`schemas/reservations.schema.json`).
  A flight, a train, a meal, a stay or a ticket, each with a status — 已訂 / 還要訂 / 不用訂 /
  自理 — its booking number and the details the family needs on the road (座位, 人數, 取消期限,
  入住). It is written only by the new skill **`record-reservation`** (paste the confirmation,
  or say "訂好了"), never by synthesis, so re-planning cannot drop a booking silently. Every
  entry is matched to the plan by date and place (`scripts/reservation.py::match`); one that
  matches no row any more is an itinerary-gate failure that routes to `record-reservation`,
  which stops and asks (`booked_place_dropped`): put it back, or cancel the booking.
- **The reader's home has five tiles**: 住宿, **交通**, **餐廳**, 出入境規定, 行前清單. On the phone the
  three used on the road keep the tall tile and 出入境規定 / 行前清單 take the desktop's bar, so the
  home still fits one screen; when it is still short, the 旅程與費用 card gets shorter and scrolls
  inside itself (its text never draws outside the card). 交通 and 餐廳 list the reserved moves and meals by
  date, each with its status pill; opening one shows the details. A tile shows 「・N 待訂」
  while something is still to book.
- **On the day page**: a meal left to the traveller (自理) draws in the 選項 green with a 建議
  tag, so it no longer reads as a fixed booking; a booked or to-book stop shows a 訂位 line when
  opened (tickets included). The 住宿 screen shows a stay's booking.
- **The md deliverable** gains 「## 交通」 and 「## 餐廳」 (bullet lists), and a stay's or a
  ticket's booking at the end of its line.
- **Booking numbers are masked everywhere**: at most the last four characters, never fewer than
  four hidden (a 6-character PNR shows two: `••••PX`). Export-gate fails any deliverable that
  shows more (`no_full_reservation_number`, non-retryable: it is a plugin defect).
- **Flights as home legs**: a flight leg carries its local arrival time `arrive`, required by
  the itinerary gate (`flight_legs_have_arrive`); depart + duration would land in the departure
  time zone.

### Changed

- **「入境規定」 is 「出入境規定」** on the home tile, its screen and the README.
- **The 行前清單 hides a 預約 line once that place or leg is booked**, and adds one for a booking
  still to make (derived at render time, never written back). A 預約 item may carry `poi_id` /
  `leg_index` to say what it is for (record-reservation adds them to an older line when it records
  the booking; a line that does not say is never hidden by a coincidence of dates).
  A booked place also satisfies its `opens_at` reminder in the gate.
- **The approximate-location disclosures fold into one line**: 「N 個地點的地圖只標到區域中心」
  with the places named once, in the reader (its detail) and the md, instead of one line per
  place.

### Migration

- Nothing to do for an existing trip: without `reservations.yaml` the two new screens are empty
  and everything else renders as before (apart from the one folded location line). To show
  bookings, paste the confirmations to the agent.
- **A trip with a flight leg needs its `arrive`**: the itinerary gate now fails a `mode: flight`
  leg without the local arrival time (`legs[i] flight has no arrive …`) and routes it to
  inter-stop-legs, which adds it from the airline's timetable on the next run.

Tests: 2315 passed, 2 skipped in CI (the two consumer-workspace checks skip there); with the consumer workspace, 2317 passed and the privacy check passes. Browser suite: 609 passed (Chromium and WebKit).

## 3.0.2 — main is protected: `test` and `interaction` must pass on an up-to-date branch

### Changed

- **Both CI jobs run on every pull request, with no path filter.** `test` (ci.yml) and
  `interaction` (browser.yml) become required checks on `main`, and a required check that
  never reports blocks the merge, so browser.yml loses its `paths:` filter. A PR that only
  changes `README.md`, `CLAUDE.md`, `CHANGELOG.md` or `docs/**` still runs `interaction`,
  which skips every step after a scope check (`.github/docs-only.sh`, from md2doc) and
  reports success. `test` has no such skip: the unit suite reads all of those files.
- **Pushes to `main` no longer re-run either workflow.** Once `main` is protected it only
  moves by a PR that is up to date with it, so the merge lands the tree that was tested.
  Both workflows can still be run by hand (`workflow_dispatch`).
- **Pinned runner.** Both jobs run on `ubuntu-24.04` instead of `ubuntu-latest`, and the
  Playwright cache key carries the runner image: md2doc's cached WebKit could not start
  once `ubuntu-latest` moved to a newer release (a missing `libicudata.so.74`).
- `tests/test_browser_workflow.py` now guards this: no path filter on either workflow, the
  pinned image, the image in the cache key, every browser step gated on the scope check,
  and no module the reader page loads counting as docs (asked of the shipped script).

Nothing the plugin ships changes.

Tests: 2227 passed, 2 skipped in CI (the two consumer-workspace checks skip there); with the consumer workspace, 2229 passed and the privacy check passes.

## 3.0.1 — two test fixtures stop sharing a coordinate with a consumer trip

### Fixed

- `tests/test_home_points.py` and `tests/test_e2e_v210_closure.py`: a made-up home point in
  these fixtures matched a value derived from a consumer workspace, so `test_privacy` failed
  on that machine (CI has no workspace and skips the check). Both fixtures now use another
  public landmark; nothing the plugin ships changes.

Tests: 2222 passed, 2 skipped in CI (the two consumer-workspace checks skip there); with the consumer workspace, the privacy check passes.

## 3.0.0 — three skills carry a tripwork- prefix, so pi loads every one

### Changed

- **Three skills are renamed** (directory and frontmatter `name`): `orchestrator` →
  `tripwork-orchestrator`, `export-artifact` → `tripwork-export-artifact`,
  `workspace-shape-preflight` → `tripwork-workspace-shape-preflight`. In Claude Code they are
  `tripwork:tripwork-orchestrator` and so on. Every place tripwork names them follows: the
  session-start pointer, `tripwork.py next` (it prints `tripwork:tripwork-export-artifact` /
  `tripwork:tripwork-workspace-shape-preflight`), the stage contracts, GEMINI.md, the Kimi and
  pi descriptors and the README. The other 15 skills keep their names.
- **The pi bootstrap explains the ids.** A skill named `tripwork:<skill>` in tripwork's docs is
  the pi skill `<skill>` (`/skill:tripwork-orchestrator`).
- **New guards** (`tests/test_skill_names_pi.py`): every SKILL.md frontmatter parses as strict
  YAML and follows pi's naming rules; no tripwork skill name is used by paperwork, chipwork,
  writing-humanizer or superpowers (a checked-in snapshot of their names,
  `tests/fixtures/sibling-skill-names.json`, since CI cannot read the private siblings); and no
  file outside this CHANGELOG names a retired id.

### Fixed

- **pi skipped tripwork's orchestrator, export and preflight skills.** pi has one skill
  namespace for every package and keeps the first skill it finds under a name; paperwork and
  chipwork ship skills called `orchestrator`, `export-artifact` and
  `workspace-shape-preflight`, so in pi whichever plugin was found first answered to those
  names and the others were dropped with a collision warning. The prefix removes the clash.

### Migration

- Claude Code, Codex, Cursor, Gemini, Kimi, OpenCode and pi pick up the new names on
  update; trips, `work/` and the stamp `work/.preflight-completed` are untouched.
- If your own notes, CLAUDE.md or scripts name the old ids, replace them:

  | before | now |
  |---|---|
  | `tripwork:orchestrator` | `tripwork:tripwork-orchestrator` |
  | `tripwork:export-artifact` | `tripwork:tripwork-export-artifact` |
  | `tripwork:workspace-shape-preflight` | `tripwork:tripwork-workspace-shape-preflight` |
  | `skills/orchestrator/` | `skills/tripwork-orchestrator/` |
  | `skills/export-artifact/` | `skills/tripwork-export-artifact/` |
  | `skills/workspace-shape-preflight/` | `skills/tripwork-workspace-shape-preflight/` |

- A script that compares the output of `tripwork.py next` with an old id must use the new one.

Tests: 2222 passed, 2 skipped in CI (the two consumer-workspace checks — privacy and survey-table categories — skip there; the corpus ships with the repo); `tests_browser`: 567 passed (headless Chromium and WebKit).

## 2.2.0 — The photo goes back where it came from, today wears a tape, the share link opens today

### Added

- **Today's tape (shared page).** During the trip the home calendar's stamp for today wears
  a strip of paper tape, a different one each day: nine patterns (stripes, dots, gingham,
  diagonal, grid, scallop, diamond, dots on stripes, edged) in six of the reader's colours
  (紅 藍 綠 芥末 橘 紫), never the colour of the stamp it sits on. The pick is made when the
  page is rendered (`scripts/render/reader/tapes.py`): a pattern cycle and a colour cycle, each
  shuffled once per trip from its title and first day, so a day shows the same tape on every
  device and reload, every pattern has a day before one comes back, and a pairing does not
  come back for 18 days; the tilt and the torn ends vary by day too. The page script only
  marks which day is today, so the offline file and the no-script preview show no tape.
  On the dark theme the ink is deeper and the dots light, so a tape keeps its colour.
- **The tape sheet in the README**, light and dark, drawn by the shipped stylesheet:
  `python docs/images/readme/demo_trip.py --tapes` re-takes it without the network.

### Changed

- **住宿 / 入境規定 / 行前清單 have a day page's top row (phone).** 「‹ 總覽」 sits at the top left,
  where a day page has it (same place, same size), and the title is centred on the screen; the
  list starts where it did.
- **A photo grows out of its thumbnail and goes back into it (shared page, every width).**
  Opening a stop's photo now opens it in the page's own layer: the photo grows from where it
  sits in its card to full screen. Dragging down (touch) the photo follows the finger and
  shrinks, the dark layer thins; let go moving down (or past 100 px) and it flies back into
  its thumbnail, else it springs back. A tap on the photo, ✕, the dark layer or Esc go back
  the same way. A thumbnail half under the map row or the list's top edge grows from, and
  lands on, the part of it that shows. It plays with reduced motion on too: it is short and
  only answers a tap or a drag. The page without script keeps the full-screen checkbox.

### Fixed

- **The base no longer jumps when a photo closes.** The full-screen photo used to be the
  figure itself turned fixed, so its card lost the photo's height while it was open and the
  list jumped back when it returned -- a moment with no photo, then the photo grew back.
- **The share link opens today.** staticrypt leaves `#staticrypt_pwd=…` in the address bar
  after the unlock, and any `#` used to stop today from opening, so the share link always
  landed on the overview. Only a fragment that names a place in the page wins over today now.
- **An opened stop shows its title (shared page, phone).** The day is one scroller whose title
  row, map row and card top stick; opening a stop (an anchor jump) put it 8 px under the
  scroller's top, under all of that, its title row and outline hidden. The scroller is now
  padded by what covers its top -- the sticky rows plus the card's top edge and fade hanging
  below them, read from the page and kept as the map row opens and closes -- so the stop lands
  just below. Map chips and 來源 links land the same way.
- **住宿 / 入境規定: the first card's top line shows.** A card's outline is a 1 px shadow outside
  it, and the list's scroller had a pixel of room only at its sides, so the first card's top
  line (and the last one's bottom line) was clipped, phone and desktop. The room is on all four
  sides now; the cards have not moved.
Tests: 2202 passed (the corpus ships with the repo, so CI runs the same count); `tests_browser`: 567 passed (headless Chromium and WebKit).

## 2.1.0 — Chinese sources carry their region, home on the map, a survey list, ratings

### Added

- **Survey: collect and verify, no itinerary.** A brief with `mode: survey` needs only
  `slug`, `short_name`, `destination` and `categories`; dates are optional. The pipeline
  skips the travel advisory, verifies, and ends with a phone list page,
  `trips/<slug>/<short_name> 清單.html` (`tripwork.py table <slug> --page`): the reader's own
  stop card per place, grouped 吃的 / 景點 / 住的 / 其他, best rated first, no script needed.
  Removing `mode` upgrades the folder to a trip; verified places carry over, and a new
  `must_do` topic sends research back for it: research records the topics it searched in
  candidates.yaml's `must_do_searched`, and the oracle asks a survey for that record.
- **`tripwork.py table <slug> [fields | 吃的 | 景點] [--out FILE]`** prints verified places as
  a Markdown table: name, category, area, address, hours, closed days, booking, intro,
  rating, review count, rating warning, status, map link, sources.
- **Opening times.** `hours.open` (optional, from the same source as `close`): lists print
  `11:00–21:00（最後點餐 20:30）`; never used for scheduling.
- **Ratings (optional).** `rating: {platform, score, count, source_url, as_of, note}` on a
  candidate rides to verified-pois. Lists sort by it and warn on fewer than 30 reviews or a
  `note`; a missing rating never stops or demotes a place, and ratings are never a conflict.
- **Home on the map.** `home_origin_point` / `home_return_point` (a landmark near home, never
  the address) are drawn first on day one and last on the last day: on the stops' map when the
  home leg is within `routing.max_hop_mins`, on a small map of their own when longer (only the leg touching home decides; a flight
  still starts a new map).
- **Taiwan road and 村里 points.** When no name lookup is accepted, a Taiwanese address that
  resolves only to its road stands in when the road point lies in the district
  (`nominatim_road`), else its 村里's centre (`village_centroid`); both are approximate and
  disclosed (「它地址那條路上的一點」/「它所在村里的中心點」), never a veto on a name hit.
- **Lodging place ids.** accommodations candidates take `gmaps_place_id`; the hotel's map
  link opens the exact place.

### Changed

- **Chinese carries its region.** `local_lang` refuses a bare `zh` (rule 1 names zh-TW /
  zh-HK / zh-CN / zh-SG / zh-MY); a source counts as local only with the same region
  (`ZH_tw`, `zh-Hant-TW` read as zh-TW). A source tagged only `zh` asks for its region.
- **A lookup counts only when its name matches.** Each geocode tier takes up to five results
  and keeps the first whose name matches the venue (local or roman); a bare-name hit must also
  lie in the claimed district. A namesake elsewhere is no hit; a precise hit outside the
  district (it may have moved) still stops to ask.
- **Country codes.** 台灣 / 臺灣 / Taiwan / 中華民國 / ROC map to `tw` without a lookup; a
  country name no lookup knows stops `verify` (exit 2) instead of searching worldwide.
- **An official source is never a search results page** — for the bookable link and in a new
  itinerary-gate check over advisory, calendar, seasonal and legs, each routed to the stage
  that wrote it. `seasonal.yaml` joins the gate's inputs.
- **Markdown labels.** A non-official source is named by its site, not 「官網」; a move row
  leads with its mode's emoji, one per icon the reader draws (🚶🚆🚌🚗⛴️✈️🚡).
- **Map labels.** The hotel is 「旅館」 at either end; 「出發／回家」 now mean home.

### Fixed

- The title list prints even without the font package; the page then stops in one line
  (`pip install fonttools brotli`, exit 2), no traceback.
- `SystemExit("text")` from a script prints its text (exit 1) through `tripwork.py`.
- Gate 1a: 「所有來源都在 X」 for three or more sources on one site; a URL with no host is
  not counted.

### Migration

- Run `python <plugin>/scripts/tripwork.py migrate <slug> --apply` once per trip (a dry run
  first lists the counts): Chinese sources get their region where the URL proves it (a
  .tw/.cn/.hk/.sg/.my domain, a zh-tw style path, a tw. subdomain); the rest stay `zh` and
  ask for a region at the next verify. A brief's `zh` becomes zh-TW for a Taiwan trip;
  another country is listed for you to set by hand.
- Geocode caches written before 2.1.0 are looked up once more on the next verify.
- To see home on the map, give trip-brief a landmark near home once; a brief with only the
  home strings draws none. Re-run `tripwork.py maps <slug>` for tiles.

Tests: 2190 passed (the corpus ships with the repo, so CI runs the same count); `tests_browser`: 485 passed (headless Chromium and WebKit).

## 2.0.0 — one command for every script, sources counted by site, only open places offered

### Added

- **One entry point: `python <plugin>/scripts/tripwork.py <command> <slug>`.** Run from the
  workspace root, it fills in `trips/<slug>` and `--work-dir work/<slug>` and calls the
  script's own `main()`; everything after the slug passes through unchanged. Commands:
  `next`, `verify`, `gate`, `export`, `export-gate`, `maps`, `photos` (defaults to
  `--backend wiki`), `picker` (with a reply line it writes the picks back), `validate`
  (without a name: every artifact), `fingerprint`, `publish`, `deploy`, `migrate`;
  `-h` lists them. No Makefile: a cloud container has no `make`, and the oracle already
  decides what runs next.
- **`tripwork.py export` renders the deliverables.** The agent no longer writes the
  rendering Python itself. md and html come from the same inputs `publish` renders from and
  `export-gate` judges against, are written only together, and only after a gate report that
  passed and is newer than every artifact the gate reads; a pre-v1.0 trip is sent to
  `migrate`.
- **The agent is told where tripwork.py is.** The session start names the absolute path
  (Claude Code, Cursor, Codex, OpenCode, Pi; GEMINI.md names Gemini's install folder);
  using-tripwork says how to find it otherwise, starting with the skill's Base directory.
- **README: using tripwork in a Claude Code cloud environment** — the hosts to allow under
  Network access › Custom, and the Cloudflare login there.

### Changed

- **Sources are counted by site.** Two URLs on one registrable domain are one source:
  `www.example.com` and `example.com`, a port or `user@`, and two sub-domains of one site
  (`zh.` and `en.wikipedia.org`). The Public Suffix List decides what one site is (a gzip'd
  snapshot ships in `assets/psl/`); a blog platform it lists (blogspot.com, hatenablog.com)
  keeps one site per author, a platform it does not list (pixnet.net) is one site. This
  **reverses 1.3.0's "two travellers on one blog platform count as two"**: collect every
  write-up as before, they just do not count twice. The gate note names the shared site.
- **A search engine's results page is never a source** (Google, Bing, DuckDuckGo, Yahoo,
  Naver, Daum, Baidu, Yandex): it does not count toward the two independent sources, and it
  is no evidence that a place is still open — and its language does not count as the
  local-language source.
- **Only verified, still-open places are offered to pick from.** Research no longer asks the
  user to choose between candidates it just found (one asked between brunch places, one of
  them closed for good); picks come from verified POIs after source-verify. Hotels offered
  for a pick each need a sourced OPERATIONAL status; routing-audit's replacement options are
  verified POIs. The user is told how many places were left out. (A rule for the agent: the
  plugin cannot intercept the question itself.)
- **A retryable export-gate failure goes back to the source text.** `export` is a fixed
  program, so re-rendering reproduced the defect forever. It now returns to
  itinerary-synthesis to fix the artifact (never the rendered file), then gate, export and
  export-gate again. When the inputs changed and the same failures come back, it stops and
  asks, as a likely plugin defect (`repeat_of_previous`; the report keeps an
  `inputs_fingerprint` to tell).
- **A deliverable older than the gate report is exported again** before anything judges it.
  An upstream change used to re-run the gate and then the export-gate on the old file, which
  could end as "complete" on a deliverable the gate never saw.
- **One trip is one Cloudflare Pages project.** `deploy` uploads this trip's locked page
  only; it used to upload every trip under `trips/` into the one project.
- `scripts/calendar.py` is `scripts/trip_calendar.py`, `scripts/render/reader/calendar.py`
  is `month_calendar.py`: both shadowed the standard library's `calendar`.

### Removed

- **`python scripts/<x>.py` for pipeline scripts.** Each now exits non-zero and prints the
  `tripwork.py` command to use. `scripts/_cli_bootstrap.py` is gone. Developer tools
  (`design_board.py`, `bump_version.py`, `build_font_subsets.py`) still run directly.

### Fixed

- **`publish` without a password no longer crashes in an agent's shell** (getpass raised
  EOFError with no terminal). It exits 2 and says to ask the user in the conversation and
  pass the password as the `TRIPWORK_PUBLISH_PASSWORD='…'` prefix of that one command — or
  to run it in the user's own terminal, which asks without echo.
- **A page could be locked with a different password than the one asked for.** staticrypt
  prefers an inherited `STATICRYPT_PASSWORD` over `-p`; every staticrypt run now gets this
  run's password through its environment and none on its command line.
- `build_font_subsets.py` started from no directory (the reader's `calendar.py` shadowed
  the standard library).
- **A place with an address wrote a verified-pois file that failed its own schema** (since
  1.3.0: `geocode.query.address` was not allowed). The schema takes it now.
- `export-gate` exits 2 when `itinerary.yaml` is missing (it used to judge against an empty
  one); `publish` and `export` exit 2 on an empty itinerary or verified-pois, and `publish`
  checks the trip (and a pre-v1.0 layout) before asking for a password.
- `tripwork.py validate <slug>` with nothing to validate is an error, not a silent pass;
  `tripwork.py next` works in a brand-new workspace with no `trips/` yet.

### Migration

- Replace every `python scripts/<x>.py …` in your own notes with
  `python <plugin>/scripts/tripwork.py <command> <slug>`:

  | before | now |
  |---|---|
  | `next_stage.py trips/<slug> --work-dir work/<slug>` | `next <slug>` |
  | `source_verify_run.py trips/<slug> --work-dir work/<slug>` | `verify <slug>` |
  | `gate.py trips/<slug>` / `export_gate.py trips/<slug>` | `gate <slug>` / `export-gate <slug>` |
  | `day_maps.py trips/<slug>` / `photo_adapter.py trips/<slug> --backend wiki` | `maps <slug>` / `photos <slug>` |
  | `title_picker.py trips/<slug>` / `title_picks.py trips/<slug> '<line>'` | `picker <slug>` / `picker <slug> '<line>'` |
  | `validate_artifact.py trips/<slug>/data/<x>.yaml` | `validate <slug> <x>` |
  | `input_fingerprint.py trips/<slug>/data/trip-brief.yaml advisory` | `fingerprint <slug> advisory` |
  | `publish.py build trips/<slug> …` / `publish.py deploy trips/<slug> …` | `publish <slug> …` / `deploy <slug> …` |
  | `migrate_v1.py trips[/<slug>]` | `migrate [<slug>]` |

- Run `tripwork.py gate <slug>` once per trip: a POI whose second source was a search results
  page, or whose operating evidence was one, is caught and sent back to source-verify to find
  the real page.
- A cloud environment needs the hosts listed in the README's FAQ allowed; deploying from the
  cloud needs `CLOUDFLARE_API_TOKEN` in the environment's variables.
- Give each trip its own Pages project name. A project that held several trips' pages keeps
  only the trip deployed last.
- The workspace layout is fixed: run tripwork.py from the folder holding `trips/` and `work/`.

### Known limitations

- The pick rule is a rule for the agent; the plugin cannot stop a question from being asked.
- The pip wheel does not package `scripts.render.publish` (nor `assets/psl/`); tripwork is
  installed as a plugin folder, which has both.
- The official-source checks (a bookable POI's official link, travel-advisory's official
  source) do not yet reject a search results page; no trip has one today.

Tests: 1984 passed (the corpus ships with the repo, so CI runs the same count); `tests_browser`: 481 passed (headless Chromium and WebKit).

## 1.3.0 — local sites and Taiwan travellers' write-ups, places checked by their address

### Added

- **Research reads Taiwanese travellers' write-ups too.** Every topic is searched twice: in
  the destination's language (official sites, local review and listing sites) and in
  Traditional Chinese for write-ups by Taiwanese travellers -- where people actually went,
  what they liked, and the local name and address they give. A write-up counts as one source;
  a place still needs at least one source in the local language before it goes on the plan.
- **A place is checked against its address.** When a source gives the street address, the
  map lookup by name is checked against it: a name match more than 2 km from the address is
  taken as a namesake somewhere else (a cafe landing in another prefecture), and the place
  is put on the street block its address names instead. That point is approximate and the
  checklist says so, like a district centre. A name match near its address keeps its exact
  point.

  The address only counts when it is found to the street block (丁目) or finer and lies in
  the place's district: an address matched far away, or only to its town, is ignored.

### Changed

- A place whose name is not on the map at all now sits on its address's street block, not
  on the district centre, when it has one.
- Hotels follow the same rule (accommodation-research).

### Fixed

- **Districts that exist on the map only as their 丁目 are found again.** 1.2.1 looked a
  district up as a settlement, which kept schools named after it out but missed districts the
  map holds only street block by street block; their places dropped to "unverified". Such a
  district is now found as a place of that name, or by its first 丁目 -- still never a
  building or bus stop named after it.
- **A flaky connection no longer ends source-verify.** A map lookup that times out or finds
  the server busy is retried; if the network stays down, the run stops with "re-run to
  continue" and keeps every lookup made so far (it used to lose them all and report a
  missing input).

### Migration

- Re-run source-verify on a trip to apply the address check; POIs with an address are looked
  up again once. A new geocode source, `nominatim_address`, may appear in verified-pois.

Tests: 1791 passed (the corpus ships with the repo, so CI runs the same count); `tests_browser`: 481 passed (headless Chromium and WebKit).

## 1.2.1 — fixes from the first shared trip

### Fixed

- **The title picker works in a phone preview.** The iPhone and Android Claude app preview
  runs no script, so every day looked picked while the button stayed at 「還差 N 天」 and
  nothing could be copied. The reply line now follows your picks without a script and is
  real text: long-press it to select the whole line, copy, paste it back (a day not picked
  yet reads `D3=?`). In a browser the 複製選擇 button works as before, and the line is
  selected after a copy in case the copy was blocked. The page no longer explains scripts.
- **The picker's small stamps are the reader's stamps.** They now show the place name, the
  day's tilt and the day's colour (a 返程 day is grey and dashed again), and the bar no
  longer cuts their outer ring.
- **The 住宿 / 入境規定 / 行前清單 cards keep their side lines.** The scrolling area cut the
  left and right lines off, leaving only the corners, on the phone and on the desktop.
- **A swipe from the screen edge is the phone's own back gesture.** On the shared page a
  back swipe from the left edge also slid the sub-page, so the pages showed stacked and went
  back twice. Swipes that start at either screen edge are left to the phone.
- **Lookups stay in the trip's country.** When a place is not found by its name and
  district, the fallback searches searched the whole world and could land on a namesake
  abroad; they now stay in the destination country.
- **A district's centre is the district.** It could land on a school or office named after
  the district; districts are now looked up as places, and only a result that is the
  district itself counts.
- **A pun may swap a character for one that sounds the same.** A title that riffs on a
  phrase with homophones (沖沖沖 for 衝衝衝) was rejected as "not reworked".

### Changed (for agents)

- `inter-stop-legs` and `itinerary-synthesis` say that `classify_leg` returns
  `(status, reason)`: write `status` into the leg.

### Migration

- None. District centres cached by an earlier run are looked up again once (they have a
  key of their own now). Re-run the title picker to get the new page.

Tests: 1752 passed (the corpus ships with the repo, so CI runs the same count); `tests_browser`: 481 passed (headless Chromium and WebKit).

## 1.2.0 — publish build for family, photos from Wikidata, phone gestures

### Added

- **A page to share with family.** When you ask to share a trip, tripwork makes a second
  reader -- the same page, behind a password -- and puts it on your Cloudflare Pages
  (`python scripts/publish.py build`, then `deploy`). It stops and asks before anything
  goes on the internet. The password page names no trip, date or place, takes a Chinese
  password (an iPhone keeps 注音: the field is plain text with a 隱藏/顯示 mask), remembers
  the password if you leave 「記得密碼」 ticked, and works in a private window. Only the
  locked page is kept; the URL is a random path, and the printed share link opens the page
  without typing the password (send it to family only). Re-publishing keeps the link
  working; a new password ends it.
- **The shared page moves on a phone.** Swipe left or right between days (past half, or a
  flick, changes the day; the first and last day bounce); swipe 住宿 / 入境規定 / 行前清單
  right to go home; pull a zoomed map or photo down to close it. Opened during the trip it
  shows today; the phone's back button always lands on the overview; the light/dark choice
  made on the password page carries over. On a phone the day page is rebuilt on native
  scrolling, so the map, title and card no longer drift apart while the calendar folds. The
  check page you open from Files or LINE is unchanged.

### Changed

- **Photos come from Wikidata first.** For a landmark, the photo adapter now takes the image
  Wikidata records for it (the entity within 1 km of the verified coordinates), and only
  then searches Openverse / Commons. Photos are shrunk to 640 px (JPEG), with the camera's
  orientation applied.

### Fixed

- **A photo you provided is never replaced.** The adapter rebuilt the whole side-file
  `verified-pois-media.yaml` on every run, so a run wiped entries another tool had written.
  It now keeps every entry already there and fills only the POIs without one.
- **A failed photo download tries the next candidate.** A failed thumbnail keeps the full
  image, and one POI's error no longer stops the run.

### Migration

- Check pages (`<stem>.html`) need nothing.
- Sharing needs Node.js 18+ and a free Cloudflare account; the first time, run
  `npx wrangler login`.
- Photo entries written by an earlier adapter run are kept as they are (not shrunk or
  re-fetched): delete an entry to have it fetched again.
- Gestures are checked in WebKit (iPhone) and Chromium at Android sizes; no real Android
  phone was tested.

Tests: 1739 passed (the corpus ships with the repo, so CI runs the same count); `tests_browser`: 436 passed (headless Chromium and WebKit; the lock page with the real staticrypt).

## 1.1.2 — the phone calendar is open or folded

### Changed

- **Opening the map card keeps a folded calendar folded.** With the small calendar
  scrolled away, opening the map card brought it back and threw the list to its top:
  every fold rule was switched off while the map was open, a guard left from an earlier
  layout. The fold now holds with the map open or closed, and the zoomed map still covers
  the screen.
- **The small calendar is open or folded, never between.** In a browser, the fold
  follows your finger as before, and a scroll that stops in between glides to the nearer
  end. A day that ‹ › opens with the calendar folded can be pulled open again. In a
  preview that runs no script (the iPhone Files app, LINE), the calendar switches at
  half its height instead.

### Added (for contributors)

- **Privacy rules and a guard.** The repository never carries a user's trip:
  `tests/test_privacy.py` rejects workspace paths, stray images and personal e-mail
  addresses everywhere. Where a consumer workspace exists, it also rejects every slug,
  stayed-at hotel, member, home endpoint and date of a trip still ahead, derived from
  that workspace. It checks files about to be committed, not only tracked ones. The test
  corpus (`tests/corpus/`) is de-identified and ships with the repo, so its guards run
  in CI too.
- **A design board any AI agent can make.** `python scripts/design_board.py board.yaml`
  writes one offline page of visual choices to `.design-board/`. Each card shows its key,
  and 「複製選擇」 gives a line to paste back.

Tests: 1692 passed (the corpus ships with the repo, so CI runs the same count); `tests_browser`: 366 passed (headless Chromium and WebKit).

## 1.1.1 — the phone calendar folds by its own height

### Fixed

- **The phone's small calendar folds by its own height.** v1.1.0 folded it a fixed
  98 px, the height of a two-week calendar. A trip inside one week has a 60 px
  calendar, so folding 98 px pushed the day's title up over the month row; a trip
  across three or more weeks has a taller one, which 98 px did not put away. Each day
  page now carries its calendar's week count, and the fold is 22 px plus 38 px per week.
  The calendar's rows are fixed to match: a week whose seven days are all trip days
  drew 30 px rows and now draws 38 px like the others. Two-week trips look exactly as
  before (trip-e: 24 screens, pixel-identical). Found on the README's one-week
  demo trip.

### Changed

- **The README shows a made-up trip.** Its screenshots, caption and file-name examples
  come from a fictional 3-day Tokyo trip (`docs/images/readme/demo_trip.py`), never a
  user's own. The title picker is shown on the desktop, where it is used.

Tests: 1677 passed with the consumer corpus mounted; `tests_browser`: 352 passed (headless Chromium and WebKit, the fold checked on one-, two- and many-week trips). The CI count is recorded in the PR.

## 1.1.0 — the phone reader holds still

The whole v1.0.0 dogfood report in one release, so the consumer upgrades once:
- topic 1, the phone layout: TW-095, TW-094, TW-087, TW-D1, the missing year-month on
  day pages, and photos that could not be opened;
- topic 2, the map card and moves;
- topic 3, the address (TW-096);
- topic 4, the licence notice (TW-D3);
- topic 5, the pipeline data fixes (TW-085, TW-088 … TW-093, TW-097);
- topic 6, the desktop layout;
- topic 7, the day titles and their picker;
- the user's check of the result.
Every choice below was made screen by screen with the user on the real trip-e trip.

### Changed

- **Phone pages no longer scroll.** A day stacks the dashboard's three blocks: a
  fixed header, a fixed map row, and the list card, which is the only thing that
  scrolls. The list card has a visible bottom edge. The home fits one screen.
  Measured on trip-e, all 8 days at 390×844 and 360×640, with and without
  JavaScript: document height equals the screen, and the edges line up at 14–376 px
  (content inside the cards at 26–364 px).
- **Header row**: "‹ 總覽" on the left, the year-month centred, the light/dark toggle
  on the right. The "D2・10/13（二）函館" line and the tip line are gone, and the title
  now ends with a "Day N" pill. The selected day on the mini calendar glows in its
  area colour. On the desktop the title sits under the mini calendar.
- **One calendar card per trip.** A trip across months is one card titled
  "2026 年 10～11 月" ("2026 年 12 月～2027 年 1 月" across years). It draws continuous
  weeks, padded to five rows. The 1st of a month reads "11/1" on every calendar that
  crosses months, the desktop's big calendar included.
  A typo'd date cannot stretch it: a run with more than two empty weeks keeps only
  the trip weeks.
- **Stamps keep both rings without crossing the text.** The inner ring cut through
  the date and area name on the 30 px day calendar (5–6 px into the text). It is now a
  second ring outside the circle, at every size; picked by the user from five
  variants on trip-e.
- **Phone map card**:
  - Collapsed, it is 44 px.
  - The chips sit in one row that scrolls sideways; there is no "‹ 上一個 / 下一個 ›".
  - No legend: the list card below already lists every stop.
  - The map is a full-width 4:3 frame, and image and pins are cropped together.
  - Every tiled frame shows "© OpenStreetMap" (the OSMF guidelines do not accept "OSM").
  - An open map row shrinks and scrolls inside itself before it can push the list off
    a small screen.
- **Overviews are 4:3.** `day_maps.py` now makes every overview 4:3 (at least
  480×360), so the phone's frame never crops a pin: 34/34 on trip-e. An older
  side-file at another ratio is shown whole, not cropped.
- **The light/dark toggle** uses the Lucide moon and sun (bundled, ISC) instead of
  text glyphs that sat off-centre. It sits top-right on the phone and bottom-right
  on the desktop.
- **Stops, map chips and 來源 open by in-page anchors, so they work with no script.**
  The reader is opened in LINE and the iPhone Files app, whose previews run no
  JavaScript, so the v1.1 centring script never ran there. Each stop, each chip
  (出發 / 回家 / 全圖 included) and each 來源 is now a link to a target on the page:
  the browser's own jump brings the stop's title to the top of the list card, and
  `:target` decides what is open and which map view shows. Tapping an open stop
  closes it in place. Measured in Playwright WebKit with JavaScript off: all 42 stops
  of trip-e at 390×844 and 360×640. The user confirmed it on an iPhone in LINE
  and in Files.
  Opening a 來源 keeps its stop's map view and chip lit. Known trade-off: each tap
  is a step in the browser history, so the back gesture first walks back through the
  stops opened (rewriting history needs a script the previews do not run).
- **On the desktop the script only polishes the jump**: it glides the stop to the
  middle of the list card. export-gate's hash follows the new constant.
- **export-gate**: an in-page link must land on an id that exists on the page
  (`links_well_formed`); the ⌄ marker is allowed inside an anchor toggle.
- **export-gate**: `map_attribution_present` now requires the credit on every tiled
  map frame. The failure message is unchanged.

### Added

- **Tap a stop's photo for fullscreen**, the same way as the map: a CSS checkbox, no
  script. The v1.0 lightbox had been retired without a replacement.
- **Sub-screens** (住宿 / 入境規定 / 行前清單) scroll inside themselves on the phone
  now that the page is locked.
- **Tapping a control no longer flashes a grey box or selects its text** (stamps, list
  titles, chips, tiles, the theme toggle; reported on the iPhone). Text inside a stop
  stays selectable for copying.
- **A home taller than the screen scrolls** (landscape, small phones), so its tiles
  stay reachable.

### Changed — map card and moves (topic 2)

- **A 移動列 is one line: mode, minutes, distance** ("計程車 30 分（9.7 km）", the user's
  pick of four formats). The note and the 估 mark are gone, and no route button was
  added (the user's call: every stop already has its own 導航). The map card's 路線列 is
  gone (the user's check): the move rows already say it.
  `legs.yaml` may record `km`; inter-stop-legs now records it.
- **The ropeway and bus icons are whole again.** The inline-icon helper stripped the
  root `<svg>`'s fixed size so CSS can size it, but stripped every child's
  `width` / `height` too: the `<rect>` that is the cable car's cabin and the bus's body
  vanished, leaving fragments (the user's "unreadable ropeway icon"). Only the root
  tag is touched now; a guard compares every bundled icon's shapes with its Lucide file.
- **The bus icon is the side view the user chose for v1.0** (train front, side-view bus,
  footprints, side-view car); it had shipped as the front view.
- **Every bundled icon comes from one Lucide release (0.469.0)**; the bundle had mixed 0.460.0
  and 0.469.0. The shapes are identical, so nothing on the page changes.
- **Time labels on the map never overlap.** On the 全圖 view labels overlapped on 5 of
  trip-e's 8 days (19 pairs); every label was 92 wide for "08:00". A label is now
  bare text with a white halo sized to its text, set in the nearest spot clear of other
  labels, dots and the credit; no pill, no leader line (the user's pick after two
  rounds on the design board). trip-e: 0 overlaps on all 8 days.
- **A hotel left by a long train has a map again.** trip-e D3 and D4 "出發" showed a
  blank grid: the hotel, then a long leg first thing, makes a segment of one, which
  `day_maps.py` drew nothing for. The reader now borrows that stop's close-up from any
  day (here, the night before's 回家), and `day_maps.py` writes one into the side-file's
  shared `closeups` for a stop that is alone on every day.
- **The chip row shows there is more** (TW-D2; chip size unchanged, the user's call).
  On the phone the right edge fades while chips remain to the right and the left edge
  while some are scrolled past; at either end that edge is crisp (a scroll-driven mask,
  Safari on iOS 26; elsewhere a static right fade).
- **The airport has a 導航 button (TW-084).** A day that starts or ends somewhere that
  is not a lodging gets a name-search button from the first / last move's endpoint,
  or its legs.yaml leg's.
- **No all-day Google Maps button (TW-086).** It strung every stop into one route, more
  waypoints than Google Maps takes on a phone. The user's call: remove it -- every stop
  (and now the airport) has its own 導航, which carries the place id.

### Added — address (topic 3: TW-096)

- **An opened stop shows its address, with a 給司機看 sheet.** Under the local name, an
  地址 row in the local language, from the venue's official source; its 給司機看 button
  opens a full-screen, big-print sheet of the local name and address to hand a taxi
  driver (an in-page target: no script, works in LINE / Files previews; closing returns
  to the stop, still open). The user's pick on the design board. Markdown rows carry
  the address too.
- `address_local` + `address_source` on verified-pois, candidates and accommodation
  candidates; source-verify and accommodation-research record them (never from Google
  Places). A scheduled stop with no address is a gate **notice**, never a failure (the
  user: an area or a market whose official address is an office has none).
- trip-e: 26 of 28 stops and all 3 hotels, each from an official page.

### Changed — licence notice (topic 4: TW-D3)

- **The licence line is off the page** (the user's pick). OFL FAQ 1.10 / 1.12: a font
  embedded in a document needs no licence text; Lucide's ISC licence wants its notice in
  every copy, not on screen. The font copyrights and the full ISC text now open the file
  as a comment, read from the licence files the plugin ships; export-gate's
  `licences_present` checks that comment.
- **Every map credit is plain text** «© OpenStreetMap». This topic first linked it to
  openstreetmap.org/copyright; the user's check removed the link (it was tapped by
  accident). The page's licence comment names the copyright page;
  `map_attribution_present` checks the credit text.

### Changed — desktop layout, home stamps, trip card, map zoom (topic 6)

Every pick made on the design board with the real trip-e page.

- **Desktop day title heads the list** (pick D2), sticky as the list scrolls; the
  phone keeps it in its fixed header. The list keeps stops clear of it
  (`scroll-padding-top`).
- **Phone home stamps are 34 px** (pick P1): the day page's mini-calendar
  proportion — the 14 px date fills the stamp and the stamps no longer touch.
- **Desktop home is the phone's month card, zoomed ×1.9** (the week grid with
  stop lists is retired): month title 27 px, weekdays 23 px, days 27 px; stamps
  65 px with whole-px lines 3 / 2 at 3 (Chromium floors a 1.5 px border, WebKit
  keeps it). Each trip stamp carries the day's theme on its ring — 13 px, the
  stamp's colour, centred at the top, turning with the stamp, 3 px out from the
  outer ring; a theme over 15 characters ends in 「…」. Stamp text is 25 / 13 px
  (21 px for a cross-month date) so it stays inside the inner ring.
  On a narrower or shorter window the stamps (ring and text with them) shrink
  until a theme clears its neighbours — ~48 px at 1024 wide; the page also keeps
  a left gutter there so the theme button covers nothing.
- **旅程與費用 card on both homes** (picks C2 + S): each stay in its stamp
  colour with nights, lodging and that stay's cost, then transport (含周遊券
  when a pass is used) and the total, with a note on what the estimate leaves
  out. Many stays scroll inside the card; the edges fade where there is more (the
  map chip row's fade, turned vertical). The desktop dates line breaks in two.
  Cost line items name their lodging with a new `poi_id`; a hotel stayed at twice
  shows each stay's own amount. A list that fits shows no fade.
- **Zoomed map and photo** (pick Z1-a + close rule A): a bar under the enlarged
  map — 在 Google Maps 開這裡 ↗ (the live map of that area) and ✕ 關閉 — and tapping the map, the dark
  layer or ✕ closes it; only the link leaves. The photo fullscreen works the same
  way with its source credit. The small-map credit is plain text again (tapping
  it zooms).
- **M-1 fixed**: on a short desktop window a split day's frames shrink to ~150 px
  and the corner credit covered a time label; the desktop shows the credit line
  under the map instead (OpenStreetMap: one attribution per document of static
  images). Guarded at four desktop sizes, every chip's view.

### Added — day titles and the title picker (topic 7)

Every rule picked on the design board.

- **Six title candidates a day**, each one shape × one twist: 兩拍對仗, 一句話, 三連,
  問句, 回環, 頂真, 數字句, 疊字擬聲 × 押韻, 諧音, 反差, 誇張, 換視角, 對調, 雙關, 轉折
  (no 四字改寫, 老梗, 從…到…, 比較句). Of the six, at least 3 paint a scene and end
  on it, at least 3 carry a twist; each skeleton at most twice; two short (≤7), two
  mid (8–10), two long (11–13, punctuation counts). Across the trip a keyword (蟹,
  熊, 啤酒 …) sits in at most 2 days, a word-play shape in at most 2, and no sound
  repeats (咕嚕 / 咕嘟). Checked by `scripts/day_titles.py` in the itinerary gate.
- **Rhyme on Taiwan readings**: the last two halves must share rhyme group and tone
  (蟹 ㄒㄧㄝˋ / 夜 ㄧㄝˋ; 雪 ㄒㄩㄝˇ / 街 ㄐㄧㄝ does not count). Readings come from
  教育部《國語小字典》 (版本編號 2019_20260929, downloaded 2026-10-01, CC BY-ND 3.0 TW),
  shipped unmodified in `assets/dict/moe-mini/` with the Ministry's usage notes and a
  `SOURCE.md`; `scripts/zhuyin.py` reads it with the standard library. A polyphone
  is read by its neighbours as the dictionary's own examples record them; when that
  cannot settle it the line is not called a rhyme.
- **The title picker** (`scripts/title_picker.py` → `work/<slug>/挑標題.html`, new
  stop `day_title_pick`): the headline on top (the brief's pick preselected), then
  one column per day — the stamp's ring shows the tapped line, the lines short to
  long with a 注音 rhyme tag, 再給我 3 個, or your own words; a bar shows every pick
  and copies one line once each day has one. The same list prints as plain text.
  `scripts/title_picks.py` reads the line (`tripwork 標題 H=2 D1=3 D2="…" D5=+`,
  full-width forms fine, partial replies fine) back into `itinerary.yaml` and
  `trip-brief.yaml`; a bad reply writes nothing.
- **Picks are never blocked by the gate**: two neighbouring days with the same
  skeleton, or one twist on more than a third of the days, is a gate notice. What the
  gate would refuse is caught when you reply instead: your own words with a mark the
  reader does not allow (an em dash …), or two days ending on the same title — the
  reply is refused with the reason and nothing is written. No line is offered on two
  days, and a candidate passes the same AI-tone scan as the rest of the text. After
  再給我 3 個 the page is written again with your other picks kept.

### Changed — headline candidates (topic 7)

- Six headline candidates instead of three, one per device; 雙關
  (`double_meaning`, with `riff_on`) replaces 老梗 (`meme`). More come three at a
  time. The day theme is ≤13 characters (was 12).

### Changed — the user's check (after topic 7)

- **The reader opens light**; the theme bubble turns it dark. On the desktop the
  bubble moved to the bottom-right corner (the page keeps a right gutter for it on
  windows under ~1360 px); the phone keeps it top-right.
- **The zoomed map's button opens Google Maps** at the area being viewed (it opened
  OpenStreetMap's copyright page); every OpenStreetMap credit is plain text.
- **No 路線列** above the map on either width.
- **「‹ Day 2 ›」 beside every day title** (picks S1 and F1): the Day chip steps to the
  previous or next day (no script; the first and last days show a dimmed end), pinned
  to the title row's right end so it holds its place whatever the title. Phone 25.5 px,
  as tall as the title row, with 13 / 15 px glyphs (pick T25b); desktop 21 px, the ink
  height of its title. Both are centred on the title by the glyphs' ink; a browser test
  measures that ink in both engines.
- **The title picker is one sheet that does not scroll** (pick L2): the headline is the
  first card of the row, each day follows; lines scroll inside their card with the
  desktop trip card's fade, the row scrolls sideways with the time chips' fade. Each
  card opens on its current title (the ring shows it); blue stamps' rings draw in blue.
  Desktop cards are 292 px, the width the longest line with its rhyme tag needs.
- **Desktop scrolling** (picks T1 + B1): the day list, the stop legend and the sub-screen
  popups show a thin scrollbar in the reader's colours instead of the 15 px grey one; the
  list and the popups fade at their edges by gradients of their own background laid over
  the content (not a mask, which cut content hard under the title): the top gradient
  hangs from the title once you have scrolled, the bottom one goes at the end, and a list
  that does not scroll shows neither. Both gradients of a scroller run on the one scroll
  timeline it names: on two anonymous timelines the first scroll after opening a day
  stalled for seconds on the user's computer (their cross-test).
- **The phone's small calendar goes away as you scroll the day** (pick H1c). The page
  stays still and the list card stays fixed to the bottom of the screen, the only thing
  that scrolls (as topic 1 decided). Scrolling the card up first puts the calendar away,
  98 px: the title, the map row and the card's top rise with your finger and the content
  moves 1:1. Every day can do it; a short day such as 10/12 scrolls at least that far.
  The card keeps its whole outline and its 8 px gap under the map. The current day's
  glow is whole with the calendar out and gone with it away. A stop you jump to lands at
  the card's top. With the map card open nothing folds. 給司機看 and a photo opened full
  screen still cover the whole screen: the card is not clipped while one is up. Only
  transform, clip-path and opacity animate. (H1b, which scrolled the whole page, was undone: it hid the card's
  outline, could drag sideways, and could not fold 10/12. H1, a collapse animation, moved
  the content faster than the finger.)
- **The stepper keeps a put-away calendar away** (H1c2, no script, so LINE and the Files
  app keep it too). Each day has a second radio, the day opened with its calendar away.
  ‹ › open the next day that way once the calendar is more than half away, and as usual
  otherwise. A day opened that way starts its list from the top. At the top of the list
  the month shows a ⌄, and tapping the month opens the calendar.
- **給司機看 closes wherever it is tapped**, not only on ✕ (the address can no longer
  be long-pressed to copy: the sheet is for showing).

### Removed

- **The LINE short text (`<stem>.txt`).** The HTML reader, sent as a file through LINE,
  is the shared deliverable now (the user's call). `scripts/render/line_short.py` and the
  `.txt` path are gone; the pipeline only ever required md + html.

### Fixed — pipeline data (topic 5: TW-085, TW-088 … TW-093, TW-097)

Each fix closes a workaround the trip-e consumer had to apply (dogfood report,
appendix A). Measured end to end on a copy of trip-e with all seven workarounds
undone at once: gate pass, export-gate pass, next_stage complete.

- **A timetabled train is no longer "implausibly fast" (TW-088).** The hop speed table
  had no `rail` or `ferry`, so a JR limited express (88 km in 160 min) was judged
  against urban transit at 15 km/h. It now covers every move mode (rail 200, ferry 40,
  taxi 40, ropeway 40 km/h), and a guard keeps it in step with the move table. All
  five of trip-e's rail hops are `ok`; 函館→洞爺 in 20 min is still implausible.
- **A move from a district-centroid stop is not judged by the straight line (TW-089).**
  When either end's coordinate is its district's centroid (`cluster_fallback`), the
  move is found but not compared, so an honest 50 m walk is no longer a mismatch.
- **Taxi is a leg mode (TW-085).** `legs.yaml` accepts `mode: taxi`; it needs a measured
  `duration_mins` and can be `drive_too_long`, like a drive. The reader shows
  "計程車 30 分" instead of "開車".
- **Re-running source-verify keeps what an overlay recorded (TW-090).** `name_zh`,
  `gmaps_place_id`, `hours`, `closed_days` (every verified-pois field a candidate cannot
  carry and the driver does not compute, read from the schemas) and a source's
  `official` flag survive a re-run. The candidate's own `official` still wins.
- **Re-running source-verify keeps a confirmed coordinate (TW-097).** A POI that was
  `verified` and is looked up with the same strings keeps its coordinate instead of
  being geocoded again; the region is still re-checked. On trip-e a full re-run
  had re-geocoded six hand-confirmed POIs to wrong places ("一番館" to Nara, "福鮨"
  to China) and marked them `conflicting` (already so before v1.1); now it changes
  none and makes no network request. `geocode.query` records the lookup strings;
  `--regeocode` forces a fresh lookup.
- **One POI pool everywhere (TW-091).** The gate, export-gate and the renderers all call
  `scripts/gate.py::poi_pool`. For an id that is both a verified POI and a chosen
  lodging, verified-pois wins each field and lodging-only fields (`booking`, cost,
  facilities) are kept. The export gate no longer fails a hotel on a "first official
  source" that only the other record had.
- **A district centroid must land in its district (TW-092).** A centroid lookup whose
  result does not name the district is refused ("小樽市堺町" resolved to a museum in
  色内), leaving the region unconfirmed instead of compared against the wrong point.
  A candidate may carry `district_query`, the string used only to geocode, so
  `district` stays the readable name used in links. On the workspace's cached
  districts: 2 of 25 refused, both genuinely elsewhere.
- **Rush-hour windows can be scoped (TW-093).** A `peak_windows` entry may carry `days`
  and `areas`; `in_peak` takes the day and the area and no longer flags a Sunday or
  another city. Unscoped windows behave as before.

### Migration

- Day titles: every day now needs `theme_candidates`. A trip from before this release
  fails the itinerary gate with `day theme invalid: … has no theme_candidates`, which
  routes to itinerary-synthesis to write them; it then stops for the title picker.
  The existing `theme` is not lost: pick it again, or keep it as your own words.
- Headline: a brief with three candidates fails `trip-brief headline invalid`, which
  routes to trip-brief's names-only re-run to propose six. A brief whose candidates use
  the retired `meme` device no longer validates against the schema, so the orchestrator
  sends it back to trip-brief (rule 1) to be rewritten.

- cost-rollup now records `poi_id` on each lodging line item. An older `cost.yaml`
  still renders: the 旅程與費用 card shows the route, transport and total, without each
  stay's cost, until cost-rollup is re-run (or `poi_id` is added by hand).

- An old trip folder may still hold a `<stem>.txt`; nothing writes or reads it any more,
  delete it if you like.

- To get 4:3 overviews, run `python scripts/day_maps.py trips/<slug>` again and re-export
  the HTML; older side-files keep working and are shown uncropped.
- **routing.yaml**: a rail or ferry hop recorded `implausible` under the old table now
  re-derives `ok`, and the gate fails the recorded value. Re-run routing-audit (or set
  those hops' `flag` to what `classify_hop` now returns). trip-e: 5 rail hops.
- Optional, to drop the workarounds: a taxi leg can say `mode: taxi`; a rewritten
  `district` can go back to its readable name with the geocode string in the
  candidate's `district_query` (then re-run source-verify); `peak_windows` can carry
  `days` / `areas`.

Tests: 1671 passed with the consumer corpus mounted; `tests_browser`: 226 passed (headless Chromium 153 and WebKit 26.6, phone 390×844 / 360×640 / landscape and desktop, with and without JavaScript). The CI count is recorded in the PR.

## 1.0.0 — the reader redesign: a trip folder you can open, a page you can read on a phone and a desktop

The deliverable is now a page to read, not a document to scroll. The trip folder shows
the deliverables at the top and keeps everything else in `data/`. The pipeline collects
the facts the page needs, and the gate refuses an itinerary that lacks them. Built in
seven plans, one PR each (#46–#51 and this one); spec
`docs/superpowers/specs/2026-09-30-tripwork-v1.0-reader-redesign-design.md` (local).

### Added

- **The HTML reader** (`scripts/render/reader/`, via `render_html_page`). It is one
  self-contained, offline page:
  - **Home**: the KUSO headline, a stamp calendar coloured by where you sleep, and the
    住宿 / 入境規定 / 行前清單 screens.
  - **Day pages**: each day runs from last night's hotel to tonight's. Every move row
    has its mode icon, minutes and km, with 估 marking estimates. Gaps and tight
    transfers are marked. One stop opens at a time and shows its photo, intro, hours,
    arrangement and named sources, official first. 備案 / 選項 appear under the stop
    they belong to.
  - **Maps**: every day has a map card. Time chips share the list's radio group; each
    stop gets a close-up; tap a map for fullscreen and pinch to zoom; one button opens
    the day's stops in Google Maps. A hotel-change day splits at the long move and
    gets a route bar.
  - **Look**: warm dark by default, with a light toggle. Zen Maru Gothic and 源泉圓體
    are subset to the page's own text; icons are Lucide. The fonts (OFL) and icons
    (ISC) ship with the plugin.
  - **Phone**: pure CSS. Quick Look runs no script.
  - **Desktop (≥1024 px)**: the same DOM becomes a big-calendar home (DH2), overlays
    for the three screens, and a per-day dashboard (calendar / map / list). One
    fixed script keeps the chosen stop centred.
- **`scripts/day_maps.py`** (optional, the `[maps]` extra) writes `data/day-maps.yaml`
  from OpenStreetMap tiles:
  - one overview per segment and a close-up per stop;
  - a User-Agent with no personal data, cached tiles, at most one request a second;
  - `--offline` reads the cache only.
  - Without the side-file each day draws a schematic. When the itinerary has moved on
    since the maps were made, the reader also falls back to the schematic instead of
    pinning onto the wrong street.
- **Data the reader needs, enforced by the itinerary gate.** Eight checks, each routed
  to the stage that fixes it:
  - `day_chain_complete`, `moves_recorded`, `alternatives_valid`, `day_theme_valid`,
    `checklist_structured`, `sources_complete`, `lodging_area_labelled`,
    `brief_names_valid`;
  - one re-derivation axis, `rederive_moves` (km never shorter than the straight
    line; minutes within each mode's speed ceiling).
- **trip-brief**:
  - a short name that names the deliverables, e.g. `2026-05-12 東京 3天2夜`;
  - three KUSO headline candidates in three different devices, then a stop for your
    pick (new `STOP_FLAGS` entry `("trip-brief", "headline_pick")`).
  - itinerary-synthesis writes a ≤12-character poetic theme for every day.
- **export-gate HTML checks**:
  - `scripts_whitelisted` (replaces `no_raw_script`): the only script allowed is the
    reader's own, matched by sha256. Handlers, frames, objects, forms, meta refresh
    and `javascript:` URLs fail.
  - `img_src_offline` (replaces `img_src_safe`): every image and stylesheet `url()`
    is embedded. An `https://` image no longer passes.
  - `licences_present`, `expandables_are_details`, `legs_have_mode_icon`.
  - `map_attribution_present`: every tiled map card carries the OpenStreetMap credit.
- **Interaction checks in CI** (`tests_browser/`, `.github/workflows/browser.yml`,
  the `[browser]` extra). Headless Chromium on the release tour measures:
  - the chip/stop/view linkage on every day;
  - overlays and fullscreen maps on screen;
  - no page wider than a phone;
  - the dashboard never scrolling;
  - the chosen stop centred within 2 px without rebound.

### Changed

- **Trip folder**:
  - `trips/<slug>/<stem>.{md,html,txt}` sit at the top; every artifact lives in
    `trips/<slug>/data/`.
  - gate / export-gate reports, stage-state and caches live in `work/<slug>/`.
  - `scripts/paths.py` is the one place paths are decided.
- **Itinerary shape**:
  - `itinerary.title` is retired. The HTML, the Markdown and the LINE text are all
    headed by the brief's `headline` plus the dates line (`scripts/render/heading.py`).
    Synthesis no longer writes a title. An old itinerary keeps its title harmlessly:
    it is read only when a renderer is called without a brief.
  - Inline `▸` rows and the trip-level `contingency` are replaced by per-stop
    `alternatives`.
  - The checklist is structured: kind / task / due / links.
- **export-gate report names**: `html_no_raw_script` is now `html_scripts_whitelisted`,
  and `html_img_src_safe` is now `html_img_src_offline`.
- **Photos** show inside the opened stop. The 0.36.0 click-to-enlarge lightbox is gone.
- **Page weight**: each distinct image (map, close-up, photo) is embedded once. On
  the real trip-e trip, before maps, the page drops from 6.15 MB to 4.85 MB
  (6,149,743 → 4,846,253 bytes).

### Migration

- **A pre-1.0 trip stops at next_stage rule 0.7.**
  - Run `python scripts/migrate_v1.py trips/` (a dry run: it lists every move), then
    run it again with `--apply`.
  - It moves files and rewrites none. Old deliverables go to `data/legacy-exports/`,
    and the gate reports go to `work/<slug>/`.
  - Re-running finishes a half-done migration.
- **After migrating**, the gate routes each trip to the stages that fill the new data.
  - trip-brief asks you to pick a headline.
  - accommodation-research adds area labels.
  - source-verify adds source names.
  - synthesis rewrites move rows, `▸` rows and the checklist, and adds day themes.
  - Then export renders the new page.
  - Checked on copies of all 10 consumer trips: every one stops at rule 0.7, migrates
    cleanly, then routes to a stage. Every trip with an itinerary renders without a
    crash before those stages run.
- **Consumer scripts** must read and write artifacts in `trips/<slug>/data/`. Use
  `scripts.paths.artifact_path(trip_dir, name)` rather than joining paths yourself.
  - `tripwork-workspace/scripts/gmaps_media.py` reads `itinerary.yaml`,
    `verified-pois.yaml`, `trip-brief.yaml` and `accommodations.yaml` from the trip root
    and writes `verified-pois-media.yaml` there.
  - After migrating, its reads fail with FileNotFoundError, and a file it writes at the
    root trips rule 0.7 again.
- **Anything reading `export-gate-report.yaml`** must look for
  `html_scripts_whitelisted` instead of `html_no_raw_script`, and `html_img_src_offline`
  instead of `html_img_src_safe`.
- **Photo side-files** with `https://` photo URLs no longer render. Photos must be
  embedded `data:image/` in png, jpeg, webp or gif. The photo adapter embeds whatever
  type the server sends, so an SVG or TIFF original is now skipped (every photo in the
  consumer corpus is jpeg).

Tests: 1455 passed with the consumer corpus mounted; 1435 passed + 20 corpus-gated skips in
CI (no corpus); `tests_browser`: 24 passed (headless Chromium 153, locally and in the new
browser workflow). Each new guard was confirmed red by injecting the bug it names.

## 0.36.0 — one stop-flag vocabulary; centroid coordinates disclosed in the deliverable

Two follow-ups from the 0.35.1 matrix review, both confirmed against the consumer corpus
before any code changed.

- **Stop-on-confirmation has one list: `scripts/orchestration.py::STOP_FLAGS`.** Three
  hand-kept lists described the same halts and had drifted: the orchestrator's paragraph
  (11 kinds), using-tripwork's iron-rule row (5), and each stage's own Stop condition. Five
  stage halts appeared in no orchestrator list: `lodging_outside_stop`,
  `holiday_blocks_must_do`, `must_do_uncovered`, `must_do_closed_every_day`,
  `must_do_after_last_call`. The orchestrator's Stop-on-Confirmation section is now a
  `| stage | flag | halt when |` table equal to `STOP_FLAGS`. Every stage's Stop condition row
  names its flags, and using-tripwork points at the table instead of keeping a copy.
- **The read-back can find a decision again.** It matches `(stage, flag, subject)` exactly,
  but flags were free text, and the corpus recorded the same halt as
  `unfilled_overnight_stop` in one trip and `unfilled_stop_pick` in another. The orchestrator
  now requires the table's flag verbatim. Names already used in consumer `stage-state.yaml`
  files (`banned_item`, `cross_source_conflict`, `far_hop`, `unfilled_overnight_stop`,
  `lead_time_missed`) were kept. `schemas/stage-state.schema.json` is unchanged: `flag` stays
  a free string, so existing files still validate and ad-hoc decisions (a naming fix, a
  preference) keep their own flags.
- **Deliverables now say when a map pin is only a district centroid.** source-verify asked
  the agent to tell the user about every `cluster_fallback` geocode. The corpus showed that
  never happened: trip-c schedules three such POIs and trip-b chose two
  such lodgings, and neither deliverable mentions it. Lodging had no such instruction at all.
  New `scripts/render/centroid.py` finds every scheduled POI and every night's lodging whose
  `geocode.geocode_source` is `cluster_fallback`, and both `render_markdown_page` and
  `render_html_page` append one 出發前檢查清單 line per place ("地圖座標是所在區域的中心點…"),
  after the authored checklist, creating the section if needed. Unscheduled POIs are not
  listed. `itinerary.yaml` is unchanged; synthesis is told not to write these lines itself.
  LINE short text carries no checklist or maps and is untouched.
- **Consumer corpus baseline regenerated** (`python -m tests.corpus_measure --write`). The
  corpus changed on 2026-09-24 (trip-d re-audit: gate `fail`, 65 findings →
  `pass`, 0). No other trip moved. The measurement is identical with and without this
  release's code, so the whole diff is the corpus.

Guards: `tests/test_stop_flags.py` reads `STOP_FLAGS` and checks the orchestrator table equals
it, every stage row names its flags, every stage whose Stop condition asks the user is
registered (three exempt skills listed with their reasons), and using-tripwork holds no copy.
Each check was confirmed red by injection: a dropped table row, a dropped stage flag, an
unregistered asking stage, a flag copied into using-tripwork. `tests/test_render_centroid.py`
calls the renderers directly. It was also run end to end on copies of real trips: an
unmodified northeast-coast copy renders with no disclosure; with its chosen lodging and one
scheduled POI switched to `cluster_fallback`, each is disclosed exactly once in md and html;
the unmodified chiayi and sun-moon-lake copies each disclose three places. The real
`export_gate.py` passes on all of them.

Migration notes: consumer `stage-state.yaml` decisions recorded under a flag not in the table
(e.g. chiayi's `unfilled_stop_pick`, sun-moon-lake's `budget_check`) are not matched by the
read-back, so that question may be asked once more. Renaming the flag to the table's name
avoids it. Existing exports gain the centroid lines the next time they are re-rendered.

Tests: 1161 passed with the consumer corpus mounted, 0 failed; 1141 passed + 20 corpus-gated
skips in CI (no corpus).

## 0.35.1 — skill prose states the current rule, and agrees with the code

A prompt audit of the skills an agent actually reads (2026-09-25) found two contradictions with
shipped behaviour and a layer of release history sitting on top of the rules. Prose-only: no
script, schema or pipeline-order change.

- **inter-stop-legs no longer points at a phantom phase for the rail-pass break-even.** It said
  the precise calculation was "deferred to B3"; `cost-rollup` already computes it with
  `scripts/cost.py::pass_break_even`. The field note and the Common Mistakes row now name that
  owner and tell this stage to record `fare` + `pass` only.
- **export-gate's Stop condition matches rule 15.** The Stage Contract said every `status: fail`
  re-renders, contradicting the skill's own Output section and `scripts/next_stage.py`: a
  `retryable: false` fail is an upstream data defect that stops and asks the user. The row now
  states both branches.
- **source-verify's `cluster_fallback` paragraph is rewritten as the current rule** (~600 words of
  release history → ~130). What it keeps: a Nominatim miss defaults to D7 `unverified`; a
  recorded `cluster_fallback` needs no proof beyond Gate 0's sourced `business_status`; and the
  one duty that was buried — tell the user the coordinate is the district centroid, not the
  venue's position.
- **Version stamps, "no longer / any more" narration and bare incident tags removed** from the
  orchestrator, source-verify, accommodation-research, itinerary-synthesis, itinerary-gate,
  export-gate, export-artifact, cost-rollup and routing-audit skills. The orchestrator's
  report-staleness definition now states the rule without the release provenance and the
  one-off "527 seconds" measurement, and says accurately that `deps_stale` is not called by the
  router. `D7` stays: it is the name of an outcome, not an incident tag.
- **New guard `tests/test_skill_prose_hygiene.py`.** The break-even check reads the owner's name
  from the imported `pass_break_even`; the Stop-condition check runs the real
  `scripts/export_gate.py` over a render defect and a data defect, feeds each report to the real
  `scripts/next_stage.py`, and requires the row to state that outcome for that `retryable` value
  (plus a check that the two fixtures really produce both values). The history scan covers every
  `skills/**/*.md` and `hooks/session-start`. Each part was confirmed red against the pre-fix
  skills, and a half fix (row naming only `retryable: true`) fails the data-defect case.

Tests: 1109 passed + 20 corpus-gated skips in CI (no corpus), 0 failed. With the consumer corpus
mounted, the 10 corpus-backed guards in `test_corpus_gate.py` / `test_rederive.py` /
`test_corpus_baseline_is_current.py` fail identically before and after this change: the corpus
itself changed on 2026-09-24 (northeast-coast re-audit) and `tests/corpus-baseline.json` has not
been regenerated. That is not touched here.

## 0.35.0 — guards that measure what they claim: ten audit defects

An adversarial audit of v0.34.0 found ten defects sharing one root cause: a guard obtained the
pipeline state it claimed to check by hand-rebuilding an equivalent copy — a literal number, a
hand-kept list, a manually-summed denominator — instead of calling the shipped function or
constant. The two copies could then drift apart silently, and every real instance in this release
did drift: a consumer fixing their own data turned eight guards red for no plugin defect; a
schema-symmetry allowlist had grown large enough to leave two re-derivation axes with zero fields
under guard; a staleness check had a blind spot for one of the two files it was supposed to be
watching. This release closes all ten (TW-074–TW-083) and, because the pattern repeated across
three releases, writes the rule itself into `CLAUDE.md` so the next instance is caught in review
rather than discovered by audit.

- **TW-074 — corpus figures stop living as literals inside tests.** Every guard that measured the
  consumer corpus (`tests/test_corpus_gate.py`, `tests/test_rederive.py`) had its expected numbers
  typed in by hand at the time it was written. When the consumer later fixed real data using the
  mechanism v0.34.0 shipped, eight of those guards went red with no plugin defect anywhere — the
  corpus had changed, not the code. `tests/corpus_measure.py` now provides `measure_corpus()`,
  built on the same `gate()` / `classify()` / `drain()` machinery the shipped CLI uses, and every
  migrated guard reads its expected values from `tests/corpus-baseline.json` instead of a literal.
  **Regenerate the baseline with `python -m tests.corpus_measure --write`** whenever the corpus
  changes — commit the regenerated diff in the same PR so a human reviews what moved.
  `tests/test_corpus_baseline_is_current.py` fails the suite if the checked-in baseline and a fresh
  measurement disagree, so a stale baseline cannot hide. Before trusting the rewritten guards, the
  original P4-fold deadlock (`scripts/gate.py::poi_pool`) was re-injected by hand: the suite went
  from 15 passed to 8 failed, confirming the baseline swap had not hollowed the guards out.
- **TW-075 — published test counts now name the environment they were measured in.** v0.34.0's
  entry stated "zero skipped or xfailed" for a figure that only holds with the consumer corpus
  mounted; CI (the environment that actually gates a merge) runs without it and produces a lower
  passed count plus a batch of corpus-gated skips — the two numbers cannot both be true of the same
  run. `tests/test_changelog_test_count_is_qualified.py` now requires every `Tests:` line in the
  **newest** CHANGELOG entry to say `CI` or `corpus`; historical entries are left as the point-in-
  time record they are. A matching guard requires the README's `pytest` line to carry the same
  qualifier.
- **TW-076 — the schema-symmetry allowlist had grown large enough to blind two axes completely.**
  `tests/test_schema_symmetry.py`'s allowlist — meant to exempt container-wrapper and sub-object
  field names from the "every field `rederive_*` reads must be schema-declared" check — had grown
  to 45 names, 12 of them ordinary record fields that had no business being exempt. The practical
  effect: `rederive_legs` and `rederive_hops` had **zero** fields under guard, meaning TW-071's
  original deadlock (an unschematized field silently read by a re-derivation axis) could be
  re-injected into either axis and the full suite would stay green. Trimmed to the 9 names that are
  genuinely container wrappers or sub-object fields (`as_of`, `candidates`, `centroid`, `clusters`,
  `district`, `geocode_source`, `hops`, `legs`, `stops`) — two independent derivations of the
  minimal set (one done ahead of the task, one done from scratch during implementation) agreed
  exactly. Fields under guard go from 11 to 26 across all axes, `rederive_legs` from 0 to 8 and
  `rederive_hops` from 0 to 7. Re-injecting TW-071's deadlock now fails immediately
  (`assert not ['last_service_exempt']`).
- **TW-077 — rule 15's staleness check now compares every export deliverable, HTML included.**
  `export_gate.py` reads and judges `exports/<slug>-itinerary.html` whenever it exists
  (`run_html_gate`), but `scripts/next_stage.py`'s rule 15 only ever compared the markdown
  deliverable and the four `EXPORT_GATE_INPUTS` yaml files against `export-gate-report.yaml`'s
  mtime — a re-render that left a stale HTML file (a leftover raw `<script>` tag, say) behind a
  fresh, passing report was invisible to the oracle. No corpus trip happened to exercise the gap,
  which is why it stayed latent through two prior releases. `scripts/orchestration.py` gains
  `EXPORT_DELIVERABLES`, the single source for the `exports/` filename templates; rule 14 and rule
  15 both read it instead of hard-coding the markdown filename a second time, so rule 15 now names
  any stale deliverable, not just the markdown one. Safety check: `next_stage.py`'s routing output
  across all four corpus trips is byte-identical before and after, including the two trips that
  reach rule 16 and so actually exercise the new HTML comparison — no verdict moved.
- **TW-078 — `--audit` now catches a manifest that was never bumped, not just one that lags.**
  `bump_version.py --audit` only grepped every file for the **current** version string, so its one
  real job — catching drift among the eight version-bearing manifests — had a blind spot for the
  single most likely real-world failure: a manifest never added to `.version-bump.json`'s file
  list, therefore never written by `bump()`, therefore stuck on the **previous** version forever,
  invisible to `--audit`, `--check`, and the whole pytest gate at once. `.version-bump.json` gains a
  `previous` field that `bump()` maintains explicitly (`cfg["previous"] = cfg["current"]` before
  overwriting, guarded so re-running `bump()` at the same version cannot clobber it); `audit()` runs
  a second scan, restricted to undeclared `.json`/`.toml` files, for that previous-version string,
  reported under its own heading — restricted to manifest-shaped files on purpose, since CHANGELOG
  and README legitimately reference old versions forever and flagging that would make every future
  `--audit` noisy. An older `.version-bump.json` with no `previous` field skips the second scan with
  an explicit `SKIPPED` line rather than silently doing nothing — this release's own thesis, that a
  check which cannot fail is indistinguishable from one that passed, applies to the release tooling
  itself. Documented limit, deliberately not built out further: this closes a **one-release**
  detection window (a manifest stuck at 0.34.0 is caught bumping to 0.35.0; skip straight to 0.36.0
  and it matches neither scan) — a real version history is scope this task does not take on.
- **TW-079 — the README mermaid order guard now derives from `_CHAIN`, not a hand-kept list.**
  `tests/test_readme_freshness.py`'s `_PIPELINE_ORDER` used to be typed in by hand, parallel to
  `scripts/next_stage.py::_CHAIN` rather than sourced from it — the two could disagree and the
  guard would never notice. Its first 11 entries now derive directly from `_CHAIN`; the trailing 4
  (rule branches 12–16: `itinerary-synthesis` through `export-gate`) stay literal with a comment
  stating why — there is no importable sequence constant covering that stretch. No new test was
  needed: `test_tw060_mermaid_stage_order_matches_pipeline` becomes load-bearing simply by having
  its comparison target now be a real derivation instead of a copy. Verified both directions:
  swapping `calendar-check` and `seasonal-advisory` inside `_CHAIN` now reds that test (it stayed
  green before this fix), and the reverse — editing the README's stage order without updating
  `_CHAIN` — reds it too.
- **TW-080/081/082 — three specific stale claims, plus a wider grep-driven pass.** A CHANGELOG passage
  described the `superseded` bucket's routing using only two of the three `business_status` shapes
  that route there (bare-string, absent), silently omitting the third (a dict-shaped but unusable
  value) while phrasing the pair as exhaustive — corrected to name all three, worded to match the
  code's own reason strings (TW-080). `scripts/rederive.py`'s `run_rederivation` docstring (and a
  duplicate in `tests/test_rederive.py`) claimed `run_gate` "does not forward" `pois` — false since
  v0.34.0 Task 4, which made `scripts/gate.py:333-335` pass `pois=pois` unconditionally; the false
  claim and its dependent consequence were deleted, the still-true part of the surrounding rationale
  kept (TW-081). README's `gmaps_place_id` shape-check line cited an all-corpus count (86)
  inconsistent with the denominator every other figure in its own section used, and both numbers
  were additionally stale; now states both denominators explicitly, measured live: four
  schema-clean trips = 64, all seven corpus trips = 99, both exactly 27 characters (TW-082).
  A follow-up grep-driven pass over `tests/`, `scripts/`, `skills/` for docstrings/comments
  carrying a numeric claim near corpus-shaped language — not another reactive one-site fix — found
  **18 more present-tense corpus figures across 11 files**, of which **4 were outright false**
  against the live corpus, not merely stale: an "0 unresolved" figure recorded as 5 (a full
  inversion, the same shape TW-074 exists to prevent); a "six real trips" denominator that is now
  seven; a "6 legs, all kind-absent" claim now 7 legs (and no longer all kind-absent, since TW-065
  legalized `kind: home` on some of them); and a "two excluded trips" comment now three. Every
  category-(a) hit (a live, unbound, present-tense corpus claim) was de-numbered in favor of
  pointing at `tests/corpus-baseline.json` or a named commit/task/release anchor; bounded historical
  records, synthetic-fixture counts, and code-structure counts were left untouched. A final pass
  re-examined the AI-tone calibration family (~15 sites previously treated as one bounded-historical
  unit) **per site** rather than by blanket rationale, and found three of those specific claims were
  themselves outright false — a cited "31 of 32" em-dash hit and a markdown-bold checklist
  attribution that no longer exist in the live corpus file they named, plus one propagated copy of
  the same false attribution — each rebound explicitly to v0.33.0, the release whose own CHANGELOG
  entry carries the point-in-time figures, rather than merely softened. **This sweep was not
  exhaustive, and the two paragraphs above should not be read as a completeness claim**: its declared
  scope was `tests/`, `scripts/`, `skills/`, and a later review round (v0.35.0 review wave 2) found
  at least six more sites carrying the identical defect outside and inside that scope — one inside
  `tests/` itself (`tests/test_verify.py`, the verbatim twin of the `scripts/verify.py:308` site this
  same sweep closed) plus five in `README.md`, which the sweep never walked at all. In a release
  whose thesis is that published claims must be measured, publishing an unqualified completeness
  claim about the sweep itself was the identical defect one level up.
- **TW-083 — the rule this release exists to demonstrate, now written down.** `CLAUDE.md` gains
  "Guards must call their subject, not rebuild it": a guard obtains pipeline state by **calling**
  the shipped function or constant (`scripts/gate.py::poi_pool`, `scripts/next_stage.py::_CHAIN`,
  `scripts/orchestration.py::EXPORT_DELIVERABLES`, `tests/corpus_measure.py::measure_corpus`, and
  siblings), never by hand-assembling an equivalent; where no importable source exists, a literal is
  allowed but must say why in a comment; and before trusting a new guard, inject the bug it names
  and confirm it goes red. The rule cites three real instances across three releases as evidence,
  not hypotheticals: v0.33.0's C1 (a corpus guard hand-built `by_id` from 58 rows while the shipped
  gate used 63), v0.34.0's inert re-derive guard (a default fixture that folded nothing, staying
  green through the exact bug it named), and this release's own TW-074/TW-076/TW-079.
- **v0.35.0 review wave 2 (G1–G8): a scoped re-review of wave 1 found it had both missed sites and
  shipped two assertions with zero added detection.** `tests/test_verify.py`'s TW-062
  safety-argument docstring carried the verbatim twin of the `scripts/verify.py:308` claim wave 1's
  F2 already closed — the same "Measured: 5 corpus records" shape, false three ways on inspection
  (of the 11 `cluster_fallback` POIs on the four schema-clean trips, 10 already had independent
  existence proof; only `trip-c/taocheng-guwei` has neither, and its `business_status` is
  currently unusable, so 0 records flip on the new proof alone today; the named sun-moon-lake `d2-6`
  is also the wrong population — a LODGING candidate, never reachable through this POI-only
  function) — de-numbered the same way (G1). `scripts/verify.py` and README both pointed the reader
  at `python -m tests.corpus_measure --write` to answer a question that function does not measure;
  both now state the predicate precisely and say plainly there is no mechanical measurement instead
  of trading one false claim for an unfollowable instruction (G4). Five more corpus figures in
  README were wrong against the live corpus — four in the v0.34.0 paragraph (POI-axis
  found/superseded, combined examined/superseded; only "found 18" checked out) and a set in the
  v0.33.0 paragraph directly contradicting a docstring wave 1 itself wrote
  ("this corpus has ZERO verdicts_match mismatches left on any axis") — both de-numbered, pointing
  at `tests/corpus-baseline.json`'s `gate_aggregate` / `rederive_axes` (G2, G3). Two of wave 1's own
  F-numbered fixes added no detection of their own: F4's chiayi-emptiness check is logically implied
  by an assertion already present ~150 lines above in the same file (corrected above); F10's
  `drain_rounds` comparison cannot detect a broken `drain()` because both sides of the equality are
  computed by that same helper — both proved by injection, both now honestly scoped (F4's routing
  half moved to a corpus-independent test that the injection DOES catch; F10 is relabeled a
  hand-edited-baseline diagnostic, not drain() coverage) (G5, G6). README's test-count line
  (`CI 1075 個測試通過`) had no mechanical pin and was guaranteed to drift the moment any test
  landed — including this commit's own nine new tests — so it is de-numbered rather than
  re-typed (G7).

**What stays out, recorded rather than silently dropped:**

- A **pre-existing flake**, not introduced by this branch: `tests/test_e2e_mechanized_pipeline.py::test_full_walk_in_new_order`
  fails intermittently (measured 1/90 and 2/30 across two points on this branch, roughly 1–7%) on the
  test's own step-by-step `assert got["next"] == expected` walk against `EXPECTED_WALK`. Which step,
  and why, is not established — no failing run was ever captured with `next_stage.py`'s `reason`
  string attached (the assertion used to report only the step name), and a follow-up 220-run sample
  at HEAD reproduced zero failures. `tests/test_e2e_mechanized_pipeline.py::_next` now returns the
  full `{next, reason}` dict so the next occurrence is diagnosable without another blind rerun hunt.
  An earlier draft of this entry named the cause as "an mtime race in rule 13's staleness comparison"
  — that was an inference, never measured, and is withdrawn here rather than repeated. Root-causing
  the actual signature is out of scope for the ten defects here, surfaced for a future release
  instead.
- The schema-symmetry guard's failure message names one cause ("the allowlist absorbed every read")
  when an empty coverage set can come from either that or a schema loosened to
  `additionalProperties: true` — reproduced by flipping `routing.schema.json`'s `hops` items to
  permissive and watching the allowlist-shaped message fire with the allowlist untouched. The new
  ceiling test (`test_the_allowlist_does_not_blind_an_entire_axis`) also only asserts non-empty
  coverage, not a minimum retained fraction — re-adding 6 of `rederive_hops`'s 7 checked names still
  passes it. Both recorded for a future pass, not fixed here.
- `EXPORT_DELIVERABLES`, `GATE_INPUTS`, and `EXPORT_GATE_INPUTS` are each single-sourced inside
  `scripts/orchestration.py` for `next_stage.py`'s own staleness comparisons only; the CLI that
  actually reads each set of filenames still hand-lists them a second time with its own literals.
  `export_gate.py`'s `main()` (plus five test fixtures) re-builds `EXPORT_DELIVERABLES`'s and
  `EXPORT_GATE_INPUTS`'s filenames with its own f-strings/`opt()` calls, and `scripts/gate.py`'s
  `main()` hand-lists the same nine artifacts `GATE_INPUTS` names, across its two required loads and
  seven `opt()` calls. Renaming any of these filenames would still silently reproduce TW-077's shape
  under a new name. Next-version follow-up: have each CLI import the constant it currently
  re-lists by hand.
- `test_no_failure_class_routes_to_a_stage_that_cannot_write_it[trip-c]` used to iterate an
  empty failure list (the consumer's chiayi trip is clean today) and so execute zero assertions while
  still reporting pass — precisely the "a check that cannot fail is indistinguishable from one that
  passed" shape this whole release is about. Wave 1 fixed it with a two-line addition: assert the
  failure list's emptiness against `tests/corpus-baseline.json`'s per-trip `total` before the loop.
  **A second review round (G5, v0.35.0 review wave 2) found that fix added no detection of its own**
  — the equality is logically implied by an assertion already asserted ~150 lines above in the same
  file, and neither one exercises what the test's own name claims (routing). Proof: injecting a bug
  that silently swallows the whole `poi_no_hours` failure class and regenerating the baseline left
  every test in the file green, the emptiness assertion included. Fixed properly this time: the
  ROUTING check moved to
  `tests/test_orchestration.py::test_every_corpus_measure_class_routes_to_the_stage_that_can_write_it`,
  parametrized over `tests/corpus_measure.py`'s `CLASSES` instead of over `CORPUS_TRIPS` — every
  message it checks is built by calling the real production re-derivation entrypoint against a tiny
  synthetic fixture, never a hand-typed literal, so it is corpus-independent (runs in CI, unlike its
  predecessor) and the same swallow-a-class injection now reds it directly. What remains in
  `tests/test_corpus_gate.py` (renamed
  `test_a_trips_failure_list_is_empty_only_when_the_baseline_says_so`) keeps only the genuinely
  corpus-coupled half: a clean trip's real failure list is really empty, a dirty one's really
  matches the baseline.
- `scripts/gate.py`'s two-trip id-collision note (POIs and lodging candidates sharing an id within
  `trip-b` and `trip-e`) was independently recomputed against all seven live trip
  directories during the doc sweep above and still matches exactly; left as an open, id-anchored
  v0.35.0 follow-up note, unchanged.

Tests: 1104 passed with the consumer corpus mounted, 0 failed; 1084 passed + 20 corpus-gated skips
in CI (no corpus). (Review wave 1 added 2 tests to the original 1093/1073 figures — F1's rule-14
required-deliverable test and F12's shipped-`.version-bump.json` `previous` guard. Review wave 2
(G5) added 9 more — `tests/test_orchestration.py`'s corpus-independent, CLASSES-parametrized
routing-invariant test, which is *why* the corpus-gated skip count holds at 20 rather than growing:
the check it replaces no longer needs the consumer corpus to run at all. No count regressed at
either wave.) Every corpus number this entry publishes remains independently reproducible by anyone
with the consumer repo, which v0.34.0's entry could not claim.

## 0.34.0 — the POI verdict axis, and the two channels it needed

v0.33.0 shipped five re-derivation axes — legs, hops, cost, the closing-buffer
rule, lodging name/geocode provenance — and omitted the one gatekeeping the
plugin's own iron rule, **only verified flows downstream**: nothing re-examined
a POI's own `verify_status`. Three gates changed shape across 0.32.0–0.33.0
(Gate 0's sourced-object `business_status`, Gate 2b's refusal on an absent
`resolved_name`, Gate 2c's existence proof) and not one recorded `verify_status`
was ever re-checked against the rules that now govern it. This release closes
that gap (TW-070) and ships the two channels the new axis needed to exist
without producing failures no consumer could fix with data (TW-071, TW-072),
plus a low-severity input-tolerance fix found alongside them (TW-073).

- **The sixth axis (TW-070): `verdicts_rule_current`, and three buckets because
  a superseded verdict is not a wrong one.** `scripts/rederive.py::rederive_pois`
  re-derives every `verified-pois.yaml` record's `verify_status` and reports it
  as one of three FIRST-APPLICABLE buckets, in this order, so one record
  produces at most one failure and names the one thing to fix first:
  `superseded` (the recorded verdict cannot stand because the rules that
  produced it were superseded — today: a `business_status` that is not the
  sourced `{status, source_url, as_of}` form at all (bare-string or absent,
  superseded by TW-063's object form), or one that IS that dict shape but
  unusable — an unrecognised status, a blank `source_url`, or an unparseable
  `as_of`), `missing` (an input
  needed to recompute is absent — today: no `resolved_name` recorded at all),
  `mismatches` (every input is present and the verdict does not follow). A
  bare-string `business_status` is deliberately **not** folded into `missing`:
  it is not an absent input and not a wrong verdict, it is a verdict produced
  under rules this release supersedes, and reporting it as "missing" would
  misdescribe what the consumer needs to do. Measured against the four
  schema-clean corpus trips through the shipped function, not estimated:
  **found 127, superseded 105, 0 missing, 0 mismatches** — the last two read
  zero because `superseded` is first-applicable, not because those buckets are
  untested (both have dedicated fixtures; the corpus alone cannot exercise
  them). 105 is not 100: the 5 recorded-`conflicting` POIs also change verdict
  under current rules, on top of the 100 recorded-`verified` ones; the 22
  unchanged are the POIs already correctly `unverified`. `rederive_lodging`
  gains the identical Gate 0 half in the same release (see below): **found 18,
  superseded 18** — every lodging candidate in the corpus, because
  `accommodations.schema.json` could not even carry a sourced `business_status`
  before this release. Combined, the `verdicts_rule_current` check reports
  **examined 145, superseded 123**.
- **Most of this flood is not new damage — but not all of it, and the parts
  differ.** The 123 decomposes exactly three ways, measured by each record's
  RECORDED verdict:
  - **100 — already announced.** 0.32.0 published that re-running
    `source-verify` demotes **100 of 100** currently-`verified` POIs (see that
    release's Migration section). This axis does not create that consequence;
    it makes a consequence that was already true the moment those verdicts
    were written **visible at gate time**, before a consumer discovers it the
    hard way by re-running `source-verify` and watching a finished trip empty
    out.
  - **5 — newly surfaced, same root cause.** Five POIs recorded `conflicting`
    also change verdict under current rules. 0.32.0's figure counted only the
    `verified` ones, so these were never in the published number even though
    the cause is identical.
  - **18 — newly surfaced, and it could not have been announced.** Every
    lodging candidate in the corpus. This is not an oversight in 0.32.0's
    count: `accommodations.schema.json` had no `business_status` field at all
    until this release, so there was no sourced Gate 0 for a lodging verdict
    to be superseded *from*. The demotion becomes statable only in the same
    release that gives the field somewhere to live — which is why the 0.33.0
    entry recorded "Gate 0 stays open, deferred to 0.34.0" rather than a
    count.
- **The clock is anchored to the artifact, not to wall-clock** — same
  precedent as the R5 deferral in the 0.33.0 CHANGELOG. `rederive_pois` (and,
  since Task 6, `rederive_lodging`'s Gate 0 half) asks "was this verdict
  correct when it was written", reading the record's own
  `business_status.as_of` era. `OPERATING_MAX_AGE_DAYS` is 90, so a wall-clock
  read would turn a trip's gate red 91 days after verification with zero
  artifact change — the exact calendar-driven class 0.33.0 cited when
  deferring R5. A fix-round leak closed the same class one gate deeper: Gate
  2c's `has_existence_proof` originally read wall-clock regardless, so a
  stale `as_of` could flip the re-derived verdict even though Gate 0 itself
  agreed with the recorded one; `today` now threads into it from the same
  anchor.
- **Gates 3a/3b are not re-derived for POIs.** The artifact records neither
  `in_claimed_region` nor `conflict_detected` — both are computed by the agent
  at research time and never written back — so the permissive values are
  passed and a region mismatch or cross-source conflict is invisible to this
  axis. Recording them was considered and rejected: each new agent-authored
  field is another self-attestation, the defect family this whole programme
  exists to shrink.
- **TW-071 — a POI can finally record `resolved_name`.**
  `verified-pois.schema.json` was `additionalProperties: false` with no such
  field, while `accommodations.schema.json` already had it — Gate 2b's own
  input was schema-illegal to record on a POI, which would have made every
  re-derived Gate-2b failure permanently unfixable with data the moment
  `rederive_pois` shipped. Callers now pass the geocoder's `display_name` or
  the literal `NO_RESULT` sentinel (mirroring `verify.NO_RESOLVED_NAME`) — an
  absent field still means "nobody looked", distinct from "the lookup ran and
  found nothing". The same commit adds a **discovered, not hard-coded**
  schema-symmetry ratchet (`tests/test_schema_symmetry.py`): every
  `rederive_*` function found in `scripts/rederive.py` must be OWNER-mapped to
  the schema it reads records from, or explicitly EXEMPT with a stated reason
  — so a future axis is enrolled in the check the moment it is written,
  instead of the scan silently staying blind to it.
- **TW-072 — Gate 2c accepts Gate 0's evidence, and the keyless asymmetry
  dissolves by construction.** Gate 2c's stated job is existence — "something
  independent of the coordinate says this place exists" — and a dated, sourced
  first-party statement that the venue is operating already is that.
  `has_existence_proof` now accepts a third proof: a `business_status` in the
  same sourced object form Gate 0 requires. Gate 0 already guaranteed two
  keyless-reachable routes (a dated official/social statement; a phone
  confirmation recorded as `tel:`); whichever one a keyless consumer took now
  satisfies Gate 2c too, so `verify_status` stops being a function of whether
  the machine happens to carry an API key. `gmaps_place_id` stays an accepted
  proof and gains a minimum-length shape check (measured on the **four
  schema-clean trips**, the same denominator every other figure in this entry
  uses: 57 POIs carry one, every one exactly 27 characters, none shorter than
  8 — the floor demotes nothing real. Across all six corpus trips it is 86,
  also every one exactly 27; the conclusion is identical on either
  denominator).
  **That shape check has no production reader as of this release.** Its only
  caller is `has_existence_proof`, whose own production callers disappeared
  when Gate 2c was retired (below) — so the floor is currently **inert**,
  exercised by `tests/test_verify.py` and nowhere else. It is documented here
  rather than quietly rewired: the one place that still reads
  `gmaps_place_id` in production is
  `scripts/render/gmaps_links.py::maps_url`'s deep-link refinement, and
  wiring the check into it is new behaviour that needs its own red→green
  cycle. Tracked for the next version, deliberately not smuggled into this
  one.
- **TW-073 — `operating_from_status`'s `today` now tolerates an ISO string.**
  `as_of` already went through `_parse_iso`; `today` did not, so passing a
  string raised `TypeError` inside the same function. Now
  `ref = _parse_iso(today) or date.today()`. No production caller was
  affected (`source_verify_run.py` always passed a `datetime.date`); this
  closes a tripwire for any future caller such as a reproducible-testing
  `--today` flag.
- **Gate 2c was RETIRED — subsumed by Gate 0, not fixed.** Accepting a sourced
  `business_status` as an existence proof has a consequence beyond closing the
  keyless asymmetry: it makes Gate 2c **unreachable** on both paths. A POI (or,
  once lodging gained the same field, a lodging candidate) that clears Gate 0
  necessarily already carries a proof identical to what Gate 2c would ask for,
  read through the identical field; one that Gate 0 refuses never reaches Gate
  2c at all. This was measured and confirmed — including for a stale `as_of`,
  after the wall-clock leak above was closed — before the check was deleted
  from `classify_candidate` rather than left in as dead code that could never
  fire. **The retirement itself changes no verdict**: `Gate 0 ∧ Gate 2c ≡
  Gate 0`, because every record Gate 2c could still be asked about has already
  satisfied it through the identical field. A release whose whole point is
  closing "a check that cannot fail is indistinguishable from a check that
  passed" must not ship an unreachable gate inside itself.
- **TW-062's shape IS now permitted, and TW-072 is what permits it — not the
  retirement.** Earlier drafts of this entry claimed the retirement "does not
  reopen TW-062". Half of that claim is true and the other half is false, and
  the two were run together. **True:** the *evidence vocabulary* narrowed —
  Gate 0 demands a *dated, sourced* statement, strictly more than the retired
  check ever accepted (an undated official link, or a bare `gmaps_place_id` of
  plausible shape, used to satisfy Gate 2c; neither satisfies Gate 0).
  **False:** the *outcome*. A place whose only evidence is a sourced
  `business_status` — no official source, no `gmaps_place_id` — now reaches
  `verified` while its coordinate is still a district centroid, which is
  precisely TW-062's shape. That follows from TW-072 making a sourced
  `business_status` an existence proof in its own right: Gate 2c, had it been
  left in place, would have *passed* these records too. The retirement is
  verdict-neutral; the loosening is TW-072's.
  Measured across the corpus, five records do this once migrated to the sourced
  form this release asks for — four `cluster_fallback` POIs in `trip-c`
  (`penshui-turkey-rice`, `taocheng-guwei`, `shanzhai-restaurant`,
  `atian-goose`) and one lodging candidate in `trip-b` (`d2-6`,
  the single record the retired check ever caught on real data). All five flip
  `has_existence_proof` from `False` to `True` on the strength of the new
  proof alone. Whether a centroid coordinate paired with a real operating
  statement deserves `verified` is the **coordinate-trustworthiness** question
  recorded under *What stays out* below — this version does not answer it.
- **Lodging gets a real Gate 0.** `accommodations.schema.json` gains
  `business_status` — the identical sourced object form, copied verbatim so
  the two schemas cannot disagree in detail — closing the 0.33.0 deferral (
  "Gate 0 stays open, deferred to 0.34.0"). `rederive_lodging` re-derives it
  for every candidate; a fix-round defect (M1) in the first draft is worth
  recording on its own: `operating is not False` treated "not established" as
  operating, the exact "not established defaults to open" shape TW-005/P1
  already closed for POIs, and it made the anchored-clock fixture pass for the wrong
  reason (a stale record, read wall-clock, degrades to `None`, and the
  fail-open then silently matched it as operating — leniency, not the
  calendar-driven redness the anchor was believed to prevent). Closed by
  making an unparseable/unsourced `business_status` land in `superseded`
  unconditionally, never fall through to `classify_candidate` as an implicit
  `True`.
- **The one wrong citation in the consumer report, corrected.**
  the re-gate defect report (kept out of the repo) (committed with this
  release, per this repo's convention of shipping the report alongside the
  release that closes it) states that `gmaps_place_id` is backfilled by an
  export-stage `scripts/gmaps_media.py`. That module does not exist:
  `gmaps_place_id` is read in exactly two places
  (`scripts/verify.py::has_existence_proof` — **not** "Gate 2c": that gate is
  retired, and this function is now the test-only primitive it used to back,
  so naming the read site after the gate would describe a caller that no
  longer exists — and `scripts/render/gmaps_links.py::maps_url`'s deep-link
  refinement, the sole surviving PRODUCTION reader) and
  **written by no plugin code at all** — it is an agent-authored field, recorded by hand per
  `skills/source-verify/SKILL.md`'s instruction only when the Places API route
  was actually used. That is precisely why TW-072 gave it a shape check
  instead of trusting it as machine-verified.
- **TW-062's `verified-pois.schema.json` `allOf` constraint leaves the
  roadmap — SUPERSEDED, not deferred again.** It was held back so that
  existing trips carrying the shape (a `cluster_fallback` geocode paired with
  `verify_status: verified` and no existence proof) would get a routed,
  fixable gate failure instead of a hard `validate_artifact` exit 1. The sixth
  axis's `superseded` bucket **is** that routed failure. Shipping the schema
  constraint on top would let the harsher check pre-empt the gentler one — a
  schema-invalid artifact fails `validate_artifact` before the gate ever runs
  — so the routing message this whole release is built around would never
  once be emitted. It is dropped from scope for that reason, not deferred to
  a future version a second time.
- **What stays out:** R5 (`lead_time_missed`) and R6 (`in_peak`)
  re-derivation; re-deriving `reception_ok` (lodging's counterpart of the
  closing-buffer check); wiring `deps_stale` into the router; `export_gate`
  rebuilding its P4 lodging fold with the opposite precedence; `resolve_place`'s
  five-request burst inside one pace interval; the hand-maintained
  `GATE_INPUTS` / `EXPORT_GATE_INPUTS` mirrors; and the
  coordinate-trustworthiness question this release's own design notes raise
  and explicitly decline to answer — a hop or a candidate can match its
  recorded verdict and still be measuring against a coordinate TW-062 already
  showed can be a fiction.

### Migration

- **60/60 consumer artifacts across the four clean corpus trips still pass
  `validate_artifact`** — every schema change this release makes
  (`resolved_name`, lodging `business_status`) is additive, so nothing on disk
  needs to change to stay schema-valid.
- **Re-gating an existing trip will report far more failures than before**,
  concentrated entirely on `verdicts_rule_current`: 105 of 127 POI records and
  all 18 lodging candidates in the corpus. As decomposed above, **100 of those
  123 are 0.32.0's already-published demotion**, surfaced at the gate instead
  of discovered by re-running `source-verify` cold; the other 23 are newly
  surfaced — 5 POIs recorded `conflicting` (same cause, outside 0.32.0's
  `verified`-only count) and 18 lodging candidates (which no earlier release
  could have counted, since lodging had no `business_status` field to be
  superseded from). Both
  failure classes route automatically: a POI verdict fix routes to
  `tripwork:source-verify` (the only stage that writes `verified-pois.yaml`),
  a lodging one to `tripwork:accommodation-research`.

Tests: 1047 → 1082 with the consumer corpus mounted; 1063 pass + 19 corpus-gated skips in CI (no corpus).

## 0.33.0 — verdict re-derivation + AI-tone gate + TW-068/TW-069

0.32.0 closed the self-attestation defect **at write time only**: a fixed value could
no longer be typed past a gate, but nothing re-checked a verdict already sitting in a
finished artifact. The root cause carried into this release too — pure decision
functions (`classify_leg`, `classify_hop`, `sum_costs`, the closing-buffer rule)
existed and nothing ever ran them against a recorded verdict to see whether the two
still agreed. This release closes that gap for four of the six candidate checks, adds
a mechanical AI-tone gate, gives `source-verify` and the markdown renderer the batch
entrypoints they never had (TW-068, TW-069), and gives lodging and Gate 2c the closure
0.32.0 left open.

- **Re-derivation, for four of six candidate checks (R1–R4).** `scripts/rederive.py`
  re-runs `classify_leg` over `legs[]`, `classify_hop` over `routing.hops[]`,
  `sum_costs` over `cost.yaml`, and the closing-buffer rule over every scheduled row,
  then compares the fresh verdict against the one recorded in the artifact.
  `verdicts_match` measured **zero** mismatches across the four schema-clean consumer
  trips (29 records) — the mechanism costs nothing when the data is already correct.
  It is also **structurally blind** by design to shapes it cannot even attempt to
  compare — a non-drive leg with no `depart` recorded, for instance, since
  `classify_leg` cannot re-derive a `missed_last_service` verdict without one. Only
  the second check, `verdicts_rederivable` — which asks "could this verdict even be
  recomputed from what the artifact kept?" — sees that; `verdicts_match` only ever
  compares two verdicts once both exist.
  Re-derivation proves **internal consistency, never truth**: `classify_hop`'s
  `min_plausible_mins` runs over cluster centroids, and TW-062 already showed those
  centroids can themselves be fictions (a POI's coordinate borrowed from a neighbour).
  A hop can match its own recorded verdict and still be measuring distance between two
  points that are not where the trip actually goes.
  `gate.py` now fails the gate outright when `legs.yaml`, `routing.yaml` or `cost.yaml`
  is absent — previously it passed. This is deliberate (an absent artifact means the
  pipeline ran out of order) but it is a **breaking change for every existing trip
  directory**, not only the two already known to be schema-dirty. See Migration below.
- **A mechanical AI-tone gate (`no_ai_tone`).** `scripts/gate.py` now scans canonical
  itinerary text (checklist + every row) via `scripts/text_hygiene.py`. Measured
  against the five canonical itineraries that have one: **32 hits, 32 true positives,
  zero false positives** — but all 32 are the em-dash and markdown-bold detectors
  (31 + 1); the em-dash one is deliberately narrow (the corpus contains 28
  non-flagged dash-adjacent characters — 22 U+2013, 6 U+FF5E — in legitimate date
  ranges and opening-hours notation, and widening the pattern to catch them would
  fail every one of those lines). The other **five word-list lexicons — slop words,
  sentence templates, promo clichés, meaning stamps, chatbot residue — measured zero
  hits on the same five itineraries: 0 true positives and 0 false positives.** They ship as
  **regression locks, not fixes**: nothing in the shipped corpus currently trips
  them, so their job this release is to stay silent and catch a future regression,
  not to have found anything today. A sixth candidate lexicon, `rule_of_three`, was
  measured too (21 hits, **21 false positives**) and **dropped** — it is
  unmechanizable on real Chinese travel prose, not merely imperfect.
- **`source-verify` gets the batch driver it never had (TW-068).** `scripts/source_verify_run.py`
  runs the existing per-candidate decision logic (`verify.py`) over a whole
  `candidates.yaml`, replacing a pattern where every consumer hand-rolled their own
  driver (one hardcoded a 9-entry official-domain allowlist). Running it exposed a
  latent Gate 0 defect: `candidates.schema.json`'s `business_status` only permitted the
  bare-string form, which `verify.py` treats as self-attested and **never lets pass** —
  so no schema-valid `candidates.yaml` could ever produce a single verified POI through
  this driver. `candidates.schema.json` is widened to the same sourced object form
  `{status, source_url, as_of}` that `verified-pois.schema.json` already carries
  (purely additive; a bare string stays schema-valid, still self-attested, still
  `unverified`).
- **The markdown renderer gets a page-level entrypoint, and `contingency` gets a
  container (TW-069).** `render_markdown_page` (`scripts/render/markdown.py`) replaces
  every consumer's hand-rolled per-trip render script (one silently rendered a missing
  lodging POI as `**宿**：<id>` with no link). Synthesis now writes 備案 into a
  `contingency` block, mirrored into the HTML checklist section the same way the
  existing checklist is. A new gate check, `home_legs_rendered`, closes the gap where a
  home leg (`legs[].kind: home`) could be fed into cost and feasibility but never
  actually appear in the rendered itinerary: an itinerary row may now carry an optional
  `leg_index` linking it back to `legs[]`, and the check fails if a recorded home leg
  has no row pointing at it. Building the fixture for that check uncovered
  `export_gate._find_rows` fighting the new markdown page in both directions, and both
  are fixed: the `**宿**：` line was not `|`-prefixed, so a bookable lodging POI
  missing its official link silently passed the export gate; the new cost table's
  `|`-rows carried POI-name substrings, so a bookable POI could get a spurious "row
  missing official source link" failure even when the link was present elsewhere in
  the deliverable.
- **Photo enrichment gets an owner (`scripts/photo_adapter.py`'s CLI, `main`).**
  Dogfood measurement: five existing trips carry **78 hand-written `photo_source: google`
  media entries**, every one bypassing `license_allowed` (the adapter's own hard
  license gate), because nothing ever ran the adapter's decision logic against
  hand-authored side-files. All five deliverables were already recorded
  `distributable: false` by `export-gate` — and every one of those five reports still
  read `status: pass`, so the pipeline shipped them cheerfully. The CLI now runs
  `build_media` + `write_media_sidefile` end to end and validates its own output
  against `media.schema.json` before writing, closing the exact "self-check passes
  because nothing checked the right schema" shape this release exists to close
  elsewhere.
- **Exactly which half of `_DEPS` is live.** `scripts/orchestration.py`'s `_DEPS` table
  (which artifact each skill's Stage Contract declares as Input) and its drift guard
  are **live and mechanically enforced**: `tests/test_deps_table.py` re-parses all 11
  producing skills' Input rows and fails the moment the table and the documentation
  disagree, in both directions (verified by live mutation). The **content predicate
  `deps_stale` is built, unit-tested, and deliberately NOT wired into the router** —
  `scripts/next_stage.py` imports six names from `scripts/orchestration.py`
  (`ADVISORY_PROJECTION`, `GATE_INPUTS`, `EXPORT_GATE_INPUTS`, `candidates_stale`,
  `input_fingerprint`, `route_gate_failures`) and `deps_stale`/`_DEPS` are not among
  them. The measured reason is data, not machinery: **zero artifacts across all six
  corpus trips record `input_fingerprints`**, so the fail-open predicate would return
  an empty list for every edge and could not be validated against anything real. The
  producing side is NOT missing — `skills/travel-advisory/SKILL.md` already instructs
  recording `input_fingerprints["trip-brief.yaml"]`, `schemas/advisory.schema.json`
  already declares the field, and rule 11 in `scripts/next_stage.py` already performs
  `deps_stale`'s comparison inline for that one edge, over the same
  `ADVISORY_PROJECTION`. So `deps_stale` is the general form of a check the router
  already runs in one hand-rolled place; 0.34.0 should unify the two rather than grow a
  second copy (a note in `scripts/orchestration.py` says so beside the function).
  `skills/orchestrator/SKILL.md` already
  describes it as "consumed by future stages"; that framing is accurate and this
  release does not change it. What ships live and enforced is the **report tier**:
  rules 13 and 15 (`scripts/next_stage.py`) now compare `gate-report.yaml` /
  `export-gate-report.yaml` against **every** artifact the corresponding CLI actually
  opens (previously a narrower, hand-maintained list), so a report can no longer look
  fresh while one of its real inputs changed underneath it.

### The three items 0.32.0 published as "Deliberately still open"

- **Gate 2c's optional trigger — CLOSED.** Omitting `geocode.geocode_source` is now an
  outright refusal (`unverified`), not a silent skip. Measured: 19 of 127 real POIs
  omitted the field; **none of the 19 was `verified`**, so closing this demotes no
  existing artifact.
- **Lodging — Gates 2b and 2c CLOSED; Gate 0 stays open, deferred to 0.34.0.**
  `itinerary-gate` now re-derives every `accommodations.yaml` candidate's
  `verify_status` for name-match and geocode-source provenance, so a gate-report
  failure naming a hotel is new output this release. Gate 0 (operating status) is
  **not** closed for lodging: `accommodations.schema.json` has no `business_status`
  field at all, and adding one means redoing TW-063's design for hotels rather than
  reusing it — that is 0.34.0's work. The measured defect this closure did find in
  delivered data: `trip-b` candidate `d2-6` is a district centroid with
  **no existence proof**, and is recorded `verified`. Gates 3a/3b (region match /
  conflict detection) are not re-derivable for lodging at all today — the artifact
  records neither `in_claimed_region` nor `conflict_detected`.
- **`classify_hop`'s `km`/`mode` omission — CLOSED at the artifact layer.** A hop
  recording no `mode`, or an endpoint with no resolvable cluster centroid, is now a
  `verdicts_rederivable` failure that routes back to `routing-audit`. The legacy
  two-argument `classify_hop` call form stays legal at the function layer,
  deliberately — this release closes the gap where an artifact could omit the
  provenance fields, not the function's own back-compat surface.

### Migration — read this before re-gating an existing trip

- **Re-gating the four existing consumer trips reports 125 gate failures in total** —
  26 / 31 / 32 / 36 for yilan / sun-moon-lake / chiayi / northeast-coast. Measured
  through the shipped `run_gate` over all five re-derivation axes at once, not through
  a subset:

  | Axis | Examined | Failures |
  |---|---|---|
  | `verdicts_rederivable` | 103 verdict-bearing records | 94 |
  | `verdicts_match` | 47 records with complete inputs | **1** |
  | `no_ai_tone` | (not a re-derivation axis) | 30 |

  The single `verdicts_match` failure is real and is named in the lodging bullet above:
  trip-b's candidate `d2-6`, a `cluster_fallback` centroid recorded
  `verified` with no existence proof. Everything else is **provenance that was never
  recorded, not verdicts that were wrong**, and the 94 split cleanly: 19 hops with no
  `duration_source` (they predate TW-066), 56 scheduled rows with no recorded
  `closing_status` or no `hours.close`, 18 lodging candidates with no `resolved_name`
  (the field is new in this release) and 1 with no `geocode_source`.

  An earlier draft of this section quoted **19 failures on 29 records**. That figure was
  measured before the closing and lodging axes existed — it is `rederive_legs` +
  `rederive_hops` + `rederive_cost` in isolation — and describing the shipped five-axis
  gate with it understated the migration by a factor of five. `tests/test_corpus_gate.py`
  now pins every number above against a real `run_gate` report, per trip and per failure
  class, so the document and the mechanism cannot drift apart again.
- **A timed `slot: lodging` row is not subject to the closing-buffer check.** The gate
  folds each stop's chosen lodging into the POI pool (P4), which briefly put check-in and
  checkout rows in `rederive_closing`'s scope and demanded `hours.close` from them —
  unsatisfiable, because `schemas/accommodations.schema.json` forbids `hours` on a
  candidate. The lodging arrival check is a separate mechanism on a field that schema DOES
  declare (`scripts/facilities.py::reception_ok` against `reception.close`, owned by
  accommodation-research); re-deriving it is deferred to 0.34.0. Seven corpus rows moved
  out of scope, which is why the closing figures above read 56 rather than 63.
- **Rule 13.5 routes the missing-hours class to `tripwork:source-verify`.** `hours` lives
  in `verified-pois.yaml` and only source-verify writes it, but the failure previously
  fell through to `tripwork:itinerary-synthesis`, which cannot write the field — so the
  feedback loop could not terminate. Granting each routed stage its best possible fix,
  all four trips now drain to `pass` in 4-5 rounds. With the route removed, the three
  trips that HAVE missing-hours rows stall on exactly those rows and never pass — yilan
  at 5, sun-moon-lake at 12, northeast-coast at 10. trip-c has none, so it is
  the one clean trip that drains either way; it is not evidence for this change.
  `tests/test_corpus_gate.py` runs the drain on all four and the route-removed
  counterfactual on yilan.
- **The gate now FAILS when `legs.yaml`, `routing.yaml` or `cost.yaml` is absent**,
  where it previously passed silently. An absent artifact means the pipeline ran out
  of order, and the gate says so now instead of shrugging. This affects every existing
  trip directory that predates this release, not only ones already known to be dirty.
- **A POI must record `geocode.geocode_source`.** Omitting it used to skip Gate 2c
  silently; it is now a refusal. 19 real POIs currently omit it, none of them
  currently `verified` (see above).

### Residual, stated rather than fixed here

- `gate.py`'s thirteen legacy checks (the pre-0.33.0 ones) still derive `passed` by
  substring-scanning a single merged failures list rather than carrying their own
  explicit pass/fail. `no_ai_tone`'s failure messages are the first to embed
  **arbitrary trip text** — an AI-tone snippet — into that shared list. The realistic
  collision surface is narrow (the markers are English literals, the corpus is
  Chinese prose) but the coupling itself is unfixed; converting every check to an
  explicit per-check failure list is a wider refactor than this release.

### Deferred to 0.34.0

- **R5 (`lead_time_missed`) and R6 (`in_peak`) re-derivation.** R5 needs a wall-clock
  read (`today_iso`) that no schema field records; naively substituting today's date
  risks a calendar-driven non-terminating loop (a `False` recorded at synthesis time
  flips to `True` purely from elapsed days, `verdicts_match` fails, rule 13.5 routes
  back to synthesis, synthesis rewrites the same itinerary, it fails again) — needs its
  own freshness-rule design, not naive re-derivation. R6 is vacuously satisfied on 2 of
  4 valid corpus trips today (`in_peak` returns `False` for every input when
  `peak_windows` is empty, so the recorded and re-derived values agree on a premise
  that was never actually true); needs a `no_peak_windows` legitimacy declaration and a
  narrowed scope before it means anything.
- **TW-062's `verified-pois.schema.json` `allOf` constraint** (a `cluster_fallback`
  geocode source paired with `verify_status: verified` must carry an existence-proof
  source). Deferred so that existing trips carrying this shape (chiayi has 8) get a
  routed, fixable gate failure rather than a hard `validate_artifact` exit 1 — tightening
  the schema before the corpus migrates would be strictly worse than the gate-level
  enforcement this release already ships.
- Lodging Gate 0 (needs `accommodations.schema.json` `business_status`).
- **Re-deriving `reception_ok`** — the lodging counterpart of the closing-buffer check.
  `slot: lodging` rows are out of `rederive_closing`'s scope because `hours` is a
  verified-pois field a lodging candidate cannot carry; the arrival-vs-reception verdict
  lives on `reception.close`, which the lodging schema DOES declare, and
  `scripts/facilities.py::reception_ok` already computes it. What is missing is the
  artifact-level re-derivation: 3 of 5 chosen lodgings in the corpus record `reception`
  at all, and only 1 records a `close`, so the axis would be almost entirely a
  rederivable gap today.
- Wiring `deps_stale` into the router. The producing side is not missing —
  `skills/travel-advisory/SKILL.md` instructs recording `input_fingerprints`,
  `schemas/advisory.schema.json` declares it, and rule 11 already runs the same
  comparison inline for that edge. What is missing is DATA: no corpus artifact records
  the field yet, so a wired predicate could not be validated against anything real.
  The wiring pass should replace rule 11's inline copy, not sit beside it.
- `gate.py`'s thirteen-legacy-check substring coupling (see Residual above).

### End-to-end consumer-fixture closure

`tests/test_e2e_v033_closure.py` builds ONE fixture trip carrying all eleven of this
release's exit-criterion defects at once and drives it through both real CLIs from a
cwd outside the repo, with an absolute script path. It exists because the eleven do
not all live at the same layer: `scripts/gate.py` consumes the `verify_status`
already recorded in `verified-pois.yaml` and never re-runs `verify_poi`, so the three
write-time defects (a `cluster_fallback` POI with no existence proof, a POI whose
`geocode` records no `geocode_source`, a bare-string `business_status`) are closed by
`scripts/source_verify_run.py` → `verify_poi` as the artifact is WRITTEN, and the
other eight by `gate.py` as the finished artifact is GATED. A closure that ran only
the gate would have reported all eleven green while proving nothing about the first
three. The layer boundary is asserted in both directions rather than described: the
fixture schedules a POI carrying the missing-`geocode_source` defect and pins that
the gate says nothing about it while `verify_poi` refuses it. The run is network-free
without `--offline` (the per-trip geocode cache is pre-seeded, and a cached miss is
what makes the `cluster_fallback` branch deterministic) — `--offline` could not be
used, because it returns before any geocode is built and so can produce neither a
`cluster_fallback` coordinate nor any coordinate at all.

Tests: 874 → 999, zero skipped or xfailed throughout.

## 0.32.0 — provenance at write time: six dogfood defects, gates that can now fail

A consumer 3D2N dogfood run finished with `gate-report.yaml` 13/13 green and
`export-gate-report.yaml` 17 of 19 (the other two are the deliberate
non-distributable labels) — and the user still caught errors by eye. Every
defect landed on one axis: **a gate that consumes a value the agent asserted about
itself cannot fail, and a check that cannot fail is indistinguishable from a check
that passed.** This release closes six instances of that axis at the moment a value
is written.

**Read the scope note at the bottom before assuming it closes more than it does.**

- **Operating status needs a source and a date (TW-063).** `business_status` was a
  bare enum — no `as_of`, no `source_url` — while `hours.as_of` and `rating_source`
  already existed in the same repo. In the dogfood run 17 of 17 verified POIs carried
  a hand-typed `OPERATIONAL`; the user caught a temporarily-closed restaurant on
  Google Maps that Gate 0 did not. It is now the object form
  `{status, source_url, as_of}` with a 90-day ceiling, and a bare string is treated
  as self-attested (`unverified`, not a silent pass).
  Both acquisition routes the SKILL used to name were measured dead: a fetched Google
  Maps card carries no `businessStatus` (client-side render), and "official-site 404"
  does not apply to venues whose only web presence is a social page. The skill now
  names the routes that work — Places API, a dated official/social statement, or a
  phone confirmation recorded as `tel:` — and says plainly that leaving a POI
  `unverified` with a pre-departure call on the checklist is the honest outcome, not
  a defect.
- **A district centroid is not a geocode (TW-062).** `cluster_fallback` lived in the
  global `geocode_source` enum but only `accommodation-research` ever authorised it,
  and `verify_poi` never read the field (`grep -rn geocode_source scripts/` returned
  nothing). So a POI carrying a neighbouring cluster's centroid passed Gate 2, skipped
  Gate 2b (no `resolved_name` meant `name_match` defaulted `True`), and satisfied
  Gate 3b by construction. The incentive inverted: a POI the geocoder could NOT
  resolve was easier to verify than one it resolved to a different name. Dogfood: 8
  of 17 verified POIs took this path, and 7 of those 8 share a verbatim-identical
  coordinate with a sibling (one group of three, two groups of two). Four were bound
  to a schedule slot at some point during the run; one survived into the shipped
  itinerary as a meal. A centroid now keeps a POI `verified` only with an existence
  proof independent of the coordinate.
  The same commit closes the twin one gate over: omitting `resolved_name` used to
  skip Gate 2b silently. Callers now pass the resolved name or the explicit
  `NO_RESOLVED_NAME` sentinel — silence is no longer a pass.
- **A re-estimated hop must say where the estimate came from (TW-066).**
  `classify_hop` compared numbers only, and the skill offered "re-estimate the hop or
  cite a timetable" — the first branch needs no evidence. Dogfood: two hops judged
  `implausible` were re-typed as 30 and 20 minutes and the gate went green with no
  source and no trace. Root cause the defect report missed: `routing.schema.json`
  constrained `flag` to `[ok, far]`, so honestly recording `implausible` produced an
  invalid artifact — raising the guess was the only schema-legal move. The enum now
  carries `implausible` and `unsourced`, hops record `duration_source` (+ `source_url`,
  required when the source is not an agent estimate), and the verdict precedence is
  **implausible > far > unsourced > ok** so the user-facing `far` halt can never be
  swallowed by a provenance verdict.
- **The iron rule binds to provenance, not to a vendor tool (TW-064).** "No search,
  no fact" halted on `WebSearch` being unavailable. Nine skills named that tool and
  `WebFetch` appeared nowhere, so on a model group without `web_search_20250305` every
  research stage halted and the plugin was unusable — a dogfood run hit exactly that
  API error and the agent invented its own WebFetch route, correctly, with nothing in
  the plugin to record it. Renamed **No unsourced fact** and rewritten as a three-rung
  source ladder; HALT fires only when every rung is unavailable. The four alt-platform
  mirrors (`GEMINI.md`, `.kimi-plugin`, `.opencode`, `.pi`) were re-synced and are now
  guarded — they had each kept the old single-tool framing.
- **The drive home is a leg, with an owner (TW-065).** `inter-stop-legs` told a
  single-base trip to write `legs: []` and return, so the home↔base drive belonged to
  no stage: `cost-rollup`'s only transport source is `legs.yaml`'s `fare`, and
  `drive_too_long` never saw what is usually the longest drive of the trip. Three real
  trips produced three incompatible shapes — one hand-wrote 1,300 into `cost.yaml` (a
  line item carries no `sources` requirement and never reaches `classify_leg`), one
  added three home legs totalling 445 min / NT$2,200 with the return split across two
  rows through a non-overnight waypoint, one broke the SKILL and got the right answer.
  `legs[].kind: inter_stop|home` plus `trip-brief.home_origin`/`home_return`, both
  optional.
- **Advisory staleness anchors on content, not on file mtime (TW-067).** Rule 11
  compared whole-file mtimes while its own comment named destination/dates/airline as
  the anchor, so editing `must_do` invalidated the advisory and the only way to clear
  the oracle was to rewrite a byte-identical file. Dogfood did it three times; the
  final `advisory.yaml` is 277 bytes of `items: []`. The damage is not the wasted run
  — it teaches an agent to satisfy an oracle by touching a file, and rules 13 and 15
  have mtimes that ARE load-bearing. Now a normalised content fingerprint, with mtime
  as the fallback when none is recorded (rule 11 is the gate that surfaces a `banned`
  regulation, so it fails closed).
- **Known schema inconsistency, not fixed here.** `candidates.schema.json`'s
  `business_status` is still the bare-string enum — only `verified-pois` gained the
  sourced object form. Nothing exercises the gap today (`destination-research` never
  writes the field; only `source-verify` does), but the two schemas now disagree.
- **Gate reports can record how many records a check examined.** `checks[]` accepts an
  optional `examined` integer. Nothing emits it yet — see the scope note.

### Migration — read this before re-running an existing trip

- **Re-running `source-verify` will empty an existing trip.** Measured against the four
  schema-clean consumer trips: **100 of 100 currently-`verified` POIs become
  `unverified`** — three trips because `business_status` is a bare string, one because
  45 POIs have no `business_status` at all. `itinerary-synthesis` reads only `verified`,
  so the next synthesis produces an empty itinerary until the operating signals are
  re-sourced. This is the intended consequence of the fix, not a regression.
- **Artifacts already on disk are untouched.** `gate.py` consumes the `verify_status`
  recorded in the artifact; nothing re-runs `verify_poi` over a finished trip. So this
  release closes the self-attestation defect **at write time only**. Closing it for
  existing artifacts requires re-deriving recorded verdicts from recorded inputs, which
  is 0.33.0's work.
- New artifact fields are **optional in schema and required by the gate**, so every
  existing artifact still passes `validate_artifact` (verified: 60/60 files across the
  four clean trips) and a stale one gets a routed gate failure rather than a hard
  validation error.

### Deliberately still open

- **Lodging does not reach the new gates.** `accommodation-research` calls
  `classify_candidate` directly, so `operating`, `name_match` and `geocode_source` all
  take permissive defaults. 14 of 18 real lodging candidates are `cluster_fallback`
  with no `business_status`. TW-062 and TW-063 do not apply to hotels yet.
- **Gate 2c can be skipped by omission.** It keys on `geocode_source`, which is
  optional; a POI that simply omits the field never reaches the check. 19 real POIs
  already omit it.
- `classify_hop`'s floor and provenance checks both sit behind `km`/`mode`, which are
  optional — omitting them skips both.
- `examined` has no producer, so gate reports still cannot say how many records they
  inspected.
- `legs[].kind: home` has no renderer: `itinerary-synthesis` renders a leg only on a
  day that moves between overnight stops, so a home leg feeds cost and feasibility but
  may never reach the deliverable.

### Scope

TW-068 (a batch driver for `source-verify`) and TW-069 (a page-level markdown render
entry plus a `contingency` container) are **not** in this release, along with verdict
re-derivation, the mechanical AI-tone gate, the `_DEPS` staleness table, and
photo-enrichment ownership. All are 0.33.0.

Tests: 813 → 874, zero skipped or xfailed.

## 0.31.0 — Codex hook 127: hooks-codex.json anchors on CLAUDE_PLUGIN_ROOT

- **`hooks/hooks-codex.json` 相對路徑必爆 127**（下游 consumer 實爆，paperwork 7.98.0 / chipwork 0.54.0 同批）：command 原為 `bash ./hooks/run-hook.cmd session-start`，但 Codex 執行 plugin hook 時 cwd 是 session workspace 而非 plugin root（`codex-rs/hooks/src/engine/command_runner.rs` — `$SHELL -lc` + `current_dir(cwd)`），SessionStart 在每一個真實 Codex 安裝上都 exit 127。Codex 對 hook process 注入 `CLAUDE_PLUGIN_ROOT`/`PLUGIN_ROOT` env（`discovery.rs` OOTB compat），故 command 改為與 `hooks.json` 相同的 `"${CLAUDE_PLUGIN_ROOT}/hooks/run-hook.cmd" session-start`。
- 測試：`tests/test_manifests_present.py` 新增 plugin-root 錨定斷言＋e2e closure（`bash -lc`、foreign cwd、僅注入 `CLAUDE_PLUGIN_ROOT` — 斷言 rc=0 且輸出 SessionStart JSON）。修復前雙 RED（127 重現），修復後 GREEN。
- 同根因掃描：`hooks.json`（Claude）不受影響；`hooks-cursor.json` 相對路徑列 follow-up（Cursor cwd 語意未驗證、無消費者回報）。

## 0.30.0 — lodging name_zh: kana-hotel gate gap closed

- **accommodations `name_zh` (product-gap closure)** — `accommodations.schema.json`
  candidates gain an optional `name_zh` (Chinese gloss) plus the same kana→required
  `allOf` if/then guard as verified-pois (0.21.0): a `verified` candidate whose
  `name_display` carries kana must carry a non-empty `name_zh`. This closes the gap
  where a kana-named hotel (ホテルXX) could NEVER pass `itinerary-gate` — the gate's
  `kana_name_without_gloss` check requires the field the schema previously forbade
  (`additionalProperties: false`). Renderers and gate logic unchanged (already
  generic over `name_zh`); `accommodation-research` now captures the gloss during
  verification. e2e fixture reverted to a kana-named hotel so the path is exercised
  end-to-end.
- **next_stage scalar-report hardening (v0.29.0 backlog)** — a report file that
  parses as a bare YAML scalar (truncated to e.g. `status`) now degrades to the
  unreadable/invalid-report branch (re-run the producing gate) instead of crashing
  with an AttributeError.

## 0.29.0 — mechanized gate invocation + early advisory

- **validate_artifact CLI (D1)** — `python scripts/validate_artifact.py <artifact.yaml>`:
  runtime schema validation for every pipeline artifact (exit 0/1/2); every stage
  SKILL's "validate against the schema" now cites this command instead of ad-hoc glue.
- **gate CLIs (D2)** — `python scripts/gate.py <trip-dir>` and
  `python scripts/export_gate.py <trip-dir>` load artifacts, fold chosen lodgings,
  apply the media overlay (export side), run the existing gate functions unchanged,
  and write their reports. Kills the hand-written merged-pois glue defect class.
- **next_stage oracle (D3)** — `python scripts/next_stage.py <trip-dir> --work-dir <dir>`
  implements orchestrator rules 0–16 (tests: tests/test_next_stage.py); the pipeline
  marker for synthesis is now the canonical `itinerary.yaml` (was the derived `.md`).
- **travel-advisory runs early (D4)** — moved to rule 1.5 (right after trip-brief) so a
  `banned` regulation surfaces before any research is spent; rule 11 is now a
  staleness re-check anchored on trip-brief mtime.
- **description hygiene (D5)** — calendar-check / seasonal-advisory triggers now cite
  their real data dependencies; test_description_hygiene enforces trigger ⊆ Stage
  Contract Input for `.yaml`-suffixed citations.

## 0.28.0 — body trim (redundant restatements)

- Compress the heaviest skill bodies by removing `Common Mistakes` / `Red Flags`
  rows and downstream-contract restatements that duplicate content already pinned
  in each skill's `Gates` / `Rules` / `Method` / `Output` / `Capture` sections;
  compress the orchestrator `Inputs` roster and the `using-tripwork` script-detail
  iron-rule rows. On-invocation preload only.
- No behaviour change: every content invariant guarded by
  `tests/test_skills_structure.py` (~60 assertions) stays green; no skill renamed,
  no stage moved, README §2/§4 unchanged.

## 0.27.0 — Tier-1 routing pointer at session-start

- `hooks/session-start` now injects a ~80-token Tier-1 routing pointer via
  `additionalContext`: every session carries the "enter
  workspace-shape-preflight → orchestrator, never plan/verify/draft from model
  memory (Source-Verified-First), re-enter orchestrator on resume" imperative.
  This closes the standalone-install routing-discipline gap (no global
  skill-first mandate) without preloading the full `using-tripwork` body — that
  stays lazy-loaded on invoke.
- New `test_session_start_pointer.py` executes the hook and asserts the parsed
  `additionalContext` carries the imperative and stays Tier-1 (not the full
  body). Guards against accidental removal or full-body regression.

## 0.26.0 — preload trim (descriptions + using-tripwork roster)

- Strip what-it-does tails from skill descriptions (13 of 18 trimmed; 5 were
  already clean); add `test_description_hygiene.py` capping every one of the 18
  descriptions at 210 chars with a `Use when` prefix (always-on preload
  regrowth guard).
- Remove the duplicate Quick Reference roster from `using-tripwork` (the
  Pipeline tree already carries the stage roster + output artifacts); add
  `test_using_tripwork_no_qr_roster.py`. Also shrinks the Gemini per-session
  `@import` body for free.
- No behaviour change: no skill renamed, no stage moved, README §2/§4 unchanged.

## 0.25.1 — maps-link gate now catches the percent-encoded (%3A) dead form

0.25.0's `maps_link_resolvable_form` was blind to the **real** dead form. 0.23.0 built
the dead link as `quote("place_id:<id>", safe="")`, which percent-encodes the colon —
the actual URL (and the 76 real consumer dead links) is `…/maps/place/?q=place_id%3A…`,
not the literal-colon `…place_id:…`. The check matched `_MAPS_DEAD = "/maps/place/?q=place_id:"`
against the raw target with no `unquote`, so `%3A` slipped past and 0.25.0 shipped green
on the exact links it was meant to block. The 0.25.0 fixtures used a literal colon, so
the unit + e2e tests were falsely green.

- **Fix:** the dead-form test now runs against `unquote(t)`, so `place_id%3A` decodes to
  `place_id:` and is caught. A resolvable `/maps/place/<name>/@` share link never decodes
  to `/maps/place/?q=place_id:`, so the 0.25.0 false-positive guard is unaffected.
- **Fixtures corrected** to the exact 0.23.0 output via `quote("place_id:<id>", safe="")`
  (real `%3A` form), and a new e2e asserts a `%3A`-form deliverable fails the gate. These
  fixtures are RED against 0.25.0 and GREEN after the `unquote`.
- `maps_url` regression lock also asserts the `%3A`-encoded twin never appears.

## 0.25.0 — export-gate now blocks dead Google Maps links (D2)

The export-gate and html-gate `links_well_formed` check was scheme-only (`^https?://`),
so the 0.23.0 dead `maps/place/?q=place_id:<id>` deep-link form — which Google does not
resolve — passed both gates green while shipping 38 dead POI links in a real deliverable
(trip-e, 2026-07-01). `maps_url` itself was already fixed in 0.24.0, but nothing
mechanically enforced the ban, so any regression to a dead-but-`https://` form shipped
unnoticed. This adds a mechanical `maps_link_resolvable_form` check to both gates.

- **New gate check `maps_link_resolvable_form`** in `run_export_gate` (over every
  markdown link target) and `run_html_gate` (over every href). It rejects a
  `www.google.com/maps` link only when it is *provably* dead/unresolvable:
  - the D1 `maps/place/?q=place_id:` deep-link form, or
  - a `/maps/search` link with an empty / whitespace-only `query=` (e.g. a nameless POI).
- **Precise blocklist, not a canonical allow-list.** "Is an arbitrary Google Maps URL
  resolvable?" is not regex-decidable — Google has many valid shapes
  (`/maps/place/<name>/@lat,lng` share links, `/maps/@`, path-style dir). An allow-list
  false-positives on those: a POI whose official-source URL is a real, resolvable
  `/maps/place/<name>/@` share link renders as `[官網](…)` and would wrongly fail the
  gate, blocking a valid export. The blocklist leaves every resolvable maps form
  untouched while still catching the dead forms.
- **`&amp;` normalisation** so an html-escaped href in a real rendered page
  (`?api=1&amp;query=`) is matched correctly and not false-failed.
- A dead maps link is **render-fixable** (re-render under the fixed `maps_url`), so it
  stays `retryable: true` — the orchestrator re-exports rather than halting.
- **Regression lock** in `tests/test_render_gmaps.py`: `maps_url` never returns the
  dead `maps/place/?q=place_id:` form and always carries `query_place_id=` when a
  place-id is present, so a future edit cannot silently reintroduce D1.
- **Coverage confirmed** (adversarial audit): the two maps-emitting adapters
  (`markdown.py` → `<slug>-itinerary.md`, `html_page.py` → `<slug>-itinerary.html`) are
  the only export paths carrying `www.google.com/maps` links, and both run through the
  new check; LINE short-text emits no maps links; Notion reuses the gated markdown.
- README §2 export-gate row updated to state Google Maps links are checked to open.

## 0.24.0 — multi-agent runtime support (Cursor / Codex / Kimi / Gemini / OpenCode / Pi)

tripwork now installs and self-bootstraps on six additional AI agent runtimes
besides Claude Code. No skill / script / schema logic changed — this is purely
the packaging, version-sync, tool-mapping, and session-start bootstrap layer,
mirrored from the sibling chipwork plugin.

- **Per-agent manifests** — `.cursor-plugin/`, `.codex-plugin/`, `.kimi-plugin/`,
  `gemini-extension.json`, `package.json` (npm). Each carries tripwork metadata and
  a tool-mapping that translates tripwork's neutral verbs to that agent's native
  tools, including the Source-Verified-First rule: map `WebSearch` to the agent's
  web search, or HALT ("No search, no fact") if it has none.
- **Version-sync** — `.version-bump.json` + `scripts/bump_version.py` keep all 8
  version-bearing manifests (json + pyproject toml) in lockstep; `--check` /
  `--audit` run in CI.
- **Bootstrap** — session-start injection of `using-tripwork` on every runtime:
  shell hooks (Claude / Cursor / Codex), in-process injectors
  (`.opencode/plugins/tripwork.js`, `.pi/extensions/tripwork.ts`), and a Gemini
  `@`-include (`GEMINI.md`). `AGENTS.md` symlinks `CLAUDE.md`.
- **Gates** — `test_version_consistency` (8-manifest), `test_bump_version`,
  `test_version_bump_manifest_lists_all`, `test_alt_platform_descriptors`,
  `test_run_hook_invariants`, `test_agent_context_files`.

## 0.23.1 — fix dead place_id maps link (consumer regression)

The 0.23.0 P9 change rewrote `maps_url`'s place_id branch to the single-param
`maps/place/?q=place_id:<id>` form. Google does **not** resolve that form — every
place_id-bearing POI rendered a dead link, hit during Sun-Moon-Lake dogfood.

- **`scripts/render/gmaps_links.py`** — restored the Maps URLs API form: the visible
  `query=<name district>` (or `query=lat,lng` under `pin_exact`) is kept and a
  `&query_place_id=<id>` refinement is appended, so Maps resolves the exact place while
  the link stays a well-formed `/maps/search/?api=1&query=…` URL. place_id now REFINES
  the query (as it did pre-0.23.0) instead of replacing it. Removed the unused
  `PLACE_BASE` constant; updated the P9 docstring to flag the dead form as not-to-reintroduce.
- **Tests** — migrated all green-locked place_id assertions (in `test_render_gmaps.py`,
  `test_defects_2026_06_21.py`, `test_e2e_defects_all9.py`, `test_e2e_photo_enrichment.py`)
  from the dead `maps/place/?q=place_id` form to `/maps/search/?api=1&query=…&query_place_id=<id>`,
  including the e2e href check asserting the dead form never reappears in a rendered deliverable.
- **`skills/source-verify/SKILL.md`** — P9 prose realigned: place_id feeds a
  `&query_place_id` refinement of the search link, not a `maps/place/?q=place_id:` deep-link.

## 0.23.0 — matrix follow-ups (twins of the v0.22.0 defects)

Three same-root-cause twins surfaced by the v0.22.0 cross-axis matrix audit, fixed via
TDD red→green (`tests/test_followups_0_23_0.py`).

- **F1 (P7-twin) — export-gate `retryable` flag.** `photo_has_attribution` and
  `bookable_has_official_source` were still on the binary fail channel that
  `orchestrator` rule 15 loops on — but they are upstream DATA defects re-rendering can
  never fix, so they looped export-artifact forever (the same infinite-loop class P7
  fixed for google photos). `run_export_gate` / `run_html_gate` now emit `retryable`:
  on `status: fail`, `retryable: false` means every failure is a data defect → the
  orchestrator **stops and asks the user to fix the data** instead of re-rendering;
  `retryable: true` means a render-fixable defect remains → re-render. A fail with both
  stays retryable until the render defect clears, then halts. New optional `retryable`
  field on `gate-report` schema; orchestrator rule 15 + stop-on-confirmation updated.
- **F2 (P6-twin) — `pass_break_even(travellers=)` head-count scaling.** Fares and the
  pass are both per-person, so a multi-traveller trip under-counted the pass cost line.
  The new `travellers` arg (default 1, back-compat) scales both sides → correct group
  `individual_total` / `pass_price` / `saving`; the `use_pass` decision is unchanged
  (head-count-invariant). cost-rollup passes `len(trip-brief.members)`.
- **F3 (P9 coverage) — capture `gmaps_place_id` during the P1 Google check.** `maps_url`'s
  canonical place-id deep-link only fires when `gmaps_place_id` is present. Rather than
  make the field required (which would force a Google dependency on every POI and break
  the no-key design), source-verify now records it **while the agent already has the POI's
  Google Maps card open for the P1 `business_status` check** — zero extra cost, maximising
  canonical-link coverage. Contract change only (source-verify SKILL); no code behaviour.

## 0.22.0 — fix 9 consumer-discovered defects (Sun-Moon-Lake dogfood)

Nine defects hit end-to-end while a consumer ran the full pipeline for a 3D2N
Sun Moon Lake self-drive trip. Each is fixed with a TDD red→green cycle; a single
e2e fixture (`tests/test_e2e_defects_all9.py`) exercises all nine simultaneously,
including the cross-defect gate run where P1/P2 filter the POIs, P4 folds the chosen
lodging, and P5 covers the thematic must_do in one pass.

- **P1 — operating status (Gate 0) is now enforced, not defaulted.** A permanently/
  temporarily closed venue used to sail through as `verified` because `operating`
  defaulted to `True` and nothing fetched a signal. `scripts/verify.py::verify_poi` now
  reads a sourced `business_status` (Google Places vocabulary `OPERATIONAL` /
  `CLOSED_TEMPORARILY` / `CLOSED_PERMANENTLY`) off the POI: CLOSED → `rejected` before
  geocode; an **absent / unknown signal → `unverified` (never a silent `verified`)**.
  New optional `business_status` field on `verified-pois` + `candidates` schemas;
  `operating_from_status` maps the vocabulary. `classify_candidate`'s low-level
  `operating` default is unchanged.
- **P2 — renamed-neighbour / name-drift false match caught.** `scripts/geocode.py::
  name_matches` confirms the resolved place corresponds to the queried venue (conservative
  CJK containment on the venue token); a mismatch (querying 星月大地 but Nominatim returns
  星月驛站) → `conflicting` ('name mismatch'), not `verified`. `verify_poi(resolved_name=…)`
  / `classify_candidate(name_match=…)` wire it in.
- **P3 — famous CJK landmarks resolve first-pass.** `resolve_place(name_roman=…)` adds an
  English-name attempt and a bare-core-name free-text attempt after the street-slot
  structured query and the combined query miss, so 日月潭文武廟 / 九族文化村 / 向山遊客中心 …
  resolve without a manual English-retry pass.
- **P4 — chosen lodging resolvable by gate AND export.** `scripts/gate.py::
  chosen_lodging_pois(accommodations)` yields each stop's chosen lodging as a POI-shaped
  dict; `run_gate` folds it into the reference pool and `itinerary-synthesis` /
  `export-artifact` build `poi_map` the same way, so a `day.lodging` hotel id resolves
  natively — without polluting canonical `verified-pois.yaml`.
- **P5 — `must_do` is thematic, gate verifies coverage.** `trip-brief.must_do` entries are
  free-text themes (e.g. `日月潭遊湖賞景`). `itinerary.must_do_coverage` (theme → covering
  POI ids) lets `run_gate` check each theme has ≥1 scheduled covering POI. A scheduled POI
  id still self-covers (id-based back-compat).
- **P6 — rooms multiply + budget scope.** `accommodations.cost.rooms` + `scripts/cost.py
  ::lodging_line_amount(cost, nights, rooms)` cost a multi-room stop as per-room × rooms ×
  nights. `trip-brief.budget` is documented as the whole-trip total (lodging + transport +
  incidentals) that `cost-rollup` already compares against.
- **P7 — non-distributable deliverable has a terminal state.** A personal HTML variant with
  `photo_source: google` no longer fails `export-gate` (which made `orchestrator` re-export
  loop forever). `run_export_gate` / `run_html_gate` emit `distributable: false` (a clean
  terminal "personal variant complete" — status stays `pass`); a genuine render defect still
  fails and loops. New optional `distributable` field on `gate-report` schema; orchestrator
  rules 15/16 recognise the terminal.
- **P8 — media side-file present but 0 photos is caught.** `run_html_gate(media_count=N)`
  fails when a media side-file was loaded but the rendered HTML has 0 `<img>` — catching a
  dropped (non-mutating) `apply_media` return. `apply_media`'s docstring + `export-artifact`
  now mandate capturing the return.
- **P9 — Maps links use the canonical place_id form.** `maps_url` returns
  `maps/place/?q=place_id:<id>` when `gmaps_place_id` is present (exact single place; wins
  over `pin_exact`), falling back to name-search otherwise. Google deprecated the official
  URL shortener, so true short links are not API-mintable — place_id canonical is the
  cleanest stable form with no new dependency.

Next-version follow-ups surfaced by the cross-axis matrix (same root-cause twins, out of
scope here): `conflict_detected` default (P1 twin), `photo_adapter` name+region image match
(P2/P3 twin), `export_gate._find_rows` name-substring matcher (P4 twin), `line_short` has no
lodging line (P4 twin), `cost.pass_break_even` no head-count multiplier (P6 twin),
`photo_has_attribution` / `bookable_has_official_source` on the binary loop channel (P7
twins), `apply_media` ignores typo'd media keys (P8 twin), `dir_url` place_id deep-link (P9
twin), and making `gmaps_place_id` non-optional (P9 depends on it).

## 0.21.0 — require name_zh for kana-named verified POIs (gloss-at-source guard)

A verified POI whose `name_display` contains kana renders its maps-link label as
`name_display（name_zh）`; without `name_zh` the label is bare kana a Chinese reader can't
read. `name_zh` was optional. This adds a forward data-quality guard so a kana-named POI
cannot be scheduled without its Chinese gloss. **Forward guard only — the dogfood data
already complies (0 verified violations; the 9 bare-kana POIs are all `unverified` and never
render).**

- **Rule:** a `verify_status: verified` POI whose **rendered name** (`name_display`, else
  `name_local`) matches kana (`[぀-ヿ]`) must carry a non-empty `name_zh`. Pure-Han names
  (五稜郭, 函館駅) are exempt (readable); non-verified POIs are exempt (never rendered).
  `name_display` is now also `minLength: 1` (an empty display name fell back to a possibly-kana
  `name_local`, slipping the guard — caught by adversarial review).
- **`scripts/gate.py::run_gate` (runtime guard):** the referenced-POI loop adds
  `referenced_pois_glossed` — a scheduled verified kana-named POI lacking `name_zh` fails the
  gate, naming the POI id. This is the load-bearing enforcement (verified-pois.yaml is not
  runtime-schema-validated). Predicate `text_hygiene.kana_name_without_gloss(poi)`.
- **`schemas/verified-pois.schema.json` (declarative contract):** a third `allOf` if/then —
  `verified` + kana `name_display` ⇒ `name_zh` required, `minLength: 1`.
- **`source-verify` SKILL:** `name_zh` is no longer "optional" — it is REQUIRED when the name
  contains kana.

No consumer migration (real data already compliant). The kana-gloss check on free *prose*
stays per-line best-effort and is a separate, abandoned concern (string-heuristic precision
on Chinese-prose-with-Japanese-names is not viable — see that work item).

## 0.20.0 — canonical content-hygiene gate (protects every renderer) + Notion de-adapted

0.19.0 added the `no_internal_jargon` check to the md + html export gates but left
`line_short.py` un-gated and `run_html_gate` without a kana-gloss check — a cross-axis gap
(the same content checks lived per-renderer and were missed for two of three text
deliverables). This release moves the **format-agnostic** content checks to the canonical
layer so a leak is blocked at the source, before any renderer runs.

- **Canonical content hygiene (`scripts/gate.py::run_gate`).** `no_internal_jargon` +
  `japanese_glossed` now run (always-on) over `_itinerary_text`, which is a **superset of
  every authored free-text field a renderer surfaces** — `title` + each day `label` +
  `checklist` + each row `text` + each move row's `from`/`to` endpoints (all unescaped).
  Blocking a leak here keeps **every** renderer clean by construction — md, html,
  line-short.txt (which has no gate of its own and renders the title + labels verbatim), and
  a Notion page pasted from the md — and future renderers too. This is the PRIMARY guard;
  the `export-gate` md/html copies stay as render-layer defense-in-depth. (An adversarial
  review caught that an earlier draft scanned only `checklist` + row `text`, so a leak in
  the title/label/endpoints would have shipped to line-short ungated — now closed.)
- **Shared `scripts/text_hygiene.py`.** `jargon_failures(text, pois)` + `kana_gloss_failures
  (text)` lifted into one module imported by both `gate.py` and `export_gate.py` (imports
  only `re` → no cycle); single implementation, no drift. Behaviour identical (messages
  unchanged); the jargon scan keeps the backslash-stripped probe so md-escaped leaks
  (`must\_do`, `(hak-yam\_yakei)`) are still caught render-side.
- **`line_short.py` gap closed at the source.** It keeps its deterministic
  `chunk_line_messages` (LINE 5000-char cap, day-boundary split) + no-URL discipline and
  needs no gate of its own — the canonical guard guarantees its input is clean. (Resolves
  the v0.19.0 "line_short follow-up".)
- **Notion de-adapted.** `export-artifact` no longer documents a Notion write-back adapter /
  graceful-skip / page-id bookkeeping. To put the itinerary in Notion, paste the gated
  `exports/<slug>-itinerary.md` via the consumer's Notion MCP — content = md = already
  validated. No code referenced a Notion path (it was always skill-only).

Scope notes (deliberately deferred to separate future items, not bundled here):
- `run_html_gate` still has no `bookable_has_official_source` check — the HTML renderer emits
  no official-source links to check (only maps chips), so gating it would require adding
  official-link *rendering* to the one-pager (a different check family — link-completeness,
  not content-hygiene; md already enforces it).
- The kana-gloss check is per-LINE, not per-RUN: a line that already carries one `（…）`
  paren (a glossed term, or a rendered maps-link target) masks a *second* ungloss kana run
  on the same line. Tightening it to per-run is a kana-heuristic redesign with its own
  false-positive edge cases (kana nested inside a gloss paren; bare-kana POI link labels for
  the ~9 dogfood POIs that lack `name_zh`) and consumer re-gloss impact, so it is tracked
  separately rather than rushed into this release.

Migration note: the canonical kana check is stricter than the old md-only check (which a
POI-link's `（gloss）` on the same line could mask), so an existing `itinerary.yaml` with
ungloss kana in a **checklist** item or row `text` will now fail `itinerary-gate` until the
synthesis author adds the （中文）gloss — the documented gloss discipline, now enforced at
the source. (e.g. the dogfood `trip-e` checklist `かに将軍` / `サンプルホテル函館` need glossing.)

## 0.19.0 — 3-col grid itinerary layout + move directions links + content-hygiene gate

The native HTML/markdown renderer adopts the consumer's hand-built one-pager layout
(G1–G5), adds structured move-row directions links (G2), and grows a mechanical gate that
stops internal jargon from reaching user-facing deliverables (G6). Verified to reproduce
the visual baseline (`trips/trip-e/exports/trip-e-itinerary.html`) structurally
on real data. Backward-compatible: trips without `from`/`to` render exactly as before.

- **G1 — 3-column grid (`_STYLE`, `_row_html`, `_photo_html`).** Rows render as a CSS grid
  `48px 1fr 64px` (時間 | 說明 | 縮圖) with an always-present reserved `.thcol` thumb cell,
  so photo-less rows still column-align. The separate `.emo` column is gone (the slot emoji
  folds into the 說明 cell); the thumb lives in `.thcol` / `.lodge` instead of a
  `margin-left:auto` flex sibling.
- **G2 — move directions chip + chip-at-start (`gmaps_links.dir_url`, `_row_chip_body`,
  `markdown._move_cell`).** New optional `row.from`/`row.to` schema fields
  (`additionalProperties:false` intact, keyword-safe via `row.get()`); `dir_url` builds
  `maps/dir/?api=1&origin=…&destination=…` with **no** `&travelmode` (user picks
  car/transit). The maps chip moves to the START of the 說明 cell with the slot emoji
  (dropping the literal 🗺️); a move row with endpoints leads with an A→B directions chip in
  both HTML and markdown. A move row without `from`/`to` is unchanged (no fabricated link).
  A move row that *also* carries a `poi_id` keeps the POI maps link + official source after
  the directions chip (so a bookable POI on a move row still satisfies the export-gate
  bookable-official-source check) and suppresses the now-mismatched thumbnail. The
  `itinerary-synthesis` SKILL output contract documents the `from`/`to` row fields so the
  synthesis author actually populates them.
- **G3 — 備案 as in-cell `.altbox` (`_STYLE`, `_row_html`).** A `▸` 備案 row is a full-width
  orange `.altbox` INSIDE the 說明 cell with an empty time cell and an empty thumb cell
  (never a thumbnail, even when its POI carries a photo) — superseding 0.18.4's whole-row
  `li.row.alt` box.
- **G4 — look-ahead dashed grouping (`_day_html`).** The dashed row separator is opt-in per
  `dashed = (not last) and not next_is_alt`: real→alt none, alt→alt none, alt→real dashed,
  real→real dashed, *→last none. This carries 0.18.4's 備案-binds-to-slot intent forward
  (the `↳` attach connector + `_attached_flags` + `.row.alt.attached` are removed).
- **G5 — lodging box (`_STYLE`).** The `.lodge` line is a light-blue rounded card
  (`background:#f0f9fb`); its thumb is right-aligned via `.lodge .thumb{margin-left:auto}`.
- **G6 — `no_internal_jargon` gate (`export_gate._jargon_failures`, `itinerary-synthesis`
  SKILL).** `run_export_gate` (md) and `run_html_gate` (html) hard-fail on a leaked internal
  `(poi-id)` token or the literal `must_do`, keyed off the authoritative POI id set (literal
  `(<id>)` match → zero false positive on legitimate romaji parentheticals). The scan runs
  over a backslash-stripped probe so a markdown-escaped leak (`must\_do`, `(hak-yam\_yakei)`)
  is still caught. Authoring rule documented in the synthesis skill.

Known follow-up (out of scope): `scripts/render/line_short.py` has no gate, so a `must_do` /
`(poi-id)` leak in `line-short.txt` still ships — closing it needs a new `run_line_gate`
(`run_export_gate` is md/html-only).

## 0.18.4 — D11 slot-level 備案 visually bound to the slot it replaces

Pure CSS/markup polish (`scripts/render/html_page.py`); no gate or schema change.

A `▸` alternative (備案) row used to render as a standalone orange box separated by the
same dashed border as every other row, so it was unclear which slot it replaced. Now a
**mid-day** alt-run is attached to the slot above it.

- **Attach rule (`_attached_flags` + `_day_html`).** A maximal run of consecutive alt
  rows is *attached* iff it is sandwiched between a real row **both before and after**
  (a fallback for the preceding slot). The attached alt gets `class="row alt attached"`
  and the real row above gets `has-alt`; a **trailing** run (day-tail 本日備案, e.g.
  「備案(示の風訂不到)」) or a **leading** run stays an independent box. Consecutive alts
  bind to the same parent.
- **Connector styling (`_STYLE`).** `.row.alt.attached` drops its top border + top
  radius, indents to the `.bd` column (`margin-left:62px`), and shows a `↳` `::before`
  connector; the parent real row drops its dashed separator (`.row.has-alt`) so the pair
  reads as “↳ if … then …”.

Note: the slot-vs-day distinction is positional only — a mid-itinerary day-level note
(e.g. a luggage-transfer line) still attaches to the row above it; cleanly separating
those would need a synthesis-level day-scope marker (out of this render-only scope).

## 0.18.3 — D10 lodging thumbnail alignment

Pure CSS/markup polish (`scripts/render/html_page.py`); no gate or schema change.

- **Lodging thumbnail right-aligned, consistent with row thumbs.** `_day_html` previously
  emitted the lodging `_photo_html` as a sibling **after** the `.lodge` `</div>`, landing
  in the non-flex `.day-card` where `.ph{margin-left:auto}` was a no-op — so the lodging
  thumb hung at the left while every row thumb sat at the right. The photo is now nested
  **inside** the `.lodge` div, and `.lodge` is a flex row
  (`display:flex;align-items:center;flex-wrap:wrap;gap:6px`), so its thumb pins to the
  right edge like the rest.

## 0.18.2 — D9 photo caption layout: thumb-title attribution + centred lightbox caption

Pure CSS/markup polish on the photo caption (`scripts/render/html_page.py`); no gate
or schema change.

- **Row caption removed.** `_photo_html` no longer emits a `<span class="phcap">` under
  the thumbnail. The duplicate caption (already shown in the lightbox) was stretching
  the 60px thumb's column to ~170px. Attribution now rides on the thumbnail's **`title`
  attribute** (visible on hover, plain-text `📷 author / license`, `_html_escape`'d) plus
  the lightbox caption — so CC attribution stays reachable without occupying the row.
- **Lightbox caption centred.** `.lbbox` is now a vertical flex column
  (`display:flex;flex-direction:column;align-items:center`) and `.lbimg` is
  `display:block`, so `.lbcap` sits centred directly under the image. Previously
  `text-align:center` on an inline image/caption pushed a landscape image's caption to
  the right.

## 0.18.1 — D8 photo polish: right-aligned thumbnail + gate-on-merged-pois

Visual + correctness polish on the 0.18.0 photo enrichment.

- **🖼️ Right-aligned thumbnail (`scripts/render/html_page.py`).** The POI photo was a
  168×120 block stacked under each row's text. It is now a **60×60 square thumbnail
  (`object-fit:cover`) pinned to the right edge of the row**: `_row_html` emits the
  `.ph` block as the last flex child of `<li class="row">` (a sibling **after** `.bd`,
  not nested inside it) and `.ph`/`.thumbwrap` carry `margin-left:auto`. The pure-CSS
  checkbox lightbox and the mandatory attribution caption are unchanged.
- **🚦 Export-gate runs on the MERGED pois (`skills/export-gate/SKILL.md`).** The gate's
  `photo_has_attribution` + `no_nondistributable_photo_source` checks only see a
  `photo`/`photo_source` on the side-file-merged pois. The Stage Contract previously fed
  the gate the canonical `verified-pois.yaml` (which never carries photos, by design),
  so those checks spun against nothing. The contract now requires overlaying
  `verified-pois-media.yaml` via `scripts/media_merge.py::apply_media` (the same overlay
  `export-artifact` applies before render) before invoking the gate; the photo checks
  and the `<img src>` whitelist are now documented in the Checks list.

## 0.18.0 — opt-in CC photo enrichment + place_id deep-link + img-src/attribution gate

Adds **optional, license-clean, attributed POI photos** to the HTML one-pager (plus
a Google-Maps `place_id` deep-link upgrade), behind a pluggable photo adapter whose
**default backend is `none`** — nothing changes for existing trips. Photos are
provenanced, CC-whitelisted, durable across re-verify (stored in a side-file, never
in the wholesale-rewritten canonical yaml), and gate-enforced. Delivered as a delta
on 0.17.0 under the 8-step pre-ship gate (TDD red→green, full pytest green, a single
cross-defect e2e fixture, an 8-agent adversarial matrix re-review).

**Boundary principle (ToS safety):** the *mechanism* (adapter dispatch, license
whitelist, base64 encode, gate) ships in-plugin and is generic; the *data* (a
licensed image, an API key) is supplied at runtime by the operator who owns the ToS
relationship. `backend=none` ships enabled; `backend=wiki` is CC-only and safe to
distribute; `backend=google` is BLOCKED (no display-surface ToS clearance / no
personal-cache exception) **and** its output is marked non-distributable by the gate.

- **🗺️ Maps `place_id` deep-link.** `scripts/render/gmaps_links.py::maps_url` appends
  `&query_place_id=<id>` (fully percent-encoded, `safe=''`) when a POI carries the new
  optional `gmaps_place_id`, in both the name-search and `pin_exact` branches — the
  visible `query` (name or coords) is left intact. Both markdown + HTML adapters inherit
  it from the shared builder.
- **🖼️ Photo schema fields.** `schemas/verified-pois.schema.json` gains optional
  `gmaps_place_id`, `photo` (`{url|data, width?, height?, thumb?}`; `url` pinned
  `^https://`, `data` pinned `^data:image/`), `photo_attribution`
  (`{author, license, source_url}`, all required + non-empty when present), and
  `photo_source` (enum `{wikimedia, openverse, google}`). A new `allOf` conditional
  enforces **photo ⇒ photo_attribution**. None are added to `required`; the line-330
  POI seal still rejects typo keys.
- **🗄️ Durable side-file + render-time merge.** A new
  `schemas/verified-pois-media.schema.json` governs `trips/<slug>/verified-pois-media.yaml`
  (keyed by `poi_id`, own `additionalProperties:false` seal). `scripts/media_merge.py`
  overlays it onto the poi_map at export (`apply_media` is a pure, non-mutating, key-
  whitelisted overlay; `load_media` degrades to `{}` on absent/corrupt/non-dict). Media
  is **never** written into canonical `verified-pois.yaml` (source-verify rewrites it
  wholesale). `export-artifact` SKILL prose wires the overlay in before render.
- **📷 Photo render: thumb + pure-CSS lightbox + mandatory caption.**
  `scripts/render/html_page.py` renders a `data:`/`https` thumbnail, a **pure-CSS
  checkbox-hack lightbox** (no `<script>`, no `href`/`#anchor` toggle), and a
  **mandatory, `_html_escape`'d attribution caption** (author / license + source link).
  Checkbox ids are unique per call site (a POI can be both a row and the day's lodging).
- **🚦 Export-gate hardening (`scripts/export_gate.py`).** `run_html_gate` adds an
  `<img src>` whitelist (`data:image/` or `https://` only — the gate was previously
  `href`-only and structurally blind to `src=`). Both gates add **photo ⇒ non-empty
  (stripped) attribution** and **`photo_source=google` ⇒ non-distributable** checks
  (`img_src_safe`, `photo_has_attribution`, `no_nondistributable_photo_source`), so
  the distributability guard ships even though no google backend exists yet.
- **🧩 Pluggable CC photo adapter (`scripts/photo_adapter.py`, `backend=wiki`).**
  Wikimedia Commons + Openverse client; **hard license whitelist** `{CC0, PD, CC-BY,
  CC-BY-SA}` rejecting NC/ND; 2-size base64 (thumb + full); descriptive User-Agent on
  every request; caller-supplied per-source `RateLimiter` (mirrors the Nominatim
  ≤1 req/s discipline); per-trip cache; `name_local`-first query + geocode location-
  match; landmark-only. CC-BY-SA is kept (share-alike binds the image, not the MIT
  plugin code; the rendered caption + source link satisfy its terms).
- **Adversarial-review hardening (step 8).** Stripped whitespace-only attribution
  before the gate truthiness test; `load_media` now guards non-dict YAML + broadens
  its `except` to `OSError`/`UnicodeDecodeError` (mirroring `geocode_cache`);
  `apply_media` ignores a non-dict media entry.

README: §3 deliverables gains a plain-language photo bullet; the §2 step-table
`export-artifact` row notes the optional photo overlay; the 開發者資訊 `<details>`
documents the adapter/side-file/schema/gate. No new pipeline stage → §2 mermaid
unchanged (render-time, in-stage feature).

## 0.17.0 — card-style HTML one-pager + mobile RWD fail-safe + XSS hardening

The `html` export adapter (`scripts/render/html_page.py`) is rewritten from a
plain card list into a magazine-style one-pager, modelled on the trip-e
dogfood deliverable. Everything new is derived strictly from `itinerary.yaml`
fields — nothing is fabricated (Source-Verified-First): the advisory `warn`
box from the hand-authored reference is intentionally omitted because that data
is not in the itinerary dict.

- **🎨 Card-style layout.** Gradient hero with a date-span (from `days[].date`)
  and a 🏨 lodging-flow line (distinct consecutive overnight stays with ×count,
  resolved from per-day `lodging`); a per-day overview table (日 / 行程 / 住宿);
  an emoji legend; rounded shadowed `.day-card`s with a day-number badge and a
  lodging maps link; per-slot row colouring (meal / visit / activity / move /
  lodging); and orange-bordered inline 備案 rows (a row whose `text` starts `▸`).
  The `lodging` field — previously ignored by every renderer — is now surfaced
  as a maps-linked line and in the overview/hero (HTML adapter only).
- **📱 Mobile RWD fail-safe.** Flex rows default to `min-width:auto` and will not
  shrink, so a long Japanese map label forced a horizontal page overflow on
  phones. Fixed with `html,body{overflow-x:hidden}` (backstop),
  `.bd{min-width:0;overflow-wrap:anywhere}`, an `a.map` that wraps
  (`word-break:break-word;max-width:100%`, no more `white-space:nowrap`), and
  `word-break:break-word` on overview table cells (the one long-content element
  outside the flex fix).
- **🔒 XSS hardening.** `_date_span` was the sole interpolation point left
  unescaped; a crafted `day.date` (e.g. `<img src=x onerror=…>`) reached the
  hero verbatim **and passed `run_html_gate`**, whose only markup guard is a
  literal `<script>` substring check. `_date_span` now escapes, matching the
  discipline applied to every other field. (Surfaced by an adversarial review.)
- **Gate compatibility unchanged.** Every emitted `href` is an https Maps URL
  (href-first attribute order) and exactly one `class="day-card"` is emitted per
  day, so `export-gate` / `run_html_gate` still pass; the markdown / gmaps /
  line / Notion adapters are untouched. README §3 deliverable copy updated.

## 0.16.0 — trip-e dogfood defects (D1-D4)

Four defects surfaced by a real 7-day dogfood run, plus a cross-cutting
audit of the false-pass shape that produced two of them.

- **D1 🔴 Google Maps links — name-search-first.** `maps_url` now returns
  `query=<name_local> <district>` so Google resolves a labelled place card,
  reversing the TW-048 coord-first default that produced unnamed pins for area
  POIs (onsen districts, parks, markets). Coordinate pinning is now opt-in via
  `geocode.pin_exact: true`. Source-verify gained `normalize_and_validate_poi`,
  which normalises legacy `lon`/`long` geocode keys to `lng` and **rejects**
  `name_local == district` (the `cluster_fallback` town-name bug, where a POI's
  name was silently overwritten by its area).
- **D2 🟠 itinerary-gate false-pass — overnight lodging floor.** New always-on
  `overnight_days_have_lodging` check derived from `itinerary.yaml`: every
  non-final day must resolve lodging (a `lodging` field or a `slot:"lodging"`
  row), independent of whether `accommodations.yaml` was passed. Previously the
  lodging check was gated behind the optional `accommodations` arg, so an
  itinerary with no overnight rows passed silently.
- **D3 🟡 Japanese gloss.** New optional `name_zh` schema field and render label
  `name_display（name_zh）`; new hard-fail export-gate `japanese_glossed` — any
  line carrying kana (hiragana/katakana) without a `（中文）` gloss fails
  (Han is excluded to avoid ZH/JP false-positives). Itinerary-synthesis must
  author inline Japanese terms as `日文（中文）`.
- **D4 🟡 HTML export adapter.** New `scripts/render/html_page.py` renders a
  self-contained, offline, elder-friendly one-page `exports/<slug>-itinerary.html`
  (inline CSS, mobile RWD, Maps links inheriting the D1 name-search fix),
  validated by the new `run_html_gate`.
- **D2-class advisory fix 🔴 itinerary-gate — advisory presence enforced.** New
  always-on `advisory_present` safety floor: `advisory` is now a **mandatory**
  gate input. An absent advisory **fails the gate** ("advisory absent — …")
  instead of silently skipping the banned/restricted surfacing check. Unlike the
  D2 lodging floor (derivable from `itinerary.yaml`), the banned/restricted list
  lives *only* inside `advisory.yaml`, so absence cannot be reconstructed — the
  only safe response is failure. An advisory that ran but flagged nothing passes
  as `{"items": []}`. The per-item `advisory_items_surfaced` loop is unchanged
  and now runs only once `advisory_present` confirms an advisory exists. This
  closes the D2-class false-pass hole for the 🔴 safety gate.
- **Cross-cutting audit.** The "optional-input → skipped-check" false-pass shape
  (root of D1+D2) was swept across `scripts/`. The advisory sibling is fixed
  above; the remaining two out-of-scope instances in `gate.py` — the **calendar
  and must_do** checks, each gated behind their optional arg — are flagged for
  **v0.17.0 follow-up**, NOT fixed here.

## 0.15.0 — 2026-06-11

Research discipline + script robustness + adapter fidelity (Wave 4, final wave of the
2026-06-11 agentic-robustness audit) — 25 defects closed.

- **Script edge-cases:** `cost.sum_costs` raises on a non-numeric `amount` (no silent
  zero); `hours.to_minutes` rejects a non-`HH:MM` value (no crash deep in scheduling)
  and `closing_status` handles overnight (past-midnight) windows; `legs.misses_last_service`
  handles a small-hours last service; `geocode.resolve_place` rejects an empty name;
  `season.approx_sunset` accepts `lng`+`utc_offset_hours` for a civil-time correction.
  (TW-014, TW-020, TW-047, TW-021, TW-045, TW-050)
- **Cache integrity:** `geocode_cache.load_cache` tolerates a corrupt/non-dict file
  (renames to `.corrupt`, returns `{}`), `save_cache` is atomic (temp + `os.replace`),
  and `resolve_place` validates a cache hit's shape/source before trusting it. (TW-046,
  TW-019)
- **Export-adapter fidelity:** link labels escape `]`/`|`/`$`, source URLs percent-encode
  `)`; Google-Maps links are coordinate-pinned (or district-disambiguated); export-gate's
  bookable check scans table rows (not a heading) across all of a POI's rows; LINE output
  chunks at day boundaries under the 5000-char cap. (TW-022, TW-048, TW-044, TW-049)
- **Research discipline:** source independence is by distinct domain (`verify.py`);
  "no search, no fact" halts a research stage when WebSearch is unavailable; conflict and
  independence are defined operationally; hours carry an `as_of` recency; calendar requires
  trip-year coverage (`provisional` field); hotel centroid-fallback needs an existence
  proof; Gate 3 resolves the claimed-district centroid; negative-cache entries are
  invalidated on manual re-verify; Notion write-back runs only post-gate. (TW-023, TW-024,
  TW-032, TW-033, TW-052, TW-051, TW-058, TW-057, TW-025, TW-039, TW-061)
- **Tests:** a cross-stage closure fixture (verify→gate→render→export-gate) and README
  mermaid stage-coverage/order guards. (TW-059, TW-060)

## 0.14.0 — 2026-06-11

Flow + skill-contract hardening (Wave 3 of the 2026-06-11 agentic-robustness audit) —
12 defects closed. Makes the orchestrator's routing predicates explicit and gives
every halt condition an owning, testable stage.

- **Orchestrator routing made explicit:** `stale` (rule 3) and `ready` are now defined
  predicates (`scripts/orchestration.py::candidates_stale`); stage names are
  `tripwork:`-namespaced (no paperwork collision); a fail-routing rule (13.5) maps
  gate failure classes to owning stages; rule 13 re-runs the gate when itinerary is
  newer; a terminal rule declares the pipeline complete on export-gate pass. (TW-053,
  TW-054, TW-029)
- **Slug binding (rule 0.5):** a new trip allocates an unused `<slug>`; a resume names
  one existing `trips/<slug>/`; file-existence rules never apply across trips.
  trip-brief derives `<yyyy-mm>-<destination>` and stops on collision. (TW-027)
- **Halt list synced with what stages emit:** adds reception-after-close (no late
  check-in), scopes the regulation halt to `banned` only, and adds a stage-state
  read-back rule so a recorded decision is not re-asked. (TW-031, TW-055)
- **stage-state.yaml schema** (`schemas/stage-state.schema.json`) — decisions are now a
  validated, re-readable record. (TW-055)
- **Owned halts:** `booking lead-time missed` is owned by itinerary-synthesis via
  `scripts/booking.py::lead_time_missed`; `missed_last_service` is re-checked at
  synthesis once the departure is known (no longer suppressed). (TW-030, TW-026)
- **Hop plausibility floor:** `scripts/distance.py::min_plausible_mins` flags an
  `implausible` hop estimate below a physical speed floor (urban transit ≈ 15 km/h);
  routing-audit re-estimates rather than trusting a too-fast guess. (TW-056)
- **travel-advisory standalone mode** must not overwrite the pipeline `advisory.yaml`
  (writes `work/<slug>/advisory-adhoc.yaml`); orchestrator rule 11 treats a stale
  advisory as re-runnable. (TW-035)
- **trip-brief** is orchestrator-routed, guards on the preflight stamp before writing,
  and **using-tripwork** regenerates the full 17-stage pipeline tree. (TW-036, TW-037)

## 0.13.0 — 2026-06-11

Schema strictness (Wave 2 of the 2026-06-11 agentic-robustness audit) — 10 defects
closed. Tightens every artifact schema so a hallucinating agent's malformed output
is rejected at validation instead of flowing downstream silently.

- **`additionalProperties: false`** on every object schema across the 13 files — a
  typo'd key (e.g. `close_days` for `closed_days`) is now rejected instead of
  silently vanishing. (TW-013)
- **Source URLs** must match `^https?://` everywhere a `url` field appears; a bare
  token like `"airline"` no longer validates. (TW-008)
- **Coordinates** bounded: `lat ∈ [-90, 90]`, `lng ∈ [-180, 180]` in verified-pois /
  accommodations / routing — swapped or placeholder coordinates rejected. (TW-043)
- **ISO date pattern** (`^\d{4}-\d{2}-\d{2}$`) on calendar / trip-brief / seasonal
  date fields, so non-ISO dates can't silently disable date-equality logic. (TW-007)
- **advisory** requires `risk` and ≥2 sources; **calendar** holiday requires `impact`
  with `crowds`/`closures`; **cost** requires `as_of` + `estimate_note` (adds
  `fx_as_of`/`fx_source`); **legs** `fare`/`pass.price` require `amount`+`currency`;
  **transit** walks/peak_windows require sources (walk requires `station`). (TW-006,
  TW-040, TW-041, TW-042)
- **legs.mode** constrained to `drive|rail|bus|flight|ferry`; a `drive` leg requires
  `duration_mins` (schema if/then) and `scripts/legs.py::classify_leg` raises instead
  of defaulting an unmeasured drive to feasible. (TW-010)
- **trip-brief** requires a `destination` object (`country`/`city`/`local_lang`) and
  an optional `airline`, consumed by source-verify and travel-advisory. (TW-011)

## 0.12.0 — 2026-06-11

Iron-rule mechanization (Wave 1 of the 2026-06-11 agentic-robustness audit) — 14
defects closed. The itinerary becomes a canonical structured artifact so the gate
validates an artifact instead of an LLM-reconstructed dict, and travel-advisory
moves before synthesis so banned/restricted regulations shape the plan.

- **Keystone — canonical `itinerary.yaml`** (`schemas/itinerary.schema.json`, new).
  `itinerary-synthesis` now emits `itinerary.yaml` (`days[].rows[]` with `poi_id`,
  `slot`, `time`, `text` + optional `checklist`) as the single source of truth;
  `itinerary.md`, LINE and Maps exports all render from it. `scripts/gate.py::run_gate`
  consumes the structured itinerary, not a reconstructed days list. (TW-003, TW-017)
- **itinerary-gate now checks verification status.** A `conflicting`/`unverified`
  POI with a geocode no longer passes; `geocode: null` is caught. New checks:
  `referenced_pois_verified`, `no_closed_day_violation`, `must_do_covered`,
  `advisory_items_surfaced`. (TW-002, TW-018, TW-038, TW-034)
- **travel-advisory runs before itinerary-synthesis.** advisory.yaml now feeds the
  synthesis checklist and the gate; banned/restricted items must be surfaced.
  README §2 mermaid + step table reordered. (TW-028, TW-034)
- **source-verify Gate 0 (operating status).** A permanently/temporarily closed
  (defunct) POI is `rejected` instead of passing as `verified`. (TW-005)
- **Schema strictness:** `verified-pois` requires `geocode` + ≥2 sources only when
  `verify_status: verified` (non-verified require a non-empty `status_reason`);
  `closed_days` constrained to canonical weekday / ISO-date / `public_holiday`
  tokens, normalized in `poi_closed_on`; `gate-report` rejects `status: pass` with
  failures or empty checks. (TW-012, TW-001, TW-009)
- **export-gate** fails an empty or too-few-days deliverable; the `official` source
  flag is now authored by source-verify so the bookable-link check is enforceable.
  (TW-015, TW-016)

## 0.11.2 — 2026-06-09

Docs — wrap README pipeline mermaid node labels to stop GitHub CJK clipping.

- `README.md` §2 flowchart: the 0.11.1 `htmlLabels` directive did not stop the
  clip on GitHub (GitHub measures CJK glyph advance too narrow at render time,
  sizing node boxes by the Latin skill-name line while the wider CJK detail line
  overflows and the trailing characters are clipped). Re-flow every node's detail
  into shorter `<br/>`-separated lines so no single CJK line exceeds the box
  width. All label text preserved verbatim — only line breaks added.

## 0.11.1 — 2026-06-09

Docs — fix README pipeline mermaid clipping CJK node labels on GitHub.

- `README.md` §2 flowchart: add `%%{init: {'flowchart':{'htmlLabels':true}}}%%`
  directive so node labels render via foreignObject (browser box-model layout)
  instead of SVG `<text>` width estimation. GitHub's client-side width measure
  undercounts CJK glyph advance (treats them as Latin half-width before the web
  font loads), sizing node boxes too narrow and clipping trailing characters.
  No label text changed — every character preserved.

## 0.11.0 — 2026-06-06

Transit polish — intra-city comfort for elderly / luggage trips.

- New `transit-detail` stage (`skills/transit-detail/`): researches the destination's
  commuter **peak windows**, an **IC-card** advisory (Suica / ICOCA / T-money / …), and
  per-POI **station-to-POI walk** notes into `transit.yaml`
  (`schemas/transit.schema.json`). Wired as orchestrator stage 9. All advisory — no
  stop-on-confirmation, no `itinerary-gate` change.
- `scripts/transit.py`: pure `in_peak` (is a move in a rush-hour window?) + `walk_too_far`
  (is a station-to-POI walk over the comfortable max?).
- `trip-brief` schema gains `routing.max_walk_mins` (default 15).
- `itinerary-synthesis` consumes `transit.yaml`: off-peak advice for groups with elders /
  children, a taxi/flag for long walks, and the IC-card + walk notes into the checklist.
  No-key research, same model as calendar / seasonal.

## 0.10.0 — 2026-06-06

Geocode cache (faster re-runs, less Nominatim load).

- New `scripts/geocode_cache.py`: a per-trip on-disk cache (`cache_key`, `cache_get`,
  `cache_put`, `load_cache`, `save_cache`). `cache_get` returns `(hit, value)` so a cached
  miss (`None`, negative caching) short-circuits the network.
- `scripts/geocode.py::resolve_place` gains an optional `cache=None` param: a hit (including
  a cached miss) returns without touching Nominatim; otherwise the result (or `None`) is
  stored. `cache=None` preserves the original behaviour.
- `source-verify` and `accommodation-research` pass a per-trip cache
  (`work/<slug>/geocode-cache/geocode.json`) so re-runs skip already-resolved and known-miss
  lookups. No pipeline / schema / orchestrator change.

## 0.9.0 — 2026-06-05

Trip-cost rollup (big-ticket estimate + budget compare).

- New `cost-rollup` stage (`skills/cost-rollup/`): sums accommodation + inter-city
  transport + rail pass + a daily-incidental allowance into `cost.yaml`
  (`schemas/cost.schema.json`), computes a precise rail-pass break-even, and compares the
  total to `trip-brief.budget` (over → stop-on-confirmation). Wired as orchestrator
  stage 9 (B3). Everything is a no-key estimate with an `as_of` date.
- `scripts/cost.py`: pure aggregation — `sum_costs`, `incidental_total`,
  `pass_break_even`, `over_budget`.
- Numeric cost recorded upstream: `accommodations` candidates gain `cost`
  (amount/currency/basis); `legs` gain per-leg `fare` + a trip-level `pass` option;
  `trip-brief` gains `budget` / `daily_incidental` / `home_currency`.
- `itinerary-synthesis` renders a cost-summary block (breakdown, total, budget status,
  pass recommendation, FX note). No `itinerary-gate` change. Cross-currency uses a
  researched approximate rate (no FX API); per-meal/per-POI pricing stays out of scope.

## 0.8.0 — 2026-06-05

Mode-aware inter-stop legs (transit + self-drive parity).

- New `inter-stop-legs` stage (`skills/inter-stop-legs/`): one mode-aware leg per pair of
  consecutive overnight stops, researched from official sources into `legs.yaml`
  (`schemas/legs.schema.json`). Transit legs carry `service` / `reserved` / `transfers` /
  `last_service` / `pass_advice`; drive legs carry `duration_mins`. Wired as orchestrator
  stage 6 (B1).
- `scripts/legs.py`: pure feasibility — `drive_too_long`, `misses_last_service`,
  `classify_leg`. A single-day drive over `routing.max_single_drive_mins` (default 300) or
  a planned same-day departure past the last service → stop-on-confirmation, like a
  routing `far` hop. No `itinerary-gate` change.
- `trip-brief` schema: `overnight_stops[].leg_mode` (per-leg mode override of the
  trip-level `transport`) + `routing.max_single_drive_mins`.
- `itinerary-synthesis` renders the inter-city move per travel day and pushes reserved /
  pass / last-service notes into the checklist. Single-base trips have an empty `legs`
  list (no behaviour change). Precise rail-pass break-even is deferred to B3.

## 0.7.0 — 2026-06-05

Seasonal/weather advisory + no-key daylight.

- New `seasonal-advisory` stage (`skills/seasonal-advisory/`): no-key seasonal/weather
  hazard research (official sources: road authority / met service / parks) into
  `seasonal.yaml` (`schemas/seasonal.schema.json`). Two-tier severity — `blocking`
  stops on confirmation (closed pass), `advisory`/`info` flow to the synthesis checklist
  (chains, gear, short daylight). Wired as orchestrator stage 7 (B2).
- `scripts/season.py`: no-key solar-geometry daylight — `daylight_hours`,
  `approx_sunset`, `after_dark`. Per overnight stop's sunset is computed and, for
  `self_drive` trips, after-dark driving legs are flagged for an earlier start.
- `trip-brief` schema gains optional `transport` (e.g. `self_drive`).
- `itinerary-synthesis` consumes `seasonal.yaml` (advisories + daylight into the
  checklist). No `itinerary-gate` change — `blocking` stops at the stage, like
  `travel-advisory` `banned`.

## 0.6.0 — 2026-06-05

Accommodation layer + no-key geocode resilience.

- New `accommodation-research` stage (`skills/accommodation-research/`): per overnight
  stop, verify a user-provided hotel or recommend N=3 verified candidates (stop-to-pick).
  Produces `accommodations.yaml` (`schemas/accommodations.schema.json`). Wired as
  orchestrator stage 5 (D1).
- `trip-brief` schema: `overnight_stops` (ordered, per-stop optional `lodging`) +
  `facility_needs` (`required` hard / `periodic` soft). `base` retained, coexists (D1).
- D7 no-key geocode: `scripts/geocode.py::resolve_place` (structured Nominatim query
  then free-text), `cluster_centroid`; a real place Nominatim cannot pin degrades to
  `unverified` (`scripts/verify.py`) instead of `rejected`; accommodations fall back to
  the stop's cluster centroid (`geocode_source: cluster_fallback`) and stay verified.
  `verified-pois`/`routing` schemas gain `geocode_source` / cluster `centroid`.
- Facilities (`scripts/facilities.py`): `stop_meets_required`, `coverage_gaps`
  (periodic cadence, advisory), `reception_ok` (late-arrival lock-out, reuses
  `hours.py`). `itinerary-gate` adds `overnight_stops_have_lodging` +
  `required_facilities_met`; lodging rows reuse the v0.5.0 renderer + export-gate.

## 0.5.0 — 2026-06-04

Export integrity — the rendered deliverable is now contract-checked.

- `scripts/render/markdown.py`: `md_escape` backslash-escapes `\ $ _ * | < ` `` ` `` in all free
  text (prices like `\$120` no longer trigger KaTeX math mode and break previews,
  D4); each POI row appends a primary `官網` source link (D2); the POI name remains
  the maps link (D5).
- `verified-pois` schema: `sources[]` gains optional `official` (marks the
  official-site source for the deliverable link, D2).
- New `export-gate` stage (`scripts/export_gate.py` + `skills/export-gate/`): a
  mechanical post-export gate on `exports/<slug>-itinerary.md` checking
  `no_naked_dollar`, `links_well_formed`, `poi_name_is_link`,
  `bookable_has_official_source`. Reuses `gate-report.schema.json`. Wired as
  orchestrator stage 10; `fail` returns to `export-artifact` (D6).
- `export-artifact`: deliverable renamed `exports/<slug>-itinerary.md` (no longer
  clashes with the synthesis intermediate, D3); day tables must go through
  `render_day_table`.

## 0.4.0 — 2026-06-04

Closing-buffer awareness (intra-day scheduling safety).

- `scripts/hours.py`: `closing_status(start, close, last_call, need_mins)`
  classifies a scheduled arrival as `ok` / `tight` / `after_last_call` /
  `closed` against a POI's closing window.
- `verified-pois` schema gains per-POI `hours` (`close` / `last_order` /
  `last_entry` / `typical_visit_mins`), recorded by `source-verify`.
- `trip-brief` schema gains optional `scheduling`
  (`min_buffer_mins` default 30, `default_visit_mins` default 60).
- `itinerary-synthesis` never schedules a slot past last order/entry, flags
  thin buffers, and stops if a `must_do` cannot fit before close on any slot.
- day-granularity calendar closure (v0.3.0) now complemented by time-of-day
  buffer — a place open on the chosen day can still be reached too late.

## 0.3.0 — 2026-06-04

Calendar-awareness feature + geocode-query hardening.

- new `calendar-check` stage → `calendar.yaml`: destination public holidays
  (incl. substitute days) overlapping the trip range, each with crowds/closures
  impact and ≥1 official source (schema: `schemas/calendar.schema.json`).
- `verified-pois` schema gains per-POI `closed_days` (weekday / ISO date /
  `public_holiday` token), recorded by `source-verify` from the hours check.
- `scripts/calendar.py`: `weekday_of` / `holiday_on` / `is_high_crowd` /
  `poi_closed_on` decision logic.
- `itinerary-synthesis` hard-avoids scheduling a POI on a closed day (must_do
  closed on every feasible day → stop-and-ask) and flags holiday/weekend
  crowd days with earlier-start / off-peak advice.
- pipeline reordered: `routing-audit → calendar-check → itinerary-synthesis`.
- `source-verify` Gate 2 geocodes by `name_local` (English descriptor
  suffixes mis-resolve on live Nominatim, e.g. "Togetsukyo Bridge" → none).
- README rewritten in Traditional Chinese for non-engineer users (install
  flow, plain-language pipeline, holiday-awareness, dogfood examples).
- `CLAUDE.md` repo conventions (paperwork-style): mandatory README-freshness
  contract + writing convention + per-PR README check.
- `tests/test_readme_freshness.py` mechanical guard: every flow skill mentioned,
  `calendar-check` present in the workflow diagram, no obsolete names.
- `.github/workflows/ci.yml`: full hermetic pytest on every push/PR.
- `tests/test_version_consistency.py`: plugin.json / marketplace.json / CHANGELOG
  versions must agree (release-flow split-version guard).

## 0.2.0 — 2026-06-03

Hardening release: 5 known-issue fixes + workspace-shape-preflight entry-gate skill.

- advisory schema requires ≥1 official source (M1)
- candidates schema requires name_local + sources (M2)
- itinerary-gate checks meals + activities + visits POI references (M4)
- configurable region radius via trip-brief.routing.region_radius_km (M5)
- e2e must-do verification-failure closure test (M3)
- workspace-shape-preflight entry-gate skill (P1)

## 0.1.0 — 2026-06-03

Initial release.

- Orchestrator-driven staged pipeline (10 skills).
- Iron rule: Source-Verified-First (multi-source + geocode + region match).
- source-verify three-gate classification; routing-audit cross-region flags.
- itinerary-synthesis with contingency + pre-trip checklist sections.
- travel-advisory for entry/customs/battery regulations.
- itinerary-gate mechanical structure check.
- export adapters: markdown, Google Maps links, LINE short, Notion (graceful skip).
- Geocoding via OSM Nominatim.
