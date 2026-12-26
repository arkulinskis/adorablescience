from anvil import *

from ._anvil_designer import DeskFridayTemplate
from ... import api, bits, state


class DeskFriday(DeskFridayTemplate):
    """#desk/friday. The mailing is off until somebody fills in the sender and switches it on; every issue needs a
    preview to yourself before Send works (the server checks all of it, server_code/Friday.py)."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.issue_panel.add_event_handler("x-edit", self._edit)
        self.issue_panel.add_event_handler("x-reload", self._reload)
        self._load()
        self.day_box.text = self.d["next"]

    def _load(self):
        d = self.d = api.load("friday_desk")
        s = d["switch"]
        self.story_box.items = [(x["title"], x["no"]) for x in d["stories"]]
        self.issue_panel.items = [dict(x, on=s["on"], readers=d["readers"]) for x in d["issues"]]
        bits.show(self.dom_nodes["none"], not d["issues"])
        self.sender_box.text, self.address_box.text, self.contact_box.text = s["sender"], s["address"], s["contact"]
        self.switch_button.text = "Switch it off" if s["on"] else "Switch it on"
        bits.text(self.dom_nodes["mail_state"], "On. %s confirmed." % bits.plural(d["readers"], "reader") if s["on"] else
                  "Off. Nobody can sign up, and nothing can be sent.")

    def _reload(self, **event_args):
        self._load()

    def _edit(self, item, **event_args):
        self.day_box.text, self.story_box.selected_value = item["day"], item["article"]["no"]
        self.intro_box.text, self.question_box.text, self.answer_box.text = item["intro"], item["question"], item["answer"]
        state.focus(self.intro_box)

    def _save(self, live):
        if not self.story_box.selected_value:
            state.toast("Pick a story first.", "error")
            return
        r = state.call("save_friday", self.day_box.text or "", self.story_box.selected_value, self.intro_box.text or "",
                       self.question_box.text or "", self.answer_box.text or "", live)
        if r is not None:
            state.toast("The page is public from that Friday on." if live else "Saved. Nobody else can see it.", "ok")
            self._load()

    @handle("publish_button", "click")
    def publish_button_click(self, **event_args):
        self._save(True)

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        self._save(False)

    @handle("switch_button", "click")
    def switch_button_click(self, **event_args):
        on = not self.d["switch"]["on"]
        if on and not confirm("People can then sign up on the Friday page. Still nothing is sent before you press Send.",
                              title="Switch the Friday email on?", buttons=[("Cancel", False), ("Switch it on", True)], role="app-dialog"):
            return
        if state.call("save_friday_switch", on, self.sender_box.text or "", self.address_box.text or "", self.contact_box.text or "") is not None:
            self._load()
