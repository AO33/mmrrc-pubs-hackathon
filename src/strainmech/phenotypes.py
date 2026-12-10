"""Phenotype tables: validate the curated annotations and merge every source.

For each model the table (``data/phenotypes/<model>/phenotype_table.tsv``)
holds one row per phenotype statement, from four kinds of source:

``catalog``     the MMRRC record: its phenotype table, its term list and its
                free-text description
``mgi``         MGI's genotype-level annotations for the model's alleles
``impc``        IMPC's calls for a knockout of the same gene (another allele,
                on C57BL/6N, standard pipeline)
``literature``  annotations curated from the abstracts of the phenotype pack
                (``kb/phenotypes/<model>/*.yaml``), each with a verbatim quote

Curated rows are checked without trusting the curator: the file matches the
schema, every quote occurs word for word in the cited record, every MP
identifier exists with the stated label, a background is only one the source
states, and every paper of the pack is accounted for.

The last step lists *discordance candidates*: the same phenotype reported as
present and as absent, or in opposite directions, with the genotype,
background, stock, sex and age of each side next to it.
"""

from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import yaml

from . import gqc as gqc_mod
from . import harvest, mp, pheno_pack, pheno_sources, references
from .registry import DATA, ROOT, Model

KB = ROOT / "kb" / "phenotypes"
OUT = DATA / "phenotypes"
SCHEMA = Path(__file__).parent / "schema" / "phenotypes.yaml"

TABLE_COLUMNS = [
    "model", "source", "source_detail", "stocks", "mp_id", "mp_label", "systems", "status", "attribution",
    "genotype", "background", "background_basis", "sex", "age", "condition", "snippet", "reference", "url",
    "authors", "journal", "year", "title", "tier", "catalog_match", "mgi_match", "note",
]  # fmt: skip
SOURCE_LABEL = {
    "catalog": "MMRRC catalog",
    "mgi": "MGI",
    "impc": "IMPC",
    "literature": "Literature",
}
BACKGROUND_FILLER = {
    "f1", "f2", "n1", "n2", "n3", "n4", "n5", "n6", "n7", "n8", "n9", "n10", "n12", "wt", "ko", "tg", "het", "hom",
}  # fmt: skip
OPPOSITES = [
    ("increased", "decreased"), ("enhanced", "impaired"), ("hyperactivity", "hypoactivity"), ("elevated", "reduced"),
    ("enlarged", "small"), ("long", "short"), ("premature", "delayed"), ("early", "late"), ("thick", "thin"),
    ("accelerated", "delayed"), ("hyperresponsive", "hyporesponsive"), ("high", "low"), ("more", "fewer"),
    ("resistance", "susceptibility"), ("prolonged", "shortened"),
]  # fmt: skip


# ------------------------------------------------------------------- loading


def files(model_id: str) -> list[Path]:
    return sorted((KB / model_id).glob("*.yaml"))


def curated_models() -> list[str]:
    return sorted(p.name for p in KB.iterdir() if p.is_dir() and files(p.name)) if KB.exists() else []


def load_file(path: Path, strict: bool = True) -> dict:
    """A curated file. With ``strict=False`` a file that is not valid YAML reads as empty."""
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError:
        if strict:
            raise
        return {}


# ---------------------------------------------------------------- validation


def _schema_errors(data: dict) -> list[str]:
    from linkml.validator import validate

    return [f"schema: {r.message}" for r in validate(data, str(SCHEMA), "PhenotypeAnnotationFile").results]


FULL_TEXT_DETAIL = "sentence from the full text, curated in this project"


def quote_origin(snippet: str, record_text: str, statements: list[dict]) -> str:
    """Where a quote comes from: the record itself, a full-text sentence of the pack, or nowhere."""
    if references.snippet_in(snippet, record_text):
        return "record"
    # The pack prints these sentences under the paper; each is quoted whole or in part.
    if any(references.snippet_in(snippet, s["sentence"]) for s in statements):
        return "full text"
    return ""


