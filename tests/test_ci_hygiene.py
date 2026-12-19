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
