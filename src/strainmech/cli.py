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

Phenotype tables (see `.claude/skills/phenotype-table/SKILL.md`):

    gqc        read the MMRRC Genetic Quality Control report of each strain
    phenopack  phenotype pack for curation: catalog, MGI, IMPC and the abstracts, in parts
    phenotypes validate the curated annotations and build the phenotype tables

Helpers for curators:

    find       search a model's corpus (titles and abstracts) with a regular expression
    term       look up an ontology term by identifier, or search by label
    mp         search the Mammalian Phenotype ontology (local copy, several queries at once)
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


def cmd_gqc(args) -> None:
    from . import gqc

    catalog = load_catalog()
    ids = [s.mmrrc_id for m in _select(args.models) for s in m.strains]
    records = gqc.run(catalog, ids)
    for mmrrc_id in ids:
        record = records.get(str(mmrrc_id))
        if not record:
            print(f"{mmrrc_id}: no GQC report")
            continue
        ideo = record.get("ideogram")
        drawn = f"ideogram read, {len(ideo['segments'])} segments ({ideo['naming']})" if ideo else "no ideogram in the report"
        print(f"{mmrrc_id}: {record.get('strain_class') or '?'} · {record.get('replicability') or 'replicability not stated'} · {drawn}")


def cmd_phenopack(args) -> None:
    from . import gqc, pheno_pack

    catalog = load_catalog()
    records = gqc.load()
    for model in _select(args.models):
        print(f"[{model.id}] building the phenotype pack", flush=True)
        written = pheno_pack.build(
            model, catalog, records, part_size=args.part_size, stock_cited=args.stock_cited,
            add_pmids=args.add_pmids, fulltext=not args.no_fulltext, log=lambda m: print(m, flush=True),
        )  # fmt: skip
        print(f"[{model.id}] {len(pheno_pack.manifest(model.id))} papers in {len(written)} part(s) -> {pheno_pack.PACKS}/{model.id}.part*.md", flush=True)


def cmd_phenotypes(args) -> None:
    from . import phenotypes

    if args.part:
        models = _select(args.models)
        if len(models) != 1:
            sys.exit("--part checks one file: give exactly one model id")
        sys.exit(0 if phenotypes.check(models[0], args.part, online=not args.offline) else 1)
    ok = phenotypes.run(_select(args.models), load_catalog(), online=not args.offline)
    sys.exit(0 if ok else 1)


def cmd_mp(args) -> None:
    from . import mp

    ontology = mp.load()
    for query in args.queries:
        print(f"## {query}")
        if query.upper().startswith("MP:"):
            term = ontology.get(query.upper())
            if not term:
                print("  not found")
                continue
            current = ontology.primary(query.upper())
            print(f"  {current}\t{ontology.label(current)}" + ("\t(obsolete)" if term.get("obsolete") else ""))
            print(f"  parents: {'; '.join(f'{ontology.label(p)} ({p})' for p in term.get('parents', []))}")
            if term.get("definition"):
                print(f"  {term['definition']}")
            continue
        hits = ontology.grep(query, max(args.limit, 40)) if args.grep else ontology.search(query, args.limit)
        for hit in hits:
            print(f"  {hit['id']}\t{hit['label']}\t< {'; '.join(hit['parents'])}")
        if not hits:
            print("  no match: try fewer or other words, or --grep with a regular expression")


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

    stage("gqc", cmd_gqc, "read the MMRRC Genetic Quality Control reports")
    p = stage("phenopack", cmd_phenopack, "phenotype pack for curation")
    p.add_argument("--part-size", type=int, default=40, help="papers per part (default 40)")
    p.add_argument("--stock-cited", type=int, default=0, metavar="N", help="also add up to N stock-citing papers per strain that the evidence pack left out")
    p.add_argument("--add-pmids", nargs="+", default=[], metavar="PMID", help="also add these papers")
    p.add_argument("--no-fulltext", action="store_true", help="do not download full texts for strain statements")
    p = stage("phenotypes", cmd_phenotypes, "validate curated phenotype annotations and build the tables")
    p.add_argument("--offline", action="store_true", help="use cached references and ontology terms only")
    p.add_argument("--part", metavar="PART", help="only check kb/phenotypes/<model>/<PART>.yaml and print the result; writes nothing")

    p = sub.add_parser("mp", help="search the Mammalian Phenotype ontology")
    p.add_argument("queries", nargs="+", help="phrases to search for, or MP identifiers to look up")
    p.add_argument("--limit", type=int, default=8)
    p.add_argument("--grep", action="store_true", help="treat each query as a regular expression on labels and synonyms")
    p.set_defaults(func=cmd_mp)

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
