# Extras: pieces that belong to a published article and get their own review, so the article itself stays on the page.
#   sure    How sure are we? (approval copies it into the article's own columns, the same ones the editor fills in)
#   words   Word taps            class   Class version
#   listen  Listen to it         try     Try this at home (needs a named adult checker)
#
# One row per article and kind. data = what the writer is working on, live = what readers see (only a Lab Director's
# approval puts it there). An approved version stays up while a new one waits. Readers never get data, only live, and
# only while the article is published.
import json
import re
import zlib

import anvil.tables as tables
from anvil.tables import app_tables

from . import lab_config as C
from . import StarterExtras
from .Lab import (Oops, ago, api, brief, card, clean, get_article_row, is_admin, log, me, now, opt, put_opt,
                  put_setting, same_user, setting, table)

TEAM_EMAIL = "team@adorablescience.invalid"  # the same account as Starters.TEAM_EMAIL
AUDIO_MAX = 4 * 1024 * 1024
AGES = ["3 and up", "5 and up", "7 and up", "9 and up", "12 and up"]


# ---------- reading ----------

def _rows(article):
    tab = table("extras")
    return list(tab.search(article=article)) if tab is not None else []


def _row(article, kind):
    return next((r for r in _rows(article) if r["kind"] == kind), None)


def live_data(article, kind):
    """What readers may see of this kind, or None. (Callers check that the article is published.)"""
    r = _row(article, kind)
    return r["live"] if r is not None and r["live"] else None


def is_team(article):
    a = article["author"]
    return a is not None and a["email"] == TEAM_EMAIL


def may_edit(user, article):
    """The writer; for the lab's own starter articles, any Lab Director. Members' articles are theirs."""
    return same_user(user, article["author"]) or (is_admin(user) and is_team(article))


def class_view(live):
    if not live:
        return None
    paras = lambda t: [" ".join(p.split()) for p in re.split(r"\n\s*\n", t or "") if p.strip()]
    return {"easy": paras(live.get("easy")), "standard": paras(live.get("standard")),
            "questions": list(live.get("questions") or []),
            "activity_title": live.get("activity_title") or "", "activity": paras(live.get("activity_text"))}


def listen_view(article, live):
    if not live:
        return None
    src = "/_/theme/%s" % live["file"] if live.get("file") else "/voice/%d" % int(article["specimen_no"])
    return {"src": src, "text": live.get("text") or "", "voice": live.get("voice") or "", "seconds": live.get("seconds") or 0}


def for_readers(article):
    """Everything approved for a published article: {"class": True, "listen": {...}, "try": {...}}."""
    if article["status"] != "published":
        return {}
    live = {r["kind"]: r["live"] for r in _rows(article) if r["live"]}
    out = {}
    if live.get("class"):
        out["class"] = True
    if live.get("listen"):
        out["listen"] = listen_view(article, live["listen"])
    if live.get("try"):
        out["try"] = live["try"]
    return out


@api
def get_class(no):
    a = get_article_row(no)
    live = live_data(a, "class") if a["status"] == "published" else None
    if live is None:
        raise Oops("There's no class version of this story yet.")
    d = card(a)
    d["class"] = class_view(live)
    d["words"] = (live_data(a, "words") or {}).get("items") or []
    d["caveat"] = opt(a, "caveat")
    from . import Pieces
    d["html"] = Pieces.class_html(d)
    return d


@api
def list_experiments():
    out = []
    tab = table("extras")
    for r in (tab.search(kind="try") if tab is not None else []):
        a = r["article"]
        if r["live"] and a is not None and a["status"] == "published":
            out.append(dict(r["live"], no=int(a["specimen_no"]), story=a["title"], cover=card(a)["cover"]))
    out.sort(key=lambda d: d["no"])
    from . import Pieces
    for d in out:
        d["html"] = Pieces.try_html(d)
    return out


# ---------- cleaning what was typed ----------

def _para(s, limit):
    return (s or "").replace("\r\n", "\n").strip()[:limit] if isinstance(s, str) else ""


