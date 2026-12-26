# lab_config — shared constants. Pure Python: imported by client pages AND server modules.
import re

APP_NAME = "Adorable Science"
TAGLINE = "Fuzzy-hearted news from the frontiers of discovery"

# (key, label, emoji, tone) — tone picks the card colour in theme.css (.tone-<tone>)
CATEGORIES = [
    ("space", "Space", "🪐", "sky"),
    ("life", "Life Sciences", "🧬", "mint"),
    ("critters", "Critters", "🐾", "peach"),
    ("chem", "Chemistry", "⚗️", "lav"),
    ("physics", "Physics", "⚛️", "sky"),
    ("earth", "Earth & Climate", "🌋", "mint"),
    ("brain", "Mind & Brain", "🧠", "pink"),
    ("health", "Health", "🩺", "pink"),
    ("tech", "Tech & AI", "🤖", "butter"),
]
CATEGORY = {k: {"key": k, "label": l, "emoji": e, "tone": t} for k, l, e, t in CATEGORIES}

# How solid is the science behind the story?
EVIDENCE = [
    ("established", "Established science", "🧱"),
    ("peer", "Fresh peer-reviewed study", "📄"),
    ("preprint", "Preprint / early results", "🧪"),
    ("speculative", "Speculative & fun", "🦄"),
]
EVIDENCE_LEVEL = {k: {"key": k, "label": l, "emoji": e} for k, l, e in EVIDENCE}

SOURCE_KINDS = [
    ("journal", "Journal article", "📄"),
    ("preprint", "Preprint", "📝"),
    ("dataset", "Dataset", "📊"),
    ("agency", "Agency / institute", "🏛️"),
    ("news", "News report", "📰"),
    ("book", "Book", "📚"),
    ("video", "Video / talk", "🎥"),
    ("other", "Other", "🔗"),
]
SOURCE_KIND = {k: {"key": k, "label": l, "emoji": e} for k, l, e in SOURCE_KINDS}

# key -> (label, emoji, explanation)
STATUSES = {
    "draft": ("In the Petri dish", "🧫", "Draft. Only you can see it."),
    "pending": ("Under the microscope", "🔬", "Waiting for a Lab Director to review it."),
    "rejected": ("Needs more data", "🧪", "Sent back with reviewer notes. Revise and resubmit!"),
    "published": ("Published", "🚀", "Live on the front page."),
}
STATUS_ORDER = ["rejected", "draft", "pending", "published"]

AVATARS = ["🐹", "🐰", "🦊", "🐼", "🐨", "🐸", "🦉", "🐙", "🦔", "🐧", "🦦", "🐝", "🐱", "🐶", "🦄", "🐢", "🦥", "🐳"]
COVERS = ["🔭", "🧪", "🧬", "🪐", "🐙", "🦠", "🌋", "🧲", "🦕", "🐝", "🌱", "⚛️", "🧠", "🛰️", "🐧", "🍄", "💎", "🌊", "🦋", "🌌"]

FUN_ADJECTIVES = ["Curious", "Fluffy", "Quantum", "Sparkly", "Brave", "Gentle", "Fizzy", "Cosmic", "Nimble", "Cozy", "Dapper", "Stellar"]
FUN_ANIMALS = ["Quokka", "Axolotl", "Otter", "Tardigrade", "Pangolin", "Capybara", "Narwhal", "Hedgehog", "Red Panda", "Puffin", "Wombat", "Octopus"]

# True (and delightful) facts for the footer.
LAB_FACTS = [
    "Octopuses have three hearts and blue blood.",
    "Wombats produce cube-shaped poop.",
    "A day on Venus is longer than its year.",
    "Tardigrades have survived exposure to the vacuum of space.",
    "Bananas are slightly radioactive, thanks to potassium-40.",
    "There are more trees on Earth than stars in the Milky Way.",
    "Sea otters often hold paws while they sleep so they don't drift apart.",
    "Honeybees can be trained to recognise human faces.",
    "A teaspoon of neutron star would weigh around a billion tonnes.",
    "Axolotls can regrow limbs, parts of their heart, and even bits of their brain.",
    "Sloths can hold their breath longer than dolphins can.",
    "Your body contains roughly as many bacterial cells as human cells.",
]

