"""Snapshot what the MMRRC catalog currently says about a strain.

Two public sources are read and merged:

* the Strain Detail Sheet (``sds.php?mmrrc_id=N``), parsed for its named
  sections (phenotype, strain development, GQC summary, references, ...);
* the bulk catalog file (``mmrrc_catalog_data.csv``), which carries the
  structured annotations: MGI allele/gene identifiers, Mammalian Phenotype
  terms, PubMed identifiers and research areas.

The snapshot is the baseline every later stage is compared against: it is what
"the catalog knows today".
"""

from __future__ import annotations

import csv
import io
import re
from collections import OrderedDict

from bs4 import BeautifulSoup

from . import http

SDS_URL = "https://www.mmrrc.org/catalog/sds.php"
BULK_URL = "https://www.mmrrc.org/about/mmrrc_catalog_data.csv"

# Section headings of the Strain Detail Sheet, in page order. Text between one
# heading and the next is stored under the heading's key.
SECTION_HEADINGS = OrderedDict(
    [
        ("Genetic Alterations", "genetic_alterations"),
        ("Genotype Determination", "genotype_determination"),
        ("Phenotype", "phenotype"),
        ("MeSH Terms", "mesh_terms"),
        ("Strain GQC Summary", "gqc_summary"),
        ("Suggested Control Mice", "suggested_controls"),
        ("Research Applications", "research_applications"),
        ("Strain Origin", "strain_origin"),
        ("Submitter", "submitter"),
        ("Primary Reference", "primary_reference"),
        ("Additional References", "additional_references"),
        ("Strain Development", "strain_development"),
        ("Disclaimer:", "_disclaimer"),
        ("Colony and Husbandry Information", "_husbandry_header"),
        ("Special Considerations", "special_considerations"),
        ("Breeding Considerations", "breeding_considerations"),
        ("Health Status Report", "_health"),
        ("Appearance", "appearance"),
        ("Breeding", "breeding"),
        # The viability/fertility table. It states whether homozygotes are
        # viable and fertile, which is a phenotype of the strain and is stated
        # nowhere else on the page -- not in the Phenotype section, and usually
        # not in any abstract. Flattened in page order like every other section,
        # so a quote stays a quote: the female and male columns of a row come
        # out as two values after the row label ("Homozygotes are viable: No No").
        ("Reproductive Statistics", "reproductive_statistics"),
        ("Order Information", "_order"),
    ]
)

PMID_RE = re.compile(r"PMID:?\s*(\d{6,9})", re.I)
MGI_ALLELE_RE = re.compile(r"informatics\.jax\.org/allele/(MGI:\d+)")
MGI_MARKER_RE = re.compile(r"informatics\.jax\.org/marker/(MGI:\d+)")
JAX_STOCK_PATTERNS = [
    # a bare six-digit entry in the comma-separated list, e.g. "A129, 010830, ..."
    re.compile(r"(?:^|,)\s*(0\d{5})\s*(?=,|$)"),
    re.compile(r"JAX:\s*0*(\d{4,6})", re.I),
    re.compile(r"IMSR_JAX:\s*0*(\d{4,6})", re.I),
    re.compile(r"jax\.org/strain/0*(\d{4,6})", re.I),
    re.compile(r"(?:JAX|Jax)\s+(?:Mice\s+)?(?:Stock|Strain)\s*(?:number|No\.?|#)?\s*#?\s*0*(\d{4,6})", re.I),
    re.compile(r"JAX Mice stock number\s+0*(\d{4,6})", re.I),
]


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def parse_sds(html: str, mmrrc_id: int) -> dict:
    """Parse one Strain Detail Sheet into a flat record."""
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style"]):
        tag.decompose()
    lines = [_clean(line) for line in soup.get_text("\n").split("\n")]
    lines = [line for line in lines if line]

    def between(label: str, stops: tuple[str, ...], joiner: str = "") -> str:
        """Text after ``label`` up to the first stop line.

        Italic and superscript markup splits a strain name over several text
        nodes, so the pieces are re-joined rather than read one line at a time.
        """
        for i, line in enumerate(lines):
            if line == label:
                chunk = []
                for nxt in lines[i + 1 :]:
                    if nxt in stops or nxt.startswith(stops):
                        break
                    chunk.append(nxt)
                return _clean(joiner.join(chunk))
        return ""

    record: dict = {
        "mmrrc_id": mmrrc_id,
        "sds_url": f"{SDS_URL}?mmrrc_id={mmrrc_id}",
        "strain_name": between("Strain Name:", ("Stock Number:",)),
        "stock_number": between("Stock Number:", ("Citation ID:",)),
        "rrid": between("Citation ID:", ("Copy RRID", "For more information")),
        "other_names": between(
            "Other Names:", ("MMRRC Strain GQC", "Strain Information", "Expand All"), joiner=" "
        ),
    }
    for label, key in (("Published:", "published"), ("Revised:", "revised")):
        match = next((line for line in lines if line.startswith(label)), "")
        record[key] = match.replace(label, "").strip()

    # Split the body into the named sections. The first occurrence of each
    # heading after "Strain Information" starts its section.
    start = lines.index("Strain Information") if "Strain Information" in lines else 0
    sections: dict[str, list[str]] = {}
    current = None
    seen: set[str] = set()
    for line in lines[start:]:
        if line in SECTION_HEADINGS and line not in seen:
            current = SECTION_HEADINGS[line]
            seen.add(line)
            sections[current] = []
            continue
        if line.startswith("Availability Level"):
            break
        if current:
            sections[current].append(line)
    for key, chunk in sections.items():
        if key.startswith("_"):
            continue
        if key in ("mesh_terms", "research_applications"):
            record[key] = [c for c in chunk if c not in ("Show More", "Show Less")]
        else:
            record[key] = _clean(" ".join(chunk))

    record["primary_pmids"] = sorted(set(PMID_RE.findall(record.get("primary_reference", ""))), key=int)
    record["additional_pmids"] = sorted(set(PMID_RE.findall(record.get("additional_references", ""))), key=int)
    record["all_page_pmids"] = sorted(set(PMID_RE.findall(" ".join(lines[start:]))), key=int)
    record["mgi_alleles_on_page"] = sorted(set(MGI_ALLELE_RE.findall(html)))
    record["mgi_markers_on_page"] = sorted(set(MGI_MARKER_RE.findall(html)))
    gqc = re.search(r'href="([^"]*GQC_Report\.pdf[^"]*)"', html)
    record["gqc_report_url"] = f"https://www.mmrrc.org{gqc.group(1)}" if gqc else ""

    stocks: set[str] = set()
    # Only the "Other Names" field states equivalence; stock numbers elsewhere
    # on the page are controls or related strains.
    for pattern in JAX_STOCK_PATTERNS:
        stocks.update(m.zfill(6) for m in pattern.findall(record["other_names"]))
    # MMRRC strains held at JAX are sold under their own MMRRC number too.
    stocks.discard(f"{mmrrc_id:06d}")
    record["equivalent_jax_stocks_detected"] = sorted(stocks)
    return record


