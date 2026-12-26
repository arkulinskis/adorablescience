from anvil import *

from ._anvil_designer import ClassVersionTemplate
from ... import api, bits


class ClassVersion(ClassVersionTemplate):
    """The class version of a story (#class/<no>). The body is HTML from the server (Pieces.class_html, escaped there);
    theme/assets/asn.js switches the reading level. The printable sheets are the server page /class/<no>."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        a, d = api.load("get_class", args[0] if args else None), self.dom_nodes
        self.page_title = "Class version: %s" % a["title"]
        bits.text(d["title"], "%s %s" % (a["cover"], a["title"]))
        d["back"].setAttribute("href", "#article/%d" % a["no"])
        d["sheet"].setAttribute("href", "/class/%d" % a["no"])
        d["body"].innerHTML = a["html"]
