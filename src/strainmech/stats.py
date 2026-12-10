"""Corpus statistics: what the harvest found, and how it compares with the catalog."""

from __future__ import annotations

import json
from collections import Counter, defaultdict

from . import annotations, harvest
from .registry import DATA, Model

# MeSH headings that describe the experimental system rather than the topic.
GENERIC_MESH = {
    "Animals", "Mice", "Humans", "Male", "Female", "Mice, Transgenic", "Mice, Knockout",
    "Mice, Inbred C57BL", "Disease Models, Animal", "Rats", "Cells, Cultured", "Mice, Inbred Strains",
    "Animals, Genetically Modified", "Mice, Mutant Strains", "Aged", "Middle Aged", "Adult",
    "Mice, 129 Strain", "Mice, Inbred BALB C", "Animals, Newborn", "Time Factors", "Models, Animal",
    "Mice, Inbred C3H", "Aging", "Age Factors", "Young Adult", "Adolescent", "Child", "Signal Transduction",
}  # fmt: skip
CENTRAL = {"catalog", "stock_cited", "mgi_curated", "name_title_abstract"}
RECENT_YEARS = 5


def _ranked(counter: Counter) -> list[tuple[str, int]]:
    """Most frequent first, ties broken by name.

    ``Counter.most_common`` leaves ties in insertion order, and these counters
    are filled by iterating a ``set`` of MeSH terms, whose order varies between
    processes with string hash randomisation. So two runs over identical input
    ranked equal-count terms differently, and re-running ``strainmech stats``
    rewrote committed files with no change in the data behind them. Ranking is
    cheap; a diff that means nothing is not.
    """
    return sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))


def _year(paper: dict) -> int | None:
    return int(paper["year"]) if paper["year"].isdigit() else None


