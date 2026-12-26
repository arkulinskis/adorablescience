from anvil import *

from ._anvil_designer import ShelfPickTemplate


class ShelfPick(ShelfPickTemplate):
    """A story to tick for the shelf. item = {no, title, cover, on}; ticking changes the page's own dict."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.box.text = "%s %s" % (self.item["cover"], self.item["title"])
        self.box.checked = bool(self.item["on"])

    @handle("box", "change")
    def box_change(self, **event_args):
        self.item["on"] = bool(self.box.checked)