def validate_file(path: Path, model: Model, ontology: mp.Ontology, online: bool = True) -> dict:
    """Check one curated file. Returns errors, warnings and counts."""
    try:
        data = load_file(path)
    except yaml.YAMLError as error:  # a half-written file is a failed check, not a crash
        problem = " ".join(str(error).split())[:200]
        empty = dict.fromkeys(("annotations", "papers_annotated", "papers_without_phenotype", "papers_in_part", "observations"), 0)
        return {"file": str(path.relative_to(ROOT)), "errors": [f"file: not valid YAML: {problem}"], "warnings": [], "counts": empty}
    errors = _schema_errors(data)
    warnings: list[str] = []
    part = path.stem
    if data.get("model") != model.id:
        errors.append(f"file: `model` is '{data.get('model')}', expected '{model.id}'")
    if data.get("part") != part:
        errors.append(f"file: `part` is '{data.get('part')}', expected '{part}' (the file name)")
    manifest = pheno_pack.manifest(model.id)
    in_pack = {f"PMID:{m['pmid']}" for m in manifest}
    in_part = {f"PMID:{m['pmid']}" for m in manifest if m["part"] == part}
    stocks = {s.curie for s in model.strains}
    statements = pheno_sources.read_statements(model.id)
    contexts: dict[str, list[str]] = defaultdict(list)  # the sentence around each stock number, also printed in the pack
    context_path = harvest.corpus_dir(model.id) / "stock_contexts.tsv"
    if context_path.exists():
        with context_path.open(encoding="utf-8", newline="") as handle:
            for line in csv.DictReader(handle, delimiter="\t"):
                contexts[line["pmid"]].append(line.get("context") or "")
    seen_rows: set[tuple] = set()
    cited: set[str] = set()

    for i, row in enumerate(data.get("annotations") or [], 1):
        if not isinstance(row, dict):
            continue
        ref, snippet = str(row.get("reference", "")), str(row.get("snippet", ""))
        where = f"annotations[{i}] {row.get('mp_id') or row.get('mp_label', '')} {ref}"
        cited.add(ref)
        if ref.startswith("MMRRC:") and ref not in stocks:
            errors.append(f"reference: {where}: not one of this model's stocks ({', '.join(sorted(stocks))})")
            continue
        if ref.startswith("PMID:") and ref not in in_pack:
            errors.append(f"reference: {where}: paper is not in the phenotype pack; add it with `strainmech phenopack {model.id} --add-pmids`")
            continue
        loaded = references.load(ref, online=online)
        if loaded is None:
            errors.append(f"evidence: {where}: reference could not be retrieved")
            continue
        if len(references.normalise(snippet).split()) < 4:
            errors.append(f"evidence: {where}: snippet is too short to check (fewer than 4 words)")
        elif not quote_origin(snippet, loaded["text"], statements.get(ref.removeprefix("PMID:"), [])):
            errors.append(f'evidence: {where}: snippet not found word for word: "{snippet[:90]}..."')
        if row.get("mp_id"):
            problem = ontology.check(row["mp_id"], str(row.get("mp_label", "")))
            if problem:
                errors.append(f"term: {where}: {problem}")
        else:
            warnings.append(f"term: {where}: no MP term given for '{row.get('mp_label')}'")
        if row.get("background"):
            key_id = ref.split(":")[1]
            source = " ".join([loaded["text"], *(s["sentence"] for s in statements.get(key_id, [])), *contexts.get(key_id, [])])
            # Full texts print "C57BL/6 J" and "129S6/SvEv Tac"; a stray space does not make another strain.
            source += " " + re.sub(r"(?<=[0-9A-Za-z]) (?=[A-Z][a-z]{0,2}\b)", "", source)
            known = pheno_pack.strain_tokens(source) | BACKGROUND_FILLER
            unknown = sorted(pheno_pack.strain_tokens(str(row["background"])) - known)
            if unknown:
                errors.append(
                    f"background: {where}: '{row['background']}' names {', '.join(unknown)}, which the abstract, "
                    "catalog text and strain statements of this reference do not"
                )
        key = (row.get("mp_id") or row.get("mp_label"), row.get("status"), ref, row.get("genotype"), row.get("condition"), row.get("age"), row.get("sex"), row.get("background"))
        if key in seen_rows:
            errors.append(f"duplicate: {where}: same term, status, reference and context given twice")
        seen_rows.add(key)

    skipped = {str(x.get("reference")) for x in data.get("no_phenotype") or [] if isinstance(x, dict)}
    for ref in sorted(skipped & cited):
        errors.append(f"coverage: {ref} is annotated and also listed under no_phenotype")
    for ref in sorted(skipped - in_part):
        errors.append(f"coverage: {ref} is listed under no_phenotype but is not in {part} of the pack")
    for ref in sorted(in_part - cited - skipped, key=lambda r: int(r.split(":")[1])):
        errors.append(f"coverage: {ref} is in {part} of the pack but is neither annotated nor listed under no_phenotype")
    for obs in data.get("observations") or []:
        for ref in obs.get("references") or []:
            if str(ref).startswith("PMID:") and ref not in in_pack:
                errors.append(f"observation: {ref} is not in the phenotype pack")
        for term in obs.get("phenotypes") or []:
            if ontology.get(term) is None:
                errors.append(f"observation: {term} is not an MP identifier")
    return {
        "file": str(path.relative_to(ROOT)),
        "errors": errors,
        "warnings": warnings,
        "counts": {
            "annotations": len(data.get("annotations") or []),
            "papers_annotated": len({r for r in cited if r.startswith("PMID:")}),
            "papers_without_phenotype": len(skipped),
            "papers_in_part": len(in_part),
            "observations": len(data.get("observations") or []),
        },
    }


# ---------------------------------------------------------------- table build


def _norm_name(text: str) -> str:
    return re.sub(r"[^0-9a-z]+", "", text.lower())


def _stock_for_background(background: str, model: Model, catalog: dict[int, dict]) -> list[str]:
    """Stocks whose catalog designation is the background string MGI recorded."""
    wanted = _norm_name(background)
    if not wanted or "/mm" not in background.lower():
        return []
    out = []
    for strain in model.strains:
        record = catalog[strain.mmrrc_id]
        names = [record.get("strain_name", "")] + [n for n in record.get("other_names", "").split(",")]
        if any(_norm_name(n) == wanted for n in names if n.strip()):
            out.append(strain.stock_id)
    return out


