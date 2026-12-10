"""Read each strain's MMRRC Genetic Quality Control (GQC) report into data.

The report is a one-page PDF linked from the Strain Detail Sheet. Its summary
paragraph is template-based (Pardo-Manuel de Villena et al., Science 2026,
doi:10.1126/science.aec3177), and under it sit two tables: the genome
composition (how much of the genome is which background, in which zygosity,
with an estimate of the SNPs still segregating) and the substrains and
constructs detected. Both are parsed here, so that a phenotype reported for a
stock can be read next to what the stock's genome actually is.

Where on each chromosome the donor segments lie is drawn in the report's
ideogram. That drawing is vector graphics, so ``ideogram.parse`` reads the
segments back out in Mb (GRCm38); crosses and stocks have no ideogram.

Output: ``data/catalog/gqc.json``, one record per MMRRC stock, and
``data/catalog/gqc_segments.tsv``, one row per ideogram segment.
"""

from __future__ import annotations

import io
import json
import re

from . import http, ideogram
from .registry import DATA

OUT = DATA / "catalog" / "gqc.json"
SEGMENTS = DATA / "catalog" / "gqc_segments.tsv"
SEGMENT_COLUMNS = [
    "stock", "chr", "start_mb", "end_mb", "length_mb", "haplotype_a", "haplotype_b", "zygosity",
    "majority_genotype", "holds_allele_marker",
]  # fmt: skip

# Strain classes of the GQC process, in the order of the paper's classifier.
CLASSES = ["Coisogenic", "Congenic", "Incipient congenic", "Cross", "Stock", "Recombinant inbred", "Consomic"]
ROW = re.compile(
    r"^(?P<indent>\s*)(?P<background>\S.*?)\s{2,}(?P<zygosity>Homozygous|Heterozygous|Segregating|N/A)"
    r"\s+(?P<pct>[<>]?[\d.]+)%(?:\s+(?P<snps>N/A|[\d,]+))?\s*$"
)
TOTAL = re.compile(r"^\s*Total\s+(?P<pct>[\d.]+)%\s*(?P<snps>[\d,]+)?\s*$")
SAMPLE = re.compile(r"\b([A-Z]{2}\d{4})\s*\((X[XY])\)")
CHROMS = re.compile(r"chromosomes?\s+((?:(?:\d{1,2}|X|Y|MT)(?:,\s*and\s+|\s+and\s+|,\s*)?)+)")


def _number(text: str | None) -> int | None:
    if not text or text == "N/A":
        return None
    return int(text.replace(",", ""))


def _names(text: str) -> list[str]:
    """Split "A, B, and C" into its parts."""
    parts = re.split(r",\s*and\s+|\s+and\s+|,\s*", text.strip())
    return [p.strip() for p in parts if p.strip()]


