"""Report sections for the phenotype tables.

Reads only what ``strainmech phenotypes`` and ``strainmech gqc`` wrote under
``data/``, so the report renders offline.
"""

from __future__ import annotations

import json
from html import escape as h

from . import gqc as gqc_mod
from . import ideogram, mp, phenotypes
from .charts import fmt
from .registry import Model

SOURCE_VAR = {"catalog": "--c1", "mgi": "--c4", "literature": "--c3", "impc": "--muted-fill"}
SOURCE_LABEL = phenotypes.SOURCE_LABEL
KIND_LABEL = {
    "DISCORDANCE": "Conflicting reports",
    "BACKGROUND_EFFECT": "Depends on background",
    "SEX_EFFECT": "Depends on sex",
    "AGE_EFFECT": "Depends on age",
    "CONDITION_EFFECT": "Depends on challenge or stage",
    "DRIFT_OR_COPY_NUMBER": "Drift or copy number",
    "CATALOG_MISMATCH": "Differs from the catalog",
    "OTHER": "Other",
}
KIND_ORDER = list(KIND_LABEL)
TYPE_LABEL = {
    "present_vs_absent": "Present in one report, absent in another",
    "opposite_direction": "Opposite directions",
    "normal_vs_abnormal": "No abnormal phenotype in some genotypes or backgrounds",
    "impc_not_significant": "Not significant in IMPC's knockout of the same gene",
}
MP_PAGE = "https://www.informatics.jax.org/vocab/mp_ontology/{}"


class PhenoContext:
    """Phenotype data for the report, loaded once."""

    def __init__(self) -> None:
        self.overview = phenotypes.overview()
        self.gqc = gqc_mod.load()
        self.tables: dict[str, list[dict]] = {}
        try:
            self.ontology = mp.load(online=False)
        except Exception:  # the ontology only supplies labels for observation chips
            self.ontology = None

    def table(self, model_id: str) -> list[dict]:
        if model_id not in self.tables:
            self.tables[model_id] = phenotypes.read_table(model_id)
        return self.tables[model_id]

    def json(self, model_id: str, name: str) -> list[dict]:
        path = phenotypes.OUT / model_id / name
        return json.loads(path.read_text()) if path.exists() else []

    def label(self, curie: str) -> str:
        return (self.ontology.label(curie) if self.ontology else "") or curie


def _pubmed(reference: str) -> str:
    pmid = reference.split(":", 1)[1]
    return f'<a class="mono" href="https://pubmed.ncbi.nlm.nih.gov/{h(pmid)}/">PMID:{h(pmid)}</a>'


def _source_chip(source: str) -> str:
    return f'<span class="chip"><i class="dot" style="background:var({SOURCE_VAR[source]})"></i>{h(SOURCE_LABEL[source])}</span>'


def _paper_cell(row: dict) -> str:
    ref = row["reference"]
    if ref.startswith("PMID:"):
        cite = " ".join(x for x in (row["authors"], row["year"]) if x)
        journal = f'<span class="sub">{h(row["journal"])}</span>' if row["journal"] else ""
        tip = f' data-tip="{h(row["title"])}"' if row["title"] else ""
        return f"<span{tip}>{h(cite) or 'Paper'}</span>{journal}<span class=\"sub\">{_pubmed(ref)}</span>"
    if ref.startswith("MMRRC:"):
        return f'<a href="{h(row["url"])}">Catalog record</a>'
    if ref.startswith("IMPC:"):
        return f'<a href="{h(row["url"])}">IMPC gene page</a><span class="sub mono">{h(ref.split(":", 1)[1])}</span>'
    return '<span class="dim">no PubMed id</span>'


def _context_cell(row: dict) -> str:
    parts = []
    if row["genotype"]:
        parts.append(f'<span class="geno">{h(row["genotype"]).replace(",", ", ")}</span>')
    if row["background"]:
        basis = f' data-tip="Background: {h(row["background_basis"])}"' if row["background_basis"] else ""
        inferred = " inferred" if row["background_basis"].startswith(("catalog background", "strains named")) else ""
        parts.append(f'<span class="sub bg{inferred}"{basis}>on {h(row["background"])}</span>')
    extra = [x for x in (row["sex"], row["age"], row["condition"]) if x]
    if extra:
        parts.append(f'<span class="sub">{h(" · ".join(extra))}</span>')
    return "".join(parts) or '<span class="dim">not stated</span>'