# Study snapshot: who or what was studied? (key, choice label, emoji, reader phrase, early-stage, card chip)
# Early-stage results (animals, cells, models) are where hype lives: their cards get a chip and reviewers look for a
# "Hold your horses" caveat.
STUDY_SUBJECTS = [
    ("people", "People", "🧑", "Studied in people", False, ""),
    ("animals", "Animals", "🐭", "Studied in animals", True, "🐭 In animals"),
    ("cells", "Cells in a dish", "🧫", "Studied in cells in a dish", True, "🧫 In cells"),
    ("model", "Computer model", "💻", "A computer model", True, "💻 Model only"),
    ("space", "Space & sky", "🔭", "Observed in space & sky", False, ""),
    ("earth", "Earth & fossils", "🪨", "Studied in rocks, ice & fossils", False, ""),
    ("review", "Many studies combined", "📚", "Many studies combined", False, ""),
    ("other", "Something else", "🔍", "Something else was studied", False, ""),
]
STUDY_SUBJECT = {k: {"key": k, "label": l, "emoji": e, "phrase": p, "early": early, "chip": chip}
                 for k, l, e, p, early, chip in STUDY_SUBJECTS}
SIZE_MAX = 40
CAVEAT_MAX = 180
EARLY_EVIDENCE = ("preprint", "speculative")

# ---------- how sure are we? (New Dawn, Dec 2026) ----------
# Has anybody checked it again? (key, choice label, reader line)
REPLICATIONS = [
    ("one", "It rests on one study", "It rests on one study. Nobody else's check is linked here yet."),
    ("some", "Other studies found something similar", "Other studies found something similar."),
    ("many", "Many studies agree", "Many studies agree."),
    ("mixed", "Studies disagree", "Studies disagree about this."),
]
REPLICATION = {k: line for k, _, line in REPLICATIONS}
SURE_STEPS = [
    ("An early hint", "Interesting, but it could easily turn out differently."),
    ("A careful first look", "Done with care, and waiting for others to check it."),
    ("Several studies agree", "Different studies point the same way."),
    ("Widely agreed", "Many studies agree, and scientists build on it."),
]
CHANGE_MAX = 300
ABOUT = {
    "animals": "This is about animals. It doesn't tell us that people work the same way.",
    "cells": "This was seen in cells in a dish, not in a whole living body.",
    "model": "This comes from a computer model, not from watching the real thing.",
    "people": "This is about people like the ones who took part.",
}


def how_many(size):
    """The number of subjects in the writer's own words ('6 dogs and 4 wolves' -> 10), or None when there is none."""
    nums = [int(n.replace(",", "").replace(" ", "")) for n in re.findall(r"[0-9]{1,3}(?:[, ][0-9]{3})+|[0-9]+", size or "")]
    return sum(nums) if nums else None


def sureness(subject, evidence, size, replication):
    """How sure are we? A step from 1 to 4 in plain words, from the kind of study, how many were studied and whether
    anybody checked it again. No percentages. None until the writer has said whether it was checked again.
    Animals never reach the top step and cells or models never pass step 2: they can't score as if they were people."""
    if replication not in REPLICATION:
        return None
    s = STUDY_SUBJECT.get(subject or "")
    n = how_many(size)
    small = n is not None and n < 10 and subject in ("people", "animals")
    if evidence == "speculative" or replication == "mixed":
        step = 1
    elif evidence == "preprint":
        step = 1 if replication == "one" else 2
    elif replication == "one":
        step = 1 if small else 2
    elif replication == "some":
        step = 2 if small else 3
    else:
        step = 4
    if subject in ("cells", "model"):
        step = min(step, 2)
    elif subject == "animals":
        step = min(step, 3)
    label, meaning = SURE_STEPS[step - 1]
    if replication == "mixed":
        label, meaning = "Scientists disagree", "Different studies point different ways, so it's too early to say."
    why = []
    if evidence in EVIDENCE_LEVEL:
        why.append({"established": "The writer calls it established science.",
                    "peer": "Other scientists checked the study before it was published.",
                    "preprint": "The study hasn't been checked by other scientists yet.",
                    "speculative": "It's a playful idea more than a result."}[evidence])
    if s:
        why.append("%s." % s["phrase"])
    if n is not None:
        if subject in ("people", "animals"):
            crowd = ("That's very few, so chance can play tricks." if n < 10 else
                     "That's a small group." if n < 100 else "That's a good number.")
            why.append("How many: %s. %s" % (size.strip().rstrip("."), crowd))
        else:
            why.append("How many: %s." % size.strip().rstrip("."))
    elif subject in ("people", "animals"):
        why.append("The article doesn't say how many were studied.")
    why.append(REPLICATION[replication])
    return {"step": step, "steps": len(SURE_STEPS), "label": label, "meaning": meaning, "why": why,
            "about": ABOUT.get(subject or "", "")}


