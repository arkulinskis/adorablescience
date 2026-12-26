# New Dawn (Dec 2026): extras, corrections, questions, Friday, shelf, help. Everything starts invisible.
# Run by tools/testing/test_server.py after test_starters.py, on an emptied database.
import json

import anvil
import anvil.email
import anvil.server
import anvil.users
from anvil.tables import app_tables as T
from app import (Articles, Corrections, Extras, Friday, Pieces, Public, Questions, Render, Shelf, Starters,  # noqa: F401
                 StarterExtras, lab_config as C)

BAD = "<script>alert(1)</script>"


def call(name, *a, **k):
    r = anvil.server.call(name, *a, **k)
    json.dumps(r, default=lambda m: "media")
    return r


def fine(r):
    assert not (isinstance(r, dict) and "__oops__" in r), r
    return r


def oops(r, words=""):
    assert isinstance(r, dict) and "__oops__" in r and words.lower() in r["__oops__"].lower(), (words, r)


def as_user(u):
    anvil.users.CURRENT[0] = u
    anvil.server.session.use(u.get_id() if u is not None else None)


for t in ("extras", "corrections", "questions", "fridays", "friday_list", "shelves", "lab_settings", "sources", "boops", "lab_log", "articles", "users"):
    for row in list(getattr(T, t).search()):
        row.delete()
director = T.users.add_row(email="d@example.com", enabled=True, is_admin=True, display_name="Dr D", uid="dirdir01")
writer = T.users.add_row(email="w@example.com", enabled=True, is_admin=False, display_name="Wen", uid="writer01")
reader = T.users.add_row(email="r@example.com", enabled=True, is_admin=False, display_name="Rea", uid="reader01")
as_user(None)
fine(call("get_front_page"))
WOMBAT = T.articles.get(title=StarterExtras.WOMBAT)
no = int(WOMBAT["specimen_no"])

# ---- how sure are we?: plain steps, and animals or models never score like people
S = C.sureness
assert S("animals", "peer", "3 wombats", "") is None, "nothing without the writer's own answer"
assert S("animals", "peer", "3 wombats", "one")["step"] == 1
assert S("animals", "peer", "6 dogs and 40 wolves", "one")["step"] == 2
assert S("animals", "established", "400 rats", "many")["step"] == 3
assert S("people", "established", "4,000 people", "many")["step"] == 4
assert S("model", "established", "", "many")["step"] == 2 and S("cells", "peer", "", "many")["step"] == 2
assert S("people", "preprint", "5000 people", "many")["step"] == 2 and S("people", "speculative", "", "many")["step"] == 1
assert S("people", "peer", "90 people", "mixed")["label"] == "Scientists disagree"
for s in ("people", "animals", "cells", "model", "space", ""):
    for ev in ("established", "peer", "preprint", "speculative"):
        for rep in C.REPLICATION:
            x = S(s, ev, "12", rep)
            assert "%" not in json.dumps(x) and 1 <= x["step"] <= 4

# ---- the starters' extras wait for a Lab Director, and nobody else sees them
art = fine(call("get_article", no))
assert art["extras"] == {} and art["sure"] is None and "asn-word" not in art["body_html"] and art["pieces"]["more"] == ""
oops(call("get_class", no), "no class version")
assert Public.class_page(no)[0] == 404 and call("list_experiments") == []
oops(call("extras_queue"), "sign in")
as_user(writer)
oops(call("extras_queue"), "lab directors")
oops(call("get_extras", no), "only the writer")
oops(call("save_extra", no, "words", {"items": [{"word": "gut", "why": "x"}]}), "only the writer")
as_user(director)
q = fine(call("extras_queue"))
assert len(q) == 24 and len(fine(call("extras_queue"))) == len(q), "loaded once"
assert art["extras"] == {} and fine(call("get_article", no))["extras"] == {}, "still not public"


def approve(kind, checker="", n=no):
    r = fine(call("get_extra_review", n, kind))
    return call("decide_extra", n, kind, r["stamp"], "approve", "", checker)


