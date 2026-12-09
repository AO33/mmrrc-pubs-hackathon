"""The Mammalian Phenotype ontology (MP), read from MGI and searched locally.

MGI is where MP is maintained, so the ontology file it publishes
(``MPheno_OBO.ontology``) is the reference. One download gives every term's
label, synonyms, definition and parents, which the phenotype stages need for
three things:

* a curator looks terms up by label instead of recalling identifiers
  (``strainmech mp "seizures" "amyloid plaques"``);
* the validator checks that an identifier exists, is not obsolete and carries
  the label the curator wrote;
* tables are grouped by body system, and a literature term is compared with
  the catalog's terms through the hierarchy (same term, broader, narrower).

The file is cached under ``.cache/`` like every other download. The terms a
run actually used are written to ``data/phenotypes/mp_terms.json`` so that
validation and rendering also work without network access.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache

from . import http
from .registry import DATA

OBO_URL = "https://www.informatics.jax.org/downloads/reports/MPheno_OBO.ontology"
USED_TERMS = DATA / "phenotypes" / "mp_terms.json"
ROOT_ID = "MP:0000001"
NO_ABNORMAL = "MP:0002169"  # "no abnormal phenotype detected"
NORMAL_BRANCH = "MP:0002873"  # "normal phenotype", parent of the above

# Words that carry no meaning in a label search.
_STOP = {"of", "the", "a", "an", "in", "to", "and", "or", "with", "by", "for", "on", "at", "is", "phenotype"}
_STEM = re.compile(r"(?:ies|es|s|ed|ing|al|ity|ion)$")


def parse_obo(text: str) -> tuple[dict[str, dict], str]:
    """Parse the OBO file into ``{id: term}`` and return it with the release tag."""
    version = re.search(r"^data-version:\s*(\S+)", text, re.M)
    terms: dict[str, dict] = {}
    for block in text.split("\n[Term]\n")[1:]:
        block = block.split("\n[Typedef]")[0]
        term = {"id": "", "label": "", "definition": "", "synonyms": [], "parents": [], "alt_ids": [], "obsolete": False, "replaced_by": ""}
        for line in block.splitlines():
            key, _, value = line.partition(": ")
            if key == "id":
                term["id"] = value.strip()
            elif key == "name":
                term["label"] = value.strip()
            elif key == "def":
                match = re.match(r'"(.*)"\s*\[', value)
                term["definition"] = match.group(1) if match else value
            elif key == "synonym":
                match = re.match(r'"(.*?)"\s+(\w+)', value)
                if match:
                    term["synonyms"].append({"text": match.group(1), "scope": match.group(2)})
            elif key == "is_a":
                term["parents"].append(value.split("!")[0].strip())
            elif key == "alt_id":
                term["alt_ids"].append(value.strip())
            elif key == "is_obsolete":
                term["obsolete"] = value.strip() == "true"
            elif key == "replaced_by":
                term["replaced_by"] = value.strip()
        if term["id"].startswith("MP:"):
            terms[term["id"]] = term
    return terms, (version.group(1) if version else "")


class Ontology:
    def __init__(self, terms: dict[str, dict], version: str = "", complete: bool = True):
        self.terms = terms
        self.version = version
        self.complete = complete  # False when only the terms a run used are loaded
        self._alt = {alt: t["id"] for t in terms.values() for alt in t.get("alt_ids", [])}
        self._ancestors: dict[str, frozenset[str]] = {}

    def get(self, curie: str) -> dict | None:
        return self.terms.get(curie)

    def label(self, curie: str) -> str:
        term = self.terms.get(curie)
        return term["label"] if term else ""

    def primary(self, curie: str) -> str:
        """Current identifier for a secondary (merged) identifier."""
        return self._alt.get(curie, curie)

    def ancestors(self, curie: str) -> frozenset[str]:
        """Every broader term, not including the term itself."""
        if curie not in self._ancestors:
            term = self.terms.get(curie)
            if term is None:
                return frozenset()
            if "ancestors" in term:  # subset file: closure stored with the term
                self._ancestors[curie] = frozenset(term["ancestors"])
            else:
                out: set[str] = set()
                stack = list(term["parents"])
                while stack:
                    parent = stack.pop()
                    if parent not in out and parent in self.terms:
                        out.add(parent)
                        stack.extend(self.terms[parent]["parents"])
                self._ancestors[curie] = frozenset(out)
        return self._ancestors[curie]

    def systems(self, curie: str) -> list[str]:
        """Top-level branches a term sits under ("nervous system phenotype", ...)."""
        term = self.terms.get(curie)
        if term is None:
            return []
        if "systems" in term:
            return term["systems"]
        tops = [a for a in self.ancestors(curie) | {curie} if ROOT_ID in self.terms.get(a, {}).get("parents", [])]
        return sorted(self.label(t) for t in tops)

    def relation(self, a: str, b: str) -> str:
        """How term ``a`` relates to term ``b``: same, narrower, broader or ''."""
        if a == b:
            return "same"
        if b in self.ancestors(a):
            return "narrower"
        if a in self.ancestors(b):
            return "broader"
        return ""

    def check(self, curie: str, label: str) -> str | None:
        """Error message for an ``{id, label}`` pair, or ``None`` when it is right."""
        term = self.terms.get(curie)
        if term is None:
            if curie in self._alt:
                return f"{curie}: merged into {self._alt[curie]} '{self.label(self._alt[curie])}'"
            return f"{curie}: identifier not found in MP" + ("" if self.complete else " terms cached for offline use")
        if term["obsolete"]:
            hint = f"; replaced by {term['replaced_by']}" if term.get("replaced_by") else ""
            return f"{curie}: term is obsolete{hint}"
        if _norm(term["label"]) != _norm(label):
            return f"{curie}: label '{label}' should be '{term['label']}'"
        return None

    # ------------------------------------------------------------------ search

    def search(self, query: str, limit: int = 8) -> list[dict]:
        """Rank terms against free text by label and synonym word overlap."""
        index = self._search_index()
        words = _words(query)
        if not words:
            return []
        wanted = set(words)
        phrase = " ".join(words)
        scored = []
        for curie, names in index:
            best = 0.0
            for rank, (name_words, name_phrase, weight) in enumerate(names):
                overlap = len(wanted & name_words)
                if not overlap:
                    continue
                # Reward covering the query, penalise extra words in the term name.
                cover = overlap / len(wanted)
                precision = overlap / len(name_words)
                score = weight * (0.7 * cover + 0.3 * precision)
                if name_phrase == phrase:
                    score += 1.0
                elif phrase in name_phrase:
                    score += 0.25
                best = max(best, score)
            if best >= 0.45:
                scored.append((best, curie))
        scored.sort(key=lambda s: (-s[0], len(self.terms[s[1]]["label"]), s[1]))
        out = []
        for score, curie in scored[:limit]:
            term = self.terms[curie]
            out.append(
                {
                    "id": curie,
                    "label": term["label"],
                    "score": round(score, 2),
                    "parents": [self.label(p) for p in term["parents"]],
                    "definition": term["definition"],
                }
            )
        return out

    def grep(self, pattern: str, limit: int = 25) -> list[dict]:
        """Terms whose label or synonym matches a regular expression."""
        rx = re.compile(pattern, re.I)
        out = []
        for curie, term in sorted(self.terms.items()):
            if term["obsolete"]:
                continue
            if rx.search(term["label"]) or any(rx.search(s["text"]) for s in term["synonyms"]):
                out.append({"id": curie, "label": term["label"], "parents": [self.label(p) for p in term["parents"]], "definition": term["definition"]})
                if len(out) >= limit:
                    break
        return out

    def _search_index(self):
        if not hasattr(self, "_index"):
            index = []
            for curie, term in self.terms.items():
                if term["obsolete"]:
                    continue
                names = [(frozenset(_words(term["label"])), " ".join(_words(term["label"])), 1.0)]
                for syn in term["synonyms"]:
                    words = _words(syn["text"])
                    if words:
                        # Broad synonyms are category names ("seizures/epilepsy"), a weaker match.
                        weight = 0.95 if syn["scope"] == "EXACT" else 0.8 if syn["scope"] in ("RELATED", "NARROW") else 0.6
                        names.append((frozenset(words), " ".join(words), weight))
                index.append((curie, [n for n in names if n[0]]))
            self._index = index
        return self._index


def _norm(label: str) -> str:
    return re.sub(r"[^0-9a-z]+", "", label.lower())


def _words(text: str) -> list[str]:
    out = []
    for word in re.split(r"[^0-9a-z]+", text.lower()):
        if not word or word in _STOP:
            continue
        stem = _STEM.sub("", word) if len(word) > 4 else word
        out.append(stem or word)
    return out


@lru_cache(maxsize=2)
def load(online: bool = True) -> Ontology:
    """The whole ontology when it can be read; otherwise the terms a run used."""
    try:
        text = http.get(OBO_URL, timeout=300) if online else _cached_obo()
    except http.FetchError:
        text = _cached_obo()
    if text:
        terms, version = parse_obo(text)
        return Ontology(terms, version)
    if USED_TERMS.exists():
        stored = json.loads(USED_TERMS.read_text())
        return Ontology(stored["terms"], stored.get("version", ""), complete=False)
    raise RuntimeError(
        "the Mammalian Phenotype ontology has not been downloaded and no offline subset exists: "
        "run once with network access (strainmech mp seizures)"
    )


def _cached_obo() -> str | None:
    path = http._cache_path(OBO_URL)
    return path.read_text(encoding="utf-8", errors="replace") if path.exists() else None


def write_used(curies: set[str], ontology: Ontology) -> None:
    """Store the terms a run used, with their ancestors, for offline validation and rendering."""
    keep: dict[str, dict] = {}
    for curie in sorted(curies):
        term = ontology.get(curie)
        if term is None:
            continue
        for cid in [curie, *sorted(ontology.ancestors(curie))]:
            t = ontology.get(cid)
            if t is None or cid in keep:
                continue
            keep[cid] = {
                "id": cid,
                "label": t["label"],
                "obsolete": t["obsolete"],
                "parents": t["parents"],
                "ancestors": sorted(ontology.ancestors(cid)),
                "systems": ontology.systems(cid),
                "alt_ids": t.get("alt_ids", []),
                "synonyms": [],
                "definition": "",
                "replaced_by": t.get("replaced_by", ""),
            }
    USED_TERMS.parent.mkdir(parents=True, exist_ok=True)
    payload = {"source": OBO_URL, "version": ontology.version, "terms": dict(sorted(keep.items()))}
    USED_TERMS.write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n")
