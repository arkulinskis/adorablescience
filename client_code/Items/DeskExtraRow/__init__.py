from anvil import *

from ._anvil_designer import DeskExtraRowTemplate
from ... import bits


class DeskExtraRow(DeskExtraRowTemplate):
    """One extra waiting for a Lab Director. item = a server extras_queue row."""

    def __init__(self, **properties):
        super().__init__(**properties)
        x, d = self.item, self.dom_nodes
        bits.text(d["link"], "%s %s" % (x["emoji"], x["label"]))
        d["link"].setAttribute("href", "#desk/extras/%d/%s" % (x["no"], x["kind"]))
        bits.text(d["meta"], "%s %s, by %s, %s" % (x["cover"], x["title"], x["who"], x["ago"]))
