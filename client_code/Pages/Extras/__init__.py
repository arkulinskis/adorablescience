from anvil import *
import anvil.js
from anvil.js import window

from ._anvil_designer import ExtrasTemplate
from ... import api, bits, router, state
from ...lab_config import EXTRA, REPLICATIONS, VOICE_SECONDS_MAX, sureness

AGES = ["3 and up", "5 and up", "7 and up", "9 and up", "12 and up"]


def _lines(text):
    return [line.strip() for line in (text or "").split("\n") if line.strip()]


class Extras(ExtrasTemplate):
    """The writer's extras for one story: the list (#extras/<no>) and the form of one kind (#extras/<no>/<kind>).
    Everything goes to a Lab Director before readers see it; the story itself stays on the page meanwhile."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.d = api.load("get_extras", args[0] if args else None)
        self.no = self.d["no"]
        self.kind = args[1] if len(args) > 1 and args[1] in EXTRA else ""
        self.words: list = []
        self.qa: list = []
        self.audio = None
        self.recording = False
        self.word_panel_ready = False
        d = self.dom_nodes
        bits.text(d["story"], "%s %s" % (self.d["cover"], self.d["title"]))
        d["story"].setAttribute("href", "#article/%d" % self.no)
        self.list_box.visible = not self.kind
        self.form_box.visible = bool(self.kind)
        if self.kind:
            self._open()
        else:
            self.page_title = "Extras"
            bits.text(d["back"], "← My lab")
            bits.text(d["sub"], "Pick one and make your story easier to use. Each goes to a Lab Director first. Your story stays on the page meanwhile.")
            self.kind_panel.items = [dict(k, no=self.no) for k in self.d["kinds"]]

    def _open(self):
        d = self.dom_nodes
        k = self.k = next(x for x in self.d["kinds"] if x["key"] == self.kind)
        v = k["data"]
        self.page_title = k["label"]
        bits.text(d["heading"], k["label"])
        bits.text(d["sub"], k["hint"])
        bits.text(d["back"], "← All extras")
        d["back"].setAttribute("href", "#extras/%d" % self.no)
        bits.show(d["note_box"], bool(k["note"]) and k["status"] == "sent_back")
        bits.text(d["note"], k["note"])
        self.down_button.visible = bool(k["live"])
        for name, box in (("sure", self.sure_box), ("words", self.words_box), ("class", self.class_box),
                          ("listen", self.listen_box), ("try", self.try_box)):
            box.visible = name == self.kind
        if self.kind == "sure":
            self.again_box.items = [(label, key) for key, label, _ in REPLICATIONS]
            self.size_box.text, self.minds_box.text = v.get("size") or "", v.get("change_minds") or ""
            self.again_box.selected_value = v.get("replication") or None
            self._sure()
        elif self.kind == "words":
            self.words = [dict(w) for w in v.get("items") or []] or [{}, {}]
            self.suggest_panel.add_event_handler("x-add", self._add_suggested)
            self._draw_words()
        elif self.kind == "class":
            self.easy_box.text, self.standard_box.text = v.get("easy") or "", v.get("standard") or ""
            self.act_title_box.text, self.act_text_box.text = v.get("activity_title") or "", v.get("activity_text") or ""
            have = [dict(q) for q in v.get("questions") or []]
            self.qa = have + [{} for _ in range(5 - len(have))]
            self.qa_panel.items = self._pairs(self.qa, ("q", "a"), ("Question", "Answer"))
        elif self.kind == "listen":
            self.listen_text_box.text = v.get("text") or ""
            if v.get("file"):
                self._play("_/theme/%s" % v["file"])
                bits.text(d["rec_state"], "Read by a computer voice. Record it yourself to replace it.")
            elif k["has_audio"]:
                bits.text(d["rec_state"], "There is a recording already. Record again to replace it.")
        else:
            self.age_box.items = AGES
            self.age_box.selected_value = v.get("age") or None
            for box, key in self._try_boxes():
                box.text = str(v.get(key) or "")
            self.materials_box.text = "\n".join(v.get("materials") or [])
            self.steps_box.text = "\n".join(v.get("steps") or [])

    def _try_boxes(self):
        return ((self.try_title_box, "title"), (self.minutes_box, "minutes"), (self.look_box, "look"), (self.why_box, "why"),
                (self.warnings_box, "warnings"), (self.src_title_box, "source_title"), (self.src_url_box, "source_url"))

    def _pairs(self, rows, keys, labels):
        for i, row in enumerate(rows):
            row.update(n=i + 1, keys=keys, labels=labels)
        return rows

    # ---------------------------------------------------------------- how sure
    @handle("size_box", "change")
    def size_box_change(self, **event_args):
        self._sure()

    @handle("again_box", "change")
    def again_box_change(self, **event_args):
        self._sure()

    def _sure(self):
        s = sureness(self.d.get("subject"), self.d.get("evidence"), self.size_box.text, self.again_box.selected_value)
        bits.text(self.dom_nodes["sure_line"], "Readers will see: %s. %s" % (s["label"], s["meaning"]) if s else "")

    # ---------------------------------------------------------------- words
    def _draw_words(self):
        self.word_panel.items = self._pairs(self.words, ("word", "why"), ("Word", "What it means"))
        have = [(w.get("word") or "").lower() for w in self.words]
        left = [w for w in self.d["suggest"] if w["word"].lower() not in have]
        self.suggest_panel.items = left
        self.suggest_box.visible = bool(left)

    @handle("add_word_button", "click")
    def add_word_button_click(self, **event_args):
        self.words.append({})
        self._draw_words()

    def _add_suggested(self, item, **event_args):
        self.words = [w for w in self.words if (w.get("word") or w.get("why"))] + [dict(item)]
        self._draw_words()

    # ---------------------------------------------------------------- recording
    def _play(self, url):
        player = self.dom_nodes["player"]
        player.setAttribute("src", url)
        bits.show(player, True)

    @handle("record_button", "click")
    def record_button_click(self, **event_args):
        rec, line = window.ASN.rec, self.dom_nodes["rec_state"]
        if self.recording:
            self.recording = False
            self.record_button.text = "Record again"
            blob = rec.stop()
            if blob is None:
                return
            self.audio = anvil.js.to_media(blob)
            self._play(window.ASN.blobUrl(blob))
            bits.text(line, "%d seconds. Listen to it, then send it." % rec.seconds())
            return
        if not rec.can():
            bits.text(line, "This browser can't record. Try another one, or your phone.")
            return
        r = rec.start(VOICE_SECONDS_MAX)
        if r != "ok":
            bits.text(line, "The microphone is blocked. Allow it next to the address, then press Record again." if r == "blocked"
                      else "No microphone found.")
            return
        self.recording = True
        self.record_button.text = "Stop"
        bits.text(line, "Recording. Three minutes at most.")

    @handle("", "hide")
    def form_hide(self, **event_args):
        if getattr(window, "ASN", None):
            window.ASN.rec.cancel()

    # ---------------------------------------------------------------- saving
    def _data(self):
        if self.kind == "sure":
            return {"size": self.size_box.text or "", "replication": self.again_box.selected_value or "", "change_minds": self.minds_box.text or ""}
        if self.kind == "words":
            return {"items": [{"word": w.get("word") or "", "why": w.get("why") or ""} for w in self.words]}
        if self.kind == "class":
            return {"easy": self.easy_box.text or "", "standard": self.standard_box.text or "", "activity_title": self.act_title_box.text or "",
                    "activity_text": self.act_text_box.text or "", "questions": [{"q": x.get("q") or "", "a": x.get("a") or ""} for x in self.qa]}
        if self.kind == "listen":
            return {"text": self.listen_text_box.text or ""}
        out = {key: str(box.text or "") for box, key in self._try_boxes()}
        out.update(age=self.age_box.selected_value or "", materials=_lines(self.materials_box.text), steps=_lines(self.steps_box.text))
        return out

    def _save(self, submit, button):
        if self.recording:
            state.toast("Press Stop first.", "error")
            return
        button.enabled = False
        try:
            r = state.call("save_extra", self.no, self.kind, self._data(), submit, self.audio)
        finally:
            button.enabled = True
        if r is not None:
            state.toast("Sent. A Lab Director will look at it." if submit else "Saved. Only you can see it.", "ok")
            router.go("extras", self.no)

    @handle("send_button", "click")
    def send_button_click(self, **event_args):
        self._save(True, self.send_button)

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        self._save(False, self.save_button)

    @handle("down_button", "click")
    def down_button_click(self, **event_args):
        if confirm("Readers won't see it any more. Your text stays here as a draft.", title="Take it off the page?",
                   buttons=[("Cancel", False), ("Take it off", True)], role="app-dialog"):
            if state.call("remove_extra", self.no, self.kind) is not None:
                router.go("extras", self.no)
