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


_REST = """([hold,ms])=>new Promise(done=>{const t0=performance.now();
 const busy=a=>(a.playState==='running'||a.pending)&&a.timeline instanceof DocumentTimeline&&!(a.effect&&a.effect.getComputedTiming().endTime===Infinity);
 const sig=()=>{const c=document.querySelector('input[name=pg]:checked');let s=(c?c.id:'')+location.hash;
  document.querySelectorAll('*').forEach((e,i)=>{if(e.scrollTop||e.scrollLeft)s+='|'+i+':'+e.scrollTop+','+e.scrollLeft});
  document.querySelectorAll('.page.day,.pmap,.lcap,.pzx').forEach(e=>{const r=e.getBoundingClientRect();s+='|'+e.className+r.x+','+r.y+','+r.width+','+r.height});return s};
 let last=null,since=t0,frames=0;
 (function f(){const n=performance.now(),now=sig();
  if(now!==last||document.getAnimations().some(busy)){last=now;since=n;frames=0}else frames++;
  if(n-since>=hold&&frames>=6)return done(true);if(n-t0>ms)return done(false);requestAnimationFrame(f)})()})"""


def rest(pg, hold=300, ms=6000):
    """Wait until the reader is at rest: no animation running, and the checked page, every
    scroll position and the moving parts unchanged for hold ms AND 6 drawn frames -- a stalled
    engine draws none, so a stall does not read as rest. Needs JavaScript on. Like `still` it
    cannot tell "not started" from "not going to": the reader's own timers are up to 140 ms
    (the fold's settle), so hold stays well above that. A page that never rests fails here."""
    assert pg.evaluate(_REST, [hold, ms]), f"the page was still moving after {ms} ms"
