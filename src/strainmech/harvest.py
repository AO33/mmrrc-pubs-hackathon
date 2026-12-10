"""Assemble the literature corpus for one model (allele set).

Five channels are harvested. They differ in how strongly a hit says "this
paper used this exact stock", which is what the tier records:

``catalog``
    References the MMRRC Strain Detail Sheet already lists.
``stock_cited``
    The MMRRC stock number / RRID, or an equivalent repository stock number,
    appears in the paper's full text (PMC). This is the only channel that
    resolves a paper to one stock, and so to one genetic background.
``mgi_curated``
    The paper is on MGI's curated reference list for the allele. Allele-level:
    a curator tied the paper to this allele, on any background.
``name_title_abstract``
    A model name appears in the title or abstract (PubMed), so the model is
    central to the paper. Name-level: nobody checked which stock was used.
``name_fulltext``
    A model name appears only in the body text (PMC). Often a methods mention,
    a comparison, or a discussion of someone else's work.

Stock-number hits are *verified* against the article's full text whenever PMC
releases the XML: the number must sit next to a repository keyword, otherwise
the hit is discarded as a coincidence.
"""

from __future__ import annotations

import csv
import datetime as dt
import gzip
import json
import re
from pathlib import Path

from . import http, ncbi
from .registry import DATA, ROOT, Model, Strain

MGI_REF_PAGE = "https://www.informatics.jax.org/reference/allele/{allele}"
MGI_REF_REPORT = "https://www.informatics.jax.org/reference/report.txt"

TIERS = ["catalog", "stock_cited", "mgi_curated", "name_title_abstract", "name_fulltext"]
CITATION_KINDS = ["unverified_strict", "vendor_number", "repository_id", "rrid"]
CENTERS = "JAX|UNC|UCD|MU"
VENDOR_WORDS = re.compile(
    r"MMRRC|Mutant Mouse Resource|Jackson|\bJAX\b|\bJax\b|IMSR|RRID|stock|strain\s*(?:#|no\b|number)|catalog",
    re.I,
)
WINDOW = 160

PAPER_COLUMNS = [
    "key", "pmid", "pmcid", "doi", "year", "journal", "title", "authors", "cited_in_pmc",
    "in_pmc", "name_in_body", "is_open_access", "is_review", "is_preprint", "pub_types",
    "tier", "channels", "stock_citations", "mesh_major", "mesh",
]  # fmt: skip


# --------------------------------------------------------------------------- MGI


def mgi_references(allele_id: str) -> list[dict]:
    """MGI's curated reference list for an allele (PMID + citation text)."""
    page = http.get(MGI_REF_PAGE.format(allele=allele_id))
    match = re.search(r"alleleKey=(\d+)", page or "")
    if not match:
        return []
    report = http.get(MGI_REF_REPORT, {"alleleKey": match.group(1), "results": 20000})
    refs = []
    for line in (report or "").splitlines():
        parts = line.rstrip("\r").split("\t")
        if len(parts) >= 2 and parts[0].strip().isdigit():
            refs.append({"pmid": parts[0].strip(), "citation": parts[1].strip()})
    return refs


# ------------------------------------------------------------------ query building


def allele_spellings(catalog_records: list[dict]) -> list[str]:
    """Plain-text spellings of the catalog's allele symbols.

    ``Scn1a<tm1Kea>`` is printed as "Scn1atm1Kea" once superscripts are lost,
    or as "Scn1a tm1Kea"; both are searched.
    """
    out: list[str] = []
    for record in catalog_records:
        for allele in record.get("bulk", {}).get("alleles", []):
            symbol = allele.get("symbol", "")
            if "<" not in symbol:
                continue
            gene, rest = symbol.split("<", 1)
            rest = rest.rstrip(">")
            out.extend([f"{gene}{rest}", f"{gene} {rest}"])
    return sorted(set(out))


def context_terms(model: Model, catalog_records: list[dict]) -> list[str]:
    """Words that tie a bare stock number to this model: names and gene symbols."""
    terms = set(model.aliases) | set(model.loose_aliases)
    for record in catalog_records:
        for gene in record.get("bulk", {}).get("genes", []):
            if gene.get("symbol") and len(gene["symbol"]) > 2:
                terms.add(gene["symbol"])
    return sorted(terms)


