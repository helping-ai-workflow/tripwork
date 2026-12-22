"""Waiting on the page's state instead of a fixed time.

Polled from Python: with JavaScript off a page runs no requestAnimationFrame of ours.
Neither helper raises: each returns the last reading, so the test's own assertion fails with
the real numbers. Which one:
- `until`: something should BECOME so. It proves arrival, and still fails if it never comes.
  When the wanted value is also the state before the change, follow it with `still`: `until`
  alone can read that old state and pass (a broken chip fade did, on WebKit).
- `still`: something should STAY so (or a page should be at rest before a baseline is read).
  It cannot tell "has not started yet" from "is not going to", so `hold` is how long the
  change is given to show up: never shorten it to save time."""
import time


def until(pg, read, ok, ms=5000, step=25):
    """Read until ok(value) holds on two equal readings in a row (one alone may be a glide
    passing through), or ms pass."""
    end, last, was = time.monotonic() + ms / 1000, None, False
    while True:
        now = read()
        good = bool(ok(now))
        if (good and was and now == last) or time.monotonic() > end:
            return now
        last, was = now, good
        pg.wait_for_timeout(step)


def still(pg, read, hold=200, ms=5000, step=25):
    """Read until the value has not changed for hold ms, or ms pass."""
    start = since = time.monotonic()
    last = read()
    while True:
        pg.wait_for_timeout(step)
        now, t = read(), time.monotonic()
        if now != last:
            last, since = now, t
        if (t - since) * 1000 >= hold or (t - start) * 1000 > ms:
            return now
