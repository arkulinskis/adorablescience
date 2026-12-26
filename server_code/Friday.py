# Friday good news: one story, one picture, one question, on a page of its own (/friday, #friday), in /friday.xml and,
# only when the owner has switched it on, by email.
#
# The app never sends anything by itself. There is no scheduled task. Sending needs, in this order:
#   1. the switch on the Friday desk (off by default) with a sender name and a postal address in it,
#   2. that issue published, and a preview emailed to the Lab Director who will send it (of exactly this text),
#   3. that Lab Director pressing Send.
# The list is double opt-in: the consent text and its time are stored, nobody is on it before they press the link in one
# confirmation email, and every email has a stop link that works with one press. Adults only (16+ by their own word).
import html
import re
import secrets
from datetime import date, datetime, timedelta, timezone

import anvil.email
import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

from . import lab_config as C
from .Lab import Oops, api, card, clean, get_article_row, me, now, opt, put_setting, setting, table

CONSENT = ("Yes, email me one good story from Adorable Science every Friday. I'm 16 or older. "
           "I can stop at any time with the link in every email.")
EMAIL_RE = re.compile(r"^[^@\s<>\",;]+@[^@\s<>\",;]+\.[A-Za-z]{2,}$")
LIST_MAX = 5000
e = html.escape


# ---------- the page ----------

def _day(s):
    s = clean(s, 10)
    try:
        d = date.fromisoformat(s)
    except ValueError:
        return None
    return d


def nice_day(s):
    d = _day(s)
    return "%s %d, %d" % (d.strftime("%A, %B"), d.day, d.year) if d else ""


def next_friday(today=None):
    today = today or now().date()
    return (today + timedelta(days=(4 - today.weekday()) % 7)).isoformat()


def _issue(r):
    a = r["article"]
    c = card(a)
    return {"day": r["day"], "nice": nice_day(r["day"]), "intro": r["intro"] or "", "question": r["question"] or "",
            "answer": r["answer"] or "", "article": c, "caveat": opt(a, "caveat")}


def _live(r):
    return bool(r is not None and r["status"] == "live" and r["article"] is not None and r["article"]["status"] == "published")


def issues():
    """Published issues up to today, newest first. An issue disappears while its story is off the front page."""
    tab = table("fridays")
    today = (now() + timedelta(hours=14)).date().isoformat()  # already Friday somewhere
    rows = [r for r in tab.search(status="live") if _live(r) and r["day"] <= today] if tab is not None else []
    return sorted(rows, key=lambda r: r["day"], reverse=True)


@api
def get_friday(day=None):
    rows = issues()
    hit = next((r for r in rows if r["day"] == day), None) if day else (rows[0] if rows else None)
    if day and hit is None:
        raise Oops("There's no Friday page for that day.")
    from . import Pieces
    issue = _issue(hit) if hit is not None else None
    return {"issue": issue, "html": Pieces.friday_html(issue, "/#article/%d" % issue["article"]["no"],
                                                       "%s/friday?day=%s" % (_origin(), issue["day"])) if issue else "",
            "older": [{"day": r["day"], "nice": nice_day(r["day"]), "title": r["article"]["title"]} for r in rows
                      if hit is None or r["day"] != hit["day"]][:12],
            "signup": signup_open(), "consent": CONSENT}


# ---------- the list ----------

def switches():
    s = setting("friday") or {}
    return {"on": bool(s.get("on")), "sender": s.get("sender") or "", "address": s.get("address") or "",
            "contact": s.get("contact") or ""}


def signup_open():
    """People can only sign up once there is a real sender behind the list."""
    s = switches()
    return bool(table("friday_list") is not None and s["on"] and s["sender"] and s["address"])


def _origin():
    from . import seo_routes
    return seo_routes.origin()


