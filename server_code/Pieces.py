# Pieces: the approved extras of a story as HTML, made once and used twice: in the app (Components/ArticleView,
# Pages/ClassVersion...) and on the server's own pages (/a/<no>, /class/<no>). Everything typed by people is escaped here.
# Look: theme/assets/asn.css. Behaviour (word taps, opening, reading levels): theme/assets/asn.js.
import html

from . import lab_config as C
from . import Render

e = lambda s: html.escape(str(s if s is not None else ""))


def _more(key, summary, inner, is_open=False):
    return ('<details class="asn-more" id="asn-%s"%s><summary>%s</summary><div class="asn-in">%s</div></details>'
            % (key, " open" if is_open else "", summary, inner))


def meter(sure):
    """Four little beakers, filled up to the step. The words carry the meaning, the picture repeats it."""
    cups = "".join('<i class="asn-cup%s"></i>' % (" on" if i < sure["step"] else "") for i in range(sure["steps"]))
    return '<span class="asn-cups" aria-hidden="true">%s</span>' % cups


def sure_html(sure, change_minds):
    if not sure:
        return ""
    why = "".join("<li>%s</li>" % e(w) for w in sure["why"])
    about = "<li>%s</li>" % e(sure["about"]) if sure["about"] else ""
    minds = ("<p><b>What would change our minds?</b> %s</p>" % e(change_minds)) if change_minds else ""
    scale = "".join('<li%s>%s</li>' % (' class="on" aria-current="true"' if i + 1 == sure["step"] else "", e(label))
                    for i, (label, _) in enumerate(C.SURE_STEPS))
    return _more("sure", 'How sure are we? <b>%s</b> %s' % (e(sure["label"]), meter(sure)),
                 '<p class="asn-lead">%s</p><ul>%s%s</ul>%s<p class="asn-quiet">Our scale, from shaky to solid:</p><ol class="asn-scale">%s</ol>'
                 % (e(sure["meaning"]), why, about, minds, scale))


def listen_html(listen):
    if not listen:
        return ""
    mins = max(1, int(round((listen.get("seconds") or 0) / 60.0))) if listen.get("seconds") else 0
    text = "".join("<p>%s</p>" % e(" ".join(p.split())) for p in (listen["text"] or "").split("\n\n") if p.strip())
    who = '<p class="asn-quiet">%s</p>' % e(listen["voice"] + ".") if listen.get("voice") else ""
    return _more("listen", "Listen to it%s" % (" <b>%d min</b>" % mins if mins else ""),
                 '<audio controls preload="none" src="%s"></audio>%s<details class="asn-read"><summary>Read along</summary>%s</details>'
                 % (e(listen["src"]), who, text))


def try_html(x, link=True):
    if not x:
        return ""
    things = "".join("<li>%s</li>" % e(m) for m in x.get("materials") or [])
    steps = "".join("<li>%s</li>" % e(s) for s in x.get("steps") or [])
    src = ('<p class="asn-quiet">From <a href="%s" target="_blank" rel="noopener nofollow">%s</a>. Checked by %s.</p>'
           % (e(x["source_url"]), e(x["source_title"]), e(x["checker"]))) if C.is_url(x.get("source_url") or "") else ""
    return _more("try", "Try this at home <b>%s</b>" % e(x["title"]),
                 '<p class="asn-lead">Age %s · %d minutes · an adult joins in</p><p class="asn-warn"><b>Careful:</b> %s</p>'
                 '<h4>You need</h4><ul>%s</ul><h4>Do this</h4><ol>%s</ol>%s%s%s'
                 % (e(x["age"]), int(x["minutes"] or 0), e(x["warnings"]), things, steps,
                    "<p><b>Look for:</b> %s</p>" % e(x["look"]) if x.get("look") else "",
                    "<details class=\"asn-read\"><summary>Why does it work?</summary><p>%s</p></details>" % e(x["why"]) if x.get("why") else "",
                    src))


