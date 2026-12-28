"""A made-up, complete local-notes.yaml: every question answered, every claim sourced."""
from scripts.local_notes import QUESTIONS

DAY = "2026-07-06"


def src(url, official=True, opened=True):
    return {"url": url, "official": official, "opened": opened, "checked": DAY, "site": "示意來源"}


def answers(**over):
    out = []
    for q in QUESTIONS:
        result = over.get(q, "same")
        a = {"q": q, "result": result, "checked": DAY}
        if result != "found":
            a["searched"] = ["官方網站首頁", "當地語言搜尋"]
        out.append(a)
    return out


def note(q="T2", **over):
    n = {"q": q, "title": "後車廂放行李要加錢", "text": "每件加 6 元，下車時和車資一起付。",
         "place": "move", "weight": "must", "claim": "price",
         "sources": [src("https://transport.gov.example/fare")]}
    n.update(over)
    return n


def local_notes(notes=(), **over):
    notes = list(notes)
    found = {n["q"]: "found" for n in notes}
    return {"as_of": DAY, "answers": answers(**{**found, **over}), "notes": notes}
