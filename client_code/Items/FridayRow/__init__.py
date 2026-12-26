from anvil import *

from ._anvil_designer import FridayRowTemplate
from ... import bits, state


class FridayRow(FridayRowTemplate):
    """One Friday on the desk. item = a server issue dict + status, sent, previewed, on, readers."""

    def __init__(self, **properties):
        super().__init__(**properties)
        x, d = self.item, self.dom_nodes
        live = x["status"] == "live"
        bits.text(d["link"], "%s %s" % (x["article"]["cover"], x["article"]["title"]))
        if live:
            d["link"].setAttribute("href", "#friday/%s" % x["day"])
        bits.text(d["meta"], "%s. %s%s" % (x["nice"], "Published" if live else "Draft", ", emailed to %d" % x["sent"] if x["sent"] else ""))
        self.preview_button.visible = live and x["on"]
        self.send_button.visible = live and x["on"] and x["previewed"] and x["readers"] > 0

    @handle("edit_button", "click")
    def edit_button_click(self, **event_args):
        self.parent.raise_event("x-edit", item=self.item)

    @handle("preview_button", "click")
    def preview_button_click(self, **event_args):
        if state.call("preview_friday", self.item["day"]) is not None:
            state.toast("Sent to your own address. Read it before you send it to everybody.", "ok")
            self.parent.raise_event("x-reload")

    @handle("send_button", "click")
    def send_button_click(self, **event_args):
        if not confirm("%s get this email now. You can't take it back." % bits.plural(self.item["readers"], "reader"), title="Send it?",
                       buttons=[("Cancel", False), ("Send it", True)], role="app-dialog"):
            return
        r = state.call("send_friday", self.item["day"])
        if r is not None:
            state.toast("On its way to %s." % bits.plural(r["n"], "reader"), "ok")
            self.parent.raise_event("x-reload")