def _paper_fields(pmid: str, papers: dict[str, dict]) -> dict:
    paper = papers.get(pmid, {})
    loaded = references.load(f"PMID:{pmid}", online=False) if pmid else None
    meta = (loaded or {}).get("meta", {})
    authors = paper.get("authors") or ""
    if not authors and meta.get("authors"):
        names = [a.strip() for a in str(meta["authors"]).split(",") if a.strip()]
        authors = names[0] + (" et al." if len(names) > 1 else "") if names else ""
    return {
        "authors": authors,
        "journal": paper.get("journal") or meta.get("journal", ""),
        "year": str(paper.get("year") or meta.get("year", "") or ""),
        "title": paper.get("title") or meta.get("title", ""),
        "tier": paper.get("tier", ""),
        "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else "",
    }


def build_rows(model: Model, catalog: dict[int, dict], ontology: mp.Ontology) -> list[dict]:
    try:
        papers = {p["pmid"]: p for p in harvest.read_papers(model.id) if p["pmid"]}
    except FileNotFoundError:
        papers = {}
    strain_by_id = {str(s.mmrrc_id): s for s in model.strains}
    statements = pheno_sources.read_statements(model.id)
    rows: list[dict] = []

    def base(source: str, detail: str, mp_id: str, label: str = "") -> dict:
        row = dict.fromkeys(TABLE_COLUMNS, "")
        current = ontology.primary(mp_id) if mp_id else ""
        row.update(
            model=model.id, source=source, source_detail=detail, mp_id=current,
            mp_label=ontology.label(current) or label, systems="; ".join(ontology.systems(current)) if current else "",
            status="PRESENT",
        )  # fmt: skip
        return row

    # -- catalog: genotype-level table, then the flat list, with MGI detail where it exists
    mgi_rows = pheno_sources.read_mgi(model.id)
    own_alleles = pheno_sources.model_alleles(model, catalog, online=False)
    catalog_terms: dict[str, set[str]] = defaultdict(set)  # mp id -> stocks listing it
    table_keys: set[tuple] = set()
    for strain in model.strains:
        record = catalog[strain.mmrrc_id]
        for a in record.get("mp_annotations", []):
            if not a["mp_id"]:
                continue
            row = base("catalog", "phenotype table on the catalog page", a["mp_id"], a["mp_label"])
            row.update(stocks=strain.stock_id, genotype=a["allelic_composition"], background=a["genetic_background"],
                       background_basis="as curated by MGI", reference=f"PMID:{a['pmid']}" if a["pmid"] else strain.curie,
                       attribution=pheno_sources.scope_of(a["allelic_composition"], own_alleles))  # fmt: skip
            row.update(_paper_fields(a["pmid"], papers))
            if not a["pmid"]:
                row["url"] = record["sds_url"]
            rows.append(row)
            catalog_terms[row["mp_id"]].add(strain.stock_id)
            table_keys.add((row["mp_id"], a["pmid"], _norm_name(a["allelic_composition"]), _norm_name(a["genetic_background"])))
        for t in record.get("bulk", {}).get("mp_terms", []):
            catalog_terms[ontology.primary(t["id"])].add(strain.stock_id)
    with_mgi_detail: set[str] = set()
    for m in mgi_rows:
        mp_id = ontology.primary(m["mp_id"])
        pmids = [p for p in m["pmids"].split("|") if p] or [""]
        listed = sorted(catalog_terms.get(mp_id, []))
        for pmid in pmids:
            if (mp_id, pmid, _norm_name(m["allelic_composition"]), _norm_name(m["genetic_background"])) in table_keys:
                continue  # already shown as a row of the catalog's own table
            if listed:
                row = base("catalog", "term listed in the catalog; genotype, background and paper from MGI", mp_id)
                with_mgi_detail.add(mp_id)
            else:
                row = base("mgi", "MGI annotation; the term is not in the catalog record", mp_id)
            matched = _stock_for_background(m["genetic_background"], model, catalog)
            row.update(
                stocks="; ".join(matched or (listed if row["source"] == "catalog" else [])),
                genotype=m["allelic_composition"], background=m["genetic_background"], background_basis="as curated by MGI",
                attribution="MODEL" if m["scope"] == "MODEL" else "COMPOUND",
                reference=f"PMID:{pmid}" if pmid else "", note="",
            )  # fmt: skip
            if m["sex"]:
                pairs = list(zip(m["sex"].split("|"), m["sex_specific_normal"].split("|")))
                affected = [s for s, normal in pairs if normal == "N"]
                normal = [s for s, n in pairs if n == "Y"]
                row["sex"] = "/".join({"M": "male", "F": "female"}.get(s, s) for s in affected)
                if normal:
                    row["note"] = "MGI: normal in " + "/".join({"M": "males", "F": "females"}.get(s, s) for s in normal)
            row.update(_paper_fields(pmid, papers))
            rows.append(row)
    for strain in model.strains:
        record = catalog[strain.mmrrc_id]
        table_terms = {ontology.primary(a["mp_id"]) for a in record.get("mp_annotations", [])}
        for t in record.get("bulk", {}).get("mp_terms", []):
            mp_id = ontology.primary(t["id"])
            if mp_id in table_terms or mp_id in with_mgi_detail:
                continue
            row = base("catalog", "term listed in the catalog; no genotype or paper given", mp_id, t["label"])
            row.update(stocks=strain.stock_id, reference=strain.curie, url=record["sds_url"])
            rows.append(row)

    # -- IMPC: another allele of the same gene, standard pipeline
    for c in pheno_sources.read_tsv(model.id, "impc.tsv"):
        row = base("impc", "IMPC knockout of the same gene: a different allele, standard pipeline", c["mp_id"], c["mp_label"])
        p = f"p={float(c['p_value']):.1e}" if c["p_value"] else ""
        row.update(
            genotype=f"{c['allele_symbol']} {c['zygosity']}", background=c["background"], background_basis="IMPC colony background",
            attribution="OTHER_ALLELE", sex=c["sex"] if c["sex"] in ("male", "female") else "", age=c["life_stage"],
            reference=f"IMPC:{c['gene_id']}", url=pheno_sources.IMPC_GENE_PAGE.format(gene_id=c["gene_id"]),
            note="; ".join(x for x in (c["procedure"], c["parameter"], p, c["center"]) if x), authors="IMPC",
        )  # fmt: skip
        rows.append(row)

    # -- curated: literature abstracts and the catalog's free text
    mgi_terms = {ontology.primary(m["mp_id"]) for m in mgi_rows}
    for path in files(model.id):
        for a in load_file(path, strict=False).get("annotations") or []:
            ref = str(a.get("reference", ""))
            is_catalog = ref.startswith("MMRRC:")
            row = base(
                "catalog" if is_catalog else "literature",
                "phenotype description in the catalog record (terms assigned here)" if is_catalog else "abstract, curated in this project",
                a.get("mp_id") or "", str(a.get("mp_label", "")),
            )  # fmt: skip
            row.update(
                status=a.get("status", "PRESENT"), attribution=a.get("attribution", ""), genotype=str(a.get("genotype", "")),
                background=str(a.get("background") or ""), sex=str(a.get("sex") or ""), age=str(a.get("age") or ""),
                condition=str(a.get("condition") or ""), snippet=" ".join(str(a.get("snippet", "")).split()),
                reference=ref, note=str(a.get("note") or ""),
            )  # fmt: skip
            if is_catalog:
                strain = next((s for s in model.strains if s.curie == ref), None)
                row.update(stocks=strain.stock_id if strain else "", url=catalog[strain.mmrrc_id]["sds_url"] if strain else "",
                           authors="MMRRC catalog", background_basis="stated in the catalog text" if row["background"] else "")  # fmt: skip
            else:
                pmid = ref.split(":")[1]
                row.update(_paper_fields(pmid, papers))
                loaded = references.load(ref, online=False)
                if loaded and quote_origin(row["snippet"], loaded["text"], statements.get(pmid, [])) == "full text":
                    row["source_detail"] = FULL_TEXT_DETAIL
                cited = [strain_by_id[s] for s in (papers.get(pmid, {}).get("stock_citations") or {}) if s in strain_by_id]
                row["stocks"] = "; ".join(s.stock_id for s in cited)
                if row["background"]:
                    row["background_basis"] = "stated in the paper"
                elif cited:
                    row["background"] = "; ".join(s.background for s in cited)
                    row["background_basis"] = "catalog background of the stock the paper cites"
                elif statements.get(pmid):
                    names = sorted({n for s in statements[pmid] for n in s["strains"]})
                    row["background"] = ", ".join(names)
                    row["background_basis"] = "strains named in the full text (automatic, unchecked)"
            rows.append(row)

    # -- how each non-catalog term relates to what the catalog and MGI already hold
    cat_ids = set(catalog_terms) | {r["mp_id"] for r in rows if r["source"] == "catalog" and r["mp_id"]}
    for row in rows:
        if not row["mp_id"]:
            continue
        if row["source"] != "catalog":
            row["catalog_match"] = _best_relation(row["mp_id"], cat_ids, ontology)
        if row["source"] in ("literature", "impc"):
            row["mgi_match"] = _best_relation(row["mp_id"], mgi_terms, ontology)
    order = {"catalog": 0, "mgi": 1, "literature": 2, "impc": 3}
    # Rows for one phenotype sit together whatever their source, so that they can be compared.
    rows.sort(key=lambda r: (r["systems"].split("; ")[0] or "~", r["mp_label"].lower(), order[r["source"]], r["year"], r["reference"]))
    return rows


