from anvil import *

from ._anvil_designer import TryRowTemplate
from ... import bits


class TryRow(TryRowTemplate):
    """One experiment. item = an approved "try" extra + no, story, html (Pieces.try_html, escaped by the server)."""

    def __init__(self, **properties):
        super().__init__(**properties)
        x, d = self.item, self.dom_nodes
        d["body"].innerHTML = x["html"]
        box = d["body"].querySelector("details")
        if box:
            box.removeAttribute("id")  # several on one page
        bits.text(d["story"], "The story behind it: %s" % x["story"])
        d["story"].setAttribute("href", "#article/%d" % x["no"])
