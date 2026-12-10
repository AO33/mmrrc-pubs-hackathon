"""Structured phenotype annotations for the registry's models, as parquet.

One normalised store for the annotations that already exist about a model, kept
apart from the curated mechanism cards so a UI can compare the two. Two sources,
each read from where it is published:

``MMRRC``
    The Mammalian Phenotype terms the MMRRC catalog lists for each stock, read
    from the catalog snapshot (``data/catalog/snapshot.json``, which stays the
    raw capture of the catalog record).
``MGI``
    Every MGI genotype that carries one of the model's alleles, with the
    annotations MGI curators made to it, plus MGI's allele-level roll-up. Read
    from the three files MGI submits to the Alliance of Genome Resources:
    genotypes (``AGM``), alleles (``ALLELE``) and phenotype annotations
    (``PHENOTYPE``). The files are cached under ``.cache/alliance``.

Five tables are written under ``data/annotations/``:

``genotypes.parquet``
    One row per model and genotype (an MMRRC stock, or an MGI genotype):
    allelic composition, background, how many alleles beyond the model's own
    it carries, and for a stock the catalog's accepted/published/revised dates.
``genotype_alleles.parquet``
    One row per genotype and allele, with zygosity where MGI gives it.
``phenotype_annotations.parquet``
    One row per model, subject (stock, genotype or allele), MP term and
    publication, with the paper's publication year and ``date_assigned``.

``phenotype_terms.parquet``
    One row per MP term used by the catalog, MGI or a mechanism card, with the
    top-level MP systems it belongs to (a term can belong to several).
``phenotype_ancestors.parquet``
    The ``is_a`` closure of those terms (each term with itself and every
    ancestor), so two sources' terms can be matched as broader or narrower
    instead of only exactly. Both are built from the MP ontology with oaklib.

``date_assigned`` means different things by source, and ``date_basis`` says which:

* ``annotation`` (MGI): the day the curator made the annotation.
* ``record_accepted`` (MMRRC): the day the stock was accepted. The MMRRC gives
  no date or reference per term, so this assumes the terms came with the
  record. It is a lower bound: ``mgi_first_assigned`` holds the earliest MGI
  date for the same term on the model's alleles, and where that is later the
  catalog term was most likely added from MGI after the record was created.

How MGI genotypes are aligned to MMRRC stocks
---------------------------------------------
An MGI genotype is not an MMRRC stock: it is the allele pairs and background of
the mice in one paper, often a cross with other alleles. Each MGI genotype that
carries any of a model's alleles is compared with the model's stocks on two
axes, and the result is written to ``genotypes.parquet``:

Alleles
    The model's alleles are the MGI allele IDs the MMRRC catalog lists for its
    stocks, plus any the registry (``config/strains.yaml``) adds.
    ``carries_all_model_alleles`` says whether the genotype has every one;
    ``missing_model_alleles`` names those it lacks; ``other_alleles`` lists
    what it carries beyond them.
Background (``background_match``)
    ``stock``: MGI's background string is one of the model's stock
    designations, compared ignoring case and the punctuation ``; : . ,`` and
    spaces (``names_mmrrc_stock`` says which stock). ``mmrrc_distribution``:
    it names an MMRRC distribution (``/Mm...``) that is not one of these
    designations. ``named_strain``: a named strain or congenic. ``mixed``: MGI
    gives only the contributing strains ("involves: ..."). ``unspecified``:
    no background.

``alignment`` combines the two into the one value the report uses:

* ``stock``: every model allele, nothing else, and the stock's background.
* ``same_alleles``: every model allele and nothing else, on another background.
* ``with_other_alleles``: every model allele plus other mutant alleles, e.g. a
  cross with a Cre driver or another disease model.
* ``partial``: lacks at least one model allele (only possible for models with
  more than one allele). Kept in the store but not used as evidence for the
  model: a Psen1 knock-in alone is not 3xTg-AD.

Annotations keep the genotype's ``alignment`` too; MGI's allele-level roll-up
rows have ``allele_rollup``. ``mgi_first_assigned`` uses only genotypes that
carry every model allele.
"""

from __future__ import annotations

import datetime as dt
import gzip
import json
from pathlib import Path

from .registry import DATA, ROOT, Model

