# The museum shelf: a handful of stories on one theme, chosen by a Lab Director for a month. A partner (a museum, a
# library) can stand on the shelf too, always labelled "Partner"; with nothing filled in, nothing of it shows.
import re

import anvil.tables as tables
from anvil.tables import app_tables

from . import lab_config as C
from .Lab import Oops, api, card, clean, now, table

MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")


def _nice(month):
    return "%s %s" % (MONTHS[int(month[5:7]) - 1], month[:4])


def _stories(r):
    out = []
    for no in (r["nos"] or [])[:8]:
        a = app_tables.articles.get(specimen_no=int(no))
        if a is not None and a["status"] == "published":
            out.append(card(a))
    return out


def current():
    """This month's shelf, or the latest one before it, or None."""
    tab = table("shelves")
    month = now().strftime("%Y-%m")
    rows = sorted([r for r in tab.search(status="live") if r["month"] <= month], key=lambda r: r["month"], reverse=True) if tab is not None else []
    for r in rows:
        stories = _stories(r)
        if stories:
            p = r["partner"] or {}
            return {"month": r["month"], "nice": _nice(r["month"]), "title": r["title"], "intro": r["intro"] or "", "stories": stories,
                    "partner": {"name": p["name"], "text": p.get("text") or "", "url": p.get("url") or ""} if p.get("name") else None}
    return None


@api
def get_shelf():
    s = current()
    from . import Pieces
    return {"shelf": s, "html": Pieces.shelf_html(s)}


@api(admin=True)
def shelf_desk():
    if table("shelves") is None:
        raise Oops("The shelf needs the new tables first.")
    return {"month": now().strftime("%Y-%m"),
            "shelves": [{"month": r["month"], "nice": _nice(r["month"]), "title": r["title"] or "", "intro": r["intro"] or "",
                         "nos": [int(n) for n in (r["nos"] or [])], "partner": r["partner"] or {}, "status": r["status"]}
                        for r in sorted(app_tables.shelves.search(), key=lambda r: r["month"], reverse=True)[:24]],
            "stories": [{"no": int(a["specimen_no"]), "title": a["title"], "cover": card(a)["cover"]} for a in
                        app_tables.articles.search(tables.order_by("published_at", ascending=False), status="published")]}


@api(admin=True)
def save_shelf(month, title, intro, nos, partner=None, live=False):
    month = clean(month, 7)
    if not re.match(r"^20\d\d-(0[1-9]|1[0-2])$", month):
        raise Oops("Pick a month.")
    title, intro = clean(title, 80), clean(intro, 300)
    known = {int(a["specimen_no"]) for a in app_tables.articles.search(status="published")}
    nos = [int(n) for n in (nos or [])[:8] if int(n) in known]
    p = partner if isinstance(partner, dict) else {}
    p = {"name": clean(p.get("name"), 80), "text": clean(p.get("text"), 240), "url": clean(p.get("url"), 300)}
    if p["url"] and not C.is_url(p["url"]):
        raise Oops("The partner's link should start with https://")
    if (p["text"] or p["url"]) and not p["name"]:
        raise Oops("Who is the partner? Write the name, or leave all three fields empty.")
    if live and (len(title) < 3 or len(nos) < 2):
        raise Oops("A shelf needs a theme and at least two stories.")
    return _save_shelf(month, title, intro, nos, p if p["name"] else {}, bool(live))


@tables.in_transaction
def _save_shelf(month, title, intro, nos, partner, live):
    r = app_tables.shelves.get(month=month) or app_tables.shelves.add_row(month=month)
    r.update(title=title, intro=intro, nos=nos, partner=partner, status="live" if live else "draft", updated=now())
    return {"month": month, "status": r["status"]}
