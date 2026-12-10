"""Phenotype statements that already exist, gathered programmatically.

Three sources, none of which involves an AI curator:

* the MMRRC catalog record: the "Mammalian Phenotype Terms" table of the
  Strain Detail Sheet and the flat term list of the bulk catalog file;
* MGI: its genotype-level phenotype annotations for the model's alleles. Each
  one names the full genotype, the genetic background and the paper, which is
  the detail the catalog's flat term list leaves out;
* the papers themselves: the sentences in the full text (PubMed Central) that
  say which strain or background was used.

Files written per model under ``data/phenotypes/<model>/``:
``mgi.tsv`` and ``strain_statements.tsv``.
"""

from __future__ import annotations

import csv
import re
from collections import defaultdict
from functools import lru_cache

from . import harvest, http, ncbi, terms
from .registry import DATA, Model

OUT = DATA / "phenotypes"
MGI_PHENO = "https://www.informatics.jax.org/downloads/reports/MGI_PhenoGenoMP.rpt"
MGI_SEX = "https://www.informatics.jax.org/downloads/reports/MGI_Pheno_Sex.rpt"

MGI_COLUMNS = [
    "genotype_id", "allelic_composition", "genetic_background", "mp_id", "pmids",
    "model_alleles", "other_alleles", "scope", "sex", "sex_specific_normal",
]  # fmt: skip
STATEMENT_COLUMNS = ["pmid", "pmcid", "strains_named", "score", "sentence"]


def model_dir(model_id: str):
    return OUT / model_id


# ----------------------------------------------------------------------- alleles


def model_alleles(model: Model, catalog: dict[int, dict], online: bool = True) -> list[str]:
    """MGI symbols of the model's alleles, written the MGI way: ``Scn1a<tm1Kea>``."""
    symbols = set(model.mgi_allele_symbols)
    for strain in model.strains:
        for allele in catalog[strain.mmrrc_id].get("bulk", {}).get("alleles", []):
            if allele.get("symbol"):
                symbols.add(allele["symbol"])
    for allele_id in model.mgi_alleles:
        entry = terms.resolve(allele_id, online=online)
        if entry and entry.get("label"):
            symbols.add(entry["label"])
    return sorted(symbols)


# --------------------------------------------------------------------------- MGI


@lru_cache(maxsize=1)
def _mgi_reports() -> tuple[dict[str, list[dict]], dict[tuple[str, str], list[tuple[str, str]]]]:
    """MGI's genotype-phenotype report indexed by allele symbol, and its sex report."""
    by_allele: dict[str, list[dict]] = defaultdict(list)
    body = http.get(MGI_PHENO, timeout=900) or ""
    for line in body.splitlines():
        parts = line.split("\t")
        if len(parts) < 7 or not parts[3].startswith("MP:"):
            continue
        row = {
            "allelic_composition": parts[0],
            "alleles": [a for a in parts[1].split("|") if a],
            "genetic_background": parts[2],
            "mp_id": parts[3],
            "pmids": [p for p in parts[4].split("|") if p],
            "genotype_id": parts[6],
        }
        for allele in row["alleles"]:
            by_allele[allele].append(row)
    sex: dict[tuple[str, str], list[tuple[str, str]]] = defaultdict(list)
    body = http.get(MGI_SEX, timeout=600) or ""
    for line in body.splitlines()[1:]:
        parts = line.split("\t")
        if len(parts) >= 7:
            sex[(parts[0], parts[2])].append((parts[1], parts[6]))
    return by_allele, sex


def alleles_in(composition: str) -> list[str]:
    """Allele symbols in an MGI allelic composition (``A<x>/A<+>,Tg(B,C)1Abc/0``), wild type left out."""
    parts, depth, current = [], 0, ""
    for char in composition:
        if char in "<(":
            depth += 1
        elif char in ">)":
            depth = max(depth - 1, 0)
        if depth == 0 and char in ",/ ":
            parts.append(current)
            current = ""
        else:
            current += char
    parts.append(current)
    return [a for a in dict.fromkeys(x.strip() for x in parts) if a and a not in ("0", "+", "Y") and not a.endswith("<+>")]


def scope_of(composition: str, model_alleles: list[str]) -> str:
    """MODEL when the genotype carries only the model's alleles, COMPOUND when another mutation is present."""
    return "COMPOUND" if any(a not in model_alleles for a in alleles_in(composition)) else "MODEL"


