from anvil import *

from ._anvil_designer import ArticleCardTemplate
from ... import bits


class ArticleCard(ArticleCardTemplate):
    """A story in a list (front page, "More from", a writer's page): an open row, no box. item = the server's card()
    dict, and new = True when it came out since this browser's last visit. The title link stretches over the row; the
    field and the writer stay clickable on top."""

    def __init__(self, **properties):
        super().__init__(**properties)
        c, d = self.item, self.dom_nodes
        d["card"].classList.add("tone-%s" % (c["category"].get("tone") or "lav"))
        bits.text(d["cover"], c["cover"])
        bits.text(d["link"], c["title"])
        d["link"].setAttribute("href", "#article/%d" % c["no"])
        bits.show(d["fresh"], bool(c.get("new")))
        bits.text(d["dek"], c["dek"])
        cat, author, n = c["category"], c["author"], int(c["sources"] or 0)
        bits.text(d["cat"], cat["label"])
        if cat.get("key"):
            d["cat"].setAttribute("href", "#topic/%s" % cat["key"])
        subject = c.get("subject")
        early = bool(subject and subject.get("early"))
        bits.show(d["early"], early)
        bits.text(d["early"], subject["chip"] if early else "")
        bits.text(d["by"], author.get("name") or "A mystery scientist")
        if author.get("uid"):
            d["by"].setAttribute("href", "#writer/%s" % author["uid"])
        bits.text(d["src"], bits.plural(n, "source") if n else "No sources linked")
        bits.text(d["boops"], "🐾 %d" % c["boops"])