def _quote_cell(row: dict) -> str:
    if row["snippet"]:
        note = f'<span class="sub">{h(row["note"])}</span>' if row["note"] else ""
        origin = ' <span class="chip">full text</span>' if row["source_detail"] == phenotypes.FULL_TEXT_DETAIL else ""
        return f"<q>{h(row['snippet'])}</q>{origin}{note}"
    detail = row["source_detail"]
    note = f" {h(row['note'])}." if row["note"] else ""
    return f'<span class="dim small">{h(detail[0].upper() + detail[1:])}.{note}</span>'


def _systems(row: dict) -> list[str]:
    return [s.removesuffix(" phenotype") for s in row["systems"].split("; ") if s]


def _row(row: dict) -> str:
    new = row["source"] == "literature" and row["mp_id"] and not row["catalog_match"]
    systems = _systems(row)
    stocks = [s for s in row["stocks"].split("; ") if s]
    absent = '<span class="pstat absent">not found</span> ' if row["status"] == "ABSENT" else ""
    term = f'<a class="mono" href="{MP_PAGE.format(h(row["mp_id"]))}">{h(row["mp_id"])}</a>' if row["mp_id"] else '<span class="dim">no MP term</span>'
    flags = ""
    if new:
        flags = '<span class="sub newterm">not in the catalog record</span>'
    elif row["source"] == "literature" and row["catalog_match"] in ("narrower", "broader"):
        flags = f'<span class="sub">{h(row["catalog_match"])} than a catalog term</span>'
    stock_line = f'<span class="sub mono" data-tip="The paper cites this stock by number">{h(", ".join(stocks))}</span>' if stocks else ""
    shown = ", ".join(systems[:2]) + (f" +{len(systems) - 2}" if len(systems) > 2 else "")
    return (
        f'<tr data-source="{row["source"]}" data-status="{row["status"]}" data-new="{int(bool(new))}" '
        f'data-systems="{h("|".join(systems))}" data-stocks="{h("|".join(stocks))}" data-year="{h(row["year"])}" '
        f'data-label="{h(row["mp_label"].lower())}">'
        f'<td>{absent}<b>{h(row["mp_label"])}</b><span class="sub" data-tip="{h(", ".join(systems))}">{h(shown)}</span>{flags}</td>'
        f"<td>{term}</td><td>{_context_cell(row)}</td>"
        f'<td class="quote">{_quote_cell(row)}</td>'
        f'<td>{_paper_cell(row)}<span class="sub">{_source_chip(row["source"])}</span>{stock_line}</td></tr>'
    )


# ----------------------------------------------------------------- stock genetics


def _pct(value) -> str:
    return f"{value:g}%" if value is not None else ""


def segregating_text(record: dict) -> str:
    parts = []
    if record.get("segregating_donor_pct") is not None:
        parts.append(f"up to {_pct(record['segregating_donor_pct'])} for the donor background")
    if record.get("segregating_substrain_pct") is not None:
        parts.append(f"at least {_pct(record['segregating_substrain_pct'])} between substrains")
    if record.get("segregating_less_than_pct") is not None:
        parts.append(f"less than {_pct(record['segregating_less_than_pct'])}")
    for row in record.get("composition") or []:
        if row["zygosity"] == "Segregating":  # crosses: the report gives one figure for the parental strains
            bound = "more than " if row["genome_pct_bound"] == ">" else ""
            parts.append(f"{bound}{_pct(row['genome_pct'])} between {row['background'].replace(', ', ' and ')}")
    return "; ".join(parts)


def _primary_names(record: dict, ideo: dict) -> set[str]:
    """Backgrounds that make up the primary background: the majority genotype and its substrains."""
    names = set(ideogram.majority(ideo))
    for row in record.get("composition") or []:
        if row["part_of"]:
            names.update(part.strip() for part in row["background"].split(" X "))
    return names


