"""Validate curated mechanism cards (``kb/models/*.yaml``).

Four independent checks, each catching a different way an AI-written record
can be wrong:

1. **Schema**     the card has the required structure (LinkML).
2. **Evidence**   every snippet is found, word for word, in the abstract of
                  the PubMed record it cites (or in the catalog record).
3. **Terms**      every ontology identifier exists and carries the stated label.
4. **Links**      every edge, modifier and alignment link points at a node that
                  exists: in the card, or in the dismech disease it names.

The checks say the card is *traceable*. They do not say it is scientifically
right; that is what expert review is for.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

from . import harvest, references, terms
from .registry import DATA, ROOT

KB = ROOT / "kb" / "models"
SCHEMA = Path(__file__).parent / "schema" / "strainmech.yaml"


def load_card(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def card_paths(model_ids: list[str] | None = None) -> list[Path]:
    paths = sorted(KB.glob("*.yaml"))
    if model_ids:
        paths = [p for p in paths if p.stem in model_ids]
    return paths


def walk(node, path=""):
    """Yield ``(path, dict)`` for every mapping inside a card."""
    if isinstance(node, dict):
        yield path, node
        for key, value in node.items():
            yield from walk(value, f"{path}.{key}" if path else key)
    elif isinstance(node, list):
        for i, value in enumerate(node):
            label = value.get("name") if isinstance(value, dict) and value.get("name") else i
            yield from walk(value, f"{path}[{label}]")


def check_schema(card: dict) -> list[str]:
    from linkml.validator import validate

    report = validate(card, str(SCHEMA), "ModelCard")
    return [f"schema: {r.message}" for r in report.results]


def check_evidence(card: dict, online: bool) -> tuple[list[str], dict]:
    errors, seen = [], {"items": 0, "references": set()}
    for path, node in walk(card):
        if "snippet" not in node or "reference" not in node:
            continue
        seen["items"] += 1
        seen["references"].add(node["reference"])
        ref = references.load(node["reference"], online=online)
        if ref is None:
            errors.append(f"evidence: {path}: {node['reference']} could not be retrieved")
        elif not references.snippet_in(node["snippet"], ref["text"]):
            errors.append(
                f"evidence: {path}: snippet not found in {node['reference']}: \"{node['snippet'][:90]}...\""
            )
        elif node.get("reference_title") and references.normalise(node["reference_title"]) != references.normalise(
            ref["meta"].get("title", "")
        ):
            errors.append(f"evidence: {path}: reference_title does not match {node['reference']}")
    return errors, seen


def check_terms(card: dict, online: bool) -> tuple[list[str], int]:
    errors, count = [], 0
    for path, node in walk(card):
        if set(node) == {"id", "label"}:
            count += 1
            problem = terms.check(node["id"], node["label"], online=online)
            if problem:
                errors.append(f"term: {path}: {problem}")
    return errors, count


FREE_TEXT_ID = re.compile(r"\b(?:MP|GO|CL|UBERON|MONDO|HP|CHEBI):\d{4,}\b")


def free_text_ids(card: dict) -> dict[str, str]:
    """Ontology identifiers written inside prose, with the place they were found.

    A structured ``{id, label}`` pair is checked by :func:`check_terms`; an
    identifier typed into a sentence would otherwise escape every check.
    """
    found: dict[str, str] = {}
    for path, node in walk(card):
        for key, value in node.items():
            if key == "id" or not isinstance(value, str):
                continue
            for curie in FREE_TEXT_ID.findall(value):
                found.setdefault(curie, f"{path}.{key}")
    return found


def check_free_text_ids(card: dict, online: bool) -> list[str]:
    errors = []
    for curie, where in free_text_ids(card).items():
        entry = terms.resolve(curie, online=online)
        if entry is None:
            errors.append(f"term: {where}: {curie} is written in the text but does not resolve")
        elif entry["obsolete"]:
            errors.append(f"term: {where}: {curie} is written in the text but is obsolete")
    return errors


def check_links(card: dict) -> list[str]:
    errors = []
    mech = [m["name"] for m in card.get("mechanisms") or []]
    pheno = [p["name"] for p in card.get("phenotypes") or []]
    nodes = set(mech) | set(pheno)
    for name in {n for n in mech + pheno if (mech + pheno).count(n) > 1}:
        errors.append(f"links: node name used twice: '{name}'")
    for m in card.get("mechanisms") or []:
        for edge in m.get("downstream") or []:
            if edge["target"] not in nodes:
                errors.append(f"links: mechanisms[{m['name']}].downstream -> '{edge['target']}' is not a node")
            if edge["target"] == m["name"]:
                errors.append(f"links: mechanisms[{m['name']}] points at itself")
    for mod in card.get("modifiers") or []:
        for target in mod.get("affects") or []:
            if target not in nodes:
                errors.append(f"links: modifiers[{mod['name']}].affects -> '{target}' is not a node")
    stocks = {s["mmrrc_id"] for s in card.get("strains") or []}
    for section in ("modifiers", "catalog_suggestions"):
        for item in card.get(section) or []:
            for stock in item.get("strains") or []:
                if stock not in stocks:
                    errors.append(f"links: {section}: '{stock}' is not one of the card's strains")
    for link in card.get("human_alignment") or []:
        index_path = DATA / "dismech_index" / f"{link['dismech_entry']}.json"
        if not index_path.exists():
            errors.append(f"links: human_alignment: dismech entry '{link['dismech_entry']}' is not indexed")
            continue
        # A dismech entry carries pathophysiology nodes and phenotype nodes, and a
        # model can inform either: that an allele produces the entry's splenomegaly
        # is a claim about the same graph as one about its upstream cascade.
        index = json.loads(index_path.read_text())
        names = {n["name"] for n in index["pathophysiology"]} | set(index.get("phenotypes") or [])
        if link["target"] not in names:
            errors.append(f"links: human_alignment -> '{link['target']}' is not a node of {link['dismech_entry']}")
        for name in link.get("model_mechanisms") or []:
            if name not in nodes:
                errors.append(f"links: human_alignment[{link['target']}].model_mechanisms -> '{name}' is not a node")
        if link["relationship"] in ("FAILS_TO_RECAPITULATE", "PARTIALLY_RECAPITULATES") and not link.get("limitations"):
            errors.append(f"links: human_alignment[{link['target']}]: {link['relationship']} needs `limitations`")
        if link["relationship"] == "FAILS_TO_RECAPITULATE" and not link.get("evidence"):
            errors.append(f"links: human_alignment[{link['target']}]: FAILS_TO_RECAPITULATE needs evidence")
    return errors


def corpus_tiers(card: dict) -> dict[str, str]:
    """Tier of each cited paper in the model's harvested corpus (or 'outside corpus')."""
    try:
        papers = {p["pmid"]: p for p in harvest.read_papers(card["id"])}
    except FileNotFoundError:
        return {}
    out = {}
    for _, node in walk(card):
        ref = node.get("reference", "") if "snippet" in node else ""
        if ref.startswith("PMID:"):
            paper = papers.get(ref.split(":")[1])
            out[ref] = paper["tier"] if paper else "outside corpus"
    return out


