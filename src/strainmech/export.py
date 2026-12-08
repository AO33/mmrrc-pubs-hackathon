"""Export a mechanism card as a dismech ``animal_models`` entry.

dismech describes human diseases; each disease file may list animal models
and say which of its mechanism nodes each model reproduces. A card's
``human_alignment`` section uses the same slots and value sets, so the export
is a re-arrangement, not a translation. Nothing is written into dismech: the
output is a YAML block a dismech curator could review and paste.
"""

from __future__ import annotations

import yaml

from .registry import ROOT

OUT = ROOT / "exports" / "dismech"


def to_dismech(card: dict, entry: str) -> dict:
    links = [x for x in card.get("human_alignment") or [] if x["dismech_entry"] == entry]
    genes, alleles = [], []
    for comp in card.get("genetic_components") or []:
        genes.extend(comp.get("genes") or [])
        if comp.get("allele"):
            alleles.append(f'{comp["allele"]["label"]} ({comp["allele"]["id"]})')
    stocks = [f'{s["background"]} ({s["rrid"]})' for s in card["strains"]]
    model = {
        "name": card["name"],
        "species": "Mouse",
        "genotype": "; ".join(c["name"] for c in card.get("genetic_components") or []),
        "background": "; ".join(stocks),
        "alleles": alleles,
        "genes": genes,
        "description": card["summary"],
        "associated_phenotypes": [p["name"] for p in card.get("phenotypes") or []],
        "modeled_mechanisms": [
            {
                key: link[key]
                for key in ("target", "relationship", "fidelity", "description", "limitations", "evidence")
                if link.get(key)
            }
            for link in links
        ],
        "notes": (
            f'Exported from the strainmech card "{card["id"]}" ({card["curation"]["status"]}, '
            f'{card["curation"]["date"]}). Distributed by the MMRRC as '
            + ", ".join(s["mmrrc_id"] for s in card["strains"])
            + "."
        ),
    }
    return {k: v for k, v in model.items() if v}


def write(card: dict) -> list[str]:
    OUT.mkdir(parents=True, exist_ok=True)
    paths = []
    for entry in sorted({x["dismech_entry"] for x in card.get("human_alignment") or []}):
        path = OUT / f"{entry}.{card['id']}.yaml"
        block = {"animal_models": [to_dismech(card, entry)]}
        header = (
            f"# For dismech kb/disorders/{entry}.yaml: an `animal_models` entry generated from\n"
            f"# kb/models/{card['id']}.yaml. Review before use; the source card is an AI draft.\n"
        )
        path.write_text(header + yaml.safe_dump(block, sort_keys=False, allow_unicode=True, width=100), encoding="utf-8")
        paths.append(str(path))
    return paths
