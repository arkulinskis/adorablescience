from anvil import *

from ._anvil_designer import ExtraRowTemplate
from ... import bits


class ExtraRow(ExtraRowTemplate):
    """One kind of extra on the writer's list (#extras/<no>). item = the server's desk dict (Extras._desk) + no."""

    def __init__(self, **properties):
        super().__init__(**properties)
        x, d = self.item, self.dom_nodes
        bits.text(d["emoji"], x["emoji"])
        bits.text(d["link"], x["label"])
        d["link"].setAttribute("href", "#extras/%d/%s" % (x["no"], x["key"]))
        bits.text(d["hint"], x["hint"])
        both = x["live"] and x["status"] != "approved"
        bits.text(d["state"], x["status_label"] + (" (the approved one stays on the page)" if both else ""))
        d["state"].classList.toggle("live", x["status"] == "approved")
        bits.show(d["note"], bool(x["note"]) and x["status"] == "sent_back")
        bits.text(d["note"], x["note"])