def _best_relation(term: str, others: set[str], ontology: mp.Ontology) -> str:
    """"same" if the term is in the set, else "narrower"/"broader" if related through the hierarchy."""
    if term in others:
        return "same"
    ancestors = ontology.ancestors(term)
    # Sharing only a body-system ancestor is not a meaningful relation.
    shallow = {mp.ROOT_ID} | {t for t in ancestors if mp.ROOT_ID in (ontology.get(t) or {}).get("parents", [])}
    if any(o in ancestors and o not in shallow for o in others):
        return "narrower"
    if any(term in ontology.ancestors(o) for o in others) and term not in shallow and term != mp.ROOT_ID:
        return "broader"
    return ""


def write_table(model_id: str, rows: list[dict]) -> Path:
    directory = OUT / model_id
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "phenotype_table.tsv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, TABLE_COLUMNS, delimiter="\t", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    return path


def read_table(model_id: str) -> list[dict]:
    path = OUT / model_id / "phenotype_table.tsv"
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


# ----------------------------------------------------------------- discordance


def _scope(row: dict) -> str:
    """Rows are only compared within one scope: the model itself, or one compound genotype."""
    if row["attribution"] in ("MODEL", "OTHER_ALLELE"):
        return "MODEL"
    return "genotype:" + _norm_name(row["genotype"])


