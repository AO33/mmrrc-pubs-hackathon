"""Build the phenotype pack: what a curator reads to fill a model's phenotype table.

The backbone is the selection already made for the model's evidence pack
(``data/evidence_packs/<model>.selection.json``), so no new literature search
is run. The pack adds what phenotype curation needs on top of the abstracts:

* what the catalog and MGI already say, so the curator uses the same terms and
  can see what is new;
* for each paper, the stock it cites (and the sentence around the number), the
  terms MGI curated from it, and the sentences of its full text that name the
  strain or background;
* a split into parts of about 40 papers, so that one curator (or one agent)
  works on a bounded piece and every paper is accounted for.

Output: ``data/phenotype_packs/<model>.partN.md`` and ``<model>.manifest.json``.
"""

from __future__ import annotations

import json
import re

from . import harvest, mp, ncbi, pheno_sources, references
from .registry import DATA, Model

PACKS = DATA / "phenotype_packs"
EVIDENCE_PACKS = DATA / "evidence_packs"
PART_SIZE = 40


def abstract_of(reference: str, online: bool = False) -> tuple[str, str]:
    """Title and abstract of a cached PubMed record."""
    loaded = references.load(reference, online=online)
    if not loaded:
        return "", ""
    title = str(loaded["meta"].get("title") or "")
    body = loaded["text"].split("## Abstract", 1)
    abstract = body[1].strip() if len(body) > 1 else ""
    return title, "" if abstract.startswith("(no abstract") else abstract


def select(model: Model, stock_cited: int = 0, add_pmids: list[str] | None = None) -> list[dict]:
    """Papers of the pack, in order: the evidence-pack selection, then any additions."""
    path = EVIDENCE_PACKS / f"{model.id}.selection.json"
    if not path.exists():
        raise SystemExit(f"[{model.id}] no evidence-pack selection: run `strainmech pack {model.id}` first")
    corpus = {p["pmid"]: p for p in harvest.read_papers(model.id) if p["pmid"]}
    chosen: list[dict] = []
    seen: set[str] = set()

    def add(pmid: str, why: list[str]) -> None:
        if pmid and pmid not in seen:
            seen.add(pmid)
            chosen.append({"pmid": pmid, "reasons": why})

    for entry in json.loads(path.read_text()):
        add(entry["pmid"], entry.get("reasons", []))
    if stock_cited:
        for strain in model.strains:
            cited = [p for p in corpus.values() if str(strain.mmrrc_id) in p["stock_citations"] and not p["is_review"]]
            cited.sort(key=lambda p: -p["cited_in_pmc"])
            added = 0
            for paper in cited:
                if added >= stock_cited:
                    break
                if paper["pmid"] not in seen:
                    add(paper["pmid"], [f"cites stock {strain.stock_id} (added for the phenotype table)"])
                    added += 1
    for pmid in add_pmids or []:
        add(str(pmid).replace("PMID:", "").strip(), ["added by the curator"])
    for entry in chosen:
        entry["paper"] = corpus.get(entry["pmid"], {})
    return chosen


def _catalog_block(model: Model, catalog: dict[int, dict], gqc: dict[int, dict], full: bool, ontology=None) -> list[str]:
    lines = ["## 1. What the catalog says today", ""]
    for strain in model.strains:
        record = catalog[strain.mmrrc_id]
        reference = references.cache_catalog(record)
        terms = record.get("bulk", {}).get("mp_terms", [])
        lines += [
            f"### {reference} — {record['strain_name']}",
            "",
            f"- Stock `{strain.stock_id}` · background in the catalog: {strain.background}",
        ]
        if gqc.get(strain.mmrrc_id):
            lines.append(f"- GQC summary: {gqc[strain.mmrrc_id]['summary']}")
        lines.append(
            f"- Mammalian Phenotype terms in the catalog ({len(terms)}): "
            # The catalog's bulk export pairs labels with the wrong identifiers after any label that
            # contains a comma, so the label printed here is the ontology's own for the identifier.
            + ("; ".join(f"{(ontology.label(t['id']) if ontology else '') or t['label']} ({t['id']})" for t in terms) if terms else "none")
        )
        table = record.get("mp_annotations", [])
        if table:
            lines.append("- Genotype-level terms shown on the catalog page:")
            for a in table:
                lines.append(
                    f"  - {a['mp_label']} ({a['mp_id']}) · {a['allelic_composition']} · background {a['genetic_background']}"
                    + (f" · PMID:{a['pmid']}" if a["pmid"] else "")
                )
        lines.append("")
        if full:
            for title, key in (("Phenotype", "phenotype"), ("Special considerations", "special_considerations"), ("Breeding considerations", "breeding_considerations")):
                if record.get(key) and record[key] not in ("N/A",):
                    lines += [f"**{title} (quote from `{reference}`).** {record[key]}", ""]
    return lines


