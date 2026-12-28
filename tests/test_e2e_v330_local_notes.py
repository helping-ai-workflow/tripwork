"""3.3.0 closure (#52, #53): one trip with every defect at once, through the shipped CLIs --
a taxi nobody asked about, its fare as one number, a map link that opens a building -- then
repaired, gated, exported, and the notes found again in both deliverables."""
import yaml

from scripts.paths import artifact_path, deliverable_paths, report_path, work_dir_for
from scripts.validate_artifact import validate_file
from tests import mech_fixtures as F
from tests.cli_helpers import run_main
from tests.local_notes_fixture import local_notes, note

PID = "ChIJxxxxxxxxxxxxxxxxxxxxxxx"
EXTRAS = [{"kind": "luggage", "amount": 6, "currency": "JPY", "per": "件"}]
CHECKS = ("local_notes_complete", "taxi_costs_split", "map_links_open_the_place")


def _with_taxi(itin):
    rows = itin["days"][0]["rows"]
    k = next((i for i, r in enumerate(rows) if r["slot"] == "move"), None)
    if k is None:
        rows.insert(1, {"slot": "move", "mode": "taxi", "km": 2, "duration_mins": 8, "duration_basis": "estimated", "text": "計程車"})
    else:
        rows[k].update(mode="taxi", text="計程車")
    return itin


def _taxi_cost(parts):
    item = {"category": "transport", "label": "計程車", "amount": 1206}
    if parts:
        item.update(mode="taxi", parts=[{"kind": "meter", "label": "跳錶", "amount": 1200},
                                        {"kind": "luggage", "label": "行李 1 件", "amount": 6}])
    return dict(F.cost(), line_items=[item], total=1206)


def _pois(kind):
    doc = F.verified_pois()
    doc["pois"][0].update(gmaps_place_id=PID, gmaps_place_check={"kind": kind, "has_reviews": True, "as_of": "2026-07-06"})
    return doc


def _write(t, **docs):
    for name, doc in docs.items():
        p = artifact_path(t, name.replace("_", "-") + ".yaml")
        F.write_artifact(p, doc)
        code, msgs = validate_file(p)
        assert code == 0, (name, msgs)


def _failed(t):
    rep = yaml.safe_load(report_path(work_dir_for(t), "gate-report.yaml").read_text(encoding="utf-8"))
    return {c["name"] for c in rep["checks"] if not c["passed"]}, rep


def test_every_330_defect_is_caught_then_repaired_and_exported(tmp_path):
    t, _ = F.build_full_trip(tmp_path)
    unasked = local_notes()
    unasked["answers"] = [a for a in unasked["answers"] if a["q"][0] != "T"]
    _write(t, itinerary=_with_taxi(F.itinerary()), cost=_taxi_cost(False), verified_pois=_pois("building"), local_notes=unasked)
    assert run_main("scripts.gate", [t]).returncode == 1
    failed, rep = _failed(t)
    assert set(CHECKS) <= failed, rep

    notes = local_notes([note(extras=EXTRAS), note("B1", title="先裝交通卡 App", text="出發前先加卡。", place="before", claim="app")])
    _write(t, local_notes=notes, cost=_taxi_cost(True), verified_pois=_pois("place"))
    r = run_main("scripts.gate", [t])
    assert r.returncode == 0, (_failed(t), r.stderr)
    r = run_main("scripts.export", [t])
    assert r.returncode == 0, r.stderr
    r = run_main("scripts.export_gate", [t])
    assert r.returncode == 0, r.stdout + r.stderr
    paths = deliverable_paths(t, F.trip_brief())
    md, html = (paths[k].read_text(encoding="utf-8") for k in ("md", "html"))
    for text in ("後車廂放行李要加錢", "先裝交通卡 App"):
        assert text in md and text in html, text
    assert "## 當地須知" in md and 'class="kn"' in html and 'for="pg-notes"' in html
    checklist = md.split("## 出發前檢查清單")[1].split("\n## ")[0]
    assert "先裝交通卡 App" in checklist
