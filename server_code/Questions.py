# Ask the writer: readers ask, a Lab Director checks the question, the writer answers, a Lab Director checks the answer.
# Nothing shows until both are checked. It is called "Ask the scientist" only when the writer says they did the study.
# new -> open -> answered -> live   (or declined at either check). No addresses, no surnames, nothing about the asker.
import re

import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

from . import lab_config as C
from .Extras import is_team
from .Lab import (Oops, ago, api, brief, card, clean, fmt_date, get_article_row, is_admin, log, me, now, opt, same_user,
                  table)

WAITING_MAX = 25        # unchecked questions per article: a flood can't bury the desk
WAITING_ALL = 200
PER_VISIT = 3

_CONTACT = [re.compile(r"\S+@\S+"), re.compile(r"(https?://|www\.)", re.I), re.compile(r"\b[\w-]+\.(com|ca|net|org|io|me|app|lv|fr|uk)\b", re.I),
            re.compile(r"(?:\d[\s().-]*){7,}")]


def has_contact(s):
    """An email address, a link or a phone number."""
    return any(p.search(s or "") for p in _CONTACT)


def _first_name(s):
    """A first name or nickname: one word (or two short ones), letters only at the start."""
    s = " ".join(clean(s, 60).split())
    if not s:
        return "A curious reader"
    if has_contact(s) or not re.match(r"^[^\W\d_][\w'’ -]{0,19}$", s):
        raise Oops("Just a first name or a nickname, please: letters, up to 20 of them.")
    if len(s.split()) > 1:
        raise Oops("One word is plenty: a first name or a nickname, never your full name.")
    return s


@api
def ask_question(no, text, name="", trap=""):
    """Anybody may ask, signed in or not."""
    text = " ".join(clean(text, C.QUESTION_MAX * 2).split())
    if trap:  # a field people can't see
        return {"ok": True}
    if table("questions") is None:
        raise Oops("Questions open soon. Please come back in a few days.")
    a = get_article_row(no)
    if a["status"] != "published":
        raise Oops("You can only ask about published stories.")
    if len(text) < 8:
        raise Oops("Write your question as a whole sentence, so the writer understands it.")
    if len(text) > C.QUESTION_MAX:
        raise Oops("That's a long one. Keep it under %d characters." % C.QUESTION_MAX)
    if has_contact(text):
        raise Oops("Please leave out addresses, phone numbers and links. The answer appears here on the page.")
    name = _first_name(name)
    asked = int(anvil.server.session.get("asked", 0))
    if asked >= PER_VISIT:
        raise Oops("Three questions in one visit! Let the writer catch up, and come back tomorrow.")
    if live_count(a) >= C.ANSWERS_PER_ARTICLE:
        raise Oops("This story already has its three answers.")
    if len(app_tables.questions.search(article=a, status="new")) >= WAITING_MAX or \
            len(app_tables.questions.search(status="new")) >= WAITING_ALL:
        raise Oops("There's a long line of questions already. Please try again in a few days.")
    app_tables.questions.add_row(article=a, name=name, text=text, status="new", created=now())
    anvil.server.session["asked"] = asked + 1  # type: ignore
    return {"ok": True}


def live_count(a):
    return len(app_tables.questions.search(article=a, status="live"))


def heading(a):
    return "Ask the scientist" if opt(a, "writer_did_study", False) else "Ask the writer"


def for_readers(a):
    tab = table("questions")
    if tab is None:
        return None
    rows = sorted(tab.search(article=a, status="live"), key=lambda r: r["answered_at"] or now())[:C.ANSWERS_PER_ARTICLE]
    return {"heading": heading(a), "did_study": bool(opt(a, "writer_did_study", False)), "writer": brief(a["author"])["name"],
            "items": [{"name": r["name"], "q": r["text"], "a": r["answer"], "date": fmt_date(r["answered_at"])} for r in rows],
            "full": len(rows) >= C.ANSWERS_PER_ARTICLE}


def _dict(r):
    a = r["article"]
    return {"id": r.get_id(), "no": int(a["specimen_no"]), "title": a["title"], "cover": card(a)["cover"], "name": r["name"], "text": r["text"],
            "status": r["status"], "answer": r["answer"] or "", "note": r["answer_note"] or "", "ago": ago(r["created"]),
            "who": brief(a["author"])["name"], "team": is_team(a), "heading": heading(a)}


def _get(qid):
    r = app_tables.questions.get_by_id(qid) if isinstance(qid, str) and re.match(r"^\[\d+,\d+\]$", qid) else None
    if r is None or r["article"] is None:
        raise Oops("That question is gone.")
    return r


@api(user=True)
def my_questions():
    """Checked questions waiting for this writer. Lab Directors also get those for the lab's own starter stories."""
    user = me()
    tab = table("questions")
    if tab is None:
        return []
    return [_dict(r) for r in tab.search(tables.order_by("created"), status="open")
            if r["article"] is not None and (same_user(user, r["article"]["author"]) or (is_admin(user) and is_team(r["article"])))]


@api(user=True)
def answer_question(qid, text):
    text = clean(text, C.ANSWER_MAX)
    if len(text) < 10:
        raise Oops("Write a sentence or two.")
    if has_contact(text) and not is_admin(me()):
        raise Oops("Please leave out email addresses, phone numbers and links. Sources belong in the article.")
    return _answer(qid, text, me())


@tables.in_transaction
def _answer(qid, text, user):
    r = _get(qid)
    a = r["article"]
    if not (same_user(user, a["author"]) or (is_admin(user) and is_team(a))):
        raise Oops("Only the writer can answer this one.")
    if r["status"] != "open":
        raise Oops("This question isn't waiting for an answer any more.")
    if live_count(a) >= C.ANSWERS_PER_ARTICLE:
        raise Oops("This story already has its three answers.")
    r.update(answer=text, answered_by=user, answered_at=now(), answer_note="", status="live" if is_admin(user) else "answered")
    log(a, "answered", r["text"][:80])
    return {"status": r["status"]}


@api(admin=True)
def questions_queue():
    tab = table("questions")
    if tab is None:
        return []
    return [_dict(r) for st in ("new", "answered") for r in tab.search(tables.order_by("created"), status=st) if r["article"] is not None]


@api(admin=True)
def decide_question(qid, was, ok, note=""):
    """was = the status the Director saw, so two people can't decide the same thing twice."""
    return _decide_q(qid, was, bool(ok), clean(note, 300))


@tables.in_transaction
def _decide_q(qid, was, ok, note):
    r = _get(qid)
    if r["status"] != was or was not in ("new", "answered"):
        raise Oops("Somebody else already looked at this one.")
    if was == "new":
        r["status"] = "open" if ok else "declined"
    elif ok:
        if live_count(r["article"]) >= C.ANSWERS_PER_ARTICLE:
            raise Oops("This story already has its three answers.")
        r["status"] = "live"
    else:
        if len(note) < 5:
            raise Oops("Tell the writer what to change in the answer.")
        r.update(status="open", answer_note=note)
    return {"status": r["status"]}


@api(admin=True)
def take_down_question(no, index):
    """Take a live answer off a story (index = its place on the page)."""
    a = get_article_row(no)
    rows = sorted(app_tables.questions.search(article=a, status="live"), key=lambda r: r["answered_at"] or now())
    if not isinstance(index, (int, float)) or not 0 <= int(index) < len(rows):
        raise Oops("That answer isn't on the page any more.")
    rows[int(index)]["status"] = "declined"
    return {"ok": True}