OUT = DATA / "annotations"
SNAPSHOT = DATA / "catalog" / "snapshot.json"
ALLIANCE_URL = "https://fms.alliancegenome.org/download/{name}_MGI.json.gz"
ALLIANCE_CACHE = ROOT / ".cache" / "alliance"
TABLES = (
    "genotypes.parquet", "genotype_alleles.parquet", "phenotype_annotations.parquet",
    "phenotype_terms.parquet", "phenotype_ancestors.parquet",
)  # fmt: skip
CARDS = ROOT / "kb" / "models"
MP_ROOT = "MP:0000001"
# Alignments whose MGI annotations count as evidence about the model.
ALIGNED = ("stock", "same_alleles", "with_other_alleles")
MP_ADAPTER = "sqlite:obo:mp"
BACKGROUND_MARK = "[background:]"
ZYGOSITY = {
    "GENO:0000134": "hemizygous",
    "GENO:0000135": "heterozygous",
    "GENO:0000136": "homozygous",
    "GENO:0000137": "unspecified",
    "GENO:0000602": "homoplasmic",
    "GENO:0000603": "heteroplasmic",
    "GENO:0000604": "hemizygous X-linked",
    "GENO:0000605": "hemizygous Y-linked",
    "GENO:0000606": "hemizygous insertion-linked",
}

# MGI plain-text nomenclature (``Scn1a<sup>tm1Kea</sup>`` -> ``Scn1a<tm1Kea>``), and the
# two halves of an MGI genotype name: "<allele pairs>  [background:] <background>".
MACROS = f"""
CREATE TEMP MACRO plain(name) AS
    trim(replace(replace(regexp_replace(coalesce(name, ''), '</?i>', '', 'g'), '<sup>', '<'), '</sup>', '>'));
CREATE TEMP MACRO composition(name) AS trim(split_part(plain(name), '{BACKGROUND_MARK}', 1));
CREATE TEMP MACRO background(name) AS trim(split_part(plain(name), '{BACKGROUND_MARK}', 2));
CREATE TEMP MACRO strain_key(name) AS regexp_replace(lower(plain(name)), '[;:.,\\s]', '', 'g');
CREATE TEMP MACRO background_kind(bg) AS CASE
    WHEN coalesce(bg, '') = '' THEN 'unspecified'
    WHEN bg LIKE 'involves:%' THEN 'mixed'
    WHEN regexp_matches(bg, '/Mm[a-z]+$') THEN 'mmrrc_distribution'
    ELSE 'named_strain' END;
"""


# ------------------------------------------------------------------ sources


def alliance_file(name: str, *, refresh: bool = False) -> dict:
    """One of MGI's Alliance submission files (``AGM``, ``ALLELE``, ``PHENOTYPE``), parsed."""
    import requests

    path = ALLIANCE_CACHE / f"{name}_MGI.json.gz"
    if refresh or not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with requests.get(ALLIANCE_URL.format(name=name), stream=True, timeout=300) as response:
            response.raise_for_status()
            with path.open("wb") as handle:
                for chunk in response.iter_content(1 << 20):
                    handle.write(chunk)
    with gzip.open(path) as handle:
        return json.load(handle)


def mgi_rows(model_alleles: set[str], *, refresh: bool = False) -> tuple[dict[str, list[tuple]], dict[str, str]]:
    """The MGI side: genotypes carrying any of ``model_alleles``, and their annotations.

    Returns ``(rows, releases)``. ``rows`` has ``genotype`` (id, name),
    ``component`` (genotype, allele, zygosity), ``symbol`` (allele, symbol) and
    ``phenotype`` (subject, MP term, label, publication, date assigned).
    """
    agm = alliance_file("AGM", refresh=refresh)
    genotypes = [
        g
        for g in agm["data"]
        if any(c["alleleID"] in model_alleles for c in g.get("affectedGenomicModelComponents", []))
    ]
    components = [
        (g["primaryID"], c["alleleID"], c.get("zygosity"))
        for g in genotypes
        for c in g.get("affectedGenomicModelComponents", [])
    ]
    alleles = {allele for _, allele, _ in components} | model_alleles
    allele_file = alliance_file("ALLELE", refresh=refresh)
    symbols = [(a["primaryId"], a["symbol"]) for a in allele_file["data"] if a["primaryId"] in alleles]

    subjects = {g["primaryID"] for g in genotypes} | model_alleles
    phenotype_file = alliance_file("PHENOTYPE", refresh=refresh)
    phenotypes = [
        (r["objectId"], term["termId"], r["phenotypeStatement"], r["evidence"]["publicationId"], r["dateAssigned"][:10])
        for r in phenotype_file["data"]
        if r["objectId"] in subjects
        for term in r["phenotypeTermIdentifiers"]
    ]
    rows = {
        "genotype": [(g["primaryID"], g["name"]) for g in genotypes],
        "component": components,
        "symbol": symbols,
        "phenotype": phenotypes,
    }
    releases = {
        name: source["metaData"].get("release", "")
        for name, source in (("AGM", agm), ("ALLELE", allele_file), ("PHENOTYPE", phenotype_file))
    }
    return rows, releases


