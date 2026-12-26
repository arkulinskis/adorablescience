# Corrections: what changed in a published story, when and why. Shown quietly at the end of the story and on /a/<no>.
#
# Editing a published story takes it off the front page until a Lab Director approves it again (as before). At that
# moment its published text is kept in articles.live_copy; when the new version is approved the two are compared and one
# row goes into `corrections`. The original publishing date stays.
import difflib
from datetime import datetime, timedelta

import anvil.tables as tables
from anvil.tables import app_tables

from . import lab_config as C
from .Lab import clean, fmt_date, has_col, iso, now, opt, put_opt, sources_of, table

FIELDS = [("title", "Title"), ("dek", "Summary"), ("evidence", "Evidence level"), ("study_subject", "Who was studied"),
          ("study_size", "How many"), ("replication", "Checked again?"), ("change_minds", "What would change our minds"),
          ("caveat", "Hold your horses")]
SHOWN_MAX = 12
PIECE_MAX = 700


def _value(a, key):
    if key == "evidence":
        return C.EVIDENCE_LEVEL[a["evidence"]]["label"] if a["evidence"] in C.EVIDENCE_LEVEL else ""
    if key in ("title", "dek"):
        return a[key] or ""
    v = opt(a, key)
    if key == "study_subject":
        return C.STUDY_SUBJECT[v]["label"] if v in C.STUDY_SUBJECT else ""
    if key == "replication":
        return dict((k, label) for k, label, _ in C.REPLICATIONS).get(v, "")
    return v


def picture_of(a):
    """The published version, as plain data."""
    d = {k: _value(a, k) for k, _ in FIELDS}
    d.update(body=a["body"] or "", published_at=iso(a["published_at"]),
             sources=[{"title": s["title"], "url": s["url"]} for s in sources_of(a)])
    return d


def keep_live(a):
    """Call before a published story is edited or taken down."""
    if has_col("live_copy"):
        put_opt(a, live_copy=picture_of(a), fix_kind="", fix_note="")


def _cut(s):
    return s if len(s) <= PIECE_MAX else s[:PIECE_MAX].rsplit(" ", 1)[0] + " …"


def changes(old, new):
    """[{"what", "before", "after"}], only what differs."""
    out = [{"what": label, "before": _cut(old.get(k) or ""), "after": _cut(new.get(k) or "")}
           for k, label in FIELDS if (old.get(k) or "") != (new.get(k) or "")]
    a = [p.strip() for p in (old.get("body") or "").replace("\r\n", "\n").split("\n") if p.strip()]
    b = [p.strip() for p in (new.get("body") or "").replace("\r\n", "\n").split("\n") if p.strip()]
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag != "equal":
            out.append({"what": "Text", "before": _cut("\n".join(a[i1:i2])), "after": _cut("\n".join(b[j1:j2]))})
    was, now_ = [s["url"] for s in old.get("sources") or []], [s["url"] for s in new.get("sources") or []]
    if was != now_:
        name = lambda d: "\n".join("%d. %s" % (i + 1, s["title"]) for i, s in enumerate(d.get("sources") or []))
        out.append({"what": "Sources", "before": _cut(name(old)), "after": _cut(name(new))})
    return out


def pending_change(a):
    """For the reviewer and the editor: what differs from the version readers had, or None for a new story."""
    old = opt(a, "live_copy", None)
    if not old:
        return None
    from . import Pieces
    diff = changes(old, picture_of(a))
    return {"kind": opt(a, "fix_kind"), "note": opt(a, "fix_note"), "changes": diff, "html": Pieces.diff_html(diff),
            "date": fmt_date(_when(old))}


def _when(old):
    s = old.get("published_at")
    return datetime.fromisoformat(s) if s else None


def on_approve(a, kind, note, show):
    """Inside the approval's transaction: write the log and give the original date back.
    Returns (published_at, kind); kind is "" for a new story or when nothing differs."""
    old = opt(a, "live_copy", None)
    if not old:
        return now(), ""
    diff = changes(old, picture_of(a))
    kind = kind if kind in C.FIX_LABEL else (opt(a, "fix_kind") or "update")
    if diff and table("corrections") is not None:
        last = max((r["at"] for r in app_tables.corrections.search(article=a)), default=None)
        at = now() if last is None else max(now(), last + timedelta(milliseconds=1))  # the log's order is never a tie
        app_tables.corrections.add_row(article=a, at=at, kind=kind, note=note or opt(a, "fix_note"),
                                       changes={"items": diff[:SHOWN_MAX], "more": max(0, len(diff) - SHOWN_MAX),
                                                "show": bool(show)})
    put_opt(a, live_copy=None, fix_kind="", fix_note="")
    return _when(old) or now(), kind if diff else ""


def log_of(a):
    """The correction log readers see, newest first."""
    tab = table("corrections")
    rows = sorted(tab.search(article=a), key=lambda r: r["at"], reverse=True) if tab is not None else []
    out = []
    for r in rows:
        c = r["changes"] or {}
        out.append({"kind": r["kind"] or "update", "label": C.FIX_LABEL.get(r["kind"], "Update"), "date": fmt_date(r["at"]),
                    "iso": iso(r["at"]), "note": r["note"] or "Wording tidied up; the facts are the same.",
                    "items": list(c.get("items") or []) if c.get("show") else []})
    return out