def mgi_annotations(model: Model, catalog: dict[int, dict]) -> list[dict]:
    """MGI phenotype annotations for every genotype that carries one of the model's alleles."""
    alleles = model_alleles(model, catalog)
    by_allele, sex_index = _mgi_reports()
    rows, seen = [], set()
    for allele in alleles:
        for hit in by_allele.get(allele, []):
            key = (hit["genotype_id"], hit["mp_id"])
            if key in seen:
                continue
            seen.add(key)
            # A wild-type allele (``Scn1a<+>``) is not a second mutation.
            others = [a for a in hit["alleles"] if a not in alleles and not a.endswith("<+>")]
            sexes = sex_index.get(key, [])
            rows.append(
                {
                    "genotype_id": hit["genotype_id"],
                    "allelic_composition": hit["allelic_composition"],
                    "genetic_background": hit["genetic_background"],
                    "mp_id": hit["mp_id"],
                    "pmids": "|".join(hit["pmids"]),
                    "model_alleles": "|".join(a for a in hit["alleles"] if a in alleles),
                    "other_alleles": "|".join(others),
                    # MODEL: only the model's own alleles; COMPOUND: with alleles from outside the model.
                    "scope": "COMPOUND" if others else "MODEL",
                    "sex": "|".join(s for s, _ in sexes),
                    "sex_specific_normal": "|".join(n for _, n in sexes),
                }
            )
    rows.sort(key=lambda r: (r["scope"] != "MODEL", r["allelic_composition"], r["genetic_background"], r["mp_id"]))
    out = model_dir(model.id)
    out.mkdir(parents=True, exist_ok=True)
    with (out / "mgi.tsv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, MGI_COLUMNS, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)
    return rows


def read_mgi(model_id: str) -> list[dict]:
    path = model_dir(model_id) / "mgi.tsv"
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


# -------------------------------------------------------- strain statements


# Inbred strain and substrain names as papers write them. Deliberately a list
# of names, not a pattern for "anything that looks like a strain": a missed
# rare strain is better than a matched figure label.
STRAIN = re.compile(
    r"(?<![\w/-])("
    r"C57BL/?6(?:[JN][A-Za-z]{0,6})?(?:/6)?|C57/?BL6(?:[JN])?|C57Bl/6[JN]?|B6[JN](?![a-z])|"
    r"B6[;.,x× ]{0,3}SJL(?:F1)?(?:/J)?|B6SJL(?:F1)?(?:/J)?|B6[;.]?C3H?(?:F1)?(?:/J)?|B6C3(?:F1)?(?:/J)?|"
    r"B6[;.]129[A-Z]?\d?(?:/\w+)?|B6129\w*|129S\d(?:/Sv\w+)?|129[PXT]\d(?:/\w+)?|129/?Sv(?:Ev|Jae|Pas|Hsd|J)?\w*|129/?Ola\w*|"
    r"SJL(?:/J)?|C3HeB/FeJ|C3H(?:/He\w*)?|FVB(?:/N\w*)?|BALB/c\w*|DBA/[12]\w*|CBA(?:/\w+)?|CD-?1|"
    r"Swiss[ -]Webster|NOD(?:/\w+)?|A129|AG129|ICR"
    r")(?![\w/])"
)
BREEDING = re.compile(
    r"backcross|background|congenic|coisogenic|hybrid|F1\b|N\d{1,2}\b|bred\b|breeding|maintained|generated|"
    r"purchased|obtained|Jackson|JAX|MMRRC|Taconic|Charles River|Janvier|Envigo|Harlan|littermate|wild[- ]type|non[- ]?transgenic|stock",
    re.I,
)
SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z(\[0-9])")


def _context_pattern(model: Model, catalog: dict[int, dict]) -> re.Pattern:
    words = set(model.aliases) | set(model.loose_aliases)
    for strain in model.strains:
        record = catalog[strain.mmrrc_id]
        words.add(f"{strain.mmrrc_id}")
        for gene in record.get("bulk", {}).get("genes", []):
            if len(gene.get("symbol", "")) > 2:
                words.add(gene["symbol"])
        for stock in strain.equivalent_stocks:
            words.add(stock["stock"].lstrip("0"))
    parts = sorted((re.escape(w) for w in words if w), key=len, reverse=True)
    return re.compile("|".join(parts) or r"(?!)", re.I)


def find_statements(text: str, context: re.Pattern, limit: int = 4) -> list[dict]:
    """Sentences of an article that say which strain or background was used."""
    found = []
    for position, sentence in enumerate(SENTENCE_END.split(text)):
        strains = STRAIN.findall(sentence)
        if not strains:
            continue
        score = 3 * bool(context.search(sentence)) + min(len(set(m.lower() for m in BREEDING.findall(sentence))), 3)
        if score < 3:
            continue
        if len(sentence) > 420:  # keep the part of a run-on sentence around the strain name
            at = STRAIN.search(sentence).start()
            lo = max(0, at - 200)
            sentence = ("… " if lo else "") + sentence[lo : lo + 420].strip() + " …"
        found.append({"strains": sorted(set(strains)), "score": score, "sentence": sentence.strip(), "position": position})
    found.sort(key=lambda s: (-s["score"], s["position"]))
    kept = sorted(found[:limit], key=lambda s: s["position"])
    return kept


def strain_statements(model: Model, catalog: dict[int, dict], pmids: list[str], log=print) -> dict[str, list[dict]]:
    """Strain and background sentences for the given papers, where PMC releases the text."""
    papers = {p["pmid"]: p for p in harvest.read_papers(model.id) if p["pmid"]}
    wanted = {pmid: papers[pmid]["pmcid"] for pmid in pmids if papers.get(pmid, {}).get("pmcid")}
    texts = ncbi.pmc_fulltexts(sorted(set(wanted.values())))
    context = _context_pattern(model, catalog)
    out: dict[str, list[dict]] = {}
    readable = 0
    for pmid, pmcid in wanted.items():
        text = texts.get(pmcid)
        if not text:
            continue
        readable += 1
        statements = find_statements(text, context)
        if statements:
            out[pmid] = statements
    log(f"  full text: {len(wanted)} of {len(pmids)} papers are in PMC, {readable} readable, {len(out)} state a strain")
    directory = model_dir(model.id)
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / "strain_statements.tsv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, STATEMENT_COLUMNS, delimiter="\t")
        writer.writeheader()
        for pmid in sorted(out, key=int):
            for s in out[pmid]:
                writer.writerow(
                    {"pmid": pmid, "pmcid": wanted[pmid], "strains_named": "|".join(s["strains"]), "score": s["score"], "sentence": s["sentence"]}
                )
    return out


def read_statements(model_id: str) -> dict[str, list[dict]]:
    path = model_dir(model_id) / "strain_statements.tsv"
    out: dict[str, list[dict]] = defaultdict(list)
    if path.exists():
        with path.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle, delimiter="\t"):
                row["strains"] = [s for s in row.pop("strains_named").split("|") if s]
                out[row["pmid"]].append(row)
    return dict(out)