def _iso(text: str | None) -> str | None:
    try:
        return dt.datetime.strptime(text or "", "%m/%d/%Y").date().isoformat()
    except ValueError:
        return None


def catalog_rows(models: list[Model], snapshot: dict) -> dict[str, list[tuple]]:
    """The MMRRC side, from the catalog snapshot: stocks, their alleles and MP terms."""
    rows: dict[str, list[tuple]] = {"stock": [], "allele": [], "term": []}
    for model in models:
        for strain in model.strains:
            record = snapshot.get(str(strain.mmrrc_id), {})
            bulk = record.get("bulk", {})
            rows["stock"].append((
                model.id, strain.curie, bulk.get("designation") or record.get("strain_name"),
                _iso(bulk.get("accepted_date")), _iso(record.get("published")), _iso(record.get("revised")),
            ))  # fmt: skip
            rows["allele"] += [(model.id, strain.curie, a["id"], a["symbol"]) for a in bulk.get("alleles", []) if a["id"]]
            rows["term"] += [(model.id, strain.curie, t["id"], t["label"]) for t in bulk.get("mp_terms", [])]
    return rows


def card_terms(models: list[Model]) -> set[str]:
    """MP terms the mechanism cards use, as phenotypes or as catalog suggestions."""
    import yaml

    found: set[str] = set()
    for model in models:
        path = CARDS / f"{model.id}.yaml"
        if not path.exists():
            continue
        card = yaml.safe_load(path.read_text())
        descriptors = [p.get("phenotype_term") for p in card.get("phenotypes") or []]
        descriptors += [t for s in card.get("catalog_suggestions") or [] for t in s.get("terms") or []]
        for descriptor in descriptors:
            term = ((descriptor or {}).get("term") or {}).get("id", "")
            if term.startswith("MP:"):
                found.add(term)
    return found


def mp_hierarchy(terms: set[str]) -> tuple[list[tuple], list[tuple], str]:
    """Top-level systems and ``is_a`` ancestors for ``terms``, from the MP ontology via oaklib.

    Returns ``(term rows, ancestor rows, ontology version)``. A top-level system
    is a direct ``is_a`` child of the MP root ("nervous system phenotype").
    """
    from oaklib import get_adapter
    from oaklib.datamodels.vocabulary import IS_A

    adapter = get_adapter(MP_ADAPTER)
    systems = {s for s, _, _ in adapter.relationships(objects=[MP_ROOT], predicates=[IS_A])}
    term_rows, ancestor_rows = [], []
    for term in sorted(terms):
        ancestors = sorted(set(adapter.ancestors(term, predicates=[IS_A], reflexive=True)) - {MP_ROOT})
        if not ancestors:  # not in this MP release
            term_rows.append((term, None, [], []))
            continue
        own = [a for a in ancestors if a in systems]
        term_rows.append((term, adapter.label(term), own, [adapter.label(a) for a in own]))
        ancestor_rows += [(term, a, adapter.label(a), a in systems) for a in ancestors]
    version = ""
    for ontology in adapter.ontologies():
        for iri in adapter.ontology_metadata_map(ontology).get("owl:versionIRI", []):
            version = iri
    return term_rows, ancestor_rows, version


def publication_years(pmids: list[str]) -> list[tuple]:
    """``(PMID CURIE, year)`` from PubMed, through the pipeline's cached client."""
    from . import ncbi

    return [(f"PMID:{r['pmid']}", int(r["year"])) for r in ncbi.pubmed_records(pmids) if r.get("year")]


