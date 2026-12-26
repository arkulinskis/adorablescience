from anvil import *

from ._anvil_designer import QuestionRowTemplate
from ... import bits, state
from ...lab_config import ANSWER_MAX


class QuestionRow(QuestionRowTemplate):
    """A reader's question, or a writer's call for help. item = a server dict + mode:
    "answer" (the writer answers), "new" and "answered" (a Lab Director checks), "help" (a Lab Director helps).
    Raises x-reload when it's dealt with."""

    def __init__(self, **properties):
        super().__init__(**properties)
        x, d, mode = self.item, self.dom_nodes, self.item["mode"]
        self.no_button.visible = mode in ("new", "answered")
        self.write_box.visible = mode != "new"
        state.maxlength(self.text_box, ANSWER_MAX)
        if mode == "help":
            bits.text(d["meta"], "%s asks for help with %s %s" % (x["author"]["name"], x["cover"], x["title"]))
            bits.text(d["q"], x["help"])
            bits.text(d["write_label"], "Your advice")
            self.yes_button.text = "Send my advice"
            d["note"].className = "asn-links"
            bits.show(d["note"], True)
            d["note"].innerHTML = '<a href="#article/%d">Read the draft</a>' % x["no"]
            return
        bits.text(d["meta"], "%s asks about %s %s, %s" % (x["name"], x["cover"], x["title"], x["ago"]))
        bits.text(d["q"], x["text"])
        bits.show(d["answer"], mode == "answered")
        bits.text(d["answer"], "%s answers: %s" % (x["who"], x["answer"]))
        bits.show(d["note"], mode == "answer" and bool(x["note"]))
        bits.text(d["note"], "A Lab Director asks you to change it: %s" % x["note"])
        if mode == "answer":
            self.text_box.text = x["answer"]
            bits.text(d["write_label"], "Your answer")
            self.yes_button.text = "Send my answer"
        elif mode == "new":
            self.yes_button.text = "Fine, pass it to the writer"
            self.no_button.text = "Decline"
        else:
            bits.text(d["write_label"], "What to change (when you send it back)")
            self.yes_button.text = "Publish question and answer"
            self.no_button.text = "Send the answer back"

    def _done(self, r, message):
        if r is not None:
            state.toast(message, "ok")
            self.parent.raise_event("x-reload")

    @handle("yes_button", "click")
    def yes_button_click(self, **event_args):
        x, mode, text = self.item, self.item["mode"], self.text_box.text or ""
        if mode == "help":
            self._done(state.call("give_help", x["no"], text), "Sent. The writer sees it on the writing desk.")
        elif mode == "answer":
            r = state.call("answer_question", x["id"], text)
            self._done(r, "It's on the page." if r and r["status"] == "live" else "Sent. A Lab Director reads it first.")
        else:
            self._done(state.call("decide_question", x["id"], mode, True), "Passed on to the writer." if mode == "new" else "It's on the page.")

    @handle("no_button", "click")
    def no_button_click(self, **event_args):
        x, mode = self.item, self.item["mode"]
        self._done(state.call("decide_question", x["id"], mode, False, self.text_box.text or ""),
                   "Declined. Nobody sees it." if mode == "new" else "Back to the writer with your note.")