# Strain families, to tell a different background from a different spelling of the same one.
FAMILIES = [
    ("C57BL/6", r"c57\W{0,2}bl\W{0,2}6|\bb6|c57bl|\bbl/?6"),
    ("SJL", r"sjl"),
    ("C3H", r"c3h|b6[;.]?c3|c3[;.]?b6|\bc3\b"),
    ("129", r"129"),
    ("FVB", r"fvb"),
    ("BALB/c", r"balb"),
    ("DBA/2", r"\bdba|\bd2\b"),
    ("CBA", r"\bcba"),
    ("outbred", r"\bcd-?1\b|\bicr\b|swiss"),
    ("NOD", r"\bnod\b"),
    ("SAMP8", r"samp8"),
    ("BXD", r"bxd"),
]
SUBSTRAIN = re.compile(r"c57bl/6(j|n[a-z]*)|\bb6(j|n[a-z]*)\b")
INFERRED_BASIS = ("strains named in the full text", "catalog background of the stock")


def background_families(text: str) -> frozenset[str]:
    low = text.lower()
    return frozenset(name for name, pattern in FAMILIES if re.search(pattern, low))


def _substrains(text: str) -> frozenset[str]:
    """C57BL/6 substrain letters a background names: J, or N for any N line."""
    return frozenset("J" if (m.group(1) or m.group(2)) == "j" else "N" for m in SUBSTRAIN.finditer(text.lower()))


UNITS = {"day": 1 / 30.4, "d": 1 / 30.4, "week": 7 / 30.4, "wk": 7 / 30.4, "month": 1.0, "mo": 1.0, "year": 12.0, "yr": 12.0}
WORDS = {w: i for i, w in enumerate("one two three four five six seven eight nine ten eleven twelve".split(), 1)} | {"eighteen": 18, "twenty": 20}
AGE = re.compile(
    r"(\d+(?:\.\d+)?|" + "|".join(WORDS) + r")(?:\s*(?:-|–|to|and)\s*(\d+(?:\.\d+)?))?\s*-?\s*(day|week|wk|month|mo|year|yr|d)s?\b"
)


def age_months(text: str) -> tuple[float, float] | None:
    """The span of ages a free-text age names, in months, or None when it names none."""
    low = text.lower()
    spans = []
    for match in AGE.finditer(low):
        first = float(WORDS[match.group(1)]) if match.group(1) in WORDS else float(match.group(1))
        last = float(match.group(2)) if match.group(2) else first
        unit = UNITS[match.group(3)]
        spans += [first * unit, last * unit]
    for match in re.finditer(r"\b(?:p|postnatal day\s*)(\d+)\b", low):  # postnatal day
        spans.append(float(match.group(1)) / 30.4)
    return (round(min(spans), 2), round(max(spans), 2)) if spans else None


def _side(rows: list[dict]) -> dict:
    def values(key: str) -> list[str]:
        return sorted({r[key] for r in rows if r[key]})

    # Only a background somebody stated: not one filled in from the stock a paper cites, which says
    # where the mice came from and not what they were crossed to, and not strain names found by search.
    reliable = [r["background"] for r in rows if r["background"] and not r["background_basis"].startswith(INFERRED_BASIS)]
    return {
        "background_families": sorted({"+".join(sorted(f)) for f in map(background_families, reliable) if f}),
        "substrains": sorted({"+".join(sorted(x)) for x in map(_substrains, reliable) if x}),
        "rows": [
            {k: r[k] for k in ("source", "mp_id", "mp_label", "status", "genotype", "background", "background_basis", "stocks", "sex", "age", "condition", "reference", "url", "authors", "year", "snippet", "note")}
            for r in rows
        ],
        "backgrounds": values("background"),
        "stocks": values("stocks"),
        "sexes": values("sex"),
        "genotypes": values("genotype"),
        "sources": sorted({SOURCE_LABEL[r["source"]] for r in rows}),
    }


def _opposite_labels(label: str) -> list[str]:
    out = []
    words = label.split()
    for a, b in OPPOSITES:
        for x, y in ((a, b), (b, a)):
            if x in words:
                out.append(" ".join(y if w == x else w for w in words))
    return out