def _line(s, limit):
    return " ".join(clean(s, limit * 2).split())[:limit]


def _clean_data(article, kind, data, submit):
    data = data if isinstance(data, dict) else {}
    if kind == "sure":
        out = {"size": _line(data.get("size"), C.SIZE_MAX),
               "replication": data.get("replication") if data.get("replication") in C.REPLICATION else "",
               "change_minds": _line(data.get("change_minds"), C.CHANGE_MAX)}
        if submit and not out["replication"]:
            raise Oops("Say whether anybody checked it again. \"It rests on one study\" is a fine answer.")
        if submit and len(out["change_minds"]) < 15:
            raise Oops("Add one sentence about what would change your mind.")
    elif kind == "words":
        items, seen = [], set()
        for w in (data.get("items") or [])[:20]:
            word, why = _line(w.get("word"), 40), _line(w.get("why"), 220)
            if not (word or why) or word.lower() in seen:
                continue
            if submit and not (word and why):
                raise Oops("Every word needs an explanation. \"%s\" is only half there." % (word or why[:30]))
            seen.add(word.lower())
            items.append({"word": word, "why": why})
        if submit and not items:
            raise Oops("Add at least one word and its explanation.")
        if submit:
            body = (article["body"] or "").lower()
            for w in items:
                if not re.search(r"(?<!\w)%s(?!\w)" % re.escape(w["word"].lower()), body):
                    raise Oops("\"%s\" isn't in the article. Write it the way it appears there." % w["word"])
        out = {"items": items}
    elif kind == "class":
        qs = [{"q": _line(q.get("q"), 220), "a": _line(q.get("a"), 400)} for q in (data.get("questions") or [])[:5]]
        out = {"easy": _para(data.get("easy"), 3000), "standard": _para(data.get("standard"), 5000), "questions": qs,
               "activity_title": _line(data.get("activity_title"), 90),
               "activity_text": _para(data.get("activity_text"), 1500)}
        if submit:
            if len(out["easy"]) < 200 or len(out["standard"]) < 300:
                raise Oops("Write both reading levels first: at least a short paragraph or two each.")
            if len(qs) < 5 or not all(q["q"] and q["a"] for q in qs):
                raise Oops("Teachers get five questions, each with an answer.")
            if not (out["activity_title"] and len(out["activity_text"]) >= 40):
                raise Oops("Add one activity the class can do, with a title.")
    elif kind == "listen":
        out = {"text": _para(data.get("text"), 4000)}
        if submit and len(out["text"]) < 120:
            raise Oops("Write down what you say. People who can't hear it read along, and the Lab Director checks it.")
    elif kind == "try":
        lines = lambda v, n, lim: [_line(x, lim) for x in (v or [])[:n] if _line(x, lim)]
        digits = re.match(r"\d{1,3}", str(data.get("minutes") or "").strip())
        minutes = int(digits.group(0)) if digits else 0
        out = {"title": _line(data.get("title"), 90), "age": data.get("age") if data.get("age") in AGES else "",
               "minutes": max(0, min(minutes, 240)), "materials": lines(data.get("materials"), 12, 90),
               "steps": lines(data.get("steps"), 10, 300), "look": _line(data.get("look"), 400),
               "why": _line(data.get("why"), 500), "warnings": _line(data.get("warnings"), 400),
               "source_title": _line(data.get("source_title"), 160), "source_url": clean(data.get("source_url"), 500)}
        if submit:
            for key, what in (("title", "a title"), ("age", "an age"), ("minutes", "how many minutes it takes"),
                              ("materials", "what you need"), ("steps", "the steps"),
                              ("warnings", "what to watch out for"), ("source_title", "where the experiment comes from")):
                if not out[key]:
                    raise Oops("The experiment still needs %s." % what)
            if not C.is_url(out["source_url"]):
                raise Oops("Link the trustworthy page the experiment comes from. It should start with https://")
    else:
        raise Oops("Unknown kind of extra.")
    return out


