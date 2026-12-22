"""tests_browser/waits.py on a fake page: the helpers must not pass early nor hide a failure."""
import importlib.util
import pathlib
import time

_spec = importlib.util.spec_from_file_location(
    "waits", pathlib.Path(__file__).resolve().parent.parent / "tests_browser" / "waits.py")
waits = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(waits)


class Page:
    def wait_for_timeout(self, ms):
        time.sleep(ms / 1000)


def _reader(values):
    it, last = iter(values), [None]

    def read():
        last[0] = next(it, last[0])
        return last[0]
    return read


def test_until_ignores_a_value_only_passed_through():
    assert waits.until(Page(), _reader([0, 10, 40, 100]), lambda v: v in (10, 100), step=1) == 100


def test_until_returns_the_last_reading_when_it_never_comes():
    assert waits.until(Page(), _reader([3]), lambda v: v == 9, ms=30, step=1) == 3


def test_still_waits_out_a_late_change():
    t0 = time.monotonic()
    assert waits.still(Page(), lambda: time.monotonic() - t0 > .05, hold=150, step=5) is True
    assert time.monotonic() - t0 >= .19


def test_still_gives_up_on_a_value_that_never_rests():
    n = iter(range(10 ** 6))
    t0 = time.monotonic()
    waits.still(Page(), lambda: next(n), hold=50, ms=100, step=5)
    assert time.monotonic() - t0 < 2