def answers_html(ask):
    """The answered questions only; the form to ask is the app's own."""
    if not ask or not ask["items"]:
        return ""
    return "".join('<div class="asn-qa"><p class="asn-q"><b>%s asks:</b> %s</p><p>%s</p><p class="asn-quiet">%s, %s</p></div>'
                   % (e(i["name"]), e(i["q"]), "<br>".join(e(l) for l in i["a"].split("\n") if l.strip()), e(ask["writer"]), e(i["date"]))
                   for i in ask["items"])


def diff_html(items):
    return "".join('<div class="asn-diff"><b>%s</b><p><span>Before</span> <del>%s</del></p><p><span>After</span> <ins>%s</ins></p></div>'
                   % (e(d["what"]), e(d["before"]).replace("\n", "<br>") or "(nothing)", e(d["after"]).replace("\n", "<br>") or "(taken out)")
                   for d in items)


def corrections_html(log):
    if not log:
        return ""
    out = []
    for c in log:
        diff = diff_html(c["items"])
        out.append('<li><p><b>%s, <time datetime="%s">%s</time>.</b> %s</p>%s</li>'
                   % (e(c["label"]), e(c["iso"]), e(c["date"]), e(c["note"]),
                      '<details class="asn-read"><summary>What it said before</summary>%s</details>' % diff if diff else ""))
    return _more("fixes", "What we changed <b>%s</b>" % e("%d time%s" % (len(log), "" if len(log) == 1 else "s")),
                 '<ul class="asn-log">%s</ul>' % "".join(out))


def links_html(no, extras, sure, corrections, asked):
    """One quiet line under the byline: only what this story really has."""
    out = []
    if extras.get("listen"):
        out.append('<a href="#asn-listen" data-asn-open="listen">Listen</a>')
    if extras.get("class"):
        out.append('<a href="/#class/%d">Class version</a>' % no)
    if extras.get("try"):
        out.append('<a href="#asn-try" data-asn-open="try">Try it at home</a>')
    if sure:
        out.append('<a href="#asn-sure" data-asn-open="sure">How sure are we?</a>')
    real = [c for c in corrections or [] if c["kind"] != "typo"]
    if real:
        out.append('<a href="#asn-fixes" data-asn-open="fixes">%s %s</a>' % ("Corrected" if real[0]["kind"] == "correction" else "Updated", e(real[0]["date"])))
    return '<p class="asn-links">%s</p>' % "".join(out) if out else ""


def level_html(paras, words):
    """A class text: paragraphs with the story's tappable words."""
    left = [dict(w) for w in words or []]
    return "".join("<p>%s</p>" % Render.inline(p, [], left) for p in paras)


def class_html(d, answers=True):
    """The class version on screen: two levels to switch between, the questions, the activity."""
    k, w = d["class"], d["words"]
    qs = "".join("<li><p>%s</p>%s</li>" % (e(q["q"]), "<details class=\"asn-read\"><summary>Answer</summary><p>%s</p></details>" % e(q["a"]) if answers else "")
                 for q in k["questions"])
    horses = '<p class="asn-warn"><b>Hold your horses:</b> %s</p>' % e(d["caveat"]) if d.get("caveat") else ""
    return ('<div class="asn-class" data-asn-level="easy"><div class="asn-switch" role="group" aria-label="Reading level">'
            '<button type="button" data-asn-set="easy" aria-pressed="true">Easier</button>'
            '<button type="button" data-asn-set="standard" aria-pressed="false">Middle school</button></div>'
            '<div class="asn-text" data-asn-is="easy">%s</div><div class="asn-text" data-asn-is="standard" hidden>%s</div>%s'
            '<h2>Five questions</h2><ol class="asn-qs">%s</ol><h2>%s</h2>%s</div>'
            % (level_html(k["easy"], w), level_html(k["standard"], w), horses, qs,
               e(k["activity_title"]), "".join("<p>%s</p>" % e(p) for p in k["activity"])))