def stock_queries(strain: Strain, context: list[str]) -> list[dict]:
    """PMC full-text queries for one strain's identifiers.

    ``strict`` queries are identifier strings that cannot plausibly mean
    anything else. ``loose`` queries catch "Jackson Laboratory, stock #34848"
    style citations and are only trusted after full-text verification.
    """
    n = strain.mmrrc_id
    padded = f"{n:06d}"
    ctx = ncbi.any_of([f'"{c}"' for c in context]) if context else ""
    strict_mmrrc = [
        f'"MMRRC_{padded}"', f'"MMRRC_{n}"', f'"MMRRC {padded}"', f'"MMRRC {n}"',
        f'"{padded}-{strain.center}"', f'"{n}-{strain.center}"',
        f'"MMRRC stock {padded}"', f'"MMRRC stock {n}"', f'"MMRRC strain {padded}"', f'"MMRRC strain {n}"',
    ]  # fmt: skip
    vendors = "(MMRRC OR Jackson OR JAX)" if strain.center == "JAX" else '(MMRRC OR "Mutant Mouse")'
    loose = f'("{padded}" OR "{n}") AND {vendors}' + (f" AND {ctx}" if ctx else "")
    target = f"MMRRC:{strain.stock_id}"
    queries = [
        {"target": target, "strictness": "strict", "query": ncbi.any_of(strict_mmrrc)},
        {"target": target, "strictness": "loose", "query": loose},
    ]
    for other in strain.equivalent_strains:
        number, repo = other["number"], other["repository"]
        short = number.lstrip("0")
        strict = f'("IMSR_{repo}:{number}" OR "{repo}:{number}" OR ("{number}" AND (Jackson OR JAX)))'
        loose = f'("{number}" OR "{short}") AND (Jackson OR JAX)' + (f" AND {ctx}" if ctx else "")
        queries.append({"target": f"{repo}:{number}", "strictness": "strict", "query": strict})
        queries.append({"target": f"{repo}:{number}", "strictness": "loose", "query": loose})
    return queries


# ---------------------------------------------------------------- text verification


def classify_stock_mention(text: str, target: str) -> tuple[str, str]:
    """Find the strongest mention of a stock number in an article's text.

    Returns ``(kind, context)`` where ``kind`` is one of

    * ``rrid``           written as a resolvable RRID
    * ``repository_id``  repository-qualified number (``MMRRC ... 034848``,
      ``034848-JAX``, ``JAX:008730``)
    * ``vendor_number``  bare number next to a vendor/stock keyword
    * ``""``             the number never appears in a stock context
    """
    repo, number = target.split(":")
    short = number.split("-")[0].lstrip("0")
    # the number, optional leading zeros, not embedded in a longer number
    pattern = re.compile(rf"(?<![\d.,])0{{0,3}}{short}(?![\d])")
    rank = {"": 0, "vendor_number": 1, "repository_id": 2, "rrid": 3}
    best, best_context = "", ""
    for match in pattern.finditer(text):
        lo, hi = max(0, match.start() - WINDOW), min(len(text), match.end() + WINDOW)
        window = text[lo:hi]
        near = text[max(0, match.start() - 40) : min(len(text), match.end() + 12)]
        kind = ""
        if repo == "MMRRC":
            if re.search(rf"RRID\s*:?\s*MMRRC[_:\s]*0*{short}", window, re.I):
                kind = "rrid"
            elif re.search(rf"MMRRC[^.;]{{0,40}}0*{short}", near, re.I) or re.search(
                rf"0*{short}\s*-\s*(?:{CENTERS})\b", near
            ):
                kind = "repository_id"
            elif VENDOR_WORDS.search(window):
                kind = "vendor_number"
        else:
            if re.search(rf"IMSR_{repo}[_:\s]*0*{short}", window, re.I):
                kind = "rrid"
            elif re.search(rf"\b{repo}\s*[:#]?\s*0*{short}", near, re.I):
                kind = "repository_id"
            elif re.search(r"Jackson|\bJAX\b|\bJax\b", window) and VENDOR_WORDS.search(window):
                kind = "vendor_number"
        if rank[kind] > rank[best]:
            best, best_context = kind, window.strip()
    return best, best_context


# ----------------------------------------------------------------------- harvest


def _blank(pmid: str = "", pmcid: str = "") -> dict:
    return {
        "key": f"PMID:{pmid}" if pmid else pmcid,
        "pmid": pmid, "pmcid": pmcid, "doi": "", "title": "", "authors": "", "journal": "", "year": "",
        "pub_types": "", "mesh": [], "mesh_major": [], "keywords": [], "abstract": "",
        "cited_in_pmc": "", "is_open_access": False, "channels": set(), "stock_citations": {},
    }  # fmt: skip