def segments_block(record: dict) -> str:
    """Where in the genome the stock is not its majority genotype, read from the ideogram."""
    ideo = record.get("ideogram")
    if not ideo:
        if record.get("report_read"):
            return (
                '<p class="small dim">The report draws no ideogram for a cross or a stock: no part of the genome can be '
                "assumed to be one background.</p>"
            )
        return ""
    if ideo["naming"] == "unresolved":
        return '<p class="small dim">The ideogram colours could not be matched to the composition table; see the PDF.</p>'
    main = ideogram.majority(ideo)
    primary = _primary_names(record, ideo)
    groups: dict[tuple[str, str], list[dict]] = {}
    for segment in ideogram.other_segments(ideo):
        groups.setdefault((segment["a"], segment["b"]), []).append(segment)
    marker = "; ".join(f"chr {m['chr']} at {m['mb']:.1f} Mb" for m in ideo["markers"])
    lead = f"Most of the genome is {h(ideogram.genotype_label(*main))}."
    if marker:
        lead += f" The allele of interest is marked on {h(marker)}."
    if not groups:
        return f'<p class="small">{lead} The ideogram shows no segment of any other genotype.</p>'

    def is_donor(pair):
        return any(name not in primary and "(not resolved)" not in name for name in pair)

    def total(pair):
        return sum(s["end_mb"] - s["start_mb"] for s in groups[pair])

    body = ""
    for pair in sorted(groups, key=lambda p: (not is_donor(p), -total(p))):
        where = ", ".join(f"chr {s['chr']}: {s['start_mb']:.1f}–{s['end_mb']:.1f}" for s in groups[pair])
        kind = "donor" if is_donor(pair) else "substrain"
        body += (
            f'<tr><td>{h(ideogram.genotype_label(*pair))} <span class="chip">{kind}</span></td>'
            f'<td>{h(where)}</td><td class="num">{total(pair):.1f}</td></tr>'
        )
    count = sum(len(v) for v in groups.values())
    return (
        f'<p class="small">{lead}</p>'
        f'<details class="datatable"><summary>Where the other {count} segment{"s" if count != 1 else ""} lie</summary>'
        '<div class="scroll"><table><thead><tr><th>Genotype</th><th>Position, Mb (GRCm38)</th><th class="num">Total Mb</th></tr></thead>'
        f"<tbody>{body}</tbody></table></div>"
        '<p class="small dim">Read from the vector drawing of the ideogram in the GQC report. Boundaries are as drawn there, '
        "at the resolution of the genotyping array, for the mice the repository genotyped.</p></details>"
    )