# ---------- extras: pieces that belong to an article and get their own review ----------
# (key, label, emoji, what it is)
EXTRA_KINDS = [
    ("sure", "How sure are we?", "📏", "How many were studied, whether anybody checked it again, and what would change your mind."),
    ("words", "Word taps", "👆", "Kind explanations for hard words. Readers tap the word."),
    ("class", "Class version", "🏫", "Two reading levels, five questions with answers, and one activity."),
    ("listen", "Listen to it", "🎧", "About two minutes of reading aloud, for younger readers and the car."),
    ("try", "Try this at home", "🧪", "One safe, cheap experiment. An adult has to check it before anybody sees it."),
]
EXTRA = {k: {"key": k, "label": l, "emoji": e, "hint": h} for k, l, e, h in EXTRA_KINDS}
EXTRA_STATUS = {"": "Not made yet", "draft": "Draft, only you can see it", "pending": "Waiting for a Lab Director",
                "approved": "Live", "sent_back": "Needs a change"}
VOICE_SECONDS_MAX = 180

# What did you change in a published article?
FIX_KINDS = [("typo", "Just a typo or wording", "Small fix"),
             ("correction", "Something was wrong", "Correction"),
             ("update", "There is something new to say", "Update")]
FIX_LABEL = {k: short for k, _, short in FIX_KINDS}
FIX_NOTE_MAX = 300

# The living specimens on the front page's lab bench, each tied to its starter story by title
BENCH = [
    ("wombat", "Why wombat poop comes out in cubes"),
    ("bear", "Water bears went to space and lived"),
    ("bee", "Bumblebees roll tiny balls just for fun"),
    ("dog", "Dogs grew a special muscle for puppy-dog eyes"),
    ("rat", "Rats giggle when tickled, and their brains show it"),
]

# What the bench says. Only things the published starter stories say themselves: a change there needs a change here.
# kind: (button, {state: line})
BENCH_ACTS = {
    "wombat": ("Nudge the wombat", {"rolled": "The ball rolls off, the cube stays put. That's one idea for why wombats leave cubes "
                                              "on rocks. The study itself found out how the corners form."}),
    "bear": ("Dry out the water bear", {"dry": "No water? It curls up into a dry tun and waits. Dried out like this, water bears "
                                               "rode through space for ten days.",
                                        "awake": "One drop, and it wakes up. Back from space, many went on to lay eggs that hatched."}),
    "bee": ("Let the bee play", {"rolled": "No food in that ball, and it rolls it anyway, again and again. Researchers say it "
                                           "ticks every box for play."}),
    "dog": ("Look at the dog", {"up": "There they go: the inner eyebrows. Dogs have a muscle for it that wolves mostly lack.",
                                  "down": "Relaxed again. Shelter dogs that raised their eyebrows more often found a home sooner."}),
    "rat": ("Tickle the rat", {"squeak": "It squeaks at around 50 kHz, far too high for us to hear without a bat detector."}),
}

# Lab report: what the reviewer can tick when an article goes back, each with a tip for the writer
FIX_TAGS = [
    ("source", "Link the original study", "Look for a DOI in the news story, or use Find the original study under Sources."),
    ("cite", "Cite sources in the text", "Put the cursor after a fact and press Cite on the source: it adds [1]."),
    ("who", "Say who was studied", "Fill in the study snapshot: people, animals, cells or a model, and how many."),
    ("hype", "Tone it down a notch", "Swap proves for suggests, and always for in this study. Would the researchers agree with your headline?"),
    ("horses", "Say what it doesn't mean", "One Hold your horses line. For example: nobody has tried this in people."),
    ("plain", "Explain the hard words", "If a ten-year-old would stop there, explain the word right away, or add it to Word taps."),
    ("credit", "Credit the researchers", "Name the lead author or the university the first time you mention the study."),
    ("short", "Tell a bit more", "How did they find out? One paragraph about the method makes a story much stronger."),
]
FIX_TAG = {k: {"key": k, "label": l, "tip": t} for k, l, t in FIX_TAGS}
QUESTION_MAX = 240
ANSWER_MAX = 900
ANSWERS_PER_ARTICLE = 3
HELP_MAX = 400

