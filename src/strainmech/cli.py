"""Command line entry point: ``strainmech <stage> [model ...]``.

Stages run in order; each reads what the previous one wrote under ``data/``.

    catalog    snapshot the MMRRC catalog records
    harvest    build the literature corpus per model
    stats      corpus statistics
    pack       evidence pack for curation (ranked abstracts)
    prompt     deep-research prompt for one strain (templates/strain_research/)
    validate   check curated mechanism cards
    render     HTML reports
    export     cards as dismech `animal_models` blocks
    annotations  MMRRC and MGI phenotype annotations, as parquet

Helpers for curators:

    find       search a model's corpus (titles and abstracts) with a regular expression
    term       look up an ontology term by identifier, or search by label
"""

from __future__ import annotations

import argparse
import json
import sys

from .registry import DATA, load_models


def _select(ids: list[str]):
    models = load_models()
    if not ids:
        return models
    known = {m.id: m for m in models}
    unknown = [i for i in ids if i not in known]
    if unknown:
        sys.exit(f"unknown model id(s): {', '.join(unknown)}. Known: {', '.join(known)}")
    return [known[i] for i in ids]


def load_catalog() -> dict[int, dict]:
    path = DATA / "catalog" / "snapshot.json"
    if not path.exists():
        sys.exit("no catalog snapshot yet: run `strainmech catalog` first")
    return {int(k): v for k, v in json.loads(path.read_text()).items()}


def cmd_catalog(args) -> None:
    from . import catalog

    ids = [s.mmrrc_id for m in load_models() for s in m.strains]
    snap = catalog.snapshot(ids)
    out = DATA / "catalog"
    out.mkdir(parents=True, exist_ok=True)
    (out / "snapshot.json").write_text(json.dumps(snap, indent=2, ensure_ascii=False) + "\n")
    print(f"catalog snapshot: {len(snap)} strains -> {out / 'snapshot.json'}")


def cmd_harvest(args) -> None:
    from . import harvest

    catalog = load_catalog()
    for model in _select(args.models):
        print(f"[{model.id}] harvesting", flush=True)
        prov = harvest.harvest_model(
            model, catalog, verify=not args.no_verify, log=lambda m: print(m, flush=True)
        )
        print(f"[{model.id}] {prov['papers_total']} papers: {prov['channel_counts']}", flush=True)


def cmd_stats(args) -> None:
    from . import harvest, stats

    catalog = load_catalog()
    for model in _select(args.models):
        if not (harvest.corpus_dir(model.id) / "papers.tsv").exists():
            print(f"[{model.id}] not harvested yet, skipped")
            continue
        summary = stats.model_stats(model, catalog)
        print(f"[{model.id}] stats written ({summary['papers_total']} papers)")
    if not args.models:
        stats.overview(load_models(), catalog)
        print("overview written")


def cmd_pack(args) -> None:
    from . import evidence_pack

    catalog = load_catalog()
    for model in _select(args.models):
        path = evidence_pack.build(model, catalog, size=args.size)
        print(f"[{model.id}] evidence pack -> {path}")


def cmd_fulltext(args) -> None:
    """Cache PMC full text for a model's corpus papers, so it can be quoted.

    Cards are curated from abstracts by default, and the project's intended way
    past that boundary is the strain research prompt. This stage is the other
    way: it caches the open-access body text of papers already in the corpus
    under their own PMID, so a curator can quote a result that lives only in
    full text and have the validator check it like any other quote. It is
    explicit and per-model because full text is large and is committed.
    """
    from . import harvest, ncbi, references

    for model in _select(args.models):
        papers = harvest.read_papers(model.id)
        wanted = {p["pmid"]: p["pmcid"] for p in papers if p.get("pmid") and p.get("pmcid")}
        if args.only:
            wanted = {k: v for k, v in wanted.items() if k in set(args.only)}
        if not wanted:
            print(f"[{model.id}] no corpus papers with a PMCID")
            continue
        texts = ncbi.pmc_fulltexts(list(wanted.values()))
        cached = withheld = missing = 0
        for pmid, pmcid in sorted(wanted.items()):
            text = texts.get(pmcid)
            if not text:
                withheld += 1
                continue
            try:
                references.cache_pmc_fulltext(pmid, pmcid, text)
            except FileNotFoundError:
                missing += 1
                continue
            cached += 1
        print(
            f"[{model.id}] full text cached for {cached}/{len(wanted)} papers"
            f" (XML withheld {withheld}, not yet cached as a reference {missing})"
        )