def harvest_model(model: Model, catalog: dict[int, dict], *, verify: bool = True, log=print) -> dict:
    """Run every channel for one model and write ``data/corpus/<model>/``."""
    records = [catalog[s.mmrrc_id] for s in model.strains]
    papers: dict[str, dict] = {}
    pmc_index: dict[str, str] = {}
    provenance: dict = {
        "model": model.id,
        "harvested": dt.date.today().isoformat(),
        "sources": {
            "pubmed": "NCBI E-utilities, db=pubmed (title, abstract, MeSH)",
            "pmc": "NCBI E-utilities, db=pmc (full text)",
            "mgi": "https://www.informatics.jax.org/reference/allele/<MGI id>",
            "mmrrc": "https://www.mmrrc.org/catalog/sds.php?mmrrc_id=<id>",
        },
        "queries": [],
        "channel_counts": {},
    }

    def paper_for(pmid: str = "", pmcid: str = "") -> dict:
        key = f"PMID:{pmid}" if pmid else pmc_index.get(pmcid, pmcid)
        if pmcid and pmcid in pmc_index:
            key = pmc_index[pmcid]
        paper = papers.get(key)
        if paper is None:
            paper = _blank(pmid, pmcid)
            papers[paper["key"]] = paper
        if pmcid:
            paper["pmcid"] = paper["pmcid"] or pmcid
            pmc_index[pmcid] = paper["key"]
        return paper

    def add_pmc_hits(uids: list[str], channel: str | None) -> list[dict]:
        hits = []
        for summary in ncbi.pmc_summaries(uids):
            paper = paper_for(summary["pmid"], summary["pmcid"])
            for field in ("doi", "title", "authors", "journal", "year"):
                paper[field] = paper[field] or summary[field]
            if channel:
                paper["channels"].add(channel)
            hits.append(paper)
        return hits

    # -- names -------------------------------------------------------------
    names = sorted(set(model.aliases) | set(allele_spellings(records)))
    provenance["names_searched"] = names
    oa_pmc: set[str] = set()
    if names:
        tiab_q = ncbi.any_of(
            [ncbi.pubmed_tiab(n) for n in names]
            + [
                ncbi.pubmed_guarded(g["phrase"], g["requires"])
                for g in model.guarded_aliases
                if "tiab" in g.get("fields", ["tiab", "body"])
            ]
        )
        body_q = ncbi.any_of(
            [ncbi.pmc_body(n) for n in names]
            + [
                ncbi.pmc_guarded(g["phrase"], g["requires"])
                for g in model.guarded_aliases
                if "body" in g.get("fields", ["tiab", "body"])
            ]
        )
        tiab_pmids = ncbi.esearch("pubmed", tiab_q)
        for pmid in tiab_pmids:
            paper_for(pmid)["channels"].add("name_title_abstract")
        body_uids = ncbi.esearch("pmc", body_q)
        log(f"  name in title/abstract: {len(tiab_pmids)}; name in PMC body text: {len(body_uids)}")
        for paper in add_pmc_hits(body_uids, None):
            paper["name_in_body"] = True
            if "name_title_abstract" not in paper["channels"]:
                paper["channels"].add("name_fulltext")
        oa_pmc = {f"PMC{u}" for u in ncbi.esearch("pmc", f'{body_q} AND "open access"[filter]')}
        provenance["queries"] += [
            {"channel": "name_title_abstract", "database": "pubmed", "query": tiab_q, "hits": len(tiab_pmids)},
            {"channel": "name_fulltext", "database": "pmc", "query": body_q, "hits": len(body_uids)},
        ]
    provenance["loose_alias_counts"] = [
        {
            "alias": alias,
            "pmc_body_hits": ncbi.esearch_count("pmc", ncbi.pmc_body(alias)),
            "pubmed_title_abstract_hits": ncbi.esearch_count("pubmed", ncbi.pubmed_tiab(alias)),
        }
        for alias in model.loose_aliases
    ]

    # -- MGI curated allele references and catalog references ----------------
    mgi_pmids: set[str] = set()
    provenance["mgi"] = []
    for allele in model.mgi_alleles:
        refs = mgi_references(allele)
        provenance["mgi"].append({"allele": allele, "references": len(refs)})
        mgi_pmids.update(r["pmid"] for r in refs)
    for pmid in mgi_pmids:
        paper_for(pmid)["channels"].add("mgi_curated")
    catalog_pmids = {p for r in records for p in r.get("catalog_pmids", [])}
    for pmid in catalog_pmids:
        paper_for(pmid)["channels"].add("catalog")
    provenance["catalog_pmids"] = sorted(catalog_pmids, key=int)
    log(f"  MGI curated references: {len(mgi_pmids)}; catalog references: {len(catalog_pmids)}")

    # -- stock identifiers ----------------------------------------------------
    context = context_terms(model, records)
    contexts_rows: list[dict] = []
    provenance["stock_verification"] = {}
    for strain in model.strains:
        summary = {"candidates": 0, "verified": 0, "rejected": 0, "strict_unverifiable": 0, "loose_unverifiable": 0}
        candidates: dict[tuple[str, str], bool] = {}
        for q in stock_queries(strain, context):
            uids = ncbi.esearch("pmc", q["query"])
            provenance["queries"].append(
                {"channel": "stock_cited", "database": "pmc", "strain": strain.mmrrc_id, **q, "hits": len(uids)}
            )
            for uid in uids:
                slot = (f"PMC{uid}", q["target"])
                candidates[slot] = candidates.get(slot, False) or q["strictness"] == "strict"
        pmcids = sorted({p for p, _ in candidates})
        summary["candidates"] = len(pmcids)
        texts = ncbi.pmc_fulltexts(pmcids) if verify else {}
        accepted: dict[str, dict] = {}
        for (pmcid, target), strict in candidates.items():
            text = texts.get(pmcid)
            if text:
                kind, snippet = classify_stock_mention(text, target)
                if not kind:
                    continue
            elif strict:
                kind, snippet = "unverified_strict", ""
            else:
                continue
            best = accepted.get(pmcid)
            if best is None or CITATION_KINDS.index(kind) > CITATION_KINDS.index(best["kind"]):
                accepted[pmcid] = {"kind": kind, "target": target, "context": snippet}
        for pmcid in pmcids:
            if pmcid in accepted:
                summary["verified" if accepted[pmcid]["kind"] != "unverified_strict" else "strict_unverifiable"] += 1
            elif texts.get(pmcid):
                summary["rejected"] += 1
            else:
                summary["loose_unverifiable"] += 1
        uid_list = [p.replace("PMC", "") for p in accepted]
        by_pmcid = {p["pmcid"]: p for p in add_pmc_hits(uid_list, "stock_cited")}
        for pmcid, hit in accepted.items():
            paper = by_pmcid.get(pmcid)
            if paper is None:
                continue
            paper["stock_citations"][str(strain.mmrrc_id)] = hit["kind"]
            contexts_rows.append(
                {
                    "key": paper["key"], "pmid": paper["pmid"], "pmcid": pmcid, "year": paper["year"],
                    "strain": strain.mmrrc_id, "matched": hit["target"], "kind": hit["kind"],
                    "context": hit["context"],
                }  # fmt: skip
            )
        log(f"  stock {strain.mmrrc_id}: {summary}")
        provenance["stock_verification"][str(strain.mmrrc_id)] = summary

    # -- PubMed metadata for every paper the model is central to ------------
    detail_pmids = [
        p["pmid"] for p in papers.values()
        if p["pmid"] and p["channels"] & {"catalog", "stock_cited", "mgi_curated", "name_title_abstract"}
    ]  # fmt: skip
    for record in ncbi.pubmed_records(detail_pmids):
        paper = papers.get(f"PMID:{record['pmid']}")
        if paper is None:
            continue
        pmcid = paper["pmcid"] or record["pmcid"]
        paper.update({k: v for k, v in record.items() if v or k not in paper})
        paper["pmcid"] = pmcid
    # Citation counts are a ranking signal for the papers about the model; the
    # full-text-only tier is counted, not ranked, so it is not looked up.
    citations = ncbi.cited_in_pmc(detail_pmids)
    log(f"  PubMed records: {len(detail_pmids)}; citation counts: {len(citations)}")

    # -- finalise ------------------------------------------------------------
    rows = []
    name_only = {"name_title_abstract", "name_fulltext"}
    provenance["dropped_before_first_report"] = 0
    for paper in papers.values():
        if not paper["channels"]:
            continue
        year = str(paper["year"])
        if (
            model.first_report_year
            and paper["channels"] <= name_only
            and year.isdigit()
            and int(year) < model.first_report_year
        ):
            # A paper older than the model cannot be about it: a name collision.
            provenance["dropped_before_first_report"] += 1
            continue
        if paper["pmid"]:
            paper["cited_in_pmc"] = citations.get(paper["pmid"], 0)
        types = paper["pub_types"].lower()
        paper["is_review"] = "review" in types
        paper["is_preprint"] = "preprint" in types
        paper["in_pmc"] = bool(paper["pmcid"])
        paper["is_open_access"] = paper["pmcid"] in oa_pmc
        paper["tier"] = next(t for t in TIERS if t in paper["channels"])
        rows.append(paper)
    rows.sort(key=lambda p: (TIERS.index(p["tier"]), -(p["cited_in_pmc"] or 0), p["key"]))
    for tier in TIERS:
        provenance["channel_counts"][tier] = sum(tier in p["channels"] for p in rows)
    provenance["tier_counts"] = {t: sum(p["tier"] == t for p in rows) for t in TIERS}
    provenance["papers_total"] = len(rows)
    provenance["name_in_pmc_body"] = sum(bool(p.get("name_in_body")) for p in rows)

    write_corpus(model.id, rows, contexts_rows, provenance)
    return provenance