# ------------------------------------------------------------------ readers


def catalog_mp_terms(record: dict) -> list[dict]:
    """MP terms the catalog lists for one snapshot record's stock.

    Read from the snapshot itself, so counts are current as soon as ``strainmech
    catalog`` has run, without waiting for the (network-bound) annotations stage.
    """
    return list((record.get("bulk") or {}).get("mp_terms") or [])


def load(out: Path | None = None) -> dict[str, list[dict]]:
    """Every table of the store as a list of row dicts, keyed by table name without the suffix."""
    import duckdb

    out = out or OUT
    con = duckdb.connect()
    store = {}
    for name in TABLES:
        path = out / name
        if not path.exists():
            raise FileNotFoundError(f"{path} is missing: run `strainmech annotations` first")
        cursor = con.execute(f"SELECT * FROM '{path}'")
        columns = [d[0] for d in cursor.description]
        store[name.removesuffix(".parquet")] = [dict(zip(columns, row)) for row in cursor.fetchall()]
    return store


# ------------------------------------------------------------------ build


def _table(con, name: str, columns: str, rows: list[tuple]) -> None:
    con.execute(f"CREATE TEMP TABLE {name} ({columns})")
    if rows:
        marks = ", ".join("?" * len(rows[0]))
        con.executemany(f"INSERT INTO {name} VALUES ({marks})", rows)


