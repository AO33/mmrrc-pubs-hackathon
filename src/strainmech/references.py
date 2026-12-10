"""Local cache of the texts that evidence snippets are checked against.

Two kinds of reference are citable from a mechanism card:

* ``PMID:<n>``            the PubMed title and abstract
* ``MMRRC:<stock id>``    the MMRRC Strain Detail Sheet text for that stock

Each is stored as a small Markdown file under ``references_cache/`` with YAML
front matter, the layout dismech uses, so the quoted text a card relies on is
versioned alongside the card.
"""

from __future__ import annotations

import json
import re
import unicodedata

import yaml

from . import ncbi
from .registry import DATA, ROOT

CACHE = ROOT / "references_cache"
CATALOG_SECTIONS = [
    ("Other names", "other_names"),
    ("Genetic alterations", "genetic_alterations"),
    ("Phenotype", "phenotype"),
    ("Strain GQC summary", "gqc_summary"),
    ("Suggested control mice", "suggested_controls"),
    ("Primary reference", "primary_reference"),
    ("Additional references", "additional_references"),
    ("Strain development", "strain_development"),
    ("Special considerations", "special_considerations"),
    ("Breeding considerations", "breeding_considerations"),
    ("Appearance", "appearance"),
    ("Breeding", "breeding"),
    ("Reproductive statistics", "reproductive_statistics"),
]


def path_for(reference: str):
    return CACHE / (reference.replace(":", "_") + ".md")


def _write(reference: str, meta: dict, body: str) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    front = yaml.safe_dump({"reference_id": reference, **meta}, sort_keys=False, allow_unicode=True, width=1000)
    path_for(reference).write_text(f"---\n{front}---\n\n{body.strip()}\n", encoding="utf-8")


FULL_TEXT_HEADING = "## Full text (PMC"


def _kept_full_text(reference: str) -> str:
    """Any full-text section already cached for this reference.

    ``cache_pubmed`` rewrites a record whenever a pack is rebuilt. Full text is
    fetched by a separate, explicit stage and must survive that, or a quote
    checked against it would start failing on an unrelated re-pack.
    """
    path = path_for(reference)
    if not path.exists():
        return ""
    raw = path.read_text(encoding="utf-8")
    index = raw.find(FULL_TEXT_HEADING)
    return raw[index:].rstrip() if index != -1 else ""


def cache_pubmed(records: list[dict]) -> None:
    for r in records:
        body = f"# {r['title']}\n\n## Abstract\n\n{r['abstract'] or '(no abstract in PubMed)'}"
        kept = _kept_full_text(f"PMID:{r['pmid']}")
        if kept:
            body = f"{body}\n\n{kept}"
        meta = {
            "title": r["title"],
            "journal": r["journal"],
            "year": r["year"],
            "authors": r["authors"],
            "doi": r["doi"],
            "pmcid": r["pmcid"],
            "content_type": "pubmed_abstract",
        }
        _write(f"PMID:{r['pmid']}", meta, body)


def cache_pmc_fulltext(pmid: str, pmcid: str, text: str) -> None:
    """Append a PMC full-text section to an already cached PubMed record.

    The card schema allows only ``PMID:`` and ``MMRRC:`` references, so full
    text is stored under the paper's own PMID rather than as a separate
    reference: one paper, one record, abstract first. A snippet taken from the
    body is then checked by the validator exactly like one taken from the
    abstract.
    """
    reference = f"PMID:{pmid}"
    path = path_for(reference)
    if not path.exists():
        raise FileNotFoundError(f"{reference} is not cached; run a pack first")
    raw = path.read_text(encoding="utf-8")
    _, front, body = raw.split("---\n", 2)
    meta = yaml.safe_load(front)
    meta["full_text"] = pmcid
    index = body.find(FULL_TEXT_HEADING)
    if index != -1:
        body = body[:index]
    body = f"{body.rstrip()}\n\n{FULL_TEXT_HEADING}{pmcid[3:]})\n\n{text.strip()}"
    _write(reference, {k: v for k, v in meta.items() if k != "reference_id"}, body)


def cache_catalog(record: dict) -> str:
    reference = f"MMRRC:{record['stock_number']}"
    parts = [f"# {record['strain_name']}"]
    for title, key in CATALOG_SECTIONS:
        if record.get(key):
            parts.append(f"## {title}\n\n{record[key]}")
    meta = {
        "title": record["strain_name"],
        "url": record["sds_url"],
        "rrid": record["rrid"],
        "revised": record.get("revised", ""),
        "content_type": "mmrrc_strain_detail_sheet",
    }
    _write(reference, meta, "\n\n".join(parts))
    return reference


def load(reference: str, online: bool = True) -> dict | None:
    """Return ``{"meta": ..., "text": ...}`` for a reference, fetching if allowed."""
    path = path_for(reference)
    if not path.exists() and online:
        if reference.startswith("PMID:"):
            cache_pubmed(ncbi.pubmed_records([reference.split(":")[1]]))
        elif reference.startswith("MMRRC:"):
            snapshot = json.loads((DATA / "catalog" / "snapshot.json").read_text())
            for record in snapshot.values():
                if f"MMRRC:{record['stock_number']}" == reference:
                    cache_catalog(record)
    if not path.exists():
        return None
    raw = path.read_text(encoding="utf-8")
    _, front, body = raw.split("---\n", 2)
    return {"meta": yaml.safe_load(front), "text": body}


def normalise(text: str) -> str:
    """Compare text on letters and digits only.

    Case, punctuation, dash/quote variants and spacing differ between PubMed
    exports; none of them changes what a sentence says.
    """
    text = unicodedata.normalize("NFKC", text).lower()
    return " ".join("".join(ch if ch.isalnum() else " " for ch in text).split())


def snippet_in(snippet: str, text: str) -> bool:
    """True when every part of ``snippet`` occurs in ``text``, in order.

    Parts are separated by an ellipsis ("..." or "…"); bracketed editorial
    insertions such as "[the mice]" are ignored.
    """
    haystack = normalise(text)
    cleaned = re.sub(r"\[[^\]]*\]", " ", snippet)
    parts = [normalise(p) for p in re.split(r"\.\.\.|…", cleaned)]
    parts = [p for p in parts if p]
    if not parts:
        return False
    position = 0
    for part in parts:
        found = haystack.find(part, position)
        if found < 0:
            return False
        position = found + len(part)
    return True
