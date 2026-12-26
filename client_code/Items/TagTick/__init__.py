from anvil import *

from ._anvil_designer import TagTickTemplate
from ... import bits


class TagTick(TagTickTemplate):
    """One line of a lab report. item = {key, label, tip, on, show_tip}; ticking changes the page's own dict."""

    def __init__(self, **properties):
        super().__init__(**properties)
        x = self.item
        self.box.text, self.box.checked = x["label"], bool(x["on"])
        bits.show(self.dom_nodes["tip"], bool(x["show_tip"]))
        bits.text(self.dom_nodes["tip"], x["tip"])

    @handle("box", "change")
    def box_change(self, **event_args):
        self.item["on"] = bool(self.box.checked)