def discordance(model: Model, rows: list[dict], ontology: mp.Ontology) -> list[dict]:
    """Candidate conflicts between rows of one model. A list to read, not a verdict."""
    usable = [r for r in rows if r["mp_id"] and not (r["source"] == "catalog" and "no genotype" in r["source_detail"])]
    by_scope: dict[str, list[dict]] = defaultdict(list)
    for row in usable:
        by_scope[_scope(row)].append(row)
    out: list[dict] = []
    for scope, group in by_scope.items():
        present = defaultdict(list)
        absent = defaultdict(list)
        for row in group:
            (absent if row["status"] == "ABSENT" else present)[row["mp_id"]].append(row)

        # the same phenotype reported present and absent: one candidate per absent finding
        closeness = {"same": 0, "narrower": 1, "broader": 2}
        for a_id, a_rows in absent.items():
            related = []
            for p_id, p_rows in present.items():
                relation = ontology.relation(p_id, a_id)
                if relation and p_id != mp.NO_ABNORMAL:
                    related.append((relation, p_id, p_rows))
            if not related:
                continue
            related.sort(key=lambda x: (closeness[x[0]], ontology.label(x[1])))
            best = related[0][0]
            others = [ontology.label(p) for rel, p, _ in related if rel != "same"]
            label = ontology.label(a_id)
            if best == "same":
                summary = f"{label}: reported present and absent"
                if others:
                    summary += f" (and {len(others)} related finding{'s' if len(others) != 1 else ''} present)"
            elif best == "narrower":
                summary = f"{label} reported absent; more specific findings present: {', '.join(others[:3])}" + (" ..." if len(others) > 3 else "")
            else:
                summary = f"{label} reported absent; only broader findings present: {', '.join(others[:3])}" + (" ..." if len(others) > 3 else "")
            out.append(
                {
                    "type": "present_vs_absent",
                    "strength": "weak" if best == "broader" else "direct",
                    "relation": {"same": "same term", "narrower": "absent term is broader", "broader": "absent term is narrower"}[best],
                    "scope": scope,
                    "summary": summary,
                    "present_terms": [{"mp_id": p, "mp_label": ontology.label(p), "relation": rel, "rows": len(rs)} for rel, p, rs in related],
                    "side_a": {"label": "present" + (f": {label} ({a_id})" if best == "same" and not others else ""), **_side([r for _, _, rs in related for r in rs])},
                    "side_b": {"label": f"absent: {label} ({a_id})", **_side(a_rows)},
                }
            )

        # opposite directions of the same measure
        labels = {ontology.label(t): t for t in present}
        done = set()
        for label, term in labels.items():
            for other in _opposite_labels(label):
                if other in labels and (labels[other], term) not in done:
                    done.add((term, labels[other]))
                    out.append(
                        {
                            "type": "opposite_direction",
                            "strength": "direct",
                            "relation": "opposite terms",
                            "scope": scope,
                            "summary": f"{label} and {other} both reported",
                            "side_a": {"label": f"{label} ({term})", **_side(present[term])},
                            "side_b": {"label": f"{other} ({labels[other]})", **_side(present[labels[other]])},
                        }
                    )

        # "no abnormal phenotype" next to abnormal findings, in the model's own genotypes
        normal = present.get(mp.NO_ABNORMAL, [])
        abnormal = [r for t, rs in present.items() if t != mp.NO_ABNORMAL for r in rs if r["source"] != "impc"]
        if scope == "MODEL" and normal and abnormal:
            out.append(
                {
                    "type": "normal_vs_abnormal",
                    "strength": "context",
                    "relation": "no abnormal phenotype detected in some genotypes or backgrounds",
                    "scope": scope,
                    "summary": f"no abnormal phenotype detected in {len(normal)} row(s); {len({r['mp_id'] for r in abnormal})} abnormal terms reported elsewhere",
                    "side_a": {"label": "no abnormal phenotype detected", **_side(normal)},
                    "side_b": {"label": "abnormal phenotypes", **_side(abnormal[:60])},
                }
            )
    if model is not None:
        out += _impc_not_significant(model, by_scope.get("MODEL", []), ontology)
    kept = []
    for item in out:
        a, b = item["side_a"], item["side_b"]
        differs = []
        for key, name in (("background_families", "background"), ("stocks", "stock"), ("sexes", "sex"), ("genotypes", "genotype")):
            if a[key] and b[key] and not set(a[key]) & set(b[key]):
                differs.append(name)
        if "background" not in differs and a["substrains"] and b["substrains"] and not set(a["substrains"]) & set(b["substrains"]):
            differs.append("substrain")
        item["sides_differ_in"] = differs
        item["sources"] = sorted(set(a["sources"]) | set(b["sources"]))
        refs_a, refs_b = {r["reference"] for r in a["rows"]}, {r["reference"] for r in b["rows"]}
        # One paper reporting both directions in the same mice is two measurements, not a conflict.
        if item["type"] == "opposite_direction" and refs_a == refs_b and len(refs_a) == 1 and not differs:
            continue
        item["explained_by"], item["triage"] = _triage(item)
        kept.append(item)
    out = kept
    out.sort(key=lambda d: (TRIAGE.index(d["triage"]), d["type"], d["summary"]))
    return out


TRIAGE = ["read first", "read", "context", "weak", "probably explained", "other allele"]


def _triage(item: dict) -> tuple[list[str], str]:
    """Ordinary explanations a candidate has, and how soon it deserves a reader."""
    a, b = item["side_a"], item["side_b"]
    hints = []
    refs_a, refs_b = {r["reference"] for r in a["rows"]}, {r["reference"] for r in b["rows"]}
    if refs_a == refs_b and len(refs_a) == 1:
        hints.append("one paper reports both sides (two ages, sexes or conditions of one study)")
    if item["type"] == "present_vs_absent":
        absent = [age_months(r["age"]) for r in b["rows"]]
        present = [x for x in (age_months(r["age"]) for r in a["rows"]) if x]
        if absent and all(absent) and present:
            oldest_absent, youngest_present = max(hi for _, hi in absent), min(lo for lo, _ in present)
            if oldest_absent < youngest_present:
                hints.append(f"absent only up to {oldest_absent:g} months, present from {youngest_present:g} months: an age of onset")
    if item["type"] == "impc_not_significant":
        return hints, "other allele"
    if hints:
        return hints, "probably explained"
    if item["strength"] == "weak":
        return hints, "weak"
    if item["strength"] == "context":
        return hints, "context"
    if {"background", "substrain", "stock"} & set(item["sides_differ_in"]):
        return hints, "read first"
    return hints, "read"