# -------------------------------------------------------------------------- IMPC

# The International Mouse Phenotyping Consortium (mousephenotype.org) serves
# its data from Solr cores hosted at EBI. It phenotypes knockouts of a gene
# with one fixed pipeline on a C57BL/6N background, so for a model whose allele
# sits in a mouse gene it gives an independent reference: a different allele
# of the same gene, on a known background, measured the same way every time.
IMPC_SOLR = "https://www.ebi.ac.uk/mi/impc/solr/{core}/select"
IMPC_GENE_PAGE = "https://www.mousephenotype.org/data/genes/{gene_id}"
IMPC_COLUMNS = [
    "gene", "gene_id", "allele_symbol", "zygosity", "sex", "life_stage", "mp_id", "mp_label",
    "p_value", "effect_size", "parameter", "procedure", "center", "background",
]  # fmt: skip
IMPC_TESTED_COLUMNS = [
    "gene", "allele_symbol", "zygosity", "procedure", "parameter", "significant", "p_value",
    "mp_options", "center", "background",
]  # fmt: skip


def targeted_genes(model: Model, catalog: dict[int, dict]) -> list[dict]:
    """Mouse genes that one of the model's alleles is an allele of (``Gene<allele>``).

    A transgene inserted at random is not an allele of the gene it carries, so
    transgenic models have no entry here and no IMPC counterpart.
    """
    alleles = model_alleles(model, catalog, online=False)
    genes: dict[str, dict] = {}
    for strain in model.strains:
        for gene in catalog[strain.mmrrc_id].get("bulk", {}).get("genes", []):
            symbol, gene_id = gene.get("symbol", ""), gene.get("id", "")
            if gene_id.startswith("MGI:") and any(a.startswith(f"{symbol}<") for a in alleles):
                genes[gene_id] = {"symbol": symbol, "id": gene_id}
    return sorted(genes.values(), key=lambda g: g["symbol"])


