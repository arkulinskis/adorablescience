from anvil import *
from anvil.js import window

from ._anvil_designer import DeskExtrasTemplate
from ... import api, bits, router, state
from ...lab_config import NOTE_MAX


class DeskExtras(DeskExtrasTemplate):
    """#desk/extras: what waits; #desk/extras/<no>/<kind>: exactly what readers would get, then approve or send back.
    The server refuses a decision about a version that has changed since (stamp)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        one = len(args) > 1
        self.list_box.visible, self.one_box.visible = not one, one
        if one:
            self._one(args[0], args[1])
        else:
            rows = api.load("extras_queue")
            self.row_panel.items = rows
            bits.text(self.dom_nodes["count"], "%s waiting. Read each one next to its story and sources." % bits.plural(len(rows), "extra")
                      if rows else "All caught up. No extras are waiting.")

    def _one(self, no, kind):
        x = self.x = api.load("get_extra_review", no, kind)
        d = self.dom_nodes
        bits.text(d["title"], "%s %s: %s" % (x["emoji"], x["label"], x["title"]))
        bits.text(d["who"], "From %s.%s" % (x["who"], "" if x["article_status"] == "published" else " The story itself isn't published yet, so this stays invisible until it is."))
        d["story"].setAttribute("href", "#article/%d" % x["no"])
        d["body"].innerHTML = x["html"]  # safe: escaped by the server (Pieces.py)
        window.ASN.openAll(d["body"])
        url = x.get("src") or (x["audio"].url if x.get("audio") is not None else "")
        bits.show(d["player"], bool(url))
        if url:
            d["player"].setAttribute("src", url)
        self.decide_box.visible = x["status"] == "pending"
        self.checker_box.visible = kind == "try"
        state.maxlength(self.note_box, NOTE_MAX)

    def _decide(self, decision, button):
        button.enabled = False
        try:
            r = state.call("decide_extra", self.x["no"], self.x["kind"], self.x["stamp"], decision, self.note_box.text or "",
                           self.checker_box_text.text or "")
        finally:
            button.enabled = True
        if r is not None:
            state.toast("Approved." if decision == "approve" else "Sent back with your note.", "ok")
            state.set_me(state.call("get_me"))
            router.go("desk", "extras")

    @handle("approve_button", "click")
    def approve_button_click(self, **event_args):
        self._decide("approve", self.approve_button)

    @handle("back_button", "click")
    def back_button_click(self, **event_args):
        self._decide("send_back", self.back_button)
