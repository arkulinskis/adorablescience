# Review — the Lab Director's desk. Nothing reaches the front page without passing through here.
import anvil.tables as tables
from anvil.tables import app_tables

from . import Corrections
from . import Extras
from . import lab_config as C
from .Lab import Oops, api, card, clean, full_article, get_article_row, log, me, now, opt, put_opt


def _snapshot_checks(a):
    """Study snapshot lines: who or what was studied, and a caveat when the results are early-stage."""
    key = opt(a, "study_subject")
    subject = C.STUDY_SUBJECT.get(key)
    size = opt(a, "study_size")
    caveat = opt(a, "caveat")
    if subject:
        who = "%s %s" % (subject["emoji"], subject["phrase"]) + (" · %s" % size if size else "")
    else:
        who = "Missing: people, animals, cells, a model…? Ask the writer to fill in the study snapshot."
    needed = C.needs_caveat(key, a["evidence"])
    if not needed:
        why = "Not needed for %s" % (str(subject["label"]).lower() if subject else "this evidence level")
    elif caveat:
        why = "🐴 " + caveat
    elif subject and subject["early"]:
        why = "Missing: results in %s need a \"Hold your horses\" line" % str(subject["label"]).lower()
    else:
        why = "Missing: preprints and speculative stories need a \"Hold your horses\" line"
    return [
        {"ok": subject is not None, "label": "Says who or what was studied", "detail": who},
        {"ok": not needed or bool(caveat), "label": "Early-stage results have a caveat", "detail": why},
    ]


def _checks(a, sources):
    """Automatic checks shown to the reviewer next to the article."""
    body = a["body"] or ""
    n = len(sources)
    cited = [x for x in C.cited_numbers(body) if 1 <= x <= n]
    insecure = [s for s in sources if s["url"].lower().startswith("http://")]
    news_only = n > 0 and all(s["kind"] == "news" for s in sources)
    words = len(body.split())
    checks = [
        {"ok": n >= 1, "label": "Has at least one source",
         "detail": "%d source%s linked" % (n, "" if n == 1 else "s") if n else "No sources at all. Be extra skeptical."},
        {"ok": n >= 3, "label": "Well sourced (3+)", "detail": C.citation_meter(n, len(cited))["label"]},
        {"ok": n == 0 or len(cited) == n, "label": "Every source is cited in the text",
         "detail": "%d of %d cited inline" % (len(cited), n) if n else "Nothing to cite"},
        {"ok": not news_only, "label": "Links beyond news coverage",
         "detail": "Only news reports, so check for the original study" if news_only else "Includes primary or expert sources"},
        {"ok": not insecure, "label": "Secure links (https)",
         "detail": "%d link%s use plain http" % (len(insecure), "" if len(insecure) == 1 else "s") if insecure else "All good"},
        {"ok": words >= 150, "label": "Substantial body (150+ words)", "detail": "%d words" % words},
        {"ok": bool(a["evidence"]), "label": "Evidence level declared",
         "detail": C.EVIDENCE_LEVEL[a["evidence"]]["label"] if a["evidence"] in C.EVIDENCE_LEVEL else "Missing"},
    ]
    # (the "No retracted or flagged papers" line comes later from Sources.check_retractions: it needs Crossref)
    return checks + _snapshot_checks(a)


@api(admin=True)
def review_queue():
    rows = app_tables.articles.search(tables.order_by("submitted_at", ascending=True), status="pending")
    return [card(r) for r in rows]


@api(admin=True)
def get_review(no):
    a = get_article_row(no)
    d = full_article(a, me())
    d["checks"] = _checks(a, d["sources_list"])
    d["fix"] = Corrections.pending_change(a)
    d["fix_tags"] = opt(a, "fix_tags", None) or {}
    d["extras_live"] = [C.EXTRA[r["kind"]]["label"] for r in Extras._rows(a) if r["live"] and r["kind"] in C.EXTRA]
    return d


@api(admin=True)
def decide(no, decision, note="", feature=False, tags=None, fix_kind="", fix_note="", fix_show=True):
    """tags = lab-report tags (C.FIX_TAGS) when it goes back; fix_* = the correction log line of an earlier story."""
    return _decide(get_article_row(no), me(), decision, clean(note, C.NOTE_MAX), bool(feature),
                   [t for t in (tags or []) if t in C.FIX_TAG], fix_kind, clean(fix_note, C.FIX_NOTE_MAX), bool(fix_show))


@tables.in_transaction
def _decide(a, director, decision, note, feature, tags, fix_kind, fix_note, fix_show):
    if a["status"] != "pending":
        raise Oops("This article isn't waiting for review any more (it's %s)."
                   % C.STATUSES.get(a["status"], ("unknown",))[0].lower())
    if decision == "approve":
        published_at, kind = Corrections.on_approve(a, fix_kind, fix_note, fix_show)
        a.update(status="published", published_at=published_at, reviewer=director, review_note=note,
                 featured=feature, updated=now())
        put_opt(a, fix_tags=None, help_open=False)
        if kind and kind != "typo":
            Extras.recheck_after_fix(a)
        log(a, "approved", note)
    elif decision == "send_back":
        if len(note) < 5 and not tags:
            raise Oops("Tell the writer what to fix. A short note helps them get it published.")
        a.update(status="rejected", reviewer=director, review_note=note, featured=False, updated=now())
        put_opt(a, fix_tags={"tags": tags, "done": []} if tags else None)
        log(a, "sent_back", note or ", ".join(C.FIX_TAG[t]["label"] for t in tags))
    else:
        raise Oops("Unknown decision.")
    return {"no": int(a["specimen_no"]), "status": a["status"]}


@api(admin=True)
def published_list():
    rows = app_tables.articles.search(tables.order_by("published_at", ascending=False), status="published")
    return [card(r) for r in rows]


@api(admin=True)
def set_featured(no, flag):
    a = get_article_row(no)
    if a["status"] != "published":
        raise Oops("Only published articles can be featured.")
    a["featured"] = bool(flag)
    log(a, "featured" if flag else "unfeatured", "")
    return {"no": int(a["specimen_no"]), "featured": bool(flag)}


@api(admin=True)
def unpublish(no, note=""):
    a = get_article_row(no)
    note = clean(note, C.NOTE_MAX)
    if a["status"] != "published":
        raise Oops("That article isn't published.")
    if len(note) < 5:
        raise Oops("Leave the writer a note explaining why it was taken down.")
    _unpublish(a, me(), note)
    return {"no": int(a["specimen_no"]), "status": "rejected"}


@tables.in_transaction
def _unpublish(a, director, note):
    if a["status"] != "published":
        raise Oops("That article isn't published any more.")
    Corrections.keep_live(a)
    a.update(status="rejected", review_note=note, featured=False, reviewer=director, updated=now())
    log(a, "unpublished", note)
