#!/usr/bin/env python
"""Copy what this repository needs from dismech into a small committed index.

Mechanism cards align a mouse model to the human pathograph curated in dismech
(https://github.com/monarch-initiative/dismech), and the strain research prompt
(`strainmech prompt`) asks for links against dismech nodes in dismech's own
terms. Both need only a little of dismech, so this script copies that out of a
dismech checkout and records the commit it came from. The copy is committed
here, which keeps this repository usable without a 160,000-file clone.

Two things are written:

- ``data/dismech_index/<entry>.json``: the node names and descriptions of one
  disorder (``kb/disorders/``) or mechanism module (``kb/modules/``).
- ``data/dismech_schema/link_slot_definitions.md``: the definition of dismech's
  model-to-mechanism link, slot by slot, produced by dismech's own emitter
  (``scripts/nam_mining_vars.py``) so the wording is dismech's and not a
  paraphrase of it.

Everything is read from git objects at one revision, not from the working tree,
so the recorded commit is exactly what was read whatever is checked out.

    python scripts/build_dismech_index.py /path/to/dismech
    python scripts/build_dismech_index.py /path/to/dismech --rev origin/main thrombogenesis
    python scripts/build_dismech_index.py /path/to/dismech --all

With no entry names, only entries that are not indexed yet are written, and each
one that is already indexed is left at the commit it was read from. That is the
default because re-reading an entry re-pins the alignment targets of every card
curated against it, and a card records in its own ``curation`` block the dismech
commit it was curated against: a rebuild nobody asked for makes that record
unreproducible even when, as is usual, no node name actually changed. Name the
entries to re-read, or pass ``--all``, and re-run ``strainmech validate``
afterwards.

The link definitions are rewritten on every run. Nothing is curated against
them; they are the schema's own wording, and the newest is the one to send.
"""

from __future__ import annotations

import argparse
import io
import json
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "dismech_index"
SCHEMA_OUT = ROOT / "data" / "dismech_schema"

GITHUB = "https://github.com/monarch-initiative/dismech/blob"
SITE = "https://dismech.monarchinitiative.org/pages"
# Where an entry can live in dismech, and the site section it is published under.
KINDS = (("disorder", "kb/disorders", "disorders"), ("module", "kb/modules", "modules"))

# What dismech's link-definition emitter needs in order to run on its own.
EMITTER_FILES = (
    "scripts/nam_mining_vars.py",
    "src/dismech/yaml_io.py",
    "src/dismech/schema/dismech.yaml",
)


def entries_wanted() -> list[str]:
    config = yaml.safe_load((ROOT / "config" / "strains.yaml").read_text())
    names = {e for m in config["models"] for e in m.get("dismech_entries", [])}
    return sorted(names | set(config.get("extra_dismech_entries", [])))


def git(dismech: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(dismech), *args], capture_output=True)


def show(dismech: Path, commit: str, path: str) -> str | None:
    result = git(dismech, "show", f"{commit}:{path}")
    return result.stdout.decode("utf-8") if result.returncode == 0 else None


def build_entry(dismech: Path, commit: str, name: str) -> dict | None:
    for kind, folder, section in KINDS:
        text = show(dismech, commit, f"{folder}/{name}.yaml")
        if text is not None:
            break
    else:
        return None
    doc = yaml.safe_load(text)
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
    return {
        "entry": name,
        "kind": kind,
        "name": doc.get("name"),
        "disease_term": (doc.get("disease_term") or {}).get("term"),
        "source": f"{GITHUB}/{commit}/{folder}/{name}.yaml",
        "page": f"{SITE}/{section}/{name}.html",
        "dismech_commit": commit,
        "animal_models_curated": len(doc.get("animal_models") or []),
        "pathophysiology": nodes,
        "phenotypes": [p["name"] for p in doc.get("phenotypes") or [] if p.get("name")],
    }


def link_slot_definitions(dismech: Path, commit: str) -> str:
    """Run dismech's own emitter against the files of one commit."""
    archive = git(dismech, "archive", commit, *EMITTER_FILES)
    if archive.returncode != 0:
        sys.exit(archive.stderr.decode("utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as tar:
            tar.extractall(tmp, filter="data")
        code = "import sys; sys.path.insert(0, 'scripts'); import nam_mining_vars as m; print(m.link_slot_definitions())"
        result = subprocess.run([sys.executable, "-c", code], cwd=tmp, capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"dismech's link-definition emitter failed:\n{result.stderr}")
    return result.stdout.rstrip() + "\n"


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("dismech", type=Path, help="path to a dismech checkout")
    parser.add_argument("entries", nargs="*", help="entry file stems to read (default: the ones not indexed yet)")
    parser.add_argument("--rev", default="HEAD", help="dismech revision to read (default: HEAD)")
    parser.add_argument("--all", action="store_true", help="re-read every entry in the config, re-pinning its commit")
    args = parser.parse_args(argv)

    resolved = git(args.dismech, "rev-parse", "--verify", f"{args.rev}^{{commit}}")
    if resolved.returncode != 0:
        sys.exit(f"{args.rev!r} is not a revision of {args.dismech}")
    commit = resolved.stdout.decode().strip()

    OUT.mkdir(parents=True, exist_ok=True)
    wanted = args.entries or entries_wanted()
    for name in wanted:
        existing = OUT / f"{name}.json"
        if existing.exists() and not args.entries and not args.all:
            pinned = json.loads(existing.read_text()).get("dismech_commit", "?")
            print(f"keep {name}: already indexed at {pinned[:10]} (name it, or pass --all, to re-read)")
            continue
        index = build_entry(args.dismech, commit, name)
        if index is None:
            print(f"skip {name}: not a disorder or module in dismech at {commit[:10]}")
            continue
        (OUT / f"{name}.json").write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n")
        print(f"{name} ({index['kind']}): {len(index['pathophysiology'])} mechanism nodes")

    SCHEMA_OUT.mkdir(parents=True, exist_ok=True)
    (SCHEMA_OUT / "link_slot_definitions.md").write_text(link_slot_definitions(args.dismech, commit), encoding="utf-8")
    source = {
        "dismech_commit": commit,
        "class": "ModelMechanismLink",
        "schema": f"{GITHUB}/{commit}/src/dismech/schema/dismech.yaml",
        "emitter": f"{GITHUB}/{commit}/scripts/nam_mining_vars.py",
    }
    (SCHEMA_OUT / "source.json").write_text(json.dumps(source, indent=2) + "\n")
    print(f"link slot definitions: dismech {commit[:10]}")


if __name__ == "__main__":
    main()