def _solr(core: str, query: str, fields: str, rows: int = 5000) -> list[dict]:
    data = http.get_json(IMPC_SOLR.format(core=core), {"q": query, "rows": rows, "wt": "json", "fl": fields}, timeout=180)
    return data.get("response", {}).get("docs", [])


def _first(value) -> str:
    if isinstance(value, list):
        return str(value[0]) if value else ""
    return "" if value is None else str(value)


def impc(model: Model, catalog: dict[int, dict]) -> tuple[list[dict], list[dict]]:
    """IMPC's significant phenotype calls and every test it ran, for the model's targeted genes."""
    calls, tested = [], []
    for gene in targeted_genes(model, catalog):
        query = f'marker_accession_id:"{gene["id"]}"'
        seen = set()
        for doc in _solr(
            "genotype-phenotype", query,
            "allele_symbol,zygosity,sex,life_stage_name,mp_term_id,mp_term_name,p_value,effect_size,"
            "parameter_name,procedure_name,phenotyping_center,strain_name,resource_name",
        ):  # fmt: skip
            if not _first(doc.get("mp_term_id")).startswith("MP:"):
                continue
            row = {
                "gene": gene["symbol"], "gene_id": gene["id"], "allele_symbol": _first(doc.get("allele_symbol")),
                "zygosity": _first(doc.get("zygosity")), "sex": _first(doc.get("sex")),
                "life_stage": _first(doc.get("life_stage_name")), "mp_id": _first(doc.get("mp_term_id")),
                "mp_label": _first(doc.get("mp_term_name")), "p_value": _first(doc.get("p_value")),
                "effect_size": _first(doc.get("effect_size")), "parameter": _first(doc.get("parameter_name")),
                "procedure": _first(doc.get("procedure_name")), "center": _first(doc.get("phenotyping_center")),
                "background": _first(doc.get("strain_name")),
            }  # fmt: skip
            key = tuple(row[c] for c in ("allele_symbol", "zygosity", "sex", "life_stage", "mp_id", "parameter", "center"))
            if key not in seen:
                seen.add(key)
                calls.append(row)
        seen = set()
        for doc in _solr(
            "statistical-result", f"{query} AND status:Successful",
            "allele_symbol,zygosity,procedure_name,parameter_name,significant,p_value,mp_term_id_options,"
            "phenotyping_center,strain_name",
        ):  # fmt: skip
            options = doc.get("mp_term_id_options") or []
            row = {
                "gene": gene["symbol"], "allele_symbol": _first(doc.get("allele_symbol")),
                "zygosity": _first(doc.get("zygosity")), "procedure": _first(doc.get("procedure_name")),
                "parameter": _first(doc.get("parameter_name")),
                "significant": "1" if doc.get("significant") else "0", "p_value": _first(doc.get("p_value")),
                "mp_options": "|".join(o for o in options if str(o).startswith("MP:")),
                "center": _first(doc.get("phenotyping_center")), "background": _first(doc.get("strain_name")),
            }  # fmt: skip
            key = tuple(row[c] for c in ("allele_symbol", "zygosity", "procedure", "parameter", "center", "significant"))
            if key not in seen:
                seen.add(key)
                tested.append(row)
    calls.sort(key=lambda r: (r["gene"], r["allele_symbol"], r["zygosity"], r["mp_label"], r["sex"]))
    tested.sort(key=lambda r: (r["gene"], r["allele_symbol"], r["zygosity"], r["procedure"], r["parameter"]))
    directory = model_dir(model.id)
    directory.mkdir(parents=True, exist_ok=True)
    for name, columns, rows in (("impc.tsv", IMPC_COLUMNS, calls), ("impc_tested.tsv", IMPC_TESTED_COLUMNS, tested)):
        path = directory / name
        if not rows:
            path.unlink(missing_ok=True)
            continue
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, columns, delimiter="\t")
            writer.writeheader()
            writer.writerows(rows)
    return calls, tested


def read_tsv(model_id: str, name: str) -> list[dict]:
    path = model_dir(model_id) / name
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))
