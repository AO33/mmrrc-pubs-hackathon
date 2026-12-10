"""Rich hover cards for the report, modelled on monarch-app's dismech tooltips.

An element opts in with ``data-tipref="<id>"``; the card's HTML sits in a
``<template id="<id>">`` that :meth:`Tips.templates` emits once per page. The
script in ``templates/report.js`` shows it anchored to the element and keeps it
open while the pointer is over it, so links and quotes inside can be used.
"""

from __future__ import annotations

from html import escape

from . import references

AI_NOTE = "Curated from the literature with AI assistance; not expert-reviewed and may have mistakes."
MAX_EVIDENCE = 4


def h(value) -> str:
    return escape(str(value), quote=True)


def truncate(text: str, n: int = 220) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= n else text[: n - 1].rstrip() + "…"


class Tips:
    """Collects hover-card HTML for one report; identical content shares one template."""

    def __init__(self) -> None:
        self._ids: dict[str, str] = {}
        self._html: list[tuple[str, str]] = []

    def add(self, html: str) -> str:
        if html not in self._ids:
            tip_id = f"tip{len(self._html)}"
            self._ids[html] = tip_id
            self._html.append((tip_id, html))
        return self._ids[html]

    def attr(self, html: str) -> str:
        """The attribute that attaches ``html`` as a hover card."""
        return f'data-tipref="{self.add(html)}" tabindex="0"'

    def templates(self) -> str:
        return "".join(f'<template id="{tip_id}">{html}</template>' for tip_id, html in self._html)


def reference_link(reference: str, url: str = "") -> str:
    if reference.startswith("PMID:"):
        return f'<a href="https://pubmed.ncbi.nlm.nih.gov/{h(reference[5:])}/">{h(reference)}</a>'
    if url:
        return f'<a class="mono" href="{h(url)}">{h(reference)}</a>'
    return h(reference)


def reference_title(reference: str, papers: dict[str, dict] | None = None) -> str:
    loaded = references.load(reference, online=False)
    title = ((loaded or {}).get("meta") or {}).get("title") or ""
    if not title and papers and reference.startswith("PMID:"):
        title = (papers.get(reference[5:]) or {}).get("title", "")
    return str(title)


def evidence(items: list[dict] | None, papers: dict[str, dict] | None = None) -> str:
    """Up to four quotes: linked reference, title, and the quote itself."""
    items = items or []
    if not items:
        return ""
    out = [f'<div class="evh">Evidence ({len(items)})</div>']
    for item in items[:MAX_EVIDENCE]:
        loaded = references.load(item["reference"], online=False)
        url = ((loaded or {}).get("meta") or {}).get("url", "")
        title = reference_title(item["reference"], papers)
        refutes = ' <span class="dim">(contradicts)</span>' if item.get("supports") == "REFUTE" else ""
        out.append(
            f'<div class="evi">{reference_link(item["reference"], url)}{refutes}'
            + (f' <span class="dim">— {h(truncate(title, 90))}</span>' if title else "")
            + f'<q>{h(truncate(item["snippet"]))}</q></div>'
        )
    if len(items) > MAX_EVIDENCE:
        out.append(f'<div class="more">+{len(items) - MAX_EVIDENCE} more on the page</div>')
    return "".join(out)


def terms(groups: list[tuple[str, list[dict]]]) -> str:
    """Ontology terms a node is made of, grouped ("Cell types", "Locations", ...)."""
    out = []
    for label, descriptors in groups:
        chips = []
        for d in descriptors or []:
            term = (d or {}).get("term") or {}
            name = term.get("label") or (d or {}).get("preferred_term", "")
            chips.append(f'<span class="term">{h(name)}' + (f' <span class="mono">{h(term["id"])}</span>' if term.get("id") else "") + "</span>")
        if chips:
            out.append(f'<div class="group">{h(label)}</div><div class="terms">{"".join(chips)}</div>')
    return "".join(out)


def node_card(kind: str, title: str, *, description: str = "", facts: list[str] | None = None,
              term_groups: list[tuple[str, list[dict]]] | None = None, items: list[dict] | None = None,
              papers: dict[str, dict] | None = None, note: str = "", intervention: str = "") -> str:  # fmt: skip
    """A hover card: kind, title, what the animal needs done to it, description, facts, terms, evidence."""
    parts = [f'<div class="kind">{h(kind)}</div><div class="title">{h(title)}</div>']
    if intervention:
        # Before the description, not among the facts: for a depletion or
        # Cre-dependent line this is the difference between the phenotype and
        # nothing at all, and a reader who skims the dim line misses it.
        parts.append(f'<div class="requires"><span>Requires</span> {h(intervention)}</div>')
    if description:
        parts.append(f'<div class="desc">{h(description)}</div>')
    if facts:
        parts.append('<div class="small dim">' + " · ".join(h(f) for f in facts if f) + "</div>")
    if term_groups:
        parts.append(terms(term_groups))
    parts.append(evidence(items, papers))
    if note:
        parts.append(f'<div class="more">{h(note)}</div>')
    return "".join(parts)