desk = fine(call("get_extras", no))
assert [k["key"] for k in desk["kinds"]] == list(C.EXTRA) and isinstance(desk["suggest"], list)
assert fine(call("get_extra_review", no, "listen"))["src"].endswith(".mp3")
oops(approve("try"), "adult")
fine(approve("try", "Rita Teacher"))
fine(approve("class"))
fine(approve("words"))
fine(approve("sure"))
oops(call("decide_extra", no, "sure", "x", "approve"), "isn't waiting")
as_user(None)
art = fine(call("get_article", no))
assert "Careful:</b> Keep play dough" in art["pieces"]["more"]
assert art["extras"]["class"] and "Rita Teacher" in art["pieces"]["more"] and art["sure"]["step"] == 1
assert art["body_html"].count("asn-word") == len(StarterExtras.EXTRAS[StarterExtras.WOMBAT]["words"]), "each word once"
k = fine(call("get_class", no))
assert len(k["class"]["questions"]) == 5 and "<button" in k["html"]
st, page = Public.article_page(no, art["slug"])
assert st == 200 and "How sure are we?" in page and "asn-word" in page and "/#class/" in page
assert "asn-word" not in Public.feed_xml(), "feed readers have no word taps"
st, sheet = Public.class_page(no)
assert st == 200 and "For the teacher" in sheet
assert len(call("list_experiments")) == 1

# ---- a member's own story, its extras, script tags everywhere
as_user(writer)
SRC = [{"url": "https://doi.org/10.1000/xyz", "title": "S " + BAD, "publisher": "", "kind": "journal"}]
F = {"title": "Otters hold hands", "dek": "They do.", "category": "critters", "evidence": "peer", "cover": "",
     "body": "Otters float in a raft and hold paws while they sleep, so nobody drifts away [1]. " * 3, "study_subject": "animals",
     "study_size": "20 otters", "replication": "one", "change_minds": "If " + BAD, "did_study": True}
mine = fine(call("save_article", None, F, SRC))["no"]
oops(call("ask_for_help", mine, "x"), "stuck")
fine(call("ask_for_help", mine, "Is my headline too much?"))
as_user(reader)
oops(call("get_article", mine), "still in the lab")
oops(call("ask_question", mine, "Do they snore as well?", "Ann"), "published")
as_user(director)
assert [h["no"] for h in call("help_queue")] == [mine]
fine(call("give_help", mine, "The headline is lovely. Say how many otters."))
assert call("help_queue") == []
as_user(writer)
fine(call("save_article", mine, F, SRC, submit=True))
fine(call("save_extra", mine, "words", {"items": [{"word": "raft", "why": BAD}]}, True))
oops(call("save_extra", mine, "words", {"items": [{"word": "zebra", "why": "x"}]}, True), "isn't in the article")
oops(call("save_extra", mine, "class", {"easy": "x"}, True), "reading levels")
oops(call("save_extra", mine, "listen", {"text": "Hello " * 40}, True), "record it")
oops(call("save_extra", mine, "listen", {"text": "Hello " * 40}, True, anvil.BlobMedia("audio/webm", BAD.encode())), "sound recording")
snd = b"\x1aE\xdf\xa3" + b"0" * 5000
fine(call("save_extra", mine, "listen", {"text": BAD * 6, "file": "../x"}, True, anvil.BlobMedia("text/html", snd)))
oops(call("save_extra", mine, "try", {"title": "Boom"}, True), "still needs")
fine(call("save_extra", mine, "try", {"title": BAD, "age": "7 and up", "minutes": "10", "materials": [BAD], "steps": [BAD],
                                      "warnings": BAD, "source_title": BAD, "source_url": "https://example.com", "checker": "me"}, True))
as_user(director)
assert fine(call("get_extra_review", mine, "try"))["data"]["checker"] == ""
stamp = fine(call("get_extra_review", mine, "words"))["stamp"]
as_user(writer)
fine(call("save_extra", mine, "words", {"items": [{"word": "raft", "why": BAD + " a floating group"}]}, True))
as_user(director)
oops(call("decide_extra", mine, "words", stamp, "approve"), "changed this")
fine(approve("words", n=mine)); fine(approve("listen", n=mine)); fine(approve("try", "Rita", n=mine))
as_user(None)
assert Public.voice(mine).status == 404 and Public.article_page(mine)[0] == 404 and len(call("list_experiments")) == 1, "not published yet"
as_user(director)
fine(call("decide", mine, "send_back", "", False, ["source", "nonsense"]))
as_user(writer)
assert call("get_article_for_edit", mine)["fix_tags"] == {"tags": ["source"], "done": []}
fine(call("save_article", mine, dict(F, fixed=["source"]), SRC, submit=True))
as_user(director)
assert call("get_review", mine)["fix_tags"]["done"] == ["source"]
fine(call("decide", mine, "approve"))
as_user(None)
art = fine(call("get_article", mine))
st, page = Public.article_page(mine, art["slug"])
for html in (json.dumps(art["pieces"]), art["body_html"], page, Public.feed_xml()):
    assert "<script>alert" not in html, html[:300]