def gqc_block(model: Model, pctx: PhenoContext, catalog: dict[int, dict]) -> str:
    cards = []
    for strain in model.strains:
        record = pctx.gqc.get(strain.mmrrc_id)
        if not record:
            continue
        donors = ", ".join(record.get("donor_backgrounds") or [])
        where = []
        if record.get("allele_chromosome"):
            where.append(f"allele on chr {record['allele_chromosome']}")
        if record.get("donor_also_on"):
            where.append(f"donor DNA also on chr {', '.join(record['donor_also_on'])}")
        facts = [
            ("Catalog background", strain.background),
            ("GQC strain class", record.get("strain_class") or "not stated"),
            ("Primary background", record.get("primary_background", "")),
            ("Donor background", "; ".join(x for x in (donors, ", ".join(where)) if x)),
            ("Replicability", record.get("replicability") or "fully replicable"),
            ("Genome still segregating", segregating_text(record) or "none reported"),
            ("Estimated segregating SNPs", fmt(record["segregating_snps_total"]) if record.get("segregating_snps_total") else ""),
            ("Substrains detected", ", ".join(s["substrain"] + (" (not in every sample)" if any(v in ("absent", 0) for v in (s.get("by_sample") or {}).values()) else "") for s in record.get("substrains_detected", []))),
            ("Constructs detected", ", ".join(record.get("constructs_detected") or [])),
            ("Samples", f"{record.get('samples_n') or len(record.get('samples', []))} ({', '.join(s['sex_chromosomes'] for s in record.get('samples', []))}), genotyped {record.get('genotyped', '')}"),
            ("Flags", "; ".join(record.get("flags") or [])),
        ]  # fmt: skip
        rows = "".join(f"<tr><th scope=\"row\">{h(k)}</th><td>{h(v)}</td></tr>" for k, v in facts if v)
        comp = ""
        if record.get("composition"):
            body = "".join(
                f'<tr><td>{"&nbsp;&nbsp;↳ " if c["part_of"] else ""}{h(c["background"])}</td><td>{h(c["zygosity"])}</td>'
                f'<td class="num">{h(c["genome_pct_bound"])}{c["genome_pct"]:g}%</td>'
                f'<td class="num">{fmt(c["segregating_snps"]) if c["segregating_snps"] else "–"}</td></tr>'
                for c in record["composition"]
            )
            comp = (
                '<details class="datatable"><summary>Genome composition table from the report</summary><div class="scroll"><table><thead><tr>'
                '<th>Background</th><th>Zygosity</th><th class="num">Genome</th><th class="num">Est. segregating SNPs</th></tr></thead>'
                f"<tbody>{body}</tbody></table></div></details>"
            )
        comp += segments_block(record)
        cards.append(
            f'<div class="card"><h3>{h(strain.label)} <span class="mono dim">{h(strain.stock_id)}</span></h3>'
            f'<table class="facts"><tbody>{rows}</tbody></table>{comp}'
            f'<p class="small dim">{h(record["summary"])}</p>'
            f'<p class="small"><a href="{h(record["report_url"])}">GQC report with ideogram (PDF)</a> · '
            f'<a href="{h(catalog[strain.mmrrc_id]["sds_url"])}">catalog record</a></p></div>'
        )
    if not cards:
        return ""
    return (
        '<div class="block"><h3>What each stock is, genetically</h3>'
        "<p>From the MMRRC Genetic Quality Control report (MiniMUGA genotyping of the repository's own mice). "
        "This is the reference for asking whether two reports of the same phenotype came from genetically different mice.</p>"
        f'<div class="cards">{"".join(cards)}</div></div>'
    )


# ------------------------------------------------------------------ discordance


def _side(side: dict, limit: int = 4) -> str:
    items = []
    for r in side["rows"][:limit]:
        context = " · ".join(x for x in (r["genotype"], ("on " + r["background"]) if r["background"] else "", r["sex"], r["age"], r["condition"], r["stocks"]) if x)
        if r["reference"].startswith("PMID:"):
            who = " ".join(x for x in (r["authors"], r["year"]) if x)
            link = f"{h(who)} {_pubmed(r['reference'])}"
        elif r["url"]:
            link = f'<a href="{h(r["url"])}">{h(r["reference"])}</a>'
        else:
            link = h(SOURCE_LABEL[r["source"]])
        if r["snippet"]:
            quote = f"<q>{h(r['snippet'])}</q>"
        elif r["source"] == "impc" and r["note"]:
            quote = f'<span class="dim">{h(r["note"])}</span>'
        else:
            quote = f'<span class="dim">{h(SOURCE_LABEL[r["source"]])} annotation: {h(r["mp_label"])}</span>'
        items.append(f'<div class="ev">{quote}<span class="src">{link}</span><span class="why">{h(context)}</span></div>')
    more = len(side["rows"]) - limit
    tail = f'<p class="small dim">and {more} more row{"s" if more != 1 else ""} in the table</p>' if more > 0 else ""
    return f'<div><h4>{h(side["label"])}</h4>{"".join(items)}{tail}</div>'


def _candidate(c: dict) -> str:
    differ = [d for d in c.get("sides_differ_in") or [] if d != "genotype"]  # genotype wording differs nearly always
    chip = (
        f'<span class="chip draft">sides differ in {h(", ".join(differ))}</span>'
        if differ
        else '<span class="chip">same or unstated background, stock and sex</span>'
    )
    scope = "" if c["scope"] == "MODEL" else '<span class="chip">compound or conditional genotype</span>'
    return (
        f'<div class="card cand"><h3>{h(c["summary"])}</h3><div class="chips"><span class="chip">{h(TYPE_LABEL[c["type"]])}</span>'
        f'{chip}{scope}</div><div class="cols2">{_side(c["side_a"])}{_side(c["side_b"])}</div></div>'
    )