def sheet_html(d, url):
    """The printable: one page per reading level, then the teacher's page with the answers."""
    k = d["class"]
    lines = '<span class="asn-line"></span>' * 2
    out = []
    for key, label in (("easy", "Easier"), ("standard", "Middle school")):
        out.append('<section class="asn-sheet" data-sheet="%s"><p class="asn-name">Name <span></span> Date <span></span></p><h1>%s %s</h1>%s'
                   '<h2>Your turn</h2><ol>%s</ol><p class="asn-quiet">%s · adorablescience.com · %s</p></section>'
                   % (key, e(d["cover"]), e(d["title"]), "".join("<p>%s</p>" % Render.inline(p, []) for p in k[key]),
                      "".join("<li>%s%s</li>" % (e(q["q"]), lines) for q in k["questions"]), label, e(url)))
    words = "".join("<li><b>%s</b>: %s</li>" % (e(w["word"]), e(w["why"])) for w in d["words"])
    out.append('<section class="asn-sheet" data-sheet="teacher"><h1>For the teacher</h1><h2>Answers</h2><ol>%s</ol><h2>%s</h2>%s%s'
               '<p>The full story, with its sources: %s</p></section>'
               % ("".join("<li>%s<br><b>%s</b></li>" % (e(q["q"]), e(q["a"])) for q in k["questions"]), e(k["activity_title"]),
                  "".join("<p>%s</p>" % e(p) for p in k["activity"]), "<h2>Words</h2><ul>%s</ul>" % words if words else "", e(url)))
    return "".join(out)


def shelf_html(s):
    """The shelf: stories standing on a plank. The partner line exists only when a Lab Director filled one in."""
    if not s:
        return ""
    books = "".join('<a class="asn-book" href="/#article/%d"><span aria-hidden="true">%s</span><b>%s</b></a>'
                    % (c["no"], e(c["cover"]), e(c["title"])) for c in s["stories"])
    p = s["partner"]
    partner = ""
    if p:
        name = '<a href="%s" target="_blank" rel="noopener sponsored nofollow">%s</a>' % (e(p["url"]), e(p["name"])) if C.is_url(p["url"]) else e(p["name"])
        partner = '<p class="asn-partner"><i>Partner</i> <b>%s</b> <span>%s</span></p>' % (name, e(p["text"]))
    return ('<section class="asn-shelf"><div class="asn-shelf-head"><h2>%s</h2><p>%s</p></div>'
            '<div class="asn-plank" tabindex="0" role="group" aria-label="Stories on this shelf">%s</div>%s</section>'
            % (e(s["title"]), e(s["intro"] or "The shelf for %s" % s["nice"]), books, partner))


def friday_html(i, story, page):
    """One Friday: hello, picture, story, Fact or fluff. story and page are addresses."""
    c = i["article"]
    return ("""<article class="asn-friday"><p class="asn-quiet">%s</p><p class="asn-hello">%s</p>
<div class="asn-pic" aria-hidden="true">%s</div><h1 class="title"><a href="%s">%s</a></h1><p class="dek">%s</p>%s
<div class="asn-fluff"><p><b>Fact or fluff?</b> %s</p><details class="asn-read"><summary>Show the answer</summary><p>%s</p></details></div>
<p class="asn-quiet asn-noprint">Print it for the fridge, or forward this address: <span class="as-break">%s</span></p>
<p class="cta as-row asn-noprint"><a class="btn btn-primary as-btn as-btn-primary" href="%s">Read the whole story</a><button class="btn as-btn" type="button" data-asn-print>Print</button></p></article>""" % (
        e(i["nice"]), e(i["intro"]), e(c["cover"]), e(story), e(c["title"]), e(c["dek"]),
        '<p class="asn-warn"><b>Hold your horses:</b> %s</p>' % e(i["caveat"]) if i["caveat"] else "",
        e(i["question"]), e(i["answer"]), e(page), e(story)))