def build(
    model: Model,
    catalog: dict[int, dict],
    gqc: dict[int, dict],
    *,
    part_size: int = PART_SIZE,
    stock_cited: int = 0,
    add_pmids: list[str] | None = None,
    fulltext: bool = True,
    log=print,
) -> list[str]:
    selection = select(model, stock_cited=stock_cited, add_pmids=add_pmids)
    pmids = [e["pmid"] for e in selection]
    missing = [p for p in pmids if not references.path_for(f"PMID:{p}").exists()]
    if missing:
        references.cache_pubmed(ncbi.pubmed_records(missing))

    ontology = mp.load()
    mgi_by_pmid: dict[str, list[dict]] = {}
    for row in pheno_sources.mgi_annotations(model, catalog):
        for pmid in row["pmids"].split("|"):
            if pmid:
                mgi_by_pmid.setdefault(pmid, []).append(row)
    statements = pheno_sources.strain_statements(model, catalog, pmids, log=log) if fulltext else pheno_sources.read_statements(model.id)
    pheno_sources.impc(model, catalog)

    contexts: dict[str, list[dict]] = {}
    path = harvest.corpus_dir(model.id) / "stock_contexts.tsv"
    if path.exists():
        import csv

        with path.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle, delimiter="\t"):
                contexts.setdefault(row["pmid"], []).append(row)
    strain_by_id = {str(s.mmrrc_id): s for s in model.strains}

    PACKS.mkdir(parents=True, exist_ok=True)
    for old in PACKS.glob(f"{model.id}.part*.md"):
        old.unlink()
    parts = [selection[i : i + part_size] for i in range(0, len(selection), part_size)] or [[]]
    # Do not leave a last part of a handful of papers: fold it into the one before.
    if len(parts) > 1 and len(parts[-1]) < part_size // 4:
        parts[-2].extend(parts.pop())
    manifest, written = [], []
    number = 0
    for index, part in enumerate(parts, 1):
        name = f"part{index}"
        lines = [
            f"# Phenotype pack: {model.label} — {name} of {len(parts)}",
            "",
            f"Model id `{model.id}` · {len(part)} papers in this part, {len(selection)} in the pack · "
            f"write `kb/phenotypes/{model.id}/{name}.yaml` · MP release {ontology.version}",
            "",
            "Quote titles and abstracts exactly as printed here. Cite a paper as `PMID:<n>` and the catalog text as `MMRRC:<stock id>`.",
            "",
            f"Alleles of this model: {', '.join(f'`{a}`' for a in pheno_sources.model_alleles(model, catalog, online=False)) or 'see the strain names below'}",
            "",
        ]
        lines += _catalog_block(model, catalog, gqc, full=index == 1, ontology=ontology)
        if index == 1:
            lines += [
                "Annotate the catalog's phenotype text above as well (reference `MMRRC:<stock id>`), one row per phenotype statement.",
                "",
            ]
        lines += ["## 2. Papers", ""]
        for entry in part:
            number += 1
            pmid, paper = entry["pmid"], entry["paper"]
            title, abstract = abstract_of(f"PMID:{pmid}")
            meta = references.load(f"PMID:{pmid}", online=False)
            info = (meta or {}).get("meta", {})
            flags = []
            if paper.get("is_review") or "review" in str(paper.get("pub_types", "")).lower():
                flags.append("REVIEW")
            lines += [
                f"### [{number}] PMID:{pmid} — {title or paper.get('title', '')}",
                "",
                f"{paper.get('authors') or info.get('authors', '')} · *{paper.get('journal') or info.get('journal', '')}* "
                f"{paper.get('year') or info.get('year', '')} · tier: {paper.get('tier', 'not in corpus')}"
                + (f" · **{' '.join(flags)}**" if flags else ""),
                "",
            ]
            for sid, kind in (paper.get("stock_citations") or {}).items():
                strain = strain_by_id.get(sid)
                if strain is None:
                    continue
                context = next((c["context"] for c in contexts.get(pmid, []) if c["strain"] == sid and c["context"]), "")
                lines.append(
                    f"- Cites stock `{strain.stock_id}` ({strain.background})"
                    + (f": “…{context}…”" if context else " (full text not downloadable, context not shown)")
                )
            for statement in statements.get(pmid, []):
                lines.append(f"- Strain statement in the full text: “{statement['sentence']}”")
            if mgi_by_pmid.get(pmid):
                seen_terms = []
                for row in mgi_by_pmid[pmid]:
                    text = f"{ontology.label(row['mp_id']) or row['mp_id']} ({row['mp_id']}) [{row['allelic_composition']}; {row['genetic_background']}]"
                    if text not in seen_terms:
                        seen_terms.append(text)
                lines.append("- MGI curated from this paper: " + "; ".join(seen_terms[:25]) + (" …" if len(seen_terms) > 25 else ""))
            lines += ["", abstract or "(no abstract in PubMed)", ""]
            manifest.append(
                {
                    "pmid": pmid,
                    "part": name,
                    "tier": paper.get("tier", ""),
                    "year": paper.get("year", ""),
                    "stock_citations": paper.get("stock_citations") or {},
                    "has_abstract": bool(abstract),
                    "is_review": "REVIEW" in flags,
                    "reasons": entry["reasons"],
                }
            )
        out = PACKS / f"{model.id}.{name}.md"
        out.write_text("\n".join(lines), encoding="utf-8")
        written.append(str(out))
    (PACKS / f"{model.id}.manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    return written


def manifest(model_id: str) -> list[dict]:
    path = PACKS / f"{model_id}.manifest.json"
    return json.loads(path.read_text()) if path.exists() else []


def strain_tokens(text: str) -> set[str]:
    """Strain-like words in a background statement: anything with a capital and a digit, or all capitals."""
    out = set()
    for token in re.findall(r"[A-Za-z0-9][A-Za-z0-9/.;]*", text):
        for piece in re.split(r"[/.;]", token):
            if len(piece) >= 2 and (re.search(r"\d", piece) or piece.isupper()) and re.search(r"[A-Za-z]", piece):
                out.add(piece.lower())
    return out