def leads_block(model: Model, pctx: PhenoContext) -> str:
    observations = pctx.json(model.id, "observations.json")
    candidates = pctx.json(model.id, "discordance_candidates.json")
    if not observations and not candidates:
        return ""
    out = ['<div class="block"><h3>Where reports differ</h3>']
    if observations:
        observations = sorted(observations, key=lambda o: KIND_ORDER.index(o["kind"]) if o["kind"] in KIND_ORDER else 99)
        items = []
        for o in observations:
            terms = "".join(f'<span class="term">{h(pctx.label(t))} <span class="mono">{h(t)}</span></span>' for t in o.get("phenotypes") or [])
            refs = " ".join(_pubmed(r) if r.startswith("PMID:") else f'<span class="mono">{h(r)}</span>' for r in o.get("references") or [])
            items.append(
                f'<tr><td><span class="chip{" draft" if o["kind"] in ("DISCORDANCE", "CATALOG_MISMATCH", "BACKGROUND_EFFECT", "DRIFT_OR_COPY_NUMBER") else ""}">'
                f'{h(KIND_LABEL.get(o["kind"], o["kind"]))}</span></td><td>{h(o["summary"])}<div class="terms">{terms}</div></td><td>{refs}</td></tr>'
            )
        out.append(
            f"<p>Noted by the curating agent while reading the abstracts ({len(observations)}). Each is a lead to check against the papers, not a finding.</p>"
            '<div class="figure"><div class="scroll tall"><table class="obs"><thead><tr><th>Kind</th><th>What differs</th><th>Papers</th></tr></thead>'
            f'<tbody>{"".join(items)}</tbody></table></div></div>'
        )
    groups = {name: [c for c in candidates if c.get("triage") == name] for name in phenotypes.TRIAGE}
    first, read = groups["read first"], groups["read"] + groups["context"]
    if first or read:
        out.append(
            f"<p>Found by comparing rows of the table: {len(first) + len(groups['read'])} finding{'s' if len(first) + len(groups['read']) != 1 else ''} "
            "reported both ways within one genotype scope and not explained by age or by coming from one study"
            + (f"; in {len(first)} the two sides are on different backgrounds, substrains or stocks, and those are listed first" if first else "")
            + ". A different assay, zygosity or sex can still explain any of them; the quotes are shown so that can be judged.</p>"
        )
        ordered = sorted(first, key=lambda c: c["scope"] != "MODEL") + read
        shown, rest = ordered[:8], ordered[8:]
        out.append(f'<div class="stack-v">{"".join(_candidate(c) for c in shown)}</div>')
        if rest:
            out.append(
                f'<details class="datatable"><summary>{len(rest)} more</summary><div class="stack-v" style="margin-top:10px">'
                f'{"".join(_candidate(c) for c in rest)}</div></details>'
            )
    for name, title in (
        ("probably explained", "with an ordinary explanation: an age of onset, or one study reporting both"),
        ("weak", "weaker: a specific finding absent, only a broader one present"),
        ("other allele", "reported for the model but not significant in IMPC's knockout of the same gene (another allele, on C57BL/6N)"),
    ):
        items = groups[name]
        if not items:
            continue
        lines = "".join(
            f"<li>{h(c['summary'])}" + (f' <span class="dim">({h("; ".join(c["explained_by"]))})</span>' if c.get("explained_by") else "") + "</li>"
            for c in items[:60]
        )
        out.append(f'<details class="datatable"><summary>{len(items)} {title}</summary><ul>{lines}</ul></details>')
    out.append("</div>")
    return "".join(out)


# ------------------------------------------------------------------ the section