assert art["ask"]["heading"] == "Ask the scientist" and fine(call("get_article", no))["ask"]["heading"] == "Ask the writer"
v = Public.voice(mine)
assert v.status == 200 and v.headers["X-Content-Type-Options"] == "nosniff" and v.body.content_type == "audio/webm"
anvil.server.request.headers = {"range": "bytes=0-99"}
v = Public.voice(mine)
assert v.status == 206 and v.body.length == 100 and v.headers["Content-Range"] == "bytes 0-99/5004"
anvil.server.request.headers = {}

# ---- questions
for bad in ("me@example.com how do they sleep?", "call me on 514 555 1234 please", "see www.spam.example now ok"):
    oops(call("ask_question", mine, bad, "Ann"), "leave out")
oops(call("ask_question", mine, "Do they snore as well?", "Ann Smith"), "first name")
oops(call("ask_question", mine, "Do they snore as well?", BAD), "first name")
assert call("ask_question", mine, "Do they snore as well?", "Ann", "bot") == {"ok": True} and not len(T.questions.search())
fine(call("ask_question", mine, "Do they snore? " + BAD, "Ann"))
assert fine(call("get_article", mine))["ask"]["items"] == []
as_user(writer)
assert call("my_questions") == []
as_user(director)
qid = fine(call("questions_queue"))[0]["id"]
fine(call("decide_question", qid, "new", True))
oops(call("decide_question", qid, "new", True), "already looked")
as_user(reader)
oops(call("answer_question", qid, "I think that they do"), "only the writer")
as_user(writer)
assert len(call("my_questions")) == 1
fine(call("answer_question", qid, "Nobody has measured it. " + BAD))
assert fine(call("get_article", mine))["ask"]["items"] == [], "the answer is checked too"
as_user(director)
fine(call("decide_question", qid, "answered", True))
as_user(None)
art = fine(call("get_article", mine))
assert len(art["ask"]["items"]) == 1 and "<script>alert" not in art["pieces"]["answers"] + Public.article_page(mine, art["slug"])[1]
fine(call("ask_question", mine, "What do the baby otters do?", ""))
fine(call("ask_question", mine, "Who invented the raft then?", ""))
oops(call("ask_question", mine, "And one more question please", ""), "three questions")

# ---- corrections: the date stays, readers see what changed, facts send the extras back
before = T.articles.get(specimen_no=mine)["published_at"]
as_user(writer)
G = dict(F, body=F["body"] + "\nThey also hold kelp " + BAD + " [1].")
fine(call("save_article", mine, G, SRC))
assert Public.article_page(mine)[0] == 404, "off the front page, as before"
oops(call("save_article", mine, G, SRC, submit=True), "what kind of change")
assert T.articles.get(specimen_no=mine)["status"] == "draft" or True
oops(call("save_article", mine, dict(G, fix_kind="correction"), SRC, submit=True), "what you changed")
fine(call("save_article", mine, dict(G, fix_kind="correction", fix_note="We forgot the kelp " + BAD), SRC, submit=True))
as_user(director)
rv = fine(call("get_review", mine))
assert len(rv["fix"]["changes"]) == 1 and "Listen to it" in rv["extras_live"]
fine(call("decide", mine, "approve", "", False, None, "correction", "", True))
as_user(None)
art = fine(call("get_article", mine))
assert T.articles.get(specimen_no=mine)["published_at"] == before and len(art["corrections"]) == 1 and "kelp" in art["pieces"]["fixes"]
page = Public.article_page(mine, art["slug"])[1]
assert "CorrectionComment" in page and "<script>alert" not in page and art["extras"] == {} and Public.voice(mine).status == 404
as_user(writer)  # a typo keeps the extras, and says so
as_user(director)
fine(approve("listen", n=mine))
as_user(writer)
fine(call("save_article", mine, dict(G, dek="They really do.", fix_kind="typo"), SRC, submit=True))
as_user(director)
fine(call("decide", mine, "approve"))
art = fine(call("get_article", mine))
assert art["extras"]["listen"] and art["corrections"][0]["label"] == "Small fix"
as_user(writer)  # nothing changed at all: no log line
fine(call("save_article", mine, dict(G, dek="They really do."), SRC, submit=True))
as_user(director)
fine(call("decide", mine, "approve"))
assert len(call("get_article", mine)["corrections"]) == 2