def _impc_not_significant(model: Model, rows: list[dict], ontology: mp.Ontology) -> list[dict]:
    """Phenotypes reported for the model that IMPC tested in its knockout of the same gene and did not find.

    IMPC records, for every parameter it measured, the MP terms a significant
    result would have produced. A parameter with no significant result in any
    sex is evidence that the phenotype was looked for and not seen: in another
    allele, on C57BL/6N.
    """
    tests = pheno_sources.read_tsv(model.id, "impc_tested.tsv")
    if not tests:
        return []
    by_parameter: dict[tuple, list[dict]] = defaultdict(list)
    for t in tests:
        by_parameter[(t["allele_symbol"], t["zygosity"], t["procedure"], t["parameter"])].append(t)
    negative: dict[str, list[dict]] = defaultdict(list)  # MP id -> tests that could have called it and did not
    for key, group in by_parameter.items():
        if any(t["significant"] == "1" for t in group):
            continue
        best = min(group, key=lambda t: float(t["p_value"]) if t["p_value"] else 1.0)
        for option in {o for t in group for o in t["mp_options"].split("|") if o}:
            negative[ontology.primary(option)].append(best)
    called = {ontology.primary(c["mp_id"]) for c in pheno_sources.read_tsv(model.id, "impc.tsv")}
    present: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        # A transgene next to the allele is not a plain allele of the gene IMPC knocked out.
        if row["status"] == "PRESENT" and row["source"] != "impc" and row["mp_id"] != mp.NO_ABNORMAL and "Tg(" not in row["genotype"]:
            present[row["mp_id"]].append(row)
    out = []
    for term, term_rows in present.items():
        # The term itself or its direct parent ("abnormal X" for "increased X"): broader options say too little.
        parents = set((ontology.get(term) or {}).get("parents", []))
        options = [o for o in negative if o == term or o in parents]
        # IMPC calling the term, or a narrower or broader one, means it agrees.
        if not options or any(ontology.relation(c, term) for c in called):
            continue
        seen, side = set(), []
        for option in options:
            for t in negative[option]:
                key = (t["allele_symbol"], t["zygosity"], t["parameter"])
                if key in seen:
                    continue
                seen.add(key)
                row = dict.fromkeys(TABLE_COLUMNS, "")
                p = f"p={float(t['p_value']):.2g}" if t["p_value"] else ""
                row.update(
                    source="impc", mp_id=option, mp_label=ontology.label(option), status="ABSENT",
                    genotype=f"{t['allele_symbol']} {t['zygosity']}", background=t["background"],
                    background_basis="IMPC colony background", reference="IMPC:" + t["gene"], authors="IMPC",
                    note="; ".join(x for x in (t["procedure"], t["parameter"], "not significant", p, t["center"]) if x),
                )  # fmt: skip
                side.append(row)
        out.append(
            {
                "type": "impc_not_significant",
                "strength": "context",
                "relation": "IMPC measured a parameter that maps to this term and found no significant difference",
                "scope": "MODEL",
                "summary": f"{ontology.label(term)} reported for the model; not significant in IMPC's knockout of the same gene",
                "side_a": {"label": f"present: {ontology.label(term)} ({term})", **_side(term_rows)},
                "side_b": {"label": "IMPC: tested, not significant", **_side(side[:6])},
            }
        )
    return out


# -------------------------------------------------------------------- summary


def summarise(model: Model, rows: list[dict], candidates: list[dict], catalog: dict[int, dict], observations: list[dict]) -> dict:
    by_source = Counter(r["source"] for r in rows)
    lit = [r for r in rows if r["source"] == "literature"]
    cat_terms = {r["mp_id"] for r in rows if r["source"] == "catalog" and r["mp_id"]}
    lit_terms = {r["mp_id"] for r in lit if r["mp_id"]}
    new_terms = {r["mp_id"] for r in lit if r["mp_id"] and not r["catalog_match"]}
    per_stock = {}
    for strain in model.strains:
        tied = [r for r in lit if strain.stock_id in r["stocks"].split("; ")]
        per_stock[strain.stock_id] = {
            "catalog_terms": len({r["mp_id"] for r in rows if r["source"] == "catalog" and strain.stock_id in r["stocks"].split("; ") and r["mp_id"]}),
            "catalog_terms_bulk": len(catalog[strain.mmrrc_id].get("bulk", {}).get("mp_terms", [])),
            "literature_rows_tied_to_stock": len(tied),
            "literature_terms_tied_to_stock": len({r["mp_id"] for r in tied if r["mp_id"]}),
            "papers_tied_to_stock": len({r["reference"] for r in tied}),
        }
    return {
        "model": model.id,
        "rows": len(rows),
        "rows_by_source": dict(by_source),
        "terms_by_source": {s: len({r["mp_id"] for r in rows if r["source"] == s and r["mp_id"]}) for s in SOURCE_LABEL},
        "literature": {
            "rows": len(lit),
            "papers": len({r["reference"] for r in lit}),
            "terms": len(lit_terms),
            "absent_rows": sum(r["status"] == "ABSENT" for r in lit),
            "rows_with_background": sum(bool(r["background"]) for r in lit),
            "rows_tied_to_a_stock": sum(bool(r["stocks"]) for r in lit),
            "terms_not_in_catalog": len(new_terms),
            "terms_same_as_catalog": len({r["mp_id"] for r in lit if r["catalog_match"] == "same"}),
            "rows_without_mp_term": sum(not r["mp_id"] for r in lit),
        },
        "catalog_terms_not_seen_in_literature": len(cat_terms - lit_terms),
        "stocks": per_stock,
        "discordance_candidates": dict(Counter(f"{c['type']}:{c['strength']}" for c in candidates)),
        "observations": dict(Counter(o["kind"] for o in observations)),
    }


