import pathlib
import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent

@pytest.fixture
def repo_root():
    return REPO_ROOT

@pytest.fixture
def fixtures_dir():
    return pathlib.Path(__file__).resolve().parent / "fixtures"


@pytest.fixture(autouse=True)
def _no_nominatim(monkeypatch):
    """The suite never asks the real Nominatim (CI is meant to need no network, and the
    service allows one request a second). A test that reaches it unmocked fails here,
    naming the query -- v1.2.1 added a country-code request, and a fixture that missed
    it went online silently. A test that mocks requests.get replaces this guard."""
    import requests
    real = requests.get

    def guarded(url, *a, **kw):
        if "nominatim" in str(url):
            raise AssertionError(f"unmocked Nominatim request in a test: {kw.get('params')}")
        return real(url, *a, **kw)
    monkeypatch.setattr(requests, "get", guarded)


@pytest.fixture(autouse=True)
def _no_urlopen(monkeypatch):
    """The same guard for urllib: scripts/forecast.py and scripts/publish.py fetch with
    urllib.request.urlopen, which the requests guard above never sees. A test that needs
    their answer mocks the module's own fetch function (forecast._get_json,
    publish._fetch); one that reaches the network unmocked fails here, naming the URL."""
    import urllib.request
    real = urllib.request.urlopen

    def guarded(url, *a, **kw):
        target = str(getattr(url, "full_url", url))
        if target.startswith(("http://", "https://")):
            raise AssertionError(f"unmocked network request in a test: {target}")
        return real(url, *a, **kw)
    monkeypatch.setattr(urllib.request, "urlopen", guarded)