def cmd_prompt(args) -> None:
    from . import research

    if not args.slug:
        print("\n".join(research.spec_slugs()) or "no strain specs in templates/strain_research/")
        return
    values = research.variables(research.load_spec(args.slug))
    if args.vars:
        print(json.dumps(values, indent=2, ensure_ascii=False))
    else:
        print(research.render(values))


def cmd_validate(args) -> None:
    from . import validate

    ok = validate.run(args.models or None, online=not args.offline)
    sys.exit(0 if ok else 1)


def cmd_find(args) -> None:
    import re

    from . import harvest, ncbi, references

    papers = harvest.read_papers(args.model)
    abstracts = harvest.read_abstracts(args.model)
    pattern = re.compile(args.pattern, re.I)
    hits = [
        p
        for p in papers
        if p["key"] in abstracts and pattern.search(f"{p['title']} {abstracts[p['key']]['abstract']}")
    ]
    hits.sort(key=lambda p: (harvest.TIERS.index(p["tier"]) > 3, -p["cited_in_pmc"]))
    print(f"{len(hits)} papers match /{args.pattern}/ in the {args.model} corpus; showing {min(len(hits), args.limit)}\n")
    shown = hits[: args.limit]
    references.cache_pubmed(ncbi.pubmed_records([p["pmid"] for p in shown if p["pmid"]]))
    for p in shown:
        print(f"### PMID:{p['pmid']} — {p['title']}")
        print(f"{p['journal']} {p['year']} · cited in PMC: {p['cited_in_pmc']} · tier: {p['tier']}\n")
        print(abstracts[p["key"]]["abstract"] + "\n")


def cmd_term(args) -> None:
    from . import terms

    if args.search:
        for hit in terms.search(args.query, args.search):
            print(f"{hit['id']}\t{hit['label']}\t{hit['description']}")
    else:
        entry = terms.resolve(args.query)
        print(f"{args.query}\t{entry['label']}" + ("\t(obsolete)" if entry["obsolete"] else "") if entry else f"{args.query}\tnot found")


def cmd_render(args) -> None:
    from . import render

    render.run(args.models or None)


def cmd_export(args) -> None:
    from . import export, validate

    for path in validate.card_paths(args.models or None):
        for written in export.write(validate.load_card(path)):
            print(f"dismech animal_models block -> {written}")


def cmd_annotations(args) -> None:
    from . import annotations

    summary = annotations.build(load_models())
    print(f"annotation tables -> {annotations.OUT}: {summary['tables']}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="strainmech", description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="stage", required=True)

    def stage(name, func, help_text):
        p = sub.add_parser(name, help=help_text)
        p.add_argument("models", nargs="*", help="model ids from config/strains.yaml (default: all)")
        p.set_defaults(func=func)
        return p

    stage("catalog", cmd_catalog, "snapshot MMRRC catalog records")
    p = stage("harvest", cmd_harvest, "build the literature corpus")
    p.add_argument("--no-verify", action="store_true", help="skip full-text verification of stock numbers")
    stage("stats", cmd_stats, "corpus statistics")
    p = stage("pack", cmd_pack, "evidence pack for curation")
    p.add_argument("--size", type=int, default=120, help="number of abstracts in the pack")
    p = stage("fulltext", cmd_fulltext, "cache PMC full text of corpus papers, so it can be quoted")
    p.add_argument("--only", nargs="*", help="limit to these PMIDs")
    p = sub.add_parser("prompt", help="deep-research prompt for one strain")
    p.add_argument("slug", nargs="?", help="strain spec in templates/strain_research/ (default: list them)")
    p.add_argument("--vars", action="store_true", help="print the variables as JSON instead of the prompt")
    p.set_defaults(func=cmd_prompt)
    p = stage("validate", cmd_validate, "validate curated mechanism cards")
    p.add_argument("--offline", action="store_true", help="use cached references and terms only")
    stage("render", cmd_render, "render HTML reports")
    stage("export", cmd_export, "export cards as dismech animal_models blocks")
    p = sub.add_parser("annotations", help="MMRRC and MGI phenotype annotations, as parquet (all models)")
    p.set_defaults(func=cmd_annotations)

    p = sub.add_parser("find", help="search a model's corpus")
    p.add_argument("model")
    p.add_argument("pattern", help="regular expression, case-insensitive")
    p.add_argument("--limit", type=int, default=12)
    p.set_defaults(func=cmd_find)
    p = sub.add_parser("term", help="look up or search an ontology term")
    p.add_argument("query", help="a CURIE (MP:0003329) or, with --search, a label")
    p.add_argument("--search", metavar="ONTOLOGY", help="search labels in this ontology (mp, go, cl, uberon, mondo)")
    p.set_defaults(func=cmd_term)

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
