"""CI hygiene the 2026-12 health check asked for, kept from drifting back.

- Both required workflows cancel a superseded run and cap a hung one (ci.yml, browser.yml).
- A dispatch can re-run part of a suite, through the environment, never spliced into shell.
- .github/docs-only.sh does not mistake moving code into docs/ for a docs-only change.
- pyproject.toml ships every package under scripts/ (scripts.render.publish was missing,
  so a non-editable install had no lock.py and `tripwork.py publish` broke).
- The urllib network guard in tests/conftest.py fires.
Each guard reads the shipped file or runs the shipped script; none keeps a copy."""
import os
import pathlib
import subprocess
import tomllib
import urllib.request

import pytest
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORKFLOWS = ROOT / ".github" / "workflows"
DOCS_ONLY = ROOT / ".github" / "docs-only.sh"
REQUIRED = (("ci.yml", "test"), ("browser.yml", "interaction"))


def _workflow(name):
    return yaml.safe_load((WORKFLOWS / name).read_text(encoding="utf-8"))


@pytest.mark.parametrize("name,job", REQUIRED)
def test_a_new_push_cancels_the_superseded_run(name, job):
    conc = _workflow(name)["concurrency"]
    assert conc["cancel-in-progress"] is True, name
    assert "github.event.pull_request.number" in conc["group"], conc["group"]
    assert "github.workflow" in conc["group"], conc["group"]


@pytest.mark.parametrize("name,job", REQUIRED)
def test_a_hung_job_is_cut_off(name, job):
    limit = _workflow(name)["jobs"][job].get("timeout-minutes")
    assert isinstance(limit, int) and 0 < limit <= 60, (name, limit)


def test_the_browser_install_steps_are_capped():
    steps = _workflow("browser.yml")["jobs"]["interaction"]["steps"]
    installs = [s for s in steps if "playwright install" in str(s.get("run", ""))]
    assert installs, "no playwright install step found"
    for s in installs:
        assert isinstance(s.get("timeout-minutes"), int), s["name"]


@pytest.mark.parametrize("name,job", REQUIRED)
def test_a_dispatch_can_run_part_of_the_suite_without_shell_splicing(name, job):
    doc = _workflow(name)
    on = doc.get("on", doc.get(True))
    assert "pytest_args" in on["workflow_dispatch"]["inputs"], name
    runs = [s for s in doc["jobs"][job]["steps"] if "pytest" in str(s.get("run", ""))]
    assert len(runs) == 1, name
    step = runs[0]
    assert "inputs." not in step["run"], "dispatch input spliced into the script"
    assert "inputs.pytest_args" in step["env"]["PYTEST_ARGS"], name
    assert "$PYTEST_ARGS" in step["run"], name


def _git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True,
                   env={**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
                        "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"})


def test_moving_code_into_docs_is_not_docs_only(tmp_path):
    """Runs the shipped script against a real two-commit repo (no CHANGED_FILES), so the
    git diff it builds itself is what is tested."""
    _git(tmp_path, "init", "-q")
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "move_me.py").write_text("print('moved')\n" * 20)
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "one")
    (tmp_path / "docs").mkdir()
    _git(tmp_path, "mv", "scripts/move_me.py", "docs/move_me.py")
    _git(tmp_path, "commit", "-qm", "two")
    env = {k: v for k, v in os.environ.items() if k not in ("CHANGED_FILES", "GITHUB_OUTPUT")}
    out = subprocess.run(["bash", str(DOCS_ONLY)], cwd=tmp_path, env={**env, "EVENT_NAME": "pull_request"},
                         capture_output=True, text=True, check=True).stdout
    assert "docs_only=false" in out.splitlines(), out


def test_every_package_under_scripts_is_shipped():
    listed = set(tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
                 ["tool"]["setuptools"]["packages"])
    on_disk = {".".join(p.parent.relative_to(ROOT).parts)
               for p in (ROOT / "scripts").rglob("__init__.py") if "__pycache__" not in p.parts}
    assert on_disk <= listed, f"not in [tool.setuptools] packages: {sorted(on_disk - listed)}"


def test_the_urllib_guard_stops_a_network_request():
    with pytest.raises(AssertionError, match="unmocked network request"):
        urllib.request.urlopen("https://example.invalid/", timeout=1)


CONSTRAINTS = ROOT / ".github" / "constraints-browser.txt"


def test_the_browser_suite_installs_a_pinned_playwright():
    """A new Playwright brings new browser builds, which can move the pixel guards: CI
    installs the one named in constraints-browser.txt, with ==."""
    steps = _workflow("browser.yml")["jobs"]["interaction"]["steps"]
    installs = [s["run"] for s in steps if "pip install" in str(s.get("run", ""))]
    assert installs and all("-c .github/constraints-browser.txt" in r for r in installs), installs
    pins = [ln.split("==") for ln in CONSTRAINTS.read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.startswith("#")]
    assert ["playwright"] in [p[:1] for p in pins] and all(len(p) == 2 and p[1] for p in pins), pins


def test_the_pixel_comparisons_pin_the_body_font():
    """_rest and _glow compare the publish build with the check build pixel for pixel; with
    system-ui left to the machine the same code measured 17 here and 28 on CI. Both must
    open their page with pin_font=True (read from the shipped test module's syntax tree)."""
    import ast
    tree = ast.parse((ROOT / "tests_browser" / "test_reader_publish.py").read_text(encoding="utf-8"))
    fns = {f.name: f for f in tree.body if isinstance(f, ast.FunctionDef)}
    for name in ("_rest", "_glow"):
        calls = [c for c in ast.walk(fns[name]) if isinstance(c, ast.Call)
                 and getattr(c.func, "id", None) == "_new"]
        assert calls, name
        for c in calls:
            kw = {k.arg: k.value for k in c.keywords}
            assert isinstance(kw.get("pin_font"), ast.Constant) and kw["pin_font"].value is True, name


def test_the_move_label_ink_check_pins_the_body_font():
    """The same code measured 1.17 px where system-ui is Inter and 0.01 on CI (tolerance 1.0).
    The pin must come before goto: the init script only reaches pages loaded after it."""
    import ast
    tree = ast.parse((ROOT / "tests_browser" / "test_reader_bookings.py").read_text(encoding="utf-8"))
    fn = next(f for f in tree.body if getattr(f, "name", "") == "test_the_move_label_sits_on_its_line")
    calls = [c for c in ast.walk(fn) if isinstance(c, ast.Call)]
    pins = [c.lineno for c in calls if getattr(c.func, "id", None) == "pin_body_font"]
    gotos = [c.lineno for c in calls if getattr(c.func, "attr", None) == "goto"]
    assert pins and gotos and max(pins) < min(gotos), (pins, gotos)