def phenotype_section(model: Model, pctx: PhenoContext, catalog: dict[int, dict]) -> str:
    rows = pctx.table(model.id)
    summary = pctx.overview.get(model.id)
    vid = model.id.replace("_", "-")
    if not rows or not summary:
        return (
            f'<div class="block" id="pheno-{vid}"><h2>Phenotypes</h2><div class="notice plain">No phenotype table has been built for this model yet: '
            f"<code>strainmech phenopack {h(model.id)}</code>, curate, then <code>strainmech phenotypes {h(model.id)}</code>.</div></div>"
            + gqc_block(model, pctx, catalog)
        )
    lit = summary["literature"]
    by = summary["rows_by_source"]
    curated = lit["rows"] > 0
    lede = (
        f"<b>{fmt(len(rows))}</b> phenotype statements. The catalog record{'s' if len(model.strains) > 1 else ''} "
        f"contribute{'' if len(model.strains) > 1 else 's'} {fmt(by.get('catalog', 0))} rows ({fmt(summary['terms_by_source']['catalog'])} terms)"
        + (f", MGI {fmt(by['mgi'])} more that the catalog does not list" if by.get("mgi") else "")
        + (f", IMPC {fmt(by['impc'])} for a knockout of the same gene" if by.get("impc") else "")
        + (
            f". <b>{fmt(lit['rows'])}</b> were curated from the abstracts of {fmt(lit['papers'])} papers: {fmt(lit['terms'])} distinct terms, "
            f"<b>{fmt(lit['terms_not_in_catalog'])}</b> of them not in the catalog record, and {fmt(lit['absent_rows'])} reports of a phenotype looked for and not found."
            if curated
            else ". No abstracts have been curated for this model yet."
        )
    )
    status = ""
    if curated:
        v = summary.get("validation", {})
        status = (
            '<div class="notice">Literature rows are an AI draft. Every quote was checked word for word against the cited abstract and every '
            "MP identifier against the ontology"
            + ("" if not v.get("errors") else f"; {v['errors']} check(s) currently fail")
            + ". Whether each quote supports the term chosen has not been reviewed by a person.</div>"
        )
    systems = sorted({s for r in rows for s in _systems(r)})
    stocks = [s.stock_id for s in model.strains]
    sources = [s for s in ("catalog", "mgi", "literature", "impc") if by.get(s)]
    source_boxes = "".join(
        f'<label><input type="checkbox" name="source" value="{s}" checked> {_source_chip(s)} <span class="dim">{fmt(by[s])}</span></label>' for s in sources
    )
    filters = (
        '<div class="filters">'
        '<label class="grow"><span class="lbl">Search</span><input type="search" placeholder="phenotype, quote, background, author, PMID"></label>'
        f'<fieldset><legend class="lbl">Source</legend>{source_boxes}</fieldset>'
        '<label><span class="lbl">Status</span><select name="status"><option value="">Present and absent</option>'
        '<option value="PRESENT">Present</option><option value="ABSENT">Looked for, not found</option></select></label>'
        '<label><span class="lbl">Body system</span><select name="system"><option value="">All systems</option>'
        + "".join(f'<option value="{h(s)}">{h(s)}</option>' for s in systems)
        + "</select></label>"
        + (
            '<label><span class="lbl">Stock</span><select name="stock"><option value="">Any</option>'
            + "".join(f'<option value="{h(s)}">{h(s)}</option>' for s in stocks)
            + '<option value="none">Not tied to a stock</option></select></label>'
        )
        + '<label><span class="lbl">Order</span><select name="sort"><option value="system">Body system, then phenotype</option>'
        '<option value="label">Phenotype</option><option value="year">Newest paper first</option></select></label>'
        + ('<label class="check"><input type="checkbox" name="new"> Only terms not in the catalog</label>' if curated else "")
        + "</div>"
    )
    table = (
        f'<div class="figure ptable" data-name="{h(model.id)}">{filters}'
        f'<div class="bar"><span class="count" aria-live="polite">{fmt(len(rows))} rows</span>'
        '<button type="button" class="dl">Download the rows shown (TSV)</button></div>'
        '<div class="scroll tall"><table><thead><tr><th>Phenotype</th><th>MP term</th><th>Genotype and context</th>'
        '<th>Quote</th><th>Paper and source</th></tr></thead>'
        f'<tbody>{"".join(_row(r) for r in rows)}</tbody></table></div>'
        '<p class="small dim">A stock is shown only when the paper cites its number. A background in grey italics was not stated in the abstract: '
        "it is the catalog background of the cited stock, or strain names found in the paper's full text. "
        f'The same table is in the repository as <code>data/phenotypes/{h(model.id)}/phenotype_table.tsv</code>.</p></div>'
    )
    return (
        f'<div class="block" id="pheno-{vid}"><h2>Phenotypes</h2><p>{lede}</p>{status}</div>'
        + table
        + leads_block(model, pctx)
        + gqc_block(model, pctx, catalog)
    )


