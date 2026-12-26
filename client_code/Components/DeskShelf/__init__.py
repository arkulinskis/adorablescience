from anvil import *
from anvil.js import window

from ._anvil_designer import DeskShelfTemplate
from ... import api, bits, state


class DeskShelf(DeskShelfTemplate):
    """#desk/shelf: this month's theme shelf. Picking another month opens its shelf."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self._load()
        self._open(self.d["month"])

    def _load(self):
        d = self.d = api.load("shelf_desk")
        bits.show(self.dom_nodes["none"], not d["shelves"])
        self.dom_nodes["list"].textContent = "   ".join(["%s: %s%s" % (s["nice"], s["title"] or "no theme yet", "" if s["status"] == "live" else " (draft)")
                                                        for s in d["shelves"]])

    def _open(self, month):
        s = next((x for x in self.d["shelves"] if x["month"] == month), {})
        p = s.get("partner") or {}
        self.month_box.text = month
        self.title_box.text, self.intro_box.text = s.get("title") or "", s.get("intro") or ""
        self.p_name_box.text, self.p_text_box.text, self.p_url_box.text = p.get("name") or "", p.get("text") or "", p.get("url") or ""
        self.picks = [dict(x, on=x["no"] in (s.get("nos") or [])) for x in self.d["stories"]]
        self.story_panel.items = self.picks

    @handle("month_box", "change")
    def month_box_change(self, **event_args):
        if self.month_box.text:
            self._open(self.month_box.text)

    def _save(self, live):
        r = state.call("save_shelf", self.month_box.text or "", self.title_box.text or "", self.intro_box.text or "",
                       [x["no"] for x in self.picks if x["on"]],
                       {"name": self.p_name_box.text or "", "text": self.p_text_box.text or "", "url": self.p_url_box.text or ""}, live)
        if r is not None:
            state.toast("The shelf is up." if live else "Saved. Nobody else can see it.", "ok")
            self._load()

    @handle("publish_button", "click")
    def publish_button_click(self, **event_args):
        self._save(True)

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        self._save(False)