def parse_summary(summary: str) -> dict:
    """Pull the fields out of the template-based summary paragraph."""
    text = re.sub(r"\s+", " ", summary).replace("MMRRC Strain GQC Report", "").strip()
    out: dict = {"summary": text}

    head = re.match(r"^(.*?)\s*carrying\b", text)
    lead = re.sub(r"\s*strain$", "", head.group(1).strip(), flags=re.I) if head else ""
    # A transgene on a single background is written "Strain carrying ..." with no class.
    out["strain_class"] = lead if lead and lead.lower() != "strain" else "Not classified (single background)"
    background = re.search(r"\bon (mixed )?((?:[A-Z0-9][\w/]*(?: and )?)+)? ?background\.", text)
    out["primary_background"] = (
        ((background.group(1) or "") + (background.group(2) or "")).strip() if background else ""
    )

    locus = re.search(r"The allele(?: of interest)? present on chromosome (\w+) is on the donor background \(([^)]+)\)", text)
    out["allele_chromosome"] = locus.group(1) if locus else ""
    donors = [locus.group(2)] if locus else []
    two = re.search(r"The two donor backgrounds \(([^)]+)\) are present on chromosomes? ([\w, and]+?)\.", text)
    if two:
        donors = _names(two.group(1))
        out["allele_chromosome"] = out["allele_chromosome"] or ", ".join(_names(two.group(2)))
    also = re.search(r"The donor background(?: \(([^)]+)\))? is also present (?:on|in) ([^.]+)\.", text)
    out["donor_also_on"] = []
    if also:
        if also.group(1) and also.group(1) not in donors:
            donors.append(also.group(1))
        chrom = CHROMS.search(also.group(2))
        out["donor_also_on"] = _names(chrom.group(1)) if chrom else [also.group(2).strip()]
    assumed = re.search(r"assumes that the donor for the transgene was ([\w/]+)", text)
    if assumed and assumed.group(1) not in donors:
        donors.append(assumed.group(1))
    out["donor_backgrounds"] = donors

    detected = re.search(r"\. ((?:[\w/]+(?:, and |, | and )?)+) (?:was|were) detected with diagnostic alleles", text)
    out["detected_with_diagnostic_alleles"] = _names(detected.group(1)) if detected else []

    if "is fully replicable" in text:
        out["replicability"] = "fully replicable"
    elif "is not fully replicable" in text:
        out["replicability"] = "not fully replicable"
    elif "is not replicable" in text:
        out["replicability"] = "not replicable"
    else:
        out["replicability"] = ""
    donor_seg = re.search(r"(up to|at least) ([\d.]+)% of the genome is segregating for the donor background", text)
    sub_seg = re.search(r"(up to|at least) ([\d.]+)% of the genome is segregating for the (?:\w+ )?(?:B6 )?substrains", text)
    less = re.search(r"less than ([\d.]+)% of the genome is segregating", text)
    out["segregating_donor_pct"] = float(donor_seg.group(2)) if donor_seg else None
    out["segregating_substrain_pct"] = float(sub_seg.group(2)) if sub_seg else None
    out["segregating_less_than_pct"] = float(less.group(1)) if less else None

    flags = []
    for pattern, flag in (
        (r"Neither parental background contributes at least 80% of the genome in homozygosity", "no background reaches 80% of the genome in homozygosity"),
        (r"cannot be resolved for most of the genome", "background cannot be resolved for most of the genome"),
        (r"potentially active allele of ([^.]+?) with unknown zygosity", "unexpected construct: {0}, zygosity unknown"),
        (r"genetic background of the Y chromosome (?:is unknown|has not been verified)", "Y chromosome not genotyped"),
        (r"assumes that the donor for the transgene was ([\w/]+)", "donor of the transgene assumed to be {0}"),
    ):
        match = re.search(pattern, text)
        if match:
            flags.append(flag.format(*match.groups()))
    out["flags"] = flags
    pipeline = re.search(r"based on the (.+?) pipeline using (\d+) samples? genotyped in ([\d and,]+)\.", text)
    out["pipeline"] = pipeline.group(1) if pipeline else ""
    out["samples_n"] = int(pipeline.group(2)) if pipeline else None
    out["genotyped"] = pipeline.group(3).strip() if pipeline else ""
    return out


def parse_report(pdf: bytes) -> dict:
    """Parse the tables of one GQC report PDF."""
    from pypdf import PdfReader

    page = PdfReader(io.BytesIO(pdf)).pages[0]
    layout = page.extract_text(extraction_mode="layout")
    plain = page.extract_text()
    lines = [line.rstrip() for line in layout.split("\n") if line.strip()]

    out: dict = {"samples": [{"id": s, "sex_chromosomes": x} for s, x in SAMPLE.findall(plain)]}
    out["genotyping_dates"] = sorted(set(re.findall(r"\b20\d\d-\d\d-\d\d\b", plain)))
    # The name's superscripts are scattered by text extraction; the background
    # prefix before the first hyphen is intact and is what differs from the catalog name.
    name = re.search(r"Name:\s*(\S+?)(?:-|\s|$)", plain)
    out["background_prefix_on_report"] = name.group(1) if name else ""
    summary = re.search(r"Summary:\s*(.*?)(?:Genetic Background|Substrain Detected|MMRRC Strain GQC - Strain)", plain, re.S)
    out["summary_on_report"] = re.sub(r"\s+", " ", summary.group(1)).strip() if summary else ""

    composition, total = [], {}
    rows = [(ROW.match(line), line) for line in lines]
    indents = [len(m.group("indent")) for m, _ in rows if m]
    base = min(indents) if indents else 0
    parent = ""
    for match, line in rows:
        if match:
            level = 1 if len(match.group("indent")) > base + 2 else 0
            if level == 0:
                parent = match.group("background") if match.group("zygosity") == "N/A" else ""
            pct = match.group("pct")
            composition.append(
                {
                    "background": match.group("background"),
                    "part_of": parent if level else "",
                    "zygosity": match.group("zygosity"),
                    "genome_pct": float(pct.lstrip("<>")),
                    "genome_pct_bound": pct[0] if pct[0] in "<>" else "",
                    "segregating_snps": _number(match.group("snps")),
                }
            )
        elif TOTAL.match(line):
            total = {"genome_pct": float(TOTAL.match(line).group("pct")), "segregating_snps": _number(TOTAL.match(line).group("snps"))}
    out["composition"] = composition
    out["segregating_snps_total"] = total.get("segregating_snps")

    # Substrains and constructs: the constructs column is the rightmost one.
    substrains, constructs = [], []
    start = next((i for i, line in enumerate(lines) if "Substrain Detected" in line), None)
    if start is not None:
        col = lines[start].find("Constructs Detected")
        sample_ids = [s["id"] for s in out["samples"]]
        for line in lines[start + 1 :]:
            if "MMRRC Strain GQC - Strain" in line:
                break
            left, right = (line[: max(col - 8, 0)], line[max(col - 8, 0) :]) if col >= 0 else (line, "")
            for item in re.split(r",\s*", right.strip()):
                if item and item not in ("None", "Annotated"):
                    constructs.append(item)
            cells = [c for c in re.split(r"\s{2,}", left.strip()) if c]
            if not cells or cells[0] in sample_ids or cells[0] in ("Annotated", "# present in"):
                continue
            if not re.match(r"^[A-Z0-9][\w/().-]*$", cells[0]):
                continue
            entry: dict = {"substrain": cells[0]}
            values = [c for c in cells[1:] if c != "Annotated"]
            for sample, value in zip(sample_ids, values):
                entry.setdefault("by_sample", {})[sample] = int(value) if value.isdigit() else value
            if len(values) > len(sample_ids) and values[len(sample_ids)].isdigit():
                entry["diagnostic_snps_annotated"] = int(values[len(sample_ids)])
            substrains.append(entry)
    out["substrains_detected"] = substrains
    out["constructs_detected"] = constructs
    out["ideogram"] = ideogram.parse(pdf, composition)
    return out


