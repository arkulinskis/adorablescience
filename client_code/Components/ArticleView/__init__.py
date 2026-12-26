from anvil import *
from anvil.js import window

from ._anvil_designer import ArticleViewTemplate
from ... import bits
from ...lab_config import BENCH, BENCH_ACTS, STATUSES


class ArticleView(ArticleViewTemplate):
    """One article as readers see it (also on the review desk). show(a) with the server's full_article dict.
    The body is HTML the server rendered from the writer's Markdown-style text (server_code/Render.py escapes
    everything first), so it is the only part set as HTML."""

    def __init__(self, **properties):
        self.toy, self.toy_kind = None, ""
        super().__init__(**properties)

    def show(self, a, preview_note="", toy=False):
        d = self.dom_nodes
        status = a["status"]
        bits.show(d["banner"], status != "published")
        if status != "published":
            label, emoji, explain = STATUSES.get(status, ("", "", ""))
            d["banner"].className = "as-banner as-banner-%s" % status
            bits.text(d["banner_emoji"], emoji)
            bits.text(d["banner_title"], label)
            bits.text(d["banner_text"], ("%s %s" % (explain, preview_note)).strip())
        note = a.get("review_note") if status == "rejected" else ""
        bits.show(d["note"], bool(note))
        bits.text(d["note_text"], note or "")

        bits.tone(d["head"], a["category"].get("tone"))
        bits.text(d["cover"], a["cover"])
        bits.cat_chip(d["cat"], a["category"])
        bits.evidence(d["ev"], a["evidence"])
        bits.specimen(d["spec"], a["no"])
        bits.text(d["title"], a["title"])
        bits.text(d["dek"], a["dek"])
        when = "Published %s" % a["date"] if status == "published" else "Last edited %s" % a["ago"]
        bits.byline(d["by"], d["by_av"], d["by_name"], d["by_extra"], a["author"],
                    " · %s · %d min read" % (when, a["minutes"]))
        n = int(a["sources"] or 0)
        bits.show(d["src_btn"], n > 0)
        bits.show(d["src_none"], n == 0)
        if n:
            d["src_btn"].className = "as-srcbadge as-srcbadge-btn" + (" as-srcbadge-gold" if n >= 3 else "")
            bits.text(d["src_btn"], "📎 %s ↓" % bits.plural(n, "source"))
        else:
            bits.sources_badge(d["src_none"], 0)
        self._snapshot(a)
        pieces = a.get("pieces") or {}  # all of it escaped by the server (Pieces.py)
        d["links"].innerHTML = pieces.get("links") or ""
        d["more"].innerHTML = (pieces.get("more") or "") + (pieces.get("fixes") or "")
        self.toy_kind = next((kind for kind, title in BENCH if title == a["title"]), "") if toy else ""
        bits.show(d["toy_box"], bool(self.toy_kind))
        bits.show(d["cover"], not self.toy_kind)
        if self.toy_kind:
            bits.text(d["toy_button"], BENCH_ACTS[self.toy_kind][0])

        d["prose"].innerHTML = a.get("body_html") or ""  # safe: rendered and escaped by the server (Render.py)

        sources = a.get("sources_list") or []
        bits.show(d["refs"], bool(sources))
        bits.show(d["refs_none"], not sources)
        bits.text(d["refs_title"], "📚 Sources (%d)" % len(sources))
        bits.show(d["gold"], len(sources) >= 3)
        self.refs_panel.items = sources

    def _snapshot(self, a):
        """The study snapshot strip (🐭 Studied in animals · 40 mice · 📄 Fresh peer-reviewed study) and the
        "Hold your horses" caveat. Both stay hidden when the writer left the snapshot empty."""
        d = self.dom_nodes
        subject, size, ev = a.get("subject"), a.get("study_size") or "", a.get("evidence")
        bits.show(d["snap"], bool(subject or size))
        bits.show(d["snap_who"], bool(subject))
        bits.text(d["snap_who"], "%s %s" % (subject["emoji"], subject["phrase"]) if subject else "")
        bits.show(d["snap_size"], bool(size))
        bits.text(d["snap_size"], "🔢 " + size if size else "")
        bits.show(d["snap_ev"], bool(ev))
        bits.text(d["snap_ev"], "%s %s" % (ev["emoji"], ev["label"]) if ev else "")
        caveat = a.get("caveat") or ""
        bits.show(d["horses"], bool(caveat))
        bits.text(d["horses_text"], caveat)

    @handle("", "show")
    def form_show(self, **event_args):
        if self.toy_kind and self.toy is None and getattr(window, "ASN", None):
            self.toy = window.ASN.mini(self.dom_nodes["toy"], self.toy_kind, {"onAct": self._acted})

    def toy_click(self, event):
        if self.toy is not None:
            self.toy.act()

    def _acted(self, kind, toy_state):
        bits.text(self.dom_nodes["toy_line"], BENCH_ACTS[kind][1].get(toy_state, ""))
        if kind == "bear":
            bits.text(self.dom_nodes["toy_button"], "Add a drop of water" if toy_state == "dry" else "Dry out the water bear")

    def src_click(self, event):
        target = self.dom_nodes["refs"] if not self.dom_nodes["refs"].hidden else self.dom_nodes["refs_none"]
        target.scrollIntoView({"behavior": "smooth", "block": "start"})
