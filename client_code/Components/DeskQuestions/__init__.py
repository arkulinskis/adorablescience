from anvil import *

from ._anvil_designer import DeskQuestionsTemplate
from ... import api, bits, router, state


class DeskQuestions(DeskQuestionsTemplate):
    """#desk/questions: questions to check, answers to check, answers the lab owes, and writers who asked for help."""

    def __init__(self, **properties):
        super().__init__(**properties)
        for panel in (self.new_panel, self.answered_panel, self.mine_panel, self.help_panel):
            panel.add_event_handler("x-reload", self._reload)
        self._load()

    def _load(self):
        q = api.load("questions_queue")
        lists = {"new": [dict(x, mode="new") for x in q if x["status"] == "new"],
                 "answered": [dict(x, mode="answered") for x in q if x["status"] == "answered"],
                 "mine": [dict(x, mode="answer") for x in api.load("my_questions")],
                 "help": [dict(x, mode="help") for x in api.load("help_queue")]}
        for key, panel in (("new", self.new_panel), ("answered", self.answered_panel), ("mine", self.mine_panel), ("help", self.help_panel)):
            panel.items = lists[key]
            bits.show(self.dom_nodes["none_" + key], not lists[key])

    def _reload(self, **event_args):
        state.set_me(state.call("get_me"))
        router.refresh_shell()
        self._load()