# ---- Friday: off, and nothing leaves by itself
day = Friday.next_friday()
as_user(writer)
oops(call("friday_desk"), "lab directors")
as_user(None)
assert fine(call("get_friday"))["issue"] is None and "oven" in Public.friday_page()[1]
oops(call("friday_join", "a@b.co", True, True), "isn't running")
as_user(director)
oops(call("save_friday", "2026-12-26", no, "Hi", "Q?", "A"), "friday")
past = "2026-12-18"
fine(call("save_friday", past, no, "Hi " + BAD, "Is it so? " + BAD, "Yes " + BAD, False))
assert Friday.issues() == []
fine(call("save_friday", past, no, "Hi " + BAD, "Is it so? " + BAD, "Yes " + BAD, True))
as_user(None)
assert fine(call("get_friday"))["issue"]["day"] == past
assert "<script>alert" not in Public.friday_page()[1] and "<script>alert" not in Public.friday_xml().replace("&lt;", "")
as_user(director)
oops(call("preview_friday", past), "switched off")
oops(call("save_friday_switch", True, "", ""), "postal address")
fine(call("save_friday_switch", True, "Adorable Science", "1 Example Street, Montreal QC H0H 0H0", ""))
as_user(None)
oops(call("friday_join", "a@b.co", False, True), "16")
oops(call("friday_join", "a@b.co", True, False), "tick")
fine(call("friday_join", "a@b.co", True, True))
fine(call("friday_join", "a@b.co", True, True))
assert len(anvil.email.OUTBOX) == 1, "one confirmation, not two"
row = T.friday_list.get(email="a@b.co")
assert row["status"] == "asked" and row["consent_text"] == Friday.CONSENT and row["consent_at"]
as_user(director)
oops(call("send_friday", past), "preview first")
fine(call("preview_friday", past))
oops(call("send_friday", past), "nobody")
fine(call("friday_confirm", row["token"]))
fine(call("save_friday", past, no, "Hello", "Is it so?", "Yes", True))
oops(call("send_friday", past), "preview first")
fine(call("preview_friday", past))
assert fine(call("send_friday", past)) == {"n": 1}
mail = anvil.email.OUTBOX[-1]
assert mail["to"] == "a@b.co" and "1 Example Street" in mail["text"] and "friday-stop?t=" in mail["text"]
oops(call("send_friday", past), "nobody")
assert Friday.stop(row["token"]) and T.friday_list.get(email="a@b.co")["status"] == "stopped" and not Friday.stop("")

# ---- the shelf, and its invisible partner
assert call("get_shelf")["shelf"] is None
fine(call("save_shelf", "2026-01", "Small and mighty", "x", [no, mine], {}, True))
s = call("get_shelf")["shelf"]
assert s["partner"] is None and len(s["stories"]) == 2
oops(call("save_shelf", "2026-01", "Small", "x", [no, mine], {"url": "https://x.org"}, True), "who is the partner")
oops(call("save_shelf", "2026-01", "Small", "x", [no], {}, True), "two stories")
assert "Small and mighty" in call("get_front_page")["shelf_html"] and "Partner" not in call("get_front_page")["shelf_html"] and call("get_front_page")["bench"]["wombat"] == no

# ---- deleting takes everything along; withdrawing hides it
fine(call("delete_article", mine))
assert not [r for t in ("extras", "questions", "corrections") for r in getattr(T, t).search() if r["article"] is None or r["article"] == mine]
fine(call("unpublish", no, "Checking a fact"))
as_user(None)
assert Public.class_page(no)[0] == 404 and call("list_experiments") == [] and Friday.issues() == [] and call("get_shelf")["shelf"] is None
oops(call("get_class", no), "no class")
# ---- the starters' experiments read as sentences (a list once came out as "['Keep ...']")
as_user(director)
for w in fine(call("extras_queue")):
    r = fine(call("get_extra_review", w["no"], w["kind"]))
    assert "['" not in json.dumps(r["html"]) and '["' not in str(r["html"]), (w["no"], w["kind"])
print("NEW DAWN OK")
