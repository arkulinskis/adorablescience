from anvil import *

from ._anvil_designer import PairRowTemplate
from ... import bits


class PairRow(PairRowTemplate):
    """Two boxes side by side. item = {n, keys: (first, second), labels: (first, second), <first>, <second>}: typing
    updates the page's own dict, so nothing has to be collected."""

    def __init__(self, **properties):
        super().__init__(**properties)
        x, d = self.item, self.dom_nodes
        bits.text(d["a_label"], "%s %d" % (x["labels"][0], x["n"]))
        bits.text(d["b_label"], x["labels"][1])
        self.a_box.text, self.b_box.text = x.get(x["keys"][0]) or "", x.get(x["keys"][1]) or ""

    @handle("a_box", "change")
    def a_box_change(self, **event_args):
        self.item[self.item["keys"][0]] = self.a_box.text or ""

    @handle("b_box", "change")
    def b_box_change(self, **event_args):
        self.item[self.item["keys"][1]] = self.b_box.text or ""
