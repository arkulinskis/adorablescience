from anvil import *

from ._anvil_designer import DeskTemplate


class Desk(DeskTemplate):
    """The Lab Director's other lists: #desk/extras[/<no>/<kind>], #desk/questions, #desk/friday, #desk/shelf.
    (Stories, published ones and members are on #review.) Each list is a component of its own."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        what = args[0] if args else "extras"
        if what == "questions":
            from ...Components.DeskQuestions import DeskQuestions
            part = DeskQuestions()
        elif what == "friday":
            from ...Components.DeskFriday import DeskFriday
            part = DeskFriday()
        elif what == "shelf":
            from ...Components.DeskShelf import DeskShelf
            part = DeskShelf()
        else:
            what = "extras"
            from ...Components.DeskExtras import DeskExtras
            part = DeskExtras(args=args[1:])
        tab = self.dom_nodes["tab_" + what]
        tab.classList.add("on")
        tab.setAttribute("aria-current", "page")
        self.page_title = "Review desk"
        self.body.add_component(part)