def observations_of(model_id: str) -> list[dict]:
    out = []
    for path in files(model_id):
        for obs in load_file(path, strict=False).get("observations") or []:
            out.append({**obs, "part": path.stem})
    return out


# ------------------------------------------------------------------------ run


def check(model: Model, part: str, online: bool = True) -> bool:
    """Validate one curated file and print the result. Writes nothing, so parts can be checked in parallel."""
    path = KB / model.id / f"{part}.yaml"
    if not path.exists():
        print(f"[{model.id}] {path.relative_to(ROOT)} does not exist")
        return False
    result = validate_file(path, model, mp.load(online=online), online=online)
    counts = result["counts"]
    print(
        f"[{model.id}] {path.name}: {counts['annotations']} annotations from {counts['papers_annotated']} papers, "
        f"{counts['papers_without_phenotype']} papers without a phenotype, {counts['papers_in_part']} papers in the part, "
        f"{counts['observations']} observations"
    )
    for warning in result["warnings"]:
        print(f"  ~ {warning}")
    for error in result["errors"]:
        print(f"  - {error}")
    print("OK" if not result["errors"] else f"{len(result['errors'])} problem(s) to fix")
    return not result["errors"]


def run(models: list[Model], catalog: dict[int, dict], online: bool = True) -> bool:
    """Validate every curated file and rebuild the tables. Returns False when a check fails."""
    ontology = mp.load(online=online)
    OUT.mkdir(parents=True, exist_ok=True)
    report_path = OUT / "validation.json"
    overview_path = OUT / "overview.json"
    reports = json.loads(report_path.read_text()) if report_path.exists() else {}
    overview = json.loads(overview_path.read_text()) if overview_path.exists() else {}
    ok = True
    used: set[str] = set()
    for model in models:
        results = [validate_file(path, model, ontology, online=online) for path in files(model.id)]
        parts = {m["part"] for m in pheno_pack.manifest(model.id)}
        missing = sorted(parts - {Path(r["file"]).stem for r in results})
        n_errors = sum(len(r["errors"]) for r in results)
        reports[model.id] = {"files": results, "parts_not_curated": missing}
        rows = build_rows(model, catalog, ontology)
        candidates = discordance(model, rows, ontology)
        observations = observations_of(model.id)
        write_table(model.id, rows)
        (OUT / model.id / "discordance_candidates.json").write_text(json.dumps(candidates, indent=1, ensure_ascii=False) + "\n")
        (OUT / model.id / "observations.json").write_text(json.dumps(observations, indent=1, ensure_ascii=False) + "\n")
        overview[model.id] = summarise(model, rows, candidates, catalog, observations)
        overview[model.id]["validation"] = {"errors": n_errors, "warnings": sum(len(r["warnings"]) for r in results), "parts_not_curated": missing}
        status = "OK" if not n_errors else f"{n_errors} problem(s)"
        lit = overview[model.id]["literature"]
        print(
            f"[{model.id}] {status} · {len(rows)} rows ({lit['rows']} curated from {lit['papers']} papers, "
            f"{lit['terms_not_in_catalog']} terms new to the catalog) · {len(candidates)} discordance candidates"
            + (f" · parts not curated: {', '.join(missing)}" if missing else "")
        )
        for result in results:
            for error in result["errors"]:
                print(f"  - {Path(result['file']).name}: {error}")
        ok = ok and not n_errors
    for model_id in overview:
        used.update(r["mp_id"] for r in read_table(model_id) if r["mp_id"])
        used.update(t for o in observations_of(model_id) for t in o.get("phenotypes") or [])
    if ontology.complete:
        mp.write_used(used, ontology)
    order = [m.id for m in models]
    report_path.write_text(json.dumps(reports, indent=1) + "\n")
    overview_path.write_text(json.dumps(overview, indent=1) + "\n")
    write_combined(sorted(overview, key=lambda k: order.index(k) if k in order else 999))
    return ok


def write_combined(model_ids: list[str]) -> None:
    """Every model's table in one file, for people who want to filter across strains."""
    with (OUT / "all_phenotypes.tsv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, TABLE_COLUMNS, delimiter="\t", extrasaction="ignore")
        writer.writeheader()
        for model_id in model_ids:
            writer.writerows(read_table(model_id))


def overview() -> dict:
    path = OUT / "overview.json"
    return json.loads(path.read_text()) if path.exists() else {}


def gqc_records() -> dict[int, dict]:
    return gqc_mod.load()