def fetch_sds(mmrrc_id: int) -> dict:
    html = http.get(SDS_URL, {"mmrrc_id": mmrrc_id})
    return parse_sds(html, mmrrc_id)


def load_bulk(mmrrc_ids: list[int]) -> dict[int, dict]:
    """Pull the structured rows for the requested strains from the bulk file.

    The bulk file repeats a strain once per allele/gene, so rows are folded
    into one record per strain.
    """
    body = http.get(BULK_URL, timeout=600)
    wanted = {f"{i:06d}": i for i in mmrrc_ids}
    csv.field_size_limit(10**9)
    out: dict[int, dict] = {}
    for row in csv.DictReader(io.StringIO(body)):
        row = {k.strip(): (v or "").strip() for k, v in row.items()}
        number = row["STRAIN/STOCK_ID"].split(":")[-1].split("-")[0]
        if number not in wanted:
            continue
        rec = out.setdefault(
            wanted[number],
            {
                "stock_id": row["STRAIN/STOCK_ID"],
                "designation": row["STRAIN/STOCK_DESIGNATION"],
                "strain_type": row["STRAIN_TYPE"],
                "state": row["STATE"],
                "accepted_date": row["ACCEPTED_DATE"],
                "mp_terms": [],
                "pubmed_ids": [],
                "research_areas": [],
                "alleles": [],
                "genes": [],
            },
        )
        for term in row["MPT_IDS"].split("|"):
            match = re.match(r"\s*(.*?)\s*\[(MP:\d+)\]\s*$", term)
            if match and match.group(2) not in {t["id"] for t in rec["mp_terms"]}:
                rec["mp_terms"].append({"id": match.group(2), "label": match.group(1)})
        for pmid in PMID_RE.findall(row["PUBMED_IDS"]):
            if pmid not in rec["pubmed_ids"]:
                rec["pubmed_ids"].append(pmid)
        for area in row["RESEARCH_AREAS"].split(","):
            if area.strip() and area.strip() not in rec["research_areas"]:
                rec["research_areas"].append(area.strip())
        if row["MGI_ALLELE_ACCESSION_ID"] or row["ALLELE_SYMBOL"]:
            allele = {
                "id": row["MGI_ALLELE_ACCESSION_ID"],
                "symbol": row["ALLELE_SYMBOL"],
                "name": row["ALLELE_NAME"],
                "mutation_type": row["MUTATION_TYPE"],
            }
            if allele not in rec["alleles"]:
                rec["alleles"].append(allele)
        if row["MGI_GENE_ACCESSION_ID"] or row["GENE_SYMBOL"]:
            gene = {
                "id": row["MGI_GENE_ACCESSION_ID"],
                "symbol": row["GENE_SYMBOL"],
                "name": row["GENE_NAME"],
                "chromosome": row["CHROMOSOME"],
            }
            if gene not in rec["genes"]:
                rec["genes"].append(gene)
    return out


def snapshot(mmrrc_ids: list[int]) -> dict[int, dict]:
    """Catalog snapshot for each strain: detail sheet merged with bulk rows."""
    bulk = load_bulk(mmrrc_ids)
    out = {}
    for mmrrc_id in mmrrc_ids:
        record = fetch_sds(mmrrc_id)
        record["bulk"] = bulk.get(mmrrc_id, {})
        record["catalog_pmids"] = sorted(
            set(record["all_page_pmids"]) | set(record["bulk"].get("pubmed_ids", [])), key=int
        )
        out[mmrrc_id] = record
    return out