def corpus_dir(model_id: str) -> Path:
    return DATA / "corpus" / model_id


def write_corpus(model_id: str, rows: list[dict], contexts: list[dict], provenance: dict) -> None:
    out = corpus_dir(model_id)
    out.mkdir(parents=True, exist_ok=True)
    with (out / "papers.tsv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, PAPER_COLUMNS, delimiter="\t", extrasaction="ignore")
        writer.writeheader()
        for p in rows:
            row = dict(p)
            authors = [a.strip() for a in p["authors"].rstrip(".").split(",") if a.strip()]
            row["authors"] = (authors[0] + (" et al." if len(authors) > 1 else "")) if authors else ""
            row["channels"] = ";".join(t for t in TIERS if t in p["channels"])
            row["stock_citations"] = ";".join(f"{k}:{v}" for k, v in sorted(p["stock_citations"].items()))
            row["mesh_major"] = "|".join(p["mesh_major"])
            row["mesh"] = "|".join(p["mesh"])
            for flag in ("in_pmc", "name_in_body", "is_open_access", "is_review", "is_preprint"):
                row[flag] = int(bool(p.get(flag)))
            writer.writerow(row)
    with (out / "strain_contexts.tsv").open("w", newline="", encoding="utf-8") as handle:
        columns = ["key", "pmid", "pmcid", "year", "strain", "matched", "kind", "context"]
        writer = csv.DictWriter(handle, columns, delimiter="\t")
        writer.writeheader()
        writer.writerows(sorted(contexts, key=lambda r: (r["strain"], r["year"], r["key"])))
    (out / "harvest.json").write_text(json.dumps(provenance, indent=2, ensure_ascii=False) + "\n")

    # Abstracts are kept out of git: they are bulky and can be re-fetched.
    cache = ROOT / ".cache" / "corpus" / model_id
    cache.mkdir(parents=True, exist_ok=True)
    with gzip.open(cache / "abstracts.jsonl.gz", "wt", encoding="utf-8") as handle:
        for p in rows:
            if p.get("abstract"):
                record = {"key": p["key"], "pmid": p["pmid"], "abstract": p["abstract"], "keywords": p["keywords"]}
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def read_papers(model_id: str) -> list[dict]:
    path = corpus_dir(model_id) / "papers.tsv"
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    for row in rows:
        row["cited_in_pmc"] = int(row["cited_in_pmc"] or 0)
        row["channels"] = [c for c in row["channels"].split(";") if c]
        row["mesh"] = [m for m in row["mesh"].split("|") if m]
        row["mesh_major"] = [m for m in row["mesh_major"].split("|") if m]
        row["stock_citations"] = dict(c.split(":") for c in row["stock_citations"].split(";") if c)
        for flag in ("in_pmc", "name_in_body", "is_open_access", "is_review", "is_preprint"):
            row[flag] = row.get(flag) == "1"
    return rows


def read_abstracts(model_id: str) -> dict[str, dict]:
    path = ROOT / ".cache" / "corpus" / model_id / "abstracts.jsonl.gz"
    out: dict[str, dict] = {}
    if path.exists():
        with gzip.open(path, "rt", encoding="utf-8") as handle:
            for line in handle:
                rec = json.loads(line)
                out[rec["key"]] = rec
    return out