def build(models: list[Model], *, out: Path = OUT, refresh: bool = False, log=print) -> dict:
    """Write the parquet tables for ``models``. Returns a summary."""
    import duckdb

    con = duckdb.connect()
    con.execute(MACROS)

    catalog = catalog_rows(models, json.loads(SNAPSHOT.read_text()) if SNAPSHOT.exists() else {})
    _table(con, "stock", "model_id VARCHAR, stock_id VARCHAR, designation VARCHAR, accepted DATE, published DATE, revised DATE", catalog["stock"])  # fmt: skip
    _table(con, "stock_allele", "model_id VARCHAR, stock_id VARCHAR, allele_id VARCHAR, symbol VARCHAR", catalog["allele"])
    _table(con, "stock_term", "model_id VARCHAR, stock_id VARCHAR, phenotype_id VARCHAR, label VARCHAR", catalog["term"])

    # A model's alleles: the registry's list, plus what the catalog lists for its stocks.
    model_alleles = {(m.id, a) for m in models for a in m.mgi_alleles}
    model_alleles |= {(model_id, allele_id) for model_id, _, allele_id, _ in catalog["allele"]}
    _table(con, "model_allele", "model_id VARCHAR, allele_id VARCHAR", sorted(model_alleles))

    mgi, releases = mgi_rows({allele for _, allele in model_alleles}, refresh=refresh)
    _table(con, "mgi_genotype", "genotype_id VARCHAR, name VARCHAR", mgi["genotype"])
    _table(con, "mgi_component", "genotype_id VARCHAR, allele_id VARCHAR, zygosity_id VARCHAR", mgi["component"])
    _table(con, "mgi_symbol", "allele_id VARCHAR, symbol VARCHAR", mgi["symbol"])
    _table(con, "mgi_phenotype", "subject_id VARCHAR, phenotype_id VARCHAR, label VARCHAR, publication VARCHAR, assigned DATE", mgi["phenotype"])  # fmt: skip

    pmids = sorted({pub.split(":", 1)[1] for *_, pub, _ in mgi["phenotype"] if pub.startswith("PMID:")})
    _table(con, "pub_year", "publication VARCHAR, year INTEGER", publication_years(pmids) if pmids else [])

    # Genotypes: the stocks themselves, and every MGI genotype carrying a model allele.
    con.execute(
        """
        CREATE TEMP TABLE model_genotype AS
        SELECT model_id, stock_id AS genotype_id, 'MMRRC' AS source FROM stock
        UNION
        SELECT DISTINCT a.model_id, c.genotype_id, 'MGI'
        FROM mgi_component c JOIN model_allele a USING (allele_id)
        """
    )
    con.execute(
        f"""
        CREATE TEMP TABLE genotype_allele AS
        SELECT DISTINCT g.model_id, g.genotype_id, g.source, c.allele_id, plain(s.symbol) AS allele_symbol,
               c.zygosity_id,
               CASE c.zygosity_id {" ".join(f"WHEN '{k}' THEN '{v}'" for k, v in ZYGOSITY.items())} END AS zygosity,
               (g.model_id, c.allele_id) IN (SELECT (model_id, allele_id) FROM model_allele) AS is_model_allele
        FROM model_genotype g
        JOIN mgi_component c USING (genotype_id)
        LEFT JOIN mgi_symbol s USING (allele_id)
        WHERE g.source = 'MGI'
        UNION ALL
        SELECT model_id, stock_id, 'MMRRC', allele_id, plain(symbol), NULL, NULL, TRUE FROM stock_allele
        """
    )
    # One row per subject, term and publication; a repeated record keeps its earliest date.
    con.execute(
        """
        CREATE TEMP TABLE annotation AS
        SELECT model_id, 'MMRRC' AS source, 'genotype' AS subject_type, stock_id AS subject_id,
               phenotype_id, label AS phenotype_label, NULL::VARCHAR AS publication, NULL::DATE AS assigned
        FROM stock_term
        UNION ALL
        SELECT g.model_id, 'MGI', 'genotype', p.subject_id, p.phenotype_id, any_value(p.label), p.publication, min(p.assigned)
        FROM model_genotype g JOIN mgi_phenotype p ON p.subject_id = g.genotype_id
        WHERE g.source = 'MGI' GROUP BY ALL
        UNION ALL
        SELECT a.model_id, 'MGI', 'allele', p.subject_id, p.phenotype_id, any_value(p.label), p.publication, min(p.assigned)
        FROM model_allele a JOIN mgi_phenotype p ON p.subject_id = a.allele_id
        GROUP BY ALL
        """
    )

    out.mkdir(parents=True, exist_ok=True)
    con.execute(
        f"""
        COPY (
            WITH alleles AS (
                SELECT model_id, genotype_id,
                       list(allele_id ORDER BY allele_id) FILTER (is_model_allele) AS model_alleles,
                       list(allele_id ORDER BY allele_id) FILTER (NOT is_model_allele) AS other_alleles,
                       list(allele_symbol ORDER BY allele_id) FILTER (NOT is_model_allele) AS other_allele_symbols
                FROM genotype_allele GROUP BY ALL
            ), carried AS (
                SELECT g.model_id, g.genotype_id,
                       list(plain(s.symbol) ORDER BY m.allele_id) FILTER (c.allele_id IS NULL) AS missing
                FROM model_genotype g
                JOIN model_allele m ON m.model_id = g.model_id
                LEFT JOIN mgi_component c ON c.genotype_id = g.genotype_id AND c.allele_id = m.allele_id
                LEFT JOIN mgi_symbol s ON s.allele_id = m.allele_id
                WHERE g.source = 'MGI' GROUP BY ALL
            ), named AS (
                SELECT g.model_id, g.genotype_id, min(st.stock_id) AS stock_id
                FROM model_genotype g JOIN mgi_genotype n USING (genotype_id)
                JOIN stock st ON st.model_id = g.model_id AND strain_key(st.designation) = strain_key(background(n.name))
                WHERE g.source = 'MGI' GROUP BY ALL
            ), ann AS (
                SELECT model_id, subject_id, count(DISTINCT phenotype_id) AS n_phenotype_terms,
                       count(DISTINCT publication) AS n_publications
                FROM annotation GROUP BY ALL
            )
            , base AS (
            SELECT g.model_id, g.source, g.genotype_id,
                   CASE WHEN g.source = 'MGI' THEN plain(n.name) ELSE plain(own.designation) END AS name,
                   CASE WHEN g.source = 'MGI' THEN composition(n.name) END AS allelic_composition,
                   CASE WHEN g.source = 'MGI' THEN background(n.name) ELSE plain(own.designation) END AS background,
                   coalesce(c.model_alleles, []) AS model_alleles,
                   coalesce(c.other_alleles, []) AS other_alleles,
                   coalesce(c.other_allele_symbols, []) AS other_allele_symbols,
                   len(coalesce(c.other_alleles, [])) AS n_other_alleles,
                   CASE WHEN g.source = 'MMRRC' THEN g.genotype_id ELSE named.stock_id END AS names_mmrrc_stock,
                   g.source = 'MMRRC' OR len(coalesce(k.missing, [])) = 0 AS carries_all_model_alleles,
                   coalesce(k.missing, []) AS missing_model_alleles,
                   CASE WHEN g.source = 'MMRRC' THEN 'stock' WHEN named.stock_id IS NOT NULL THEN 'stock'
                        ELSE background_kind(background(n.name)) END AS background_match,
                   coalesce(a.n_phenotype_terms, 0) AS n_phenotype_terms,
                   coalesce(a.n_publications, 0) AS n_publications,
                   own.accepted AS mmrrc_accepted_date, own.published AS mmrrc_published_date,
                   own.revised AS mmrrc_revised_date
            FROM model_genotype g
            LEFT JOIN mgi_genotype n ON n.genotype_id = g.genotype_id
            LEFT JOIN stock own ON g.source = 'MMRRC' AND own.model_id = g.model_id AND own.stock_id = g.genotype_id
            LEFT JOIN alleles c ON c.model_id = g.model_id AND c.genotype_id = g.genotype_id
            LEFT JOIN ann a ON a.model_id = g.model_id AND a.subject_id = g.genotype_id
            LEFT JOIN named ON named.model_id = g.model_id AND named.genotype_id = g.genotype_id
            LEFT JOIN carried k ON k.model_id = g.model_id AND k.genotype_id = g.genotype_id
            )
            SELECT *,
                   CASE WHEN source = 'MMRRC' THEN 'mmrrc_stock'
                        WHEN NOT carries_all_model_alleles THEN 'partial'
                        WHEN n_other_alleles > 0 THEN 'with_other_alleles'
                        WHEN background_match = 'stock' THEN 'stock'
                        ELSE 'same_alleles' END AS alignment
            FROM base
            ORDER BY model_id, source DESC,
                     list_position(['mmrrc_stock', 'stock', 'same_alleles', 'with_other_alleles', 'partial'], alignment),
                     n_other_alleles, genotype_id
        ) TO '{out / "genotypes.parquet"}' (FORMAT parquet)
        """
    )
    con.execute(
        f"""
        COPY (SELECT * FROM genotype_allele ORDER BY model_id, genotype_id, allele_id)
        TO '{out / "genotype_alleles.parquet"}' (FORMAT parquet)
        """
    )
    con.execute(
        f"""
        COPY (
            WITH geno AS (SELECT model_id, genotype_id, alignment FROM '{out / "genotypes.parquet"}'),
            first_mgi AS (
                SELECT a.model_id, a.phenotype_id, min(a.assigned) AS assigned
                FROM annotation a JOIN geno g ON g.model_id = a.model_id AND g.genotype_id = a.subject_id
                WHERE a.source = 'MGI' AND g.alignment IN ('stock', 'same_alleles', 'with_other_alleles')
                GROUP BY ALL
            )
            SELECT a.model_id, a.source, a.subject_type, a.subject_id,
                   CASE WHEN a.subject_type = 'allele' THEN 'allele_rollup' ELSE g.alignment END AS alignment,
                   a.phenotype_id, a.phenotype_label,
                   a.publication, y.year AS publication_year,
                   CASE WHEN a.source = 'MGI' THEN a.assigned ELSE s.accepted END AS date_assigned,
                   CASE WHEN a.source = 'MGI' AND a.assigned IS NOT NULL THEN 'annotation'
                        WHEN a.source = 'MMRRC' AND s.accepted IS NOT NULL THEN 'record_accepted' END AS date_basis,
                   f.assigned AS mgi_first_assigned,
                   CASE a.source WHEN 'MGI' THEN 'infores:mgi' ELSE 'infores:mmrrc' END AS primary_knowledge_source,
                   CASE a.source WHEN 'MGI' THEN 'PHENOTYPE_MGI.json' ELSE 'mmrrc_catalog_data.csv' END AS provided_by
            FROM annotation a
            LEFT JOIN pub_year y ON y.publication = a.publication
            LEFT JOIN stock s ON a.source = 'MMRRC' AND s.model_id = a.model_id AND s.stock_id = a.subject_id
            LEFT JOIN first_mgi f ON f.model_id = a.model_id AND f.phenotype_id = a.phenotype_id
            LEFT JOIN geno g ON a.subject_type = 'genotype' AND g.model_id = a.model_id AND g.genotype_id = a.subject_id
            ORDER BY a.model_id, a.source DESC, a.subject_type DESC, a.subject_id, a.phenotype_id, a.publication
        ) TO '{out / "phenotype_annotations.parquet"}' (FORMAT parquet)
        """
    )

    used = {r[0] for r in con.execute("SELECT DISTINCT phenotype_id FROM annotation").fetchall()} | card_terms(models)
    term_rows, ancestor_rows, mp_version = mp_hierarchy(used)
    con.execute("CREATE TEMP TABLE term (phenotype_id VARCHAR, label VARCHAR, systems VARCHAR[], system_labels VARCHAR[])")
    con.executemany("INSERT INTO term VALUES (?, ?, ?, ?)", term_rows)
    _table(con, "ancestor", "phenotype_id VARCHAR, ancestor_id VARCHAR, ancestor_label VARCHAR, is_system BOOLEAN", ancestor_rows)
    con.execute(f"COPY (SELECT * FROM term ORDER BY phenotype_id) TO '{out / 'phenotype_terms.parquet'}' (FORMAT parquet)")
    con.execute(
        f"COPY (SELECT * FROM ancestor ORDER BY phenotype_id, ancestor_id) TO '{out / 'phenotype_ancestors.parquet'}' (FORMAT parquet)"
    )

    per_model = con.execute(
        f"""
        SELECT g.model_id,
               count(*) FILTER (g.source = 'MGI') AS mgi_genotypes,
               count(*) FILTER (g.alignment = 'stock') AS stock,
               count(*) FILTER (g.alignment = 'same_alleles') AS same_alleles,
               count(*) FILTER (g.alignment = 'with_other_alleles') AS with_other_alleles,
               count(*) FILTER (g.alignment = 'partial') AS partial
        FROM '{out / "genotypes.parquet"}' g GROUP BY ALL
        """
    ).fetchall()
    terms = dict(
        (row[0], row[1:])
        for row in con.execute(
            f"""
            SELECT model_id,
                   count(DISTINCT phenotype_id) FILTER (source = 'MMRRC') AS mmrrc_terms,
                   count(DISTINCT phenotype_id) FILTER (source = 'MGI' AND alignment IN {ALIGNED}) AS mgi_terms,
                   count(DISTINCT phenotype_id) FILTER (source = 'MMRRC' AND phenotype_id IN (
                       SELECT phenotype_id FROM '{out / "phenotype_annotations.parquet"}' b
                       WHERE b.model_id = a.model_id AND b.source = 'MGI' AND b.alignment IN {ALIGNED})) AS shared_terms
            FROM '{out / "phenotype_annotations.parquet"}' a GROUP BY ALL
            """
        ).fetchall()
    )
    summary = {
        "built": dt.date.today().isoformat(),
        "sources": {
            "mmrrc": "data/catalog/snapshot.json",
            "mgi": {name: {"url": ALLIANCE_URL.format(name=name), "release": release} for name, release in releases.items()},
            "mp": {"adapter": MP_ADAPTER, "version": mp_version},
        },
        "tables": {name: con.execute(f"SELECT count(*) FROM '{out / name}'").fetchone()[0] for name in TABLES},
        "models": {
            model_id: {
                "mgi_genotypes": n,
                "mgi_genotypes_by_alignment": {"stock": stock, "same_alleles": same, "with_other_alleles": other, "partial": partial},
                "mmrrc_phenotype_terms": terms.get(model_id, (0, 0, 0))[0],
                "mgi_genotype_phenotype_terms": terms.get(model_id, (0, 0, 0))[1],
                "terms_in_both": terms.get(model_id, (0, 0, 0))[2],
            }
            for model_id, n, stock, same, other, partial in sorted(per_model)
        },
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    for model_id, row in summary["models"].items():
        log(
            f"[{model_id}] MGI genotypes {row['mgi_genotypes']} "
            f"({', '.join(f'{k} {v}' for k, v in row['mgi_genotypes_by_alignment'].items())}); MP terms: "
            f"MMRRC {row['mmrrc_phenotype_terms']}, MGI {row['mgi_genotype_phenotype_terms']}, "
            f"both {row['terms_in_both']}"
        )
    return summary