def sniff_audio(b):
    """The real content type of a recording, from its first bytes; None when it isn't audio we know."""
    if b[:4] == b"\x1aE\xdf\xa3":
        return "audio/webm"
    if b[:4] == b"OggS":
        return "audio/ogg"
    if b[4:8] == b"ftyp":
        return "audio/mp4"
    if b[:3] == b"ID3" or (len(b) > 1 and b[0] == 0xFF and b[1] & 0xE0 == 0xE0):
        return "audio/mpeg"
    if b[:4] == b"RIFF" and b[8:12] == b"WAVE":
        return "audio/wav"
    return None


# ---------- the writer's desk ----------

def _stamp(row):
    """Changes with every save, also with two saves in the same moment."""
    if row is None or not row["updated"]:
        return ""
    return "%s/%d" % (row["updated"].isoformat(), zlib.crc32(json.dumps(row["data"] or {}, sort_keys=True).encode()))


def _desk(a, r, kind):
    k: dict = dict(C.EXTRA[kind])
    data = dict(r["data"] or {}) if r is not None else {}
    if kind == "sure" and (r is None or r["status"] == "approved"):  # the article's own columns are the truth
        data = {"size": opt(a, "study_size"), "replication": opt(a, "replication"), "change_minds": opt(a, "change_minds")}
    live = bool(r is not None and r["live"])
    status = (r["status"] or "") if r is not None else ("approved" if kind == "sure" and data.get("replication") else "")
    k.update(data=data, status=status, status_label=C.EXTRA_STATUS.get(status, ""), live=live, note=(r["note"] or "") if r is not None else "",
             stamp=_stamp(r), has_audio=bool(r is not None and (r["audio"] is not None or data.get("file"))))
    return k


@api(user=True)
def get_extras(no):
    a = get_article_row(no)
    if not may_edit(me(), a):
        raise Oops("Only the writer can work on a story's extras.")
    if table("extras") is None:
        raise Oops("Extras aren't switched on yet. Please come back soon.")
    if is_admin(me()):
        ensure_starter_extras()
    rows = {r["kind"]: r for r in _rows(a)}
    return {"no": int(a["specimen_no"]), "title": a["title"], "status": a["status"], "cover": card(a)["cover"],
            "subject": opt(a, "study_subject"), "evidence": a["evidence"] or "",
            "kinds": [_desk(a, rows.get(k), k) for k in C.EXTRA], "suggest": suggest_words(a)}


def suggest_words(a):
    """Glossary words that are in this article and aren't on its list yet."""
    r = _row(a, "words")
    have = {w["word"].lower() for w in ((r["data"] or {}).get("items") or [])} if r is not None else set()
    body = (a["body"] or "").lower()
    return [{"word": w, "why": why} for w, why in StarterExtras.GLOSSARY.items()
            if w.lower() not in have and re.search(r"(?<!\w)%s(?!\w)" % re.escape(w.lower()), body)][:8]


@api(user=True)
def save_extra(no, kind, data, submit=False, audio=None):
    if kind not in C.EXTRA:
        raise Oops("Unknown kind of extra.")
    user = me()
    a = get_article_row(no)
    if not may_edit(user, a):
        raise Oops("Only the writer can work on a story's extras.")
    out = _clean_data(a, kind, data, submit)
    if audio is not None:
        if kind != "listen":
            raise Oops("Only Listen to it takes a recording.")
        raw = audio.get_bytes()
        if len(raw) > AUDIO_MAX:
            raise Oops("That recording is too big. Keep it under three minutes.")
        ctype = sniff_audio(raw)
        if ctype is None:
            raise Oops("That file doesn't look like a sound recording.")
        import anvil
        audio = anvil.BlobMedia(ctype, raw, name="listen")
    return _save_extra(a, user, kind, out, submit, audio)


