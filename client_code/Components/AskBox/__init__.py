from anvil import *

from ._anvil_designer import AskBoxTemplate
from ... import bits, state
from ...lab_config import QUESTION_MAX


class AskBox(AskBoxTemplate):
    """Readers' questions under a story. show(a) with the server's full_article dict; hidden for unpublished ones."""

    def __init__(self, **properties):
        self.no = None
        super().__init__(**properties)
        state.maxlength(self.text_box, QUESTION_MAX)
        state.maxlength(self.name_box, 20)
        state.set_control_attr(self.name_box, "autocomplete", "off")
        state.set_control_attr(self.trap_box, "tabindex", "-1")
        state.set_control_attr(self.trap_box, "autocomplete", "off")

    def show(self, a):
        ask, d = a.get("ask"), self.dom_nodes
        self.visible = bool(ask)
        if not ask:
            return
        self.no = a["no"]
        n = len(ask["items"])
        bits.text(d["heading"], ask["heading"])
        bits.text(d["count"], "%d answered" % n if n else "")
        d["answers"].innerHTML = a["pieces"]["answers"]  # safe: escaped by the server (Pieces.py)
        bits.text(d["hint"], "%s did this study. What would you like to know?" % ask["writer"] if ask["did_study"] else
                  "%s wrote this story and read the study, but didn't do it. Up to three questions get an answer here." % ask["writer"])
        self.form_box.visible = not ask["full"]

    @handle("ask_button", "click")
    def ask_button_click(self, **event_args):
        self.ask_button.enabled = False
        try:
            r = state.call("ask_question", self.no, self.text_box.text or "", self.name_box.text or "", self.trap_box.text or "")
        finally:
            self.ask_button.enabled = True
        if r is not None:
            self.form_box.visible = False
            bits.show(self.dom_nodes["done"], True)
