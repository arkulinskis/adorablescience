from anvil import *
from anvil.js import window

from ._anvil_designer import FridayNewsTemplate
from ... import api, bits, state


class FridayNews(FridayNewsTemplate):
    """Friday good news (#friday, #friday/<day>): one story, one picture, one question. #friday-ok/<token> confirms the
    email sign-up first. The sign-up shows only while a Lab Director has the mailing switched on."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        d = self.dom_nodes
        day = args[0] if args else None
        if day == "friday-ok":
            api.load("friday_confirm", args[1] if len(args) > 1 else "")
            bits.show(d["yes"], True)
            day = None
        r = api.load("get_friday", day)
        d["body"].innerHTML = r["html"]  # safe: escaped by the server (Pieces.friday_html)
        self.empty_box.visible = not r["issue"]
        self.join_box.visible = bool(r["signup"])
        self.agree_box.text = r["consent"]
        state.set_control_attr(self.email_box, "autocomplete", "email")
        state.set_control_attr(self.trap_box, "tabindex", "-1")
        self.older_box.visible = bool(r["older"])
        for x in r["older"]:
            link = window.document.createElement("a")
            link.setAttribute("href", "#friday/%s" % x["day"])
            link.textContent = "%s: %s" % (x["nice"], x["title"])
            d["older"].appendChild(link)

    @handle("join_button", "click")
    def join_button_click(self, **event_args):
        agreed = bool(self.agree_box.checked)
        self.join_button.enabled = False
        try:
            r = state.call("friday_join", self.email_box.text or "", agreed, agreed, self.trap_box.text or "")
        finally:
            self.join_button.enabled = True
        if r is not None:
            self.join_box.visible = False
            bits.show(self.dom_nodes["done"], True)
