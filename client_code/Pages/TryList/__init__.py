from anvil import *

from ._anvil_designer import TryListTemplate
from ... import api


class TryList(TryListTemplate):
    """Every approved experiment (#try), each with its story."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        items = api.load("list_experiments")
        self.panel.items = items
        self.empty_box.visible = not items