def model_stats(model: Model, catalog: dict[int, dict]) -> dict:
    papers = harvest.read_papers(model.id)
    prov = json.loads((harvest.corpus_dir(model.id) / "harvest.json").read_text())
    years = [y for y in map(_year, papers) if y]
    last_full_year = int(prov["harvested"][:4]) - 1

    by_year: dict[int, Counter] = defaultdict(Counter)
    for p in papers:
        if _year(p):
            by_year[_year(p)][p["tier"]] += 1

    combos = Counter(tuple(p["channels"]) for p in papers)
    overlap = [{"channels": list(c), "papers": n} for c, n in combos.most_common()]

    # -- stock citations -------------------------------------------------------
    stock = {}
    for strain in model.strains:
        sid = str(strain.mmrrc_id)
        cited = [p for p in papers if sid in p["stock_citations"]]
        stock[sid] = {
            "label": strain.label,
            "rrid": strain.rrid,
            "orders_3y": strain.orders_3y,
            "papers": len(cited),
            "by_kind": dict(Counter(p["stock_citations"][sid] for p in cited)),
            "by_year": dict(sorted(Counter(_year(p) for p in cited if _year(p)).items())),
        }
    cited_any = [p for p in papers if p["stock_citations"]]
    named = [p for p in papers if p["name_in_body"]]
    ident_year: dict[int, dict] = {}
    for p in named:
        if not _year(p):
            continue
        slot = ident_year.setdefault(_year(p), {"named": 0, "cited": 0})
        slot["named"] += 1
        slot["cited"] += bool(p["stock_citations"])
    recent = [y for y in ident_year if last_full_year - RECENT_YEARS < y <= last_full_year]
    identifiability = {
        "named_in_pmc_body": len(named),
        "citing_a_stock": sum(bool(p["stock_citations"]) for p in named),
        "by_year": dict(sorted(ident_year.items())),
        "recent_window": f"{last_full_year - RECENT_YEARS + 1}-{last_full_year}",
        "recent_named": sum(ident_year[y]["named"] for y in recent),
        "recent_cited": sum(ident_year[y]["cited"] for y in recent),
    }
    multi = sum(len(p["stock_citations"]) > 1 for p in cited_any)

    # -- topics ---------------------------------------------------------------
    central = [p for p in papers if set(p["channels"]) & CENTRAL and p["mesh"]]
    mesh = Counter(m for p in central for m in set(p["mesh_major"]) if m not in GENERIC_MESH)
    recent_cut = last_full_year - RECENT_YEARS
    old = [p for p in central if _year(p) and _year(p) <= recent_cut]
    new = [p for p in central if _year(p) and recent_cut < _year(p) <= last_full_year]
    mesh_old = Counter(m for p in old for m in set(p["mesh_major"]))
    mesh_new = Counter(m for p in new for m in set(p["mesh_major"]))
    mesh_top = []
    for term, n in _ranked(mesh)[:25]:
        mesh_top.append(
            {
                "term": term,
                "papers": n,
                "share": round(n / len(central), 4) if central else 0,
                "share_recent": round(mesh_new[term] / len(new), 4) if new else None,
                "share_earlier": round(mesh_old[term] / len(old), 4) if old else None,
            }
        )
    rising = []
    if len(new) >= 30 and len(old) >= 30:
        for term, n in mesh_new.items():
            if term in GENERIC_MESH or n < max(5, 0.02 * len(new)):
                continue
            share_new, share_old = n / len(new), mesh_old[term] / len(old)
            if share_new >= 2 * share_old:
                rising.append(
                    {"term": term, "recent_papers": n, "share_recent": round(share_new, 4), "share_earlier": round(share_old, 4)}
                )
        rising.sort(key=lambda r: (-r["recent_papers"], r["term"]))

    journals = Counter(p["journal"] for p in papers if set(p["channels"]) & CENTRAL and p["journal"])
    top_cited = sorted(
        (p for p in papers if set(p["channels"]) & CENTRAL), key=lambda p: -p["cited_in_pmc"]
    )[:15]

    cat_records = [catalog[s.mmrrc_id] for s in model.strains]
    summary = {
        "model": model.id,
        "label": model.label,
        "harvested": prov["harvested"],
        "papers_total": len(papers),
        "tier_counts": prov["tier_counts"],
        "channel_counts": prov["channel_counts"],
        "first_year": min(years) if years else None,
        "last_year": max(years) if years else None,
        "peak_year": max(by_year, key=lambda y: sum(by_year[y].values())) if by_year else None,
        "by_year": {y: dict(c) for y, c in sorted(by_year.items())},
        "channel_overlap": overlap,
        "stock": stock,
        "papers_citing_more_than_one_stock": multi,
        "identifiability": identifiability,
        "stock_verification": prov["stock_verification"],
        "loose_alias_counts": prov["loose_alias_counts"],
        "names_searched": prov.get("names_searched", []),
        "mgi": prov["mgi"],
        "central_papers": len(central),
        "reviews": sum(p["is_review"] for p in papers if set(p["channels"]) & CENTRAL),
        "preprints": sum(p["is_preprint"] for p in papers),
        "in_pmc": sum(p["in_pmc"] for p in papers),
        "mesh_top": mesh_top,
        "mesh_rising": rising[:12],
        "journals_top": [{"journal": j, "papers": n} for j, n in journals.most_common(10)],
        "top_cited": [
            {k: p[k] for k in ("pmid", "title", "authors", "journal", "year", "cited_in_pmc", "tier")}
            for p in top_cited
        ],
        "catalog": {
            "pmids_listed": sorted({p for r in cat_records for p in r.get("catalog_pmids", [])}, key=int),
            "mp_terms": {str(r["mmrrc_id"]): len(annotations.catalog_mp_terms(r)) for r in cat_records},
            "research_applications": sorted({a for r in cat_records for a in r.get("research_applications") or []}),
        },
    }
    (harvest.corpus_dir(model.id) / "stats.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
    return summary


def overview(models: list[Model], catalog: dict[int, dict]) -> dict:
    """One row per model and per strain, for the cross-strain report."""
    rows, strain_rows = [], []
    for model in models:
        path = harvest.corpus_dir(model.id) / "stats.json"
        if not path.exists():
            continue
        s = json.loads(path.read_text())
        ident = s["identifiability"]
        rows.append(
            {
                "model": model.id,
                "label": model.label,
                "model_type": model.model_type,
                "disease_area": model.disease_area,
                "strains": [st.mmrrc_id for st in model.strains],
                "orders_3y": model.orders_3y,
                "papers_total": s["papers_total"],
                "tier_counts": s["tier_counts"],
                "channel_counts": s["channel_counts"],
                "catalog_pmids": len(s["catalog"]["pmids_listed"]),
                "mgi_references": sum(m["references"] for m in s["mgi"]),
                "named_in_pmc_body": ident["named_in_pmc_body"],
                "citing_a_stock": ident["citing_a_stock"],
                "first_year": s["first_year"],
                "peak_year": s["peak_year"],
                "loose_alias_counts": s["loose_alias_counts"],
            }
        )
        for strain in model.strains:
            st = s["stock"][str(strain.mmrrc_id)]
            rec = catalog[strain.mmrrc_id]
            strain_rows.append(
                {
                    "mmrrc_id": strain.mmrrc_id,
                    "stock_id": strain.stock_id,
                    "model": model.id,
                    "label": strain.label,
                    "center": strain.center,
                    "orders_3y": strain.orders_3y,
                    "stock_cited_papers": st["papers"],
                    "by_kind": st["by_kind"],
                    "catalog_pmids": len(rec.get("catalog_pmids", [])),
                    "catalog_mp_terms": len(annotations.catalog_mp_terms(rec)),
                    "catalog_research_applications": rec.get("research_applications") or [],
                    "verification": s["stock_verification"][str(strain.mmrrc_id)],
                }
            )
    out = {"models": rows, "strains": strain_rows}
    (DATA / "corpus" / "overview.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    return out
