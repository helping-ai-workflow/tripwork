---
name: local-notes
description: Use when transit.yaml is ready and what a traveller must know on the spot (taxi extras, ticket traps, table customs, tips, fines) must be researched before the cost estimate. Produces local-notes.yaml.
---

# local-notes — 當地須知

What locals take for granted and a visitor finds out too late: which taxi to flag, that the
boot costs extra, which card works on their phone, what the hot tea on the table is for.
Produces `trips/<slug>/data/local-notes.yaml` (schema: `schemas/local-notes.schema.json`).

The plugin holds **questions, never answers**: `references/questions.md` is the same list for
every country. Do not carry an answer over from another trip, from this file or from memory —
prices, apps and rules change; each trip looks again.

## Which questions

Read `references/questions.md`. Always answer groups M, D, N and X. Answer T, B, E, S and V when
the trip has that action: legs and stays say so already, and meals and visits are in every
trip. When in doubt whether a taxi will be taken, answer T — the gate reads the finished
itinerary and sends a trip with a taxi and no taxi answers back here.

Read the trip first (dates, members and their phones, legs, stops, `transit.yaml`'s
`ic_card`), so the answers are about this trip's routes and days, not the country in general.

## How to research

Use the **source ladder** in `tripwork:using-tripwork`; search in the local language as well as
the traveller's. One search usually serves a whole group — ask by group, not by question.
**Open the page** a fact comes from: a search summary is a lead (`opened: false`). For X1 and X2
search from at least three angles (first-timers' regrets, locals on visitors, recent forum
threads), because a question list cannot foresee everything. Look for the newest page: an old
price that still ranks first is the usual mistake.

## Record

Every question asked gets one `answers[]` entry with `checked`:

| `result` | Means | Also needs |
|---|---|---|
| `found` | differs from home, or costs money, or is a rule | at least one note |
| `same` | no different from the traveller's home | `searched` |
| `not_found` | looked, nothing usable | `searched` |

Each fact is a `notes[]` entry: `title` (≤ 24 characters, readable alone), `text` (what to do, with
amounts), `place` (`before` / `move` / `meal` / `stay` / `visit` / `general` — where it is needed),
`modes` when it is for one kind of transport only, `weight`, `claim` and `sources`.

- `price`, `rule`, `fine`, `app`: `must` only with an **official page that was opened**. Otherwise
  `nice`; the page then prints 據報導 by itself.
- `custom`: two independent sites, at least one opened. The page adds 不是每家都這樣 by itself —
  do not write it.
- `tip`: anything else; one opened page to be `must`.
- Two sources disagree on a number: write the range, cite both.
- D6 (plug and voltage) `found` means something to pack: one `must` note at `before` naming the
  adapter, so it reaches the pre-trip checklist. The gate refuses anything less.
- At most **12 `must`** for the whole trip, chosen by money lost, then by what is illegal, then by
  what this trip is certain to meet. The rest is `nice`.
- What T2 finds goes into the note's `extras[]` too (`kind`, `amount`, `currency`, `per`, `when`):
  `cost-rollup` gives each its own part of a taxi's cost.

Not here: visa, entry registration, banned goods and power banks (`travel-advisory`); one shop's
hours, booking or payment, one hotel's deposit (that place's own record).

## Output

Write `trips/<slug>/data/local-notes.yaml`, then validate it:
`python <plugin>/scripts/tripwork.py validate <slug> local-notes`
(exit 0 required before returning). Return to `tripwork:tripwork-orchestrator`.

## Stage Contract

| Field | Value |
|---|---|
| Input | `trips/<slug>/data/trip-brief.yaml` (destination, dates, members) + `trips/<slug>/data/verified-pois.yaml` + `trips/<slug>/data/accommodations.yaml` + `trips/<slug>/data/legs.yaml` + `trips/<slug>/data/transit.yaml`. |
| Output | `trips/<slug>/data/local-notes.yaml` (an answer per question + the notes shown on the page). |
| Stop condition | None. An unanswered question or an unsourced `must` fails `itinerary-gate`, which returns here. |
| Next stage | `tripwork:tripwork-orchestrator`. |

## Common Mistakes

| Mistake | Fix |
|---|---|
| Marking a question `same` because nothing came up | That is `not_found`; `same` means you know it is no different. |
| Copying an amount from a search summary | Open the page; the summary often mixes an old price with a new one. |
| Writing the notes into the itinerary's rows or checklist | The page places them from this file; synthesis leaves them out. |
| Thirteen things that all feel important | Rank by money lost; the traveller reads twelve. |
