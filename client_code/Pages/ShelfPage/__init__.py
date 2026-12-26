from anvil import *

from ._anvil_designer import ShelfPageTemplate
from ... import api


class ShelfPage(ShelfPageTemplate):
    """This month's shelf on a page of its own (#shelf). HTML from the server (Pieces.shelf_html, escaped there)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        r = api.load("get_shelf")
        self.dom_nodes["body"].innerHTML = r["html"]
        self.empty_box.visible = not r["shelf"]