# -------------------------------------------------------------------- overview


def overview_block(models: list[Model], pctx: PhenoContext) -> str:
    done = [m for m in models if pctx.overview.get(m.id)]
    if not done:
        return ""
    total_lit = sum(pctx.overview[m.id]["literature"]["rows"] for m in done)
    total_papers = sum(pctx.overview[m.id]["literature"]["papers"] for m in done)
    total_new = sum(pctx.overview[m.id]["literature"]["terms_not_in_catalog"] for m in done)
    total_cat = sum(pctx.overview[m.id]["terms_by_source"]["catalog"] for m in done)
    rows = []
    for m in done:
        o = pctx.overview[m.id]
        lit = o["literature"]
        cand = o["discordance_candidates"]
        direct = sum(v for k, v in cand.items() if k.endswith(":direct"))
        obs = o.get("observations", {})
        leads = sum(obs.get(k, 0) for k in ("DISCORDANCE", "BACKGROUND_EFFECT", "CATALOG_MISMATCH", "DRIFT_OR_COPY_NUMBER"))
        rows.append(
            f'<tr><td><a href="#{m.id.replace("_", "-")}">{h(m.label)}</a><span class="sub mono">{h(", ".join(s.stock_id for s in m.strains))}</span></td>'
            f'<td class="num">{fmt(o["terms_by_source"]["catalog"])}</td><td class="num">{fmt(o["rows_by_source"].get("mgi", 0)) or "–"}</td>'
            f'<td class="num">{fmt(o["rows_by_source"].get("impc", 0)) if o["rows_by_source"].get("impc") else "–"}</td>'
            f'<td class="num">{fmt(lit["papers"])}</td><td class="num">{fmt(lit["rows"])}</td><td class="num">{fmt(lit["terms"])}</td>'
            f'<td class="num"><b>{fmt(lit["terms_not_in_catalog"])}</b></td><td class="num">{fmt(lit["absent_rows"])}</td>'
            f'<td class="num">{fmt(direct)}</td><td class="num">{fmt(leads)}</td></tr>'
        )
    gqc_rows = []
    for m in models:
        for s in m.strains:
            r = pctx.gqc.get(s.mmrrc_id)
            if not r:
                continue
            donor = ", ".join(r.get("donor_backgrounds") or [])
            chrom = f" (chr {r['allele_chromosome']}" + (f"; also {', '.join(r['donor_also_on'])}" if r.get("donor_also_on") else "") + ")" if r.get("allele_chromosome") else ""
            extra = [f"constructs: {', '.join(r['constructs_detected'])}"] if r.get("constructs_detected") else []
            extra += r.get("flags") or []
            gqc_rows.append(
                f'<tr><td><a href="#{m.id.replace("_", "-")}">{h(s.label)}</a><span class="sub mono">{h(s.stock_id)}</span></td>'
                f"<td>{h(s.background)}</td><td>{h(r.get('strain_class') or '')}<span class=\"sub\">{h(r.get('primary_background', ''))}</span></td>"
                f"<td>{h(donor + chrom)}</td><td>{h(segregating_text(r)) or '<span class=dim>none reported</span>'}</td>"
                f'<td class="num">{fmt(r["segregating_snps_total"]) if r.get("segregating_snps_total") else "–"}</td>'
                f'<td class="small">{h("; ".join(extra))}</td></tr>'
            )
    return (
        '<div class="block" id="overview-phenotypes"><h2>Phenotypes: catalog, databases and literature</h2>'
        f"<p>For each model, one table lists every phenotype statement with its Mammalian Phenotype term, the genotype and background it was "
        f"reported in, the sentence it rests on and the paper. The catalog records hold {fmt(total_cat)} terms across these models. "
        f"Reading the abstracts of {fmt(total_papers)} already-selected papers added {fmt(total_lit)} quoted statements, "
        f"with {fmt(total_new)} model-term pairs the catalog does not have.</p>"
        '<div class="figure"><div class="scroll"><table><thead><tr><th>Model</th><th class="num">Catalog terms</th>'
        '<th class="num">MGI rows beyond the catalog</th><th class="num">IMPC rows, same gene</th><th class="num">Papers with a phenotype</th>'
        '<th class="num">Literature rows</th><th class="num">Literature terms</th><th class="num">Not in the catalog</th>'
        '<th class="num">Reported absent</th><th class="num">Reported both ways</th><th class="num">Curator leads</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>'
        '<p class="small dim">"Reported both ways": the same term present in one row and absent in another, or opposite directions, within one genotype scope. '
        '"Curator leads": notes by the curating agent that reports conflict, differ from the catalog, or depend on background or drift.</p></div>'
        "<h3>What each stock is, genetically</h3>"
        "<p>From the MMRRC Genetic Quality Control reports. A stock whose genome still segregates, or whose background differs from its name, "
        "is where a phenotype can differ between colonies and between papers.</p>"
        '<div class="figure"><div class="scroll"><table><thead><tr><th>Stock</th><th>Catalog background</th><th>GQC class, primary background</th>'
        '<th>Donor background</th><th>Genome still segregating</th><th class="num">Est. segregating SNPs</th><th>Notes</th></tr></thead>'
        f'<tbody>{"".join(gqc_rows)}</tbody></table></div></div></div>'
    )