@api
def friday_join(email, adult=False, agreed=False, trap=""):
    if trap:
        return {"ok": True}
    if not signup_open():
        raise Oops("The Friday email isn't running yet. The page and the RSS feed are.")
    email = clean(email, 120).lower()
    if not EMAIL_RE.match(email):
        raise Oops("That doesn't look like an email address.")
    if not adult:
        raise Oops("The email is for people of 16 and older. Everybody can read the Friday page here.")
    if not agreed:
        raise Oops("Tick the box to say you want the email.")
    asked = int(anvil.server.session.get("friday", 0))
    if asked >= 3:
        raise Oops("That's enough for one visit. Please try again tomorrow.")
    anvil.server.session["friday"] = asked + 1  # type: ignore
    token = _join(email)
    if token:
        s = switches()
        link = "%s/#friday-ok/%s" % (_origin(), token)
        anvil.email.send(to=email, from_name=s["sender"], subject="One press, and the Friday story is yours",
                         text="Hello!\n\nSomebody (you, we hope) asked for one good story from Adorable Science every "
                              "Friday. Press this link to say yes:\n\n%s\n\nIf it wasn't you, do nothing. You won't hear "
                              "from us again.\n\n%s\n%s" % (link, s["sender"], s["address"]))
    return {"ok": True}  # the same answer for everybody: the page never tells who is on the list


@tables.in_transaction
def _join(email):
    """The token to confirm with, or None when no email should go out."""
    r = app_tables.friday_list.get(email=email)
    if r is None:
        if len(app_tables.friday_list.search()) >= LIST_MAX:
            return None
        r = app_tables.friday_list.add_row(email=email)
    elif r["status"] == "yes" or (r["asked_at"] is not None and now() - r["asked_at"] < timedelta(hours=24)):
        return None  # already on it, or asked today: no second email
    r.update(status="asked", token=secrets.token_urlsafe(24), consent_at=now(), consent_text=CONSENT, asked_at=now(),
             confirmed_at=None, stopped_at=None)
    return r["token"]


@api
def friday_confirm(token):
    r = app_tables.friday_list.get(token=clean(token, 60)) if clean(token) and table("friday_list") is not None else None
    if r is None or r["status"] == "stopped":
        raise Oops("That link doesn't work any more. Sign up again on the Friday page.")
    if r["status"] != "yes":
        r.update(status="yes", confirmed_at=now())
    return {"ok": True}


def stop(token):
    r = app_tables.friday_list.get(token=clean(token, 60)) if clean(token) and table("friday_list") is not None else None
    if r is None:
        return False
    if r["status"] != "stopped":
        r.update(status="stopped", stopped_at=now())
    return True


@api
def friday_stop(token):
    if not stop(token):
        raise Oops("We can't find that link. If you still get emails, use Submit feedback below and we'll take you off.")
    return {"ok": True}


# ---------- the Lab Director's desk ----------

@api(admin=True)
def friday_desk():
    if table("fridays") is None:
        raise Oops("Friday pages need the new tables first.")
    rows = sorted(app_tables.fridays.search(), key=lambda r: r["day"], reverse=True)[:30]
    people = app_tables.friday_list
    return {"issues": [dict(_issue(r), status=r["status"], sent=int(r["sent_n"] or 0), previewed=bool(r["previewed"] and r["previewed"] == _print(r)))
                       for r in rows if r["article"] is not None],
            "next": next_friday(), "switch": switches(), "readers": len(people.search(status="yes")),
            "stories": [{"no": int(a["specimen_no"]), "title": a["title"]} for a in
                        app_tables.articles.search(tables.order_by("published_at", ascending=False), status="published")]}


@api(admin=True)
def save_friday(day, no, intro, question, answer, live=False):
    d = _day(day)
    if d is None or d.weekday() != 4:
        raise Oops("Pick a Friday.")
    a = get_article_row(no)
    if a["status"] != "published":
        raise Oops("Pick a published story.")
    intro, question, answer = clean(intro, 400), clean(question, 200), clean(answer, 300)
    if live and not (intro and question and answer):
        raise Oops("Write the hello, the question and its answer before you publish.")
    return _save_friday(d.isoformat(), a, intro, question, answer, bool(live))


@tables.in_transaction
def _save_friday(day, a, intro, question, answer, live):
    r = app_tables.fridays.get(day=day) or app_tables.fridays.add_row(day=day, sent_n=0)
    if r["sent_at"] is not None and live is False:
        raise Oops("This one has already been emailed, so its page stays up. You can still fix the text.")
    r.update(article=a, intro=intro, question=question, answer=answer, status="live" if live else "draft", updated=now())
    return {"day": day, "status": r["status"]}


@api(admin=True)
def save_friday_switch(on, sender, address, contact=""):
    sender, address, contact = clean(sender, 80), clean(address, 200), clean(contact, 120)
    if on and (len(sender) < 3 or len(address) < 12):
        raise Oops("The law wants to see who is writing: fill in the sender's name and a postal address first.")
    _put_switch({"on": bool(on), "sender": sender, "address": address, "contact": contact})
    return switches()


