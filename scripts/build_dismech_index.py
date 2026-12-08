#!/usr/bin/env python
"""Extract the mechanism nodes of selected dismech disorders into a small index.

Mechanism cards align a mouse model to the human pathograph curated in dismech
(https://github.com/monarch-initiative/dismech). The cards only need each
disorder's node names and descriptions, so this script copies those out of a
dismech checkout and records the commit they came from. The index is committed
here, which keeps this repository usable without a 160,000-file clone.

    python scripts/build_dismech_index.py /path/to/dismech
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "dismech_index"


def entries_wanted() -> list[str]:
    config = yaml.safe_load((ROOT / "config" / "strains.yaml").read_text())
    names = {e for m in config["models"] for e in m.get("dismech_entries", [])}
    return sorted(names | set(config.get("extra_dismech_entries", [])))


def main(dismech: Path) -> None:
    commit = subprocess.run(
        ["git", "-C", str(dismech), "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    OUT.mkdir(parents=True, exist_ok=True)
    for name in entries_wanted():
        path = dismech / "kb" / "disorders" / f"{name}.yaml"
        if not path.exists():
            print(f"skip {name}: not in dismech")
            continue
        doc = yaml.safe_load(path.read_text())
        nodes = []
        for node in doc.get("pathophysiology") or []:
            nodes.append(
                {
                    "name": node["name"],
                    "description": " ".join((node.get("description") or "").split()),
                    "biological_scale": node.get("biological_scale", ""),
                    "downstream": [d["target"] for d in node.get("downstream") or [] if d.get("target")],
                    "evidence_items": len(node.get("evidence") or []),
                }
            )
        index = {
            "entry": name,
            "name": doc.get("name"),
            "disease_term": (doc.get("disease_term") or {}).get("term"),
            "source": f"https://github.com/monarch-initiative/dismech/blob/{commit}/kb/disorders/{name}.yaml",
            "page": f"https://dismech.monarchinitiative.org/pages/disorders/{name}.html",
            "dismech_commit": commit,
            "animal_models_curated": len(doc.get("animal_models") or []),
            "pathophysiology": nodes,
            "phenotypes": [p["name"] for p in doc.get("phenotypes") or [] if p.get("name")],
        }
        (OUT / f"{name}.json").write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n")
        print(f"{name}: {len(nodes)} mechanism nodes")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]))
