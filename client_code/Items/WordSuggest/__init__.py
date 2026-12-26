from anvil import *

from ._anvil_designer import WordSuggestTemplate
from ... import bits, state


class WordSuggest(WordSuggestTemplate):
    """A glossary word found in the story. item = {word, why}. Raises x-add on the panel."""

    def __init__(self, **properties):
        super().__init__(**properties)
        bits.text(self.dom_nodes["word"], self.item["word"])
        bits.text(self.dom_nodes["why"], self.item["why"])
        state.set_control_attr(self.add_button, "aria-label", "Add %s" % self.item["word"])

    @handle("add_button", "click")
    def add_button_click(self, **event_args):
        self.parent.raise_event("x-add", item=self.item)
