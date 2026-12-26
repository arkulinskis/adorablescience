from anvil import *
from anvil.js import window

from ._anvil_designer import FirstStoryTemplate
from ... import bits, router, state
from ...lab_config import CATEGORIES, DEK_MAX, REPLICATIONS, STUDY_SUBJECTS, TITLE_MAX, doi_of

STEPS = [
    ("Which study made you go aww?", "Start with the real thing: the paper the news is about. We'll look it up for you."),
    ("Who was in it?", "In mice and in people are very different stories. Readers want to know right away."),
    ("Tell it to a friend", "Two or three sentences each. Write it the way you'd say it out loud."),
    ("The fun part, and the honest part", "Why does it matter to you? And where should readers slow down?"),
    ("Give it a name", "A good headline promises exactly what the study found, and not a bit more."),
]
KEY = "first-story"


class FirstStory(FirstStoryTemplate):
    """Write your first article, step by step (#first). Five short questions become a draft in the normal writing desk
    (server save_article), with the source filled in and cited; a Lab Director can be asked to help. Nothing is sent
    anywhere before the last step, and nothing is ever published from here."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.step = 0
        self.source: dict = {}
        self.subject_box.items = [("%s %s" % (subj[2], subj[1]), subj[0]) for subj in STUDY_SUBJECTS]
        self.again_box.items = [(label, key) for key, label, _ in REPLICATIONS]
        self.cat_box.items = [("%s %s" % (emoji, label), key) for key, label, emoji, _ in CATEGORIES]
        state.maxlength(self.title_box, TITLE_MAX)
        self.study_panel.add_event_handler("x-use", self._use)
        self._restore()
        self._draw()

    def _boxes(self):
        return {"size": self.size_box, "found": self.found_box, "how": self.how_box, "smile": self.smile_box, "horses": self.horses_box,
                "title": self.title_box, "help": self.help_text}

    def _picks(self):
        return {"subject": self.subject_box, "again": self.again_box, "cat": self.cat_box}

    def _keep(self):
        v = {key: box.text or "" for key, box in self._boxes().items()}
        v.update({key: box.selected_value or "" for key, box in self._picks().items()})
        v["source"], v["step"] = self.source, self.step
        state.store_set(KEY, window.JSON.stringify(v))

    def _restore(self):
        text = state.store_get(KEY)
        if not text:
            return
        v = dict(window.JSON.parse(text))
        for key, box in self._boxes().items():
            box.text = v.get(key) or ""
        for key, box in self._picks().items():
            box.selected_value = v.get(key) or None
        self.source = dict(v.get("source") or {})
        self.step = int(v.get("step") or 0) if self.source else 0

    def _draw(self):
        d = self.dom_nodes
        bits.text(d["title"], STEPS[self.step][0])
        bits.text(d["text"], STEPS[self.step][1])
        for i, box in enumerate((self.s1, self.s2, self.s3, self.s4, self.s5)):
            box.visible = i == self.step
        window.ASN.steps(d["steps"], self.step)
        self.help_note.visible = bool(self.help_box.checked)
        self.back_button.visible = self.step > 0
        self.next_button.text = "Make my draft" if self.step == 4 else "Next"
        bits.show(d["problem"], False)
        if self.step == 0 and self.source:
            bits.text(d["find_msg"], "Your study: %s" % self.source["title"])

    def _problem(self):
        if self.step == 0 and not self.source:
            return "Find the study first, or paste its link."
        if self.step == 1 and not self.subject_box.selected_value:
            return "Pick who or what was studied."
        if self.step == 2 and (len(self.found_box.text or "") < 20 or len(self.how_box.text or "") < 20):
            return "Write at least a sentence for both."
        if self.step == 4 and len((self.title_box.text or "").strip()) < 4:
            return "Give it a headline."
        if self.step == 4 and self.help_box.checked and len((self.help_text.text or "").strip()) < 8:
            return "Write in one sentence what you're stuck on."
        return ""

    # ---------------------------------------------------------------- the study
    @handle("find_button", "click")
    def find_button_click(self, **event_args):
        words, msg = (self.find_box.text or "").strip(), self.dom_nodes["find_msg"]
        if len(words) < 8:
            bits.text(msg, "Type a few more words, or paste the link.")
            return
        self.find_button.enabled = False
        bits.text(msg, "Looking in Crossref, the library of papers…")
        try:
            r = state.call("lookup_doi", words) if doi_of(words) else state.call("find_study", words)
        finally:
            self.find_button.enabled = True
        if r is None:
            bits.text(msg, "")
        elif r.get("url"):
            self._use(r)
        elif r.get("items"):
            bits.text(msg, "Which one is it?")
            self.study_panel.items = [dict(w, used=False) for w in r["items"]]
        elif words.startswith("https://"):
            self._use({"url": words, "title": "", "publisher": "", "kind": "other"})
        else:
            bits.text(msg, "Nothing found. Paste the link to the study instead: it should start with https://")

    @handle("find_box", "pressed_enter")
    def find_box_pressed_enter(self, **event_args):
        self.find_button_click()

    def _use(self, work, **event_args):
        self.source = {"url": work["url"], "title": work.get("title") or work["url"], "publisher": work.get("publisher") or "",
                       "kind": work["kind"] if work.get("kind") in ("journal", "preprint", "agency", "news") else "other"}
        self.study_panel.items = []
        bits.show(self.dom_nodes["problem"], False)
        bits.text(self.dom_nodes["find_msg"], "Your study: %s" % self.source["title"])
        if work.get("flag") == "retracted":
            bits.text(self.dom_nodes["find_msg"], "Careful: this paper was retracted. Pick another one, unless that is your story.")
        self._keep()

    # ---------------------------------------------------------------- steps
    @handle("help_box", "change")
    def help_box_change(self, **event_args):
        self.help_note.visible = bool(self.help_box.checked)

    @handle("back_button", "click")
    def back_button_click(self, **event_args):
        self.step -= 1
        self._keep()
        self._draw()

    @handle("next_button", "click")
    def next_button_click(self, **event_args):
        wrong = self._problem()
        if wrong:
            bits.text(self.dom_nodes["problem"], wrong)
            bits.show(self.dom_nodes["problem"], True)
            return
        self._keep()
        if self.step < 4:
            self.step += 1
            self._keep()
            self._draw()
            window.scrollTo(0, 0)
            return
        self._make()

    def _make(self):
        found, how, smile = [(box.text or "").strip() for box in (self.found_box, self.how_box, self.smile_box)]
        body = "%s [1]\n\n## How they found out\n%s [1]" % (found, how)
        if smile:
            body += "\n\n## Why it made me smile\n%s" % smile
        fields = {"title": self.title_box.text or "", "dek": found[:DEK_MAX], "body": body, "category": self.cat_box.selected_value or "",
                  "evidence": "preprint" if self.source.get("kind") == "preprint" else "",
                  "cover": "", "study_subject": self.subject_box.selected_value or "", "study_size": self.size_box.text or "",
                  "caveat": self.horses_box.text or "", "replication": self.again_box.selected_value or ""}
        self.next_button.enabled = False
        try:
            r = state.call("save_article", None, fields, [self.source])
            if r is None:
                return
            if self.help_box.checked:
                state.call("ask_for_help", r["no"], self.help_text.text or "")
        finally:
            self.next_button.enabled = True
        state.store_set(KEY, "")
        state.toast("Your draft is ready. Read it once more, then submit it.", "ok")
        router.go("write", r["no"])