@tables.in_transaction
def _save_extra(a, user, kind, out, submit, audio):
    r = app_tables.extras.get(article=a, kind=kind)
    if r is None:
        r = app_tables.extras.add_row(article=a, kind=kind, status="draft", author=user)
    old = r["data"] or {}
    out = dict(out)
    if kind == "listen":
        if audio is None and old.get("file"):  # a starter's own recording, kept while only the text is fixed
            out = {**out, "file": old["file"], "voice": old.get("voice") or "", "seconds": old.get("seconds") or 0}
        elif submit and audio is None and r["audio"] is None:
            raise Oops("Record it first: press Record and read your text aloud.")
        if audio is not None:
            r["audio"] = audio
    if kind == "try":
        out["checker"] = ""  # a changed experiment needs a new adult check
    r.update(data=out, status="pending" if submit else "draft", author=user, updated=now(), note="")
    if submit:
        log(a, "extra_in", C.EXTRA[kind]["label"])
    return {"status": r["status"], "stamp": _stamp(r)}


@api(user=True)
def remove_extra(no, kind):
    a = get_article_row(no)
    if not (may_edit(me(), a) or is_admin(me())):
        raise Oops("Only the writer or a Lab Director can take an extra down.")
    return _remove(a, kind)


@tables.in_transaction
def _remove(a, kind):
    r = app_tables.extras.get(article=a, kind=kind)
    if r is None or not r["live"]:
        raise Oops("That extra isn't on the page.")
    r.update(live=None, live_audio=None, status="draft", updated=now())
    if kind == "sure":
        put_opt(a, replication="", change_minds="")
    log(a, "extra_out", C.EXTRA[kind]["label"])
    return {"status": "draft"}


# ---------- the Lab Director's desk ----------

@api(admin=True)
def extras_queue():
    ensure_starter_extras()
    tab = table("extras")
    rows = sorted((tab.search(status="pending") if tab is not None else []), key=lambda r: r["updated"] or now())
    order = list(C.EXTRA)
    out = [{"no": int(r["article"]["specimen_no"]), "title": r["article"]["title"], "cover": card(r["article"])["cover"],
            "kind": r["kind"], "label": C.EXTRA[r["kind"]]["label"], "emoji": C.EXTRA[r["kind"]]["emoji"],
            "who": brief(r["article"]["author"])["name"], "ago": ago(r["updated"]),
            "waits": r["article"]["status"] != "published"}
           for r in rows if r["article"] is not None and r["kind"] in C.EXTRA]
    out.sort(key=lambda d: (d["no"], order.index(str(d["kind"]))))
    return out


@api(admin=True)
def get_extra_review(no, kind):
    a = get_article_row(no)
    r = _row(a, kind)
    if r is None:
        raise Oops("That extra doesn't exist yet.")
    d = {"no": int(a["specimen_no"]), "title": a["title"], "article_status": a["status"], "kind": kind,
         "label": C.EXTRA[kind]["label"], "emoji": C.EXTRA[kind]["emoji"], "status": r["status"], "data": dict(r["data"] or {}),
         "was": dict(r["live"] or {}), "stamp": _stamp(r), "who": brief(r["author"])["name"], "note": r["note"] or "",
         "subject": opt(a, "study_subject"), "evidence": a["evidence"] or ""}
    if kind == "listen":
        d["audio"] = r["audio"]
        d["src"] = "/_/theme/%s" % d["data"]["file"] if d["data"].get("file") else ""
    from . import Pieces
    x = d["data"]
    if kind == "class":
        d["html"] = Pieces.class_html({"class": class_view(x), "words": []})
    elif kind == "try":
        d["html"] = Pieces.try_html(dict(x, checker=x.get("checker") or "(nobody yet)"))
    elif kind == "words":
        d["html"] = "<dl class=\"asn-words\">%s</dl>" % "".join(
            "<dt>%s</dt><dd>%s</dd>" % (Pieces.e(w["word"]), Pieces.e(w["why"])) for w in x.get("items") or [])
    elif kind == "listen":
        d["html"] = "".join("<p>%s</p>" % Pieces.e(p) for p in (x.get("text") or "").split("\n\n") if p.strip())
    else:
        d["html"] = Pieces.sure_html(C.sureness(d["subject"], d["evidence"], x.get("size"), x.get("replication")), x.get("change_minds"))
    if kind == "sure":
        d["sure"] = C.sureness(d["subject"], d["evidence"], d["data"].get("size"), d["data"].get("replication"))
    return d