def methods_block() -> str:
    return (
        '<div class="block"><h2>Stage 3: the phenotype table</h2><ol class="steps">'
        "<li><div><h3>Gather what exists</h3><p>The catalog record's phenotype terms and its genotype-level table; MGI's phenotype annotations "
        "for the model's alleles, which add the genotype, background and paper behind each term; IMPC's calls for a knockout of the same gene "
        "(another allele, on C57BL/6N, one fixed pipeline); and the MMRRC Genetic Quality Control report of each stock, including the "
        "ideogram, whose coloured segments are read back out of the PDF in Mb and checked against the report's own genome percentages.</p></div></li>"
        "<li><div><h3>Build a phenotype pack</h3><p>The papers already selected for the model, in parts of about 40, each with its abstract, "
        "the stock it cites, the terms MGI curated from it, and the sentences of its full text that name a strain or background. No new search.</p></div></li>"
        "<li><div><h3>Curate</h3><p>An AI agent reads each part and writes one row per phenotype statement: the MP term, whether the phenotype "
        "was present or looked for and absent, the genotype, the background only if the source states it, sex, age, the challenge it depends on, "
        "and the sentence, copied exactly. Every paper is either annotated or listed with the reason it has no phenotype of the model. "
        "The rules are a skill in the repository, <code>.claude/skills/phenotype-table</code>.</p></div></li>"
        "<li><div><h3>Check and merge</h3><p>Each quote must occur word for word in the cited abstract, a full-text sentence of the pack or the catalog text; each MP identifier must exist "
        "with the stated label; a background may name only strains the source names; every paper of the pack must be accounted for. "
        "The four sources are then merged into one table per model.</p></div></li>"
        "<li><div><h3>List what conflicts</h3><p>Within one genotype scope, the table is searched for a finding reported present and absent, for opposite "
        "directions of the same measure, and for \"no abnormal phenotype\" next to abnormal findings. Each candidate records whether its two sides differ "
        "in stated background (compared by strain family), C57BL/6 substrain, stock or sex; those come first. A candidate whose absent report is "
        "younger than every dated present report, or whose two sides are one study, is set aside as probably explained. "
        "These are candidates to read, next to the GQC facts of the stocks involved.</p></div></li>"
        "</ol><p>Limits: quotes come from titles, abstracts and the few full-text sentences that name a strain, so most of what a paper's full text "
        "says is missed; most papers do not say which stock or background they used; IMPC rows describe a different allele; and the ideogram "
        "segments describe the few mice the repository genotyped, not the mice of any paper. Crosses and stocks have no ideogram.</p></div>"
    )