@tables.in_transaction
def _put_switch(v):
    put_setting("friday", v)


def _print(r):
    """What exactly was previewed: any change means a new preview."""
    s = switches()
    return "|".join([str(r["article"]["specimen_no"]), r["article"]["title"] or "", r["intro"] or "", r["question"] or "",
                     r["answer"] or "", s["sender"], s["address"], s["contact"]])


def _mail(r, token):
    o, s, i = _origin(), switches(), _issue(r)
    c = i["article"]
    url = "%s/a/%d/%s" % (o, c["no"], c["slug"])
    page = "%s/friday?day=%s" % (o, i["day"])
    out = "%s/friday-stop?t=%s" % (o, token)
    text = ("%s\n\n%s\n%s\n%s\n\nFact or fluff? %s\nThe answer is on the Friday page: %s\n\n--\n%s\n%s\n%sStop these emails: %s\n"
            % (i["intro"], c["title"], c["dek"], url, i["question"], page, s["sender"], s["address"],
               (s["contact"] + "\n") if s["contact"] else "", out))
    body = ("<div style=\"max-width:560px;font:17px/1.6 Verdana,sans-serif;color:#2b2a4c\"><p>%s</p><p style=\"font-size:56px;margin:0\">%s</p>"
            "<h1 style=\"font-size:24px;margin:8px 0\"><a style=\"color:#5a3fc4\" href=\"%s\">%s</a></h1><p>%s</p>"
            "<p><b>Fact or fluff?</b> %s <a style=\"color:#5a3fc4\" href=\"%s\">See the answer</a></p>"
            "<p style=\"font-size:13px;color:#67658a\">%s<br>%s<br>%sYou asked for this email on adorablescience.com. "
            "<a style=\"color:#5a3fc4\" href=\"%s\">Stop these emails</a></p></div>"
            % (e(i["intro"]), e(c["cover"]), e(url), e(c["title"]), e(c["dek"]), e(i["question"]), e(page), e(s["sender"]),
               e(s["address"]), (e(s["contact"]) + "<br>") if s["contact"] else "", e(out)))
    return dict(subject="Friday good news: %s" % c["title"], text=text, html=body, from_name=s["sender"] or "Adorable Science",
                headers={"List-Unsubscribe": "<%s>" % out})


def _ready(day):
    r = app_tables.fridays.get(day=clean(day, 10))
    if not _live(r):
        raise Oops("Publish this Friday page first.")
    return r


@api(admin=True)
def preview_friday(day):
    """One email, to the signed-in Lab Director only."""
    r = _ready(day)
    if not switches()["on"]:
        raise Oops("Sending is switched off. Fill in the sender below and switch it on first.")
    m = _mail(r, "preview")
    m["subject"] = "Preview · " + m["subject"]
    anvil.email.send(to=me()["email"], **m)
    r["previewed"] = _print(r)
    return {"ok": True}


@api(admin=True)
def send_friday(day):
    r = _ready(day)
    if not signup_open():
        raise Oops("Sending is switched off.")
    if r["previewed"] != _print(r):
        raise Oops("Send yourself a preview first, and read it. The text changed, or nobody has previewed it yet.")
    n = len([p for p in app_tables.friday_list.search(status="yes") if p["sent_day"] != r["day"]])
    if not n:
        raise Oops("Nobody is waiting for this one.")
    anvil.server.launch_background_task("friday_send", r["day"])
    return {"n": n}


@tables.in_transaction
def _claim(p, day):
    """Marks the reader before the email goes out, so a second press or a restart never sends the same Friday twice."""
    if p["status"] != "yes" or p["sent_day"] == day:
        return None
    p["sent_day"] = day
    return p["token"]


@anvil.server.background_task
def friday_send(day):
    r = _ready(day)
    n = 0
    for p in list(app_tables.friday_list.search(status="yes")):
        token = _claim(p, day)
        if token is None:
            continue
        try:
            anvil.email.send(to=p["email"], **_mail(r, token))
            n += 1
        except Exception as err:  # one bad address must not stop the rest; it is logged, without the address
            print("friday_send: one email failed: %r" % type(err).__name__)
    r.update(sent_at=now(), sent_n=int(r["sent_n"] or 0) + n)