def fetch(record: dict) -> dict | None:
    """GQC record for one catalog snapshot entry, or ``None`` when no report is linked."""
    url = record.get("gqc_report_url")
    if not url:
        return None
    parsed = parse_summary(record.get("gqc_summary", ""))
    try:
        pdf = http.get(url, binary=True, timeout=180)
    except http.FetchError:
        pdf = None
    if pdf and pdf[:4] == b"%PDF":
        report = parse_report(pdf)
        if not parsed["summary"] and report["summary_on_report"]:
            parsed = parse_summary(report["summary_on_report"])
        report.pop("summary_on_report", None)
        parsed.update(report)
        parsed["report_read"] = True
    else:
        parsed["report_read"] = False
    parsed.update(
        {
            "mmrrc_id": record["mmrrc_id"],
            "stock_number": record["stock_number"],
            "rrid": record["rrid"],
            "strain_name": record["strain_name"],
            "report_url": url,
        }
    )
    return parsed


def run(catalog: dict[int, dict], mmrrc_ids: list[int]) -> dict:
    existing = json.loads(OUT.read_text()) if OUT.exists() else {}
    for mmrrc_id in mmrrc_ids:
        parsed = fetch(catalog[mmrrc_id])
        if parsed:
            existing[str(mmrrc_id)] = parsed
    ordered = dict(sorted(existing.items(), key=lambda kv: int(kv[0])))
    OUT.write_text(json.dumps(ordered, indent=2, ensure_ascii=False) + "\n")
    write_segments(ordered)
    return ordered


def write_segments(records: dict) -> None:
    """One row per ideogram segment of every stock, for overlap with genes or loci."""
    lines = ["\t".join(SEGMENT_COLUMNS)]
    for record in records.values():
        ideo = record.get("ideogram")
        if not ideo or ideo["naming"] == "unresolved":
            continue
        main = ideogram.majority(ideo)
        marked = {m["chr"]: m["mb"] for m in ideo["markers"]}
        for s in ideo["segments"]:
            holds = s["chr"] in marked and s["start_mb"] <= marked[s["chr"]] <= s["end_mb"]
            lines.append(
                "\t".join(
                    str(v)
                    for v in (
                        record["stock_number"], s["chr"], s["start_mb"], s["end_mb"], round(s["end_mb"] - s["start_mb"], 2),
                        s["a"], s["b"], "homozygous" if s["a"] == s["b"] else "heterozygous",
                        "yes" if (s["a"], s["b"]) == main else "no", "yes" if holds else "",
                    )
                )
            )
    SEGMENTS.write_text("\n".join(lines) + "\n")


def load() -> dict[int, dict]:
    if not OUT.exists():
        return {}
    return {int(k): v for k, v in json.loads(OUT.read_text()).items()}