def validate_card(path: Path, online: bool = True) -> dict:
    card = load_card(path)
    errors = check_schema(card)
    evidence_errors, seen = check_evidence(card, online)
    term_errors, n_terms = check_terms(card, online)
    errors += evidence_errors + term_errors + check_free_text_ids(card, online) + check_links(card)
    tiers = corpus_tiers(card)
    return {
        "card": path.stem,
        "errors": errors,
        "counts": {
            "mechanisms": len(card.get("mechanisms") or []),
            "phenotypes": len(card.get("phenotypes") or []),
            "causal_edges": sum(len(m.get("downstream") or []) for m in card.get("mechanisms") or []),
            "human_alignment_links": len(card.get("human_alignment") or []),
            "modifiers": len(card.get("modifiers") or []),
            "catalog_suggestions": len(card.get("catalog_suggestions") or []),
            "evidence_items": seen["items"],
            "distinct_references": len(seen["references"]),
            "ontology_terms": n_terms,
        },
        "evidence_by_corpus_tier": {t: list(tiers.values()).count(t) for t in sorted(set(tiers.values()))},
    }


def run(model_ids: list[str] | None = None, online: bool = True) -> bool:
    ok = True
    reports = []
    for path in card_paths(model_ids):
        report = validate_card(path, online=online)
        reports.append(report)
        status = "OK" if not report["errors"] else f"{len(report['errors'])} problem(s)"
        print(f"{path.name}: {status}  {report['counts']}")
        for error in report["errors"]:
            print(f"  - {error}")
        ok = ok and not report["errors"]
    if not model_ids:
        (DATA / "validation_report.json").write_text(json.dumps(reports, indent=2) + "\n")
    return ok