@api(admin=True)
def decide_extra(no, kind, stamp, decision, note="", checker=""):
    note, checker = clean(note, C.NOTE_MAX), _line(checker, 60)
    if decision not in ("approve", "send_back"):
        raise Oops("Unknown decision.")
    if decision == "send_back" and len(note) < 5:
        raise Oops("Say what to change. One short sentence is enough.")
    if decision == "approve" and kind == "try" and len(checker) < 3:
        raise Oops("An adult has to check this experiment first. Write the name of the person who did.")
    return _decide(get_article_row(no), me(), kind, stamp, decision, note, checker)


@tables.in_transaction
def _decide(a, director, kind, stamp, decision, note, checker):
    r = app_tables.extras.get(article=a, kind=kind)
    if r is None or r["status"] != "pending":
        raise Oops("This extra isn't waiting any more. Somebody else may have looked at it.")
    if _stamp(r) != stamp:
        raise Oops("The writer changed this while you were reading. Open it again to see the new version.")
    label = C.EXTRA[kind]["label"]
    if decision == "send_back":
        r.update(status="sent_back", note=note, reviewer=director, updated=now())
        log(a, "extra_back", "%s: %s" % (label, note))
        return {"status": "sent_back"}
    data = dict(r["data"] or {})
    if kind == "try":
        data["checker"] = checker
    if kind == "sure":
        put_opt(a, study_size=data.get("size") or "", replication=data.get("replication") or "",
                change_minds=data.get("change_minds") or "")
    r.update(status="approved", data=data, live=data, live_audio=r["audio"], reviewer=director, note=note,
             approved_at=now(), updated=now())
    log(a, "extra_ok", label)
    return {"status": "approved"}


def recheck_after_fix(a):
    """A fact in the article changed: its class version, recording, word list and experiment go back to the reviewer,
    because they may repeat the mistake. (How sure are we? is part of the article and was reviewed with it.)
    Called inside the approval's transaction."""
    n = 0
    for r in _rows(a):
        if r["kind"] != "sure" and r["live"]:
            if r["status"] == "approved":
                r["status"] = "pending"
            r.update(live=None, live_audio=None, updated=now())
            n += 1
    return n


def delete_for(a):
    for name in ("extras", "questions", "corrections"):
        tab = table(name)
        for r in (tab.search(article=a) if tab is not None else []):
            r.delete()


# ---------- the five starters' extras, written by hand (server_code/StarterExtras.py) ----------

def ensure_starter_extras():
    """The first time a Lab Director opens a desk, the starters' extras go into the review queue, once. Never live."""
    if table("extras") is None or setting("starter_extras") == 1:
        return 0
    return _seed_extras()


@tables.in_transaction
def _seed_extras():
    if setting("starter_extras") == 1:
        return 0
    team = app_tables.users.get(email=TEAM_EMAIL)
    if team is None:
        return 0
    made = 0
    for a in app_tables.articles.search(author=team):
        x = StarterExtras.EXTRAS.get(a["title"])
        if x is None:
            continue
        pieces = {
            "sure": dict(x["sure"]),
            "words": {"items": [{"word": w, "why": why} for w, why in x["words"]]},
            "class": {"easy": x["easy"], "standard": x["standard"], "questions": [{"q": q, "a": an} for q, an in x["questions"]],
                      "activity_title": x["activity"]["title"], "activity_text": x["activity"]["text"]},
            "listen": {"text": x["listen"], "file": x["audio"][0], "seconds": x["audio"][1],
                       "voice": "A computer voice reads this text"} if x.get("audio") else None,
            "try": dict(x["experiment"], checker="") if x.get("experiment") else None,
        }
        have = {r["kind"] for r in app_tables.extras.search(article=a)}
        for kind in C.EXTRA:
            if pieces[kind] and kind not in have:
                app_tables.extras.add_row(article=a, kind=kind, data=pieces[kind], status="pending", author=team,
                                          updated=now(), note="")
                made += 1
    put_setting("starter_extras", 1)
    return made
