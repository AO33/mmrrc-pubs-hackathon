"""Check that an ontology identifier exists and carries the label a card gives it.

An AI curator can write a plausible identifier that points at the wrong term.
Every ``{id, label}`` pair in a card is therefore resolved at its source:

* MP, GO, CL, UBERON, MONDO, HP, CHEBI, NCBITaxon, hgnc: EBI Ontology Lookup Service
* MGI (genes, alleles, transgenes): the MGI accession page. Allele symbols
  are written the MGI plain-text way, superscript in angle brackets:
  ``Scn1a<tm1Kea>``.

Resolved labels are stored in ``data/term_cache.json`` so validation also runs
offline and the lookups are reviewable.
"""

from __future__ import annotations

import html
import json
import os
import re

from . import http
from .registry import DATA

CACHE_FILE = DATA / "term_cache.json"
OLS = "https://www.ebi.ac.uk/ols4/api/ontologies/{ontology}/terms"
MGI = "https://www.informatics.jax.org/accession/{curie}"
OLS_PREFIXES = {"MP", "GO", "CL", "UBERON", "MONDO", "HP", "CHEBI", "NCBITaxon", "hgnc"}

_cache: dict | None = None


def _load() -> dict:
    global _cache
    if _cache is None:
        _cache = json.loads(CACHE_FILE.read_text()) if CACHE_FILE.exists() else {}
    return _cache


def _save() -> None:
    """Merge with what is on disk and replace the file in one step.

    Several curators may validate at once; a plain rewrite could drop another
    process's lookups or leave a half-written file for it to read.
    """
    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    merged = json.loads(CACHE_FILE.read_text()) if CACHE_FILE.exists() else {}
    merged.update(_load())
    _load().update(merged)
    tmp = CACHE_FILE.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(dict(sorted(merged.items())), indent=2, ensure_ascii=False) + "\n")
    os.replace(tmp, CACHE_FILE)


def _norm(label: str) -> str:
    return re.sub(r"[^0-9a-z]+", "", html.unescape(label).lower())


def resolve(curie: str, online: bool = True) -> dict | None:
    """Return ``{"label": ..., "obsolete": bool}`` or ``None`` if unknown."""
    cache = _load()
    if curie in cache:
        return cache[curie]
    if not online:
        return None
    prefix = curie.split(":")[0]
    entry = None
    if prefix in OLS_PREFIXES:
        try:
            data = http.get_json(OLS.format(ontology=prefix.lower()), {"obo_id": curie}, timeout=90)
            terms = data.get("_embedded", {}).get("terms", [])
        except http.FetchError:
            terms = []
        if terms:
            entry = {"label": terms[0].get("label", ""), "obsolete": bool(terms[0].get("is_obsolete"))}
    elif prefix == "MGI":
        page = http.get(MGI.format(curie=curie))
        title = re.search(r"<title>(.*?)</title>", page or "", re.S)
        if title and "Error" not in title.group(1):
            # Page titles read "<symbol> Targeted Allele Detail MGI Mouse (...)"; symbols have no spaces.
            entry = {"label": html.unescape(title.group(1)).split()[0], "obsolete": False}
    if entry is not None:
        cache[curie] = entry
        _save()
    return entry


def check(curie: str, label: str, online: bool = True) -> str | None:
    """Return an error message, or ``None`` when the pair is correct."""
    entry = resolve(curie, online=online)
    if entry is None:
        return f"{curie}: identifier not found" + ("" if online else " in the offline cache")
    if entry["obsolete"]:
        return f"{curie}: term is obsolete"
    if _norm(entry["label"]) != _norm(label):
        return f"{curie}: label '{label}' should be '{entry['label']}'"
    return None


def search(text: str, ontology: str, rows: int = 8) -> list[dict]:
    """Find candidate terms by label, so identifiers are looked up rather than recalled."""
    data = http.get_json(
        "https://www.ebi.ac.uk/ols4/api/search",
        {"q": text, "ontology": ontology.lower(), "rows": rows, "fieldList": "obo_id,label,description", "exact": "false"},
        timeout=90,
    )
    out = []
    for doc in data.get("response", {}).get("docs", []):
        if doc.get("obo_id", "").upper().startswith(ontology.upper() + ":"):
            out.append({"id": doc["obo_id"], "label": doc.get("label", ""), "description": " ".join(doc.get("description") or [])[:160]})
    return out