TITLE_MAX = 140
DEK_MAX = 280
BODY_MAX = 40000
BODY_MIN_SUBMIT = 80
SOURCES_MAX = 20
NOTE_MAX = 2000
BIO_MAX = 500

_URL_RE = re.compile(r"^https?://[A-Za-z0-9.-]+\.[A-Za-z]{2,}(:[0-9]+)?([/?#][^\s]*)?$")
_CITE_RE = re.compile(r"\[(\d{1,2})\](?!\()")
_DOI_RE = re.compile(r"10\.[0-9]{4,9}/[^\s\"<>?#&]+")
_SLUG_FROM = "àáâãäåāăąçćčďđèéêëēėęěìíîïīįıłñńňòóôõöøōőřśšşťùúûüūůűųýÿžźż"
_SLUG_TO = "a" * 9 + "c" * 3 + "d" * 2 + "e" * 8 + "i" * 7 + "l" + "n" * 3 + "o" * 8 + "r" + "s" * 3 + "t" + "u" * 8 + "y" * 2 + "z" * 3


def needs_caveat(subject, evidence):
    """Early-stage results (animals, cells, models, preprints, speculation) should say what they don't mean yet."""
    s = STUDY_SUBJECT.get(subject or "")
    return bool(s and s["early"]) or (evidence or "") in EARLY_EVIDENCE


def doi_of(text):
    """The DOI inside a doi.org link, a publisher link or a bare 'doi:10.xxxx/...' (or '' when there is none)."""
    m = _DOI_RE.search((text or "").strip())
    if not m:
        return ""
    doi = m.group(0)
    while doi and doi[-1] in ".,;:)]}'":
        doi = doi[:-1]
    return doi if len(doi) > 8 else ""


def slugify(title, limit=60):
    """'Why wombat poop comes out in cubes!' -> 'why-wombat-poop-comes-out-in-cubes' (ASCII, at most 60 characters)."""
    out = []
    for ch in (title or "").lower():
        i = _SLUG_FROM.find(ch)
        if i >= 0:
            ch = _SLUG_TO[i]
        elif ch == "ß":
            ch = "ss"
        elif ch == "æ":
            ch = "ae"
        elif ch == "œ":
            ch = "oe"
        if len(ch) > 1 or ("a" <= ch <= "z") or ("0" <= ch <= "9"):
            out.append(ch)
        elif out and out[-1] != "-":
            out.append("-")
    slug = "".join(out).strip("-")
    if len(slug) > limit:
        cut = slug[:limit]
        slug = cut.rsplit("-", 1)[0] if "-" in cut[limit // 2:] else cut
        slug = slug.strip("-")
    return slug or "story"


def is_url(s):
    return bool(s) and bool(_URL_RE.match(s.strip()))


def domain_of(url):
    url = (url or "").strip()
    if "://" in url:
        url = url.split("://", 1)[1]
    host = url.split("/", 1)[0].split("?", 1)[0].split("#", 1)[0]
    if host.lower().startswith("www."):
        host = host[4:]
    return host.lower()


def cited_numbers(body):
    """Which [n] citation markers appear in an article body."""
    return sorted(set(int(n) for n in _CITE_RE.findall(body or "")))


def citation_meter(n_sources, n_cited=0):
    """How well-sourced is this? -> dict(pct, label, emoji, tone, tip)."""
    m: dict
    if n_sources <= 0:
        m = dict(pct=6, label="Pure hypothesis", emoji="😿", tone="peach",
                 tip="No sources yet. Link the original study so readers can check your work.")
    elif n_sources == 1:
        m = dict(pct=38, label="Single specimen", emoji="🙂", tone="butter",
                 tip="A good start! A second, independent source makes a story much stronger.")
    elif n_sources == 2:
        m = dict(pct=70, label="Corroborated", emoji="😺", tone="sky",
                 tip="Nice. One more source unlocks the Peer-purr-viewed gold star.")
    else:
        m = dict(pct=100, label="Peer-purr-viewed", emoji="😻", tone="mint",
                 tip="Beautifully sourced. Reviewers love this.")
    if n_sources > 0 and n_cited < n_sources:
        m["tip"] += " Tip: type [1], [2]… in your text to cite each source inline."
    return m
