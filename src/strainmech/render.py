"""Render everything into one self-contained HTML report (``reports/index.html``).

One file, three kinds of view switched by the URL hash:

* ``#overview``  the 20 strains side by side: catalog record against literature
* ``#methods``   how the corpus and the cards were built, with the run's numbers
* ``#<model>``   one view per model: literature profile and, where a mechanism
                 card has been curated, the card itself

Everything shown is read from ``data/`` and ``kb/``; nothing is typed in here.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from html import escape as h
from pathlib import Path

from . import annotations, charts, harvest, pathograph, references, validate
from .charts import TIER_GROUPS, fmt
from .registry import DATA, ROOT, Model, load_models

TEMPLATES = Path(__file__).parent / "templates"
OUT = ROOT / "reports"

REL_LABEL = {
    "RECAPITULATES": ("Recapitulates", "✓"),
    "PARTIALLY_RECAPITULATES": ("Partly recapitulates", "~"),
    "FAILS_TO_RECAPITULATE": ("Does not recapitulate", "✕"),
    "PERTURBS": ("Perturbs", "P"),
    "MEASURES": ("Measures", "M"),
    "RESCUES": ("Rescues", "R"),
}
KIND_LABEL = {
    "rrid": "RRID",
    "repository_id": "MMRRC stock number",
    "vendor_number": "Other repository's stock number",
    "unverified_strict": "Number found by search, text not downloadable",
}
KIND_VAR = {"rrid": "--c1", "repository_id": "--c2", "vendor_number": "--c3", "unverified_strict": "--muted-fill"}
MODEL_TYPE = {
    "DISEASE_MODEL": "Disease model",
    "SUSCEPTIBILITY_MODEL": "Susceptibility model",
    "TOOL_STRAIN": "Tool strain",
}
MODIFIER_LABEL = {
    "GENETIC_BACKGROUND": "Genetic background", "SEX": "Sex", "AGE": "Age", "PARENTAL_ORIGIN": "Parental origin",
    "ZYGOSITY": "Zygosity", "TRANSGENE_INSTABILITY": "Transgene instability", "PASSENGER_VARIANT": "Passenger variant",
    "ENVIRONMENT": "Environment", "OTHER": "Other",
}  # fmt: skip
FIELD_LABEL = {
    "PHENOTYPE_TERMS": "Phenotype terms", "PHENOTYPE_DESCRIPTION": "Phenotype description", "REFERENCES": "References",
    "RESEARCH_APPLICATIONS": "Research applications", "SPECIAL_CONSIDERATIONS": "Special considerations",
    "SUGGESTED_CONTROLS": "Suggested controls", "NOMENCLATURE": "Nomenclature", "DISEASE_ANNOTATION": "Disease annotation",
}  # fmt: skip


def view_id(model_id: str) -> str:
    return model_id.replace("_", "-")


def pubmed(pmid: str, text: str | None = None) -> str:
    cls = "" if text else ' class="mono"'
    return f'<a href="https://pubmed.ncbi.nlm.nih.gov/{h(pmid)}/"{cls}>{h(text or "PMID:" + pmid)}</a>'


def figure(title: str, subtitle: str, body: str, table: str = "") -> str:
    return f'<div class="figure"><h3>{h(title)}</h3><p>{subtitle}</p>{body}{table}</div>'


def tier_values(counts: dict) -> dict:
    return {key: sum(counts.get(t, 0) for t in tiers) for key, _, _, tiers in TIER_GROUPS}


def term_chip(descriptor: dict | None) -> str:
    if not descriptor:
        return ""
    term = descriptor.get("term")
    label = descriptor.get("preferred_term", "")
    if term:
        return f'<span class="term">{h(term["label"])} <span class="mono">{h(term["id"])}</span></span>'
    return f'<span class="term">{h(label)}</span>'


# ------------------------------------------------------------------ loading


class Context:
    """Everything the views read, loaded once."""

    def __init__(self) -> None:
        self.models = load_models()
        self.catalog = {int(k): v for k, v in json.loads((DATA / "catalog" / "snapshot.json").read_text()).items()}
        self.stats: dict[str, dict] = {}
        self.papers: dict[str, dict[str, dict]] = {}
        for model in self.models:
            path = harvest.corpus_dir(model.id) / "stats.json"
            if path.exists():
                self.stats[model.id] = json.loads(path.read_text())
        self.cards: dict[str, dict] = {}
        self.validation: dict[str, dict] = {}
        for path in validate.card_paths():
            card = validate.load_card(path)
            self.cards[card["id"]] = card
            self.validation[card["id"]] = validate.validate_card(path, online=False)
        self.dismech = {p.stem: json.loads(p.read_text()) for p in sorted((DATA / "dismech_index").glob("*.json"))}
        store = annotations.load()
        self.terms = {t["phenotype_id"]: t for t in store["phenotype_terms"]}
        self.ancestors: dict[str, set[str]] = {}
        for row in store["phenotype_ancestors"]:
            self.ancestors.setdefault(row["phenotype_id"], set()).add(row["ancestor_id"])
        self.crosses = {(g["model_id"], g["genotype_id"]): g["n_other_alleles"] > 0 for g in store["genotypes"]}
        self.annotations: dict[str, list[dict]] = {}
        for row in store["phenotype_annotations"]:
            self.annotations.setdefault(row["model_id"], []).append(row)
        self.harvested = max((s["harvested"] for s in self.stats.values()), default="")
        self.last_full_year = int(self.harvested[:4]) - 1 if self.harvested else 0

    def paper_index(self, model_id: str) -> dict[str, dict]:
        if model_id not in self.papers:
            try:
                self.papers[model_id] = {p["pmid"]: p for p in harvest.read_papers(model_id) if p["pmid"]}
            except FileNotFoundError:
                self.papers[model_id] = {}
        return self.papers[model_id]


# ----------------------------------------------------------------- evidence


def evidence_block(items: list[dict] | None, model: Model, ctx: Context, label: str = "quote") -> str:
    if not items:
        return ""
    papers = ctx.paper_index(model.id)
    strain_by_id = {str(s.mmrrc_id): s for s in model.strains}
    out = []
    for item in items:
        ref = item["reference"]
        loaded = references.load(ref, online=False)
        meta = (loaded or {}).get("meta", {})
        if ref.startswith("PMID:"):
            pmid = ref.split(":")[1]
            source = pubmed(pmid)
            authors = [a.strip() for a in str(meta.get("authors") or "").split(",") if a.strip()]
            who = (authors[0] + (" et al." if len(authors) > 1 else "")) if authors else ""
            detail = " · ".join(str(x) for x in (who, meta.get("journal"), meta.get("year")) if x)
            paper = papers.get(pmid)
            chips = ""
            if paper and paper["stock_citations"]:
                for sid in paper["stock_citations"]:
                    strain = strain_by_id.get(sid)
                    if strain:
                        chips += f'<span class="chip" data-tip="The paper cites this stock by number, so its findings can be tied to this background.">cites {h(strain.stock_id)} · {h(strain.background)}</span>'
        else:
            source = f'<a class="mono" href="{h(meta.get("url", "#"))}">{h(ref)}</a>'
            detail = "MMRRC catalog record"
            chips = ""
        kind = item["evidence_source"].replace("_", " ").lower()
        refute = ' <span class="chip">contradicts</span>' if item["supports"] == "REFUTE" else ""
        out.append(
            f'<div class="ev {h(item["supports"])}"><q>{h(item["snippet"])}</q>'
            f'<div class="src">{source}<span>{h(detail)}</span><span class="chip">{h(kind)}</span>{chips}{refute}</div>'
            f'<div class="why">{h(item["explanation"])}</div></div>'
        )
    n = len(items)
    return (
        f'<details class="evidence"><summary>{n} {label}{"s" if n != 1 else ""}</summary>{"".join(out)}</details>'
    )


def collect_evidence(card: dict) -> list[dict]:
    return [node for _, node in validate.walk(card) if "snippet" in node and "reference" in node]


# ------------------------------------------------------------ literature view


def literature_section(model: Model, ctx: Context) -> str:
    s = ctx.stats.get(model.id)
    if not s:
        return '<div class="notice plain">No literature harvest has been run for this model yet.</div>'
    vid = view_id(model.id)
    tiers = tier_values(s["tier_counts"])
    out = ['<div class="block">', "<h2>Literature</h2>"]
    cat_n = len(s["catalog"]["pmids_listed"])
    stock_n = tiers["stock"]
    out.append(
        f'<p>The harvest on {h(s["harvested"])} found <b>{fmt(s["papers_total"])}</b> papers. '
        f'{fmt(stock_n)} cite {"one of the stocks" if len(model.strains) > 1 else "the stock"} by number; '
        f'the catalog {"records list" if len(model.strains) > 1 else "record lists"} {fmt(cat_n)} reference{"s" if cat_n != 1 else ""}. '
        "Each paper is counted once, in the most specific group it qualifies for.</p>"
    )

    # papers per year by tier group
    this_year = ctx.last_full_year + 1
    years = sorted(int(y) for y in s["by_year"] if int(y) <= this_year)
    if years:
        start = max(min(years), max(years) - 24)
        xs = list(range(start, max(years) + 1))
        values = {y: tier_values(s["by_year"].get(str(y), {})) for y in xs}
        series = [(key, label, var) for key, label, var, _ in TIER_GROUPS]
        chart = charts.stacked_columns(xs, series, values, y_title="Papers per year")
        legend = charts.legend([(label, var) for _, label, var, _ in TIER_GROUPS])
        table = charts.data_table(
            ["Year"] + [label for _, label, _, _ in TIER_GROUPS],
            [[str(y)] + [values[y][k] for k, *_ in TIER_GROUPS] for y in xs],
        )
        partial = f" {max(years)} is incomplete (harvested {h(s['harvested'])})." if max(years) > ctx.last_full_year else ""
        out.append(
            figure(
                "Papers per year, by how specifically they are tied to the model",
                f"Publication year, {start}–{max(years)}.{partial}",
                legend + chart,
                table,
            )
        )

    # stock citations
    blocks = []
    ident = s["identifiability"]
    stock_rows = []
    for strain in model.strains:
        st = s["stock"][str(strain.mmrrc_id)]
        segs = [(KIND_LABEL[k], KIND_VAR[k], st["by_kind"].get(k, 0)) for k in KIND_LABEL]
        stock_rows.append(
            f'<tr><td>{h(strain.label)}<span class="sub mono">{h(strain.rrid)}</span></td>'
            f'<td class="num">{fmt(st["papers"])}</td><td style="min-width:150px">{charts.stacked_hbar(segs)}</td></tr>'
        )
    legend = charts.legend([(KIND_LABEL[k], KIND_VAR[k]) for k in KIND_LABEL])
    share = 100 * ident["citing_a_stock"] / ident["named_in_pmc_body"] if ident["named_in_pmc_body"] else 0
    ident_text = (
        f'Of {fmt(ident["named_in_pmc_body"])} full-text papers that name the model, {fmt(ident["citing_a_stock"])} '
        f"({share:.0f}%) also give a stock number or RRID that resolves to "
        f'{"one of these stocks" if len(model.strains) > 1 else "this stock"}. For the rest, the stock and '
        "background used cannot be told from the text."
        if ident["named_in_pmc_body"]
        else "The model's name was not searched in full text (it is shared with other alleles), so only papers citing the stock by number are tied to it."
    )
    blocks.append(
        figure(
            "Papers that cite the stock by number",
            ident_text,
            legend
            + '<div class="scroll"><table><thead><tr><th>Stock</th><th class="num">Papers</th><th>How the stock is cited</th>'
            f'</tr></thead><tbody>{"".join(stock_rows)}</tbody></table></div>',
        )
    )
    by_year = {int(y): v for y, v in ident["by_year"].items()}
    yrs = [y for y in sorted(by_year) if y <= ctx.last_full_year and by_year[y]["named"] >= 10]
    if len(yrs) >= 4:
        xs = list(range(yrs[0], yrs[-1] + 1))
        vals = [
            (100 * by_year[y]["cited"] / by_year[y]["named"]) if y in by_year and by_year[y]["named"] >= 10 else None
            for y in xs
        ]
        extra = {("Share citing a stock", y): f'{by_year[y]["cited"]} of {by_year[y]["named"]}' for y in xs if y in by_year}
        chart = charts.line_chart(
            xs, [("Share citing a stock", "--c1", vals)], percent=True, tip_extra=extra, y_title="Share", width=470, height=230
        )
        table = charts.data_table(
            ["Year", "Papers naming the model", "Citing a stock"],
            [[str(y), by_year[y]["named"], by_year[y]["cited"]] for y in xs if y in by_year],
        )
        blocks.append(
            figure(
                "Share of papers naming the model that identify the stock",
                "Full-text papers in PMC, by publication year. Years with fewer than 10 papers are left out.",
                chart,
                table,
            )
        )
    out.append(f'<div class="cols2">{"".join(blocks)}</div>')

    # topics
    cols = []
    if s["mesh_top"]:
        rows = [
            {"label": m["term"], "value": m["papers"], "tip": f'{m["term"]}: {fmt(m["papers"])} papers ({100 * m["share"]:.0f}% of indexed papers)'}
            for m in s["mesh_top"][:12]
        ]
        cols.append(
            figure(
                "What the papers are about",
                f'Most frequent major MeSH topics among {fmt(s["central_papers"])} indexed papers tied to the model.',
                charts.hbars(rows, var="--c1"),
            )
        )
    if s["mesh_rising"]:
        rows = [
            {
                "label": m["term"],
                "value": round(100 * m["share_recent"], 1),
                "note": f'{100 * m["share_earlier"]:.1f}% before',
                "tip": f'{m["term"]}: {100 * m["share_recent"]:.1f}% of papers in {s["identifiability"]["recent_window"]} ({m["recent_papers"]} papers), {100 * m["share_earlier"]:.1f}% earlier',
            }
            for m in s["mesh_rising"][:8]
        ]
        cols.append(
            figure(
                "Topics that are growing",
                f'Share of papers in {h(s["identifiability"]["recent_window"])} for topics at least twice as common as before.',
                charts.hbars(rows, var="--c3", unit="%"),
            )
        )
    if cols:
        out.append(f'<div class="cols2">{"".join(cols)}</div>')

    # most cited
    if s["top_cited"]:
        rows = "".join(
            f'<tr><td>{pubmed(p["pmid"], p["title"])}<span class="sub">{h(p["authors"])} · {h(p["journal"])} {h(str(p["year"]))}</span></td>'
            f'<td class="num">{fmt(p["cited_in_pmc"])}</td><td>{h(tier_name(p["tier"]))}</td></tr>'
            for p in s["top_cited"][:10]
        )
        listed = set(s["catalog"]["pmids_listed"])
        missing = sum(p["pmid"] not in listed for p in s["top_cited"][:10])
        out.append(
            figure(
                "Most cited papers tied to the model",
                f"Citations counted from articles in PubMed Central. {missing} of these 10 are not among the catalog's references.",
                f'<div class="scroll"><table><thead><tr><th>Paper</th><th class="num">Cited by</th><th>Tied to the model by</th></tr></thead><tbody>{rows}</tbody></table></div>',
            )
        )
    names = ", ".join(f"<code>{h(n)}</code>" for n in s["names_searched"]) or "none (stock numbers and curated references only)"
    loose = "; ".join(
        f'<code>{h(a["alias"])}</code> ({fmt(a["pmc_body_hits"])} full-text papers)' for a in s["loose_alias_counts"]
    )
    out.append(
        f'<p class="small dim">Names searched: {names}.'
        + (f" Counted but not harvested, because other alleles share the name: {loose}." if loose else "")
        + f' Full paper list: <code>data/corpus/{h(model.id)}/papers.tsv</code>.</p>'
    )
    out.append("</div>")
    return "".join(out)


def tier_name(tier: str) -> str:
    for _, label, _, tiers in TIER_GROUPS:
        if tier in tiers:
            return label[0].lower() + label[1:]
    return tier


# ------------------------------------------------------------------ card view


def catalog_gap(model: Model, card: dict | None, ctx: Context) -> str:
    s = ctx.stats.get(model.id, {})
    rows = []
    for strain in model.strains:
        rec = ctx.catalog[strain.mmrrc_id]
        mp_n = len(annotations.catalog_mp_terms(rec))
        ref_n = len(rec.get("catalog_pmids", []))
        cited = s.get("stock", {}).get(str(strain.mmrrc_id), {}).get("papers")
        apps = rec.get("research_applications") or []
        proposed_mp = 0
        if card:
            for sug in card.get("catalog_suggestions") or []:
                if sug["field"] == "PHENOTYPE_TERMS" and (not sug.get("strains") or strain.curie in sug["strains"]):
                    proposed_mp += len(sug.get("terms") or [])
        rows.append(
            f'<tr><td><a href="{h(rec["sds_url"])}">{h(strain.label)}</a><span class="sub mono">{h(strain.rrid)}</span></td>'
            f'<td class="num">{fmt(strain.orders_3y)}</td>'
            f'<td class="num">{fmt(ref_n)}</td><td class="num">{fmt(cited) if cited is not None else "–"}</td>'
            f'<td class="num">{fmt(mp_n)}</td><td class="num">{fmt(proposed_mp) if card else "–"}</td>'
            f'<td>{h(", ".join(apps)) or "<span class=dim>none</span>"}</td></tr>'
        )
    return (
        '<div class="figure"><h3>The catalog record today, against what was found</h3>'
        '<div class="scroll"><table><thead><tr><th>Stock</th><th class="num">Orders, 3 years</th>'
        '<th class="num">References in catalog</th><th class="num">Papers citing the stock</th>'
        '<th class="num">Phenotype terms in catalog</th><th class="num">Phenotype terms proposed</th>'
        f'<th>Research applications in catalog</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div></div>'
    )


def phenotype_systems(model: Model, card: dict | None, ctx: Context) -> str:
    """Existing MP annotations (catalog, MGI) next to the card's, rolled up to top-level MP systems."""
    catalog: set[str] = set()
    mgi: dict[str, dict] = {}
    for row in ctx.annotations.get(model.id, []):
        term = row["phenotype_id"]
        if row["source"] == "MMRRC":
            catalog.add(term)
        elif row["subject_type"] == "genotype":
            entry = mgi.setdefault(term, {"alone": False, "first": None, "papers": set()})
            entry["alone"] |= not ctx.crosses.get((model.id, row["subject_id"]), False)
            if row["publication"]:
                entry["papers"].add(row["publication"])
            if row["date_assigned"] and (entry["first"] is None or row["date_assigned"] < entry["first"]):
                entry["first"] = row["date_assigned"]
    in_card: dict[str, str] = {}
    for phenotype in (card or {}).get("phenotypes") or []:
        term = ((phenotype.get("phenotype_term") or {}).get("term") or {}).get("id", "")
        if term.startswith("MP:"):
            in_card[term] = phenotype["name"]
    existing = catalog | set(mgi)
    every = existing | set(in_card)
    if not every:
        return ""

    def label(term: str) -> str:
        return (ctx.terms.get(term) or {}).get("label") or term

    def systems(term: str) -> list[str]:
        return (ctx.terms.get(term) or {}).get("system_labels") or ["not in the current MP release"]

    # How each card term relates to what is already annotated.
    relation: dict[str, tuple[str, str]] = {}
    for term in in_card:
        if term in existing:
            relation[term] = ("same", "")
            continue
        broader = sorted(label(o) for o in existing if o in ctx.ancestors.get(term, set()))
        narrower = sorted(label(o) for o in existing if term in ctx.ancestors.get(o, set()))
        if broader:
            relation[term] = ("related", "narrower than " + broader[0])
        elif narrower:
            relation[term] = ("related", "broader than " + narrower[0])
        else:
            relation[term] = ("new", "")

    columns = [("catalog", "MMRRC catalog"), ("alone", "MGI, model's alleles alone"), ("cross", "MGI, crosses only")]
    if card:
        columns.append(("card", "Mechanism card"))

    def member(term: str) -> dict[str, bool]:
        return {
            "catalog": term in catalog,
            "alone": term in mgi and mgi[term]["alone"],
            "cross": term in mgi and not mgi[term]["alone"],
            "card": term in in_card,
        }

    by_system: dict[str, dict[str, int]] = {}
    for term in every:
        flags = member(term)
        for system in systems(term):
            counts = by_system.setdefault(system, dict.fromkeys(("catalog", "alone", "cross", "card", "any"), 0))
            counts["any"] += 1
            for key, _ in columns:
                counts[key] += flags[key]
    totals = {key: sum(member(t)[key] for t in every) for key, _ in columns}

    def be(n: int) -> str:
        return f"{n} {'is' if n == 1 else 'are'}"

    def cell(n: int) -> str:
        return f'<td class="num">{fmt(n)}</td>' if n else '<td class="num"><span class="dim">–</span></td>'

    rows = [
        f"<tr><td>{h(system)}</td>" + "".join(cell(counts[key]) for key, _ in columns) + "</tr>"
        for system, counts in sorted(by_system.items(), key=lambda kv: (-kv[1]["any"], kv[0]))
    ]
    rows.append("<tr><td><b>Distinct terms</b></td>" + "".join(cell(totals[key]) for key, _ in columns) + "</tr>")
    head = "<tr><th>MP system</th>" + "".join(f'<th class="num">{h(name)}</th>' for _, name in columns) + "</tr>"

    detail = []
    for term in sorted(every, key=lambda t: (systems(t)[0], label(t))):
        flags = member(term)
        cells = [
            f'<td><span class="term">{h(label(term))} <span class="mono">{h(term)}</span></span></td>',
            f"<td>{h('; '.join(systems(term)))}</td>",
            f"<td>{'listed' if flags['catalog'] else ''}</td>",
        ]
        if term in mgi:
            entry = mgi[term]
            note = [f"first annotated {entry['first'].year}"] if entry["first"] else []
            note.append(f"{len(entry['papers'])} paper{'s' if len(entry['papers']) != 1 else ''}")
            cells.append(
                f"<td>{'model alone' if entry['alone'] else 'crosses only'}<span class=\"sub\">{h(' · '.join(note))}</span></td>"
            )
        else:
            cells.append("<td></td>")
        if card:
            if term in in_card:
                kind, note = relation[term]
                text = {"same": "also annotated elsewhere", "related": note, "new": "not in MGI or the catalog"}[kind]
                cells.append(f'<td>{h(in_card[term])}<span class="sub">{h(text)}</span></td>')
            else:
                cells.append("<td></td>")
        detail.append("<tr>" + "".join(cells) + "</tr>")
    detail_head = "<tr><th>Term</th><th>MP system</th><th>MMRRC catalog</th><th>MGI</th>" + ("<th>Mechanism card</th>" if card else "") + "</tr>"

    parts = [
        f"The MMRRC catalog lists {fmt(len(catalog))} Mammalian Phenotype term{'s' if len(catalog) != 1 else ''} for this model; "
        f"MGI curators have annotated {fmt(len(mgi))} to genotypes that carry its alleles"
    ]
    if mgi:
        alone = sum(e["alone"] for e in mgi.values())
        parts[0] += f", {fmt(alone)} of them in mice carrying the model's alleles alone and {fmt(len(mgi) - alone)} only in crosses with other alleles"
    parts[0] += "."
    if in_card:
        kinds = [relation[t][0] for t in in_card]
        parts.append(
            f"Of the mechanism card's {len(in_card)} terms, {be(kinds.count('same'))} also in MGI or the catalog, "
            f"{be(kinds.count('related'))} broader or narrower than one that is, and {be(kinds.count('new'))} in neither."
        )
    parts.append(
        "Terms are grouped by top-level MP system; a term can belong to more than one, so rows overlap. "
        "An MGI genotype is the mice of one paper, on that paper's background, and is not necessarily an MMRRC stock."
    )
    return (
        f'<div class="figure"><h3>Phenotype annotations by body system</h3><p>{h(" ".join(parts))}</p>'
        f'<div class="scroll"><table><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table></div>'
        f'<details class="datatable"><summary>All {fmt(len(every))} terms</summary><div class="scroll"><table>'
        f'<thead>{detail_head}</thead><tbody>{"".join(detail)}</tbody></table></div></details></div>'
    )


def card_section(model: Model, card: dict, ctx: Context) -> str:
    vid = view_id(model.id)
    val = ctx.validation[model.id]
    counts = val["counts"]
    evidence = collect_evidence(card)
    papers = ctx.paper_index(model.id)
    refs = {e["reference"].split(":")[1] for e in evidence if e["reference"].startswith("PMID:")}
    traced = sum(bool(papers.get(p, {}).get("stock_citations")) for p in refs)
    out = []

    ok = not val["errors"]
    status = (
        f'All {counts["evidence_items"]} quotes were found word for word in the cited abstract or catalog record, '
        f'and all {counts["ontology_terms"]} ontology terms resolve with the stated label.'
        if ok
        else f'{len(val["errors"])} validation problem(s) remain; see <code>strainmech validate {h(model.id)}</code>.'
    )
    out.append(
        f'<div class="notice"><b>AI draft, not expert-reviewed.</b> Written by an AI agent from '
        f'{counts["distinct_references"]} abstracts and the catalog record. {status} '
        f"{traced} of the {len(refs)} cited papers name a stock number, so their findings can be tied to a background. "
        "The checks show the card is traceable to its sources, not that it is complete or correct.</div>"
    )
    out.append(f'<p class="lede">{h(card["summary"])}</p>')

    # genetics
    comps = []
    for comp in card.get("genetic_components") or []:
        chips = "".join(term_chip(g) for g in comp.get("genes") or [])
        if comp.get("allele"):
            chips = f'<span class="term">{h(comp["allele"]["label"])} <span class="mono">{h(comp["allele"]["id"])}</span></span>' + chips
        variants = ", ".join(comp.get("variants") or [])
        extra = " · ".join(x for x in (variants, comp.get("regulatory_elements") or "") if x)
        comps.append(
            f'<div class="card"><h3>{h(comp["name"])} <span class="chip">{h(comp["component_type"].replace("_", " ").lower())}</span></h3>'
            f'<p>{h(comp["description"])}</p>'
            + (f'<p class="small dim">{h(extra)}</p>' if extra else "")
            + f'<div class="terms">{chips}</div>{evidence_block(comp.get("evidence"), model, ctx)}</div>'
        )
    if comps:
        out.append(f'<div class="block"><h2>What was engineered</h2><div class="cards">{"".join(comps)}</div></div>')

    # pathograph
    svg = pathograph.build(card, vid)
    if svg:
        legend = charts.legend([("Mechanism", "--c1"), ("Phenotype", "--c2")])
        out.append(
            '<div class="block"><h2>Pathograph</h2>'
            "<p>The model's causal chain as curated from the literature, read left to right. Solid arrows carry their own "
            "quote; dashed arrows are asserted from the node descriptions. Select a node to see its evidence.</p>"
            f'{legend}<div class="pg-wrap" tabindex="0">{svg}</div>'
            + ('<p class="small dim">The graph is wider than the page: scroll it sideways.</p>' if 'style="max-width' not in svg else "")
            + "</div>"
        )

    # mechanisms
    mods_by_node = defaultdict(list)
    for mod in card.get("modifiers") or []:
        for target in mod.get("affects") or []:
            mods_by_node[target].append(mod["name"])
    items = []
    for m in card.get("mechanisms") or []:
        chips = "".join(term_chip(t) for key in ("biological_processes", "cell_types", "locations") for t in m.get(key) or [])
        meta = " · ".join(x for x in ((m.get("biological_scale") or "").lower(), f'from {m["onset"]}' if m.get("onset") else "") if x)
        down = ""
        if m.get("downstream"):
            links = []
            for e in m["downstream"]:
                links.append(
                    f'<li><a href="#{vid}" data-goto="{h(pathograph.slug(vid, e["target"]))}" onclick="return false">{h(e["target"])}</a>'
                    + (f' <span class="dim">{h(e["description"])}</span>' if e.get("description") else "")
                    + evidence_block(e.get("evidence"), model, ctx, "edge quote")
                    + "</li>"
                )
            down = f'<div class="small"><span class="dim">Leads to</span><ul style="margin:4px 0 0;padding-left:18px">{"".join(links)}</ul></div>'
        varies = (
            f'<p class="small dim">Varies with: {h("; ".join(mods_by_node[m["name"]]))}</p>' if mods_by_node.get(m["name"]) else ""
        )
        items.append(
            f'<div class="card node" id="{h(pathograph.slug(vid, m["name"]))}"><h3>{h(m["name"])} <span class="dim small">{h(meta)}</span></h3>'
            f'<p>{h(m["description"])}</p><div class="terms">{chips}</div>{varies}{down}'
            f'{evidence_block(m.get("evidence"), model, ctx)}</div>'
        )
    out.append(f'<div class="block"><h2>Mechanisms</h2><div class="stack-v">{"".join(items)}</div></div>')

    # phenotypes
    if card.get("phenotypes"):
        rows = []
        for p in card["phenotypes"]:
            rows.append(
                f'<tr class="node" id="{h(pathograph.slug(vid, p["name"]))}"><td><b>{h(p["name"])}</b>'
                + (f'<span class="sub">{h(p["description"])}</span>' if p.get("description") else "")
                + f'{evidence_block(p.get("evidence"), model, ctx)}</td>'
                f'<td>{term_chip(p.get("phenotype_term"))}</td><td>{h(str(p.get("onset") or ""))}</td><td>{h(p.get("genotype") or "")}</td></tr>'
            )
        out.append(
            '<div class="block"><h2>Phenotypes</h2><div class="figure"><div class="scroll"><table><thead><tr><th>Phenotype</th>'
            f'<th>Mammalian Phenotype term</th><th>Onset</th><th>Genotype</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div></div></div>'
        )

    # human alignment
    if card.get("human_alignment"):
        by_entry = defaultdict(list)
        for link in card["human_alignment"]:
            by_entry[link["dismech_entry"]].append(link)
        for entry, links in by_entry.items():
            idx = ctx.dismech.get(entry, {})
            order = {n["name"]: i for i, n in enumerate(idx.get("pathophysiology", []))}
            links.sort(key=lambda link: order.get(link["target"], 999))
            rows = []
            for link in links:
                label, glyph = REL_LABEL[link["relationship"]]
                fid = f' <span class="dim small">fidelity {h(link["fidelity"].lower())}</span>' if link.get("fidelity") else ""
                lim = f'<span class="sub"><b>Caveat.</b> {h(link["limitations"])}</span>' if link.get("limitations") else ""
                rows.append(
                    f'<tr><td><b>{h(link["target"])}</b></td>'
                    f'<td><span class="status"><span class="glyph {h(link["relationship"])}">{glyph}</span>{h(label)}</span>{fid}</td>'
                    f'<td>{h(link["description"])}{lim}{evidence_block(link.get("evidence"), model, ctx)}</td></tr>'
                )
            assessed = {link["target"] for link in links}
            unassessed = [n["name"] for n in idx.get("pathophysiology", []) if n["name"] not in assessed]
            note = (
                f'<p class="small dim">Not assessed from the evidence pack ({len(unassessed)} of {len(order)} nodes): {h("; ".join(unassessed))}.</p>'
                if unassessed
                else ""
            )
            out.append(
                f'<div class="block"><h2>Against the human disease: {h(idx.get("name", entry).replace("_", " "))}</h2>'
                f'<p>Each row is one mechanism node of the <a href="{h(idx.get("page", "#"))}">dismech entry for {h(idx.get("name", entry).replace("_", " "))}</a>, '
                "with what the literature says the model does at that node.</p>"
                '<div class="figure"><div class="scroll"><table><thead><tr><th>Human mechanism node</th><th>Model</th>'
                f'<th>What the literature shows</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>{note}</div></div>'
            )

    # modifiers
    if card.get("modifiers"):
        strain_label = {s.curie: s for s in model.strains}
        items = []
        for mod in card["modifiers"]:
            chips = "".join(
                f'<span class="chip mono">{h(strain_label[c].stock_id if c in strain_label else c)}</span>' for c in mod.get("strains") or []
            )
            affects = (
                '<p class="small dim">Affects: '
                + ", ".join(
                    f'<a href="#{vid}" data-goto="{h(pathograph.slug(vid, a))}" onclick="return false">{h(a)}</a>' for a in mod["affects"]
                )
                + "</p>"
                if mod.get("affects")
                else ""
            )
            items.append(
                f'<div class="card"><h3>{h(mod["name"])} <span class="chip">{h(MODIFIER_LABEL[mod["modifier_type"]])}</span>{chips}</h3>'
                f'<p>{h(mod["description"])}</p>{affects}{evidence_block(mod.get("evidence"), model, ctx)}</div>'
            )
        out.append(
            '<div class="block"><h2>What changes the phenotype</h2>'
            "<p>Factors reported to shift what the model shows. Where a statement is known to apply to one stock, the stock is named.</p>"
            f'<div class="cards">{"".join(items)}</div></div>'
        )

    # applications + limitations
    for key, title in (("applications", "What it is used for"), ("limitations", "What it does not show")):
        if card.get(key):
            items = "".join(
                f'<div class="card"><h3>{h(x["name"])}</h3><p>{h(x["description"])}</p>{evidence_block(x.get("evidence"), model, ctx)}</div>'
                for x in card[key]
            )
            out.append(f'<div class="block"><h2>{title}</h2><div class="cards">{items}</div></div>')

    # catalog suggestions
    if card.get("catalog_suggestions"):
        strain_label = {s.curie: s for s in model.strains}
        rows = []
        for sug in card["catalog_suggestions"]:
            terms = "".join(term_chip(t) for t in sug.get("terms") or [])
            who = ", ".join(strain_label[c].stock_id if c in strain_label else c for c in sug.get("strains") or []) or "all stocks"
            support = " ".join(pubmed(p.split(":")[1]) for p in sug.get("supported_by") or [])
            rows.append(
                f'<tr><td><b>{h(FIELD_LABEL[sug["field"]])}</b><span class="sub mono">{h(who)}</span></td>'
                f'<td>{h(sug["suggestion"])}<div class="terms" style="margin-top:6px">{terms}</div></td>'
                f'<td>{h(sug["rationale"])}<span class="sub">{support}</span></td></tr>'
            )
        out.append(
            '<div class="block"><h2>Suggested additions to the catalog record</h2>'
            "<p>Proposals for a curator to accept, edit or reject. None has been applied anywhere.</p>"
            '<div class="figure"><div class="scroll"><table><thead><tr><th>Catalog field</th><th>Proposed</th><th>Why</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div></div></div>'
        )
    return "".join(out)


def model_view(model: Model, ctx: Context) -> str:
    vid = view_id(model.id)
    card = ctx.cards.get(model.id)
    strains = "".join(
        f'<span class="chip mono" data-tip="{h(s.label)} · {h(s.background)}">{h(s.rrid)}</span>' for s in model.strains
    )
    head = (
        f'<div class="block"><span class="eyebrow">{h(MODEL_TYPE[model.model_type])} · {h(model.disease_area)}</span>'
        f"<h1>{h(model.label)}</h1>"
        f'<div class="chips">{strains}<span class="chip">{fmt(model.orders_3y)} orders in 3 years</span>'
        + ('<span class="chip draft">Mechanism card: AI draft</span>' if card else '<span class="chip">Literature profile only</span>')
        + "</div></div>"
    )
    body = [head, catalog_gap(model, card, ctx), phenotype_systems(model, card, ctx)]
    if card:
        body.append(card_section(model, card, ctx))
        body.append('<hr class="rule">')
    else:
        body.append(
            '<div class="notice plain">No mechanism card has been curated for this model yet. The literature profile below '
            f"is what a curator would start from: <code>strainmech pack {h(model.id)}</code> builds the evidence pack.</div>"
        )
    body.append(literature_section(model, ctx))
    return f'<section class="view" id="view-{vid}">{"".join(body)}</section>'


# ------------------------------------------------------------------ overview


def overview_view(ctx: Context) -> str:
    models = [m for m in ctx.models if m.id in ctx.stats]
    strains = [(m, s) for m in models for s in m.strains]
    total_papers = sum(ctx.stats[m.id]["papers_total"] for m in models)
    stock_cited = sum(ctx.stats[m.id]["stock"][str(s.mmrrc_id)]["papers"] for m, s in strains)
    cat_refs = sum(len(ctx.catalog[s.mmrrc_id].get("catalog_pmids", [])) for _, s in strains)
    no_mp = sum(not annotations.catalog_mp_terms(ctx.catalog[s.mmrrc_id]) for _, s in strains)
    named = sum(ctx.stats[m.id]["identifiability"]["named_in_pmc_body"] for m in models)
    named_cited = sum(ctx.stats[m.id]["identifiability"]["citing_a_stock"] for m in models)
    out = [
        '<section class="view" id="view-overview">',
        '<div class="block"><span class="eyebrow">MMRRC · 20 most-ordered strains with a released GQC report</span>'
        "<h1>What the literature says about each strain, next to what the catalog says</h1>"
        f'<p class="lede">The catalog records for these {len(strains)} strains list {fmt(cat_refs)} references between them. '
        f"A programmatic search of PubMed, PubMed Central and MGI found {fmt(stock_cited)} papers that cite one of the "
        f"stocks by number, and {fmt(total_papers)} papers tied to the {len(models)} underlying models in some way. "
        f"{len(ctx.cards)} model{'s have' if len(ctx.cards) != 1 else ' has'} a prototype mechanism card built from that literature.</p></div>",
        '<div class="tiles">'
        f'<div class="tile"><b>{fmt(cat_refs)}</b><span>references listed in the catalog records of the {len(strains)} strains</span></div>'
        f'<div class="tile"><b>{fmt(stock_cited)}</b><span>papers citing one of the stocks by MMRRC number, RRID or equivalent repository number</span></div>'
        f'<div class="tile"><b>{100 * named_cited / named:.0f}%</b><span>of {fmt(named)} full-text papers naming a model also identify the stock</span></div>'
        f'<div class="tile"><b>{no_mp} of {len(strains)}</b><span>strains have no Mammalian Phenotype terms in the catalog</span></div>'
        "</div>",
    ]

    # main table
    top = max(ctx.stats[m.id]["stock"][str(s.mmrrc_id)]["papers"] for m, s in strains) or 1
    rows = []
    for m, s in sorted(strains, key=lambda ms: -ms[1].orders_3y):
        st = ctx.stats[m.id]
        rec = ctx.catalog[s.mmrrc_id]
        cited = st["stock"][str(s.mmrrc_id)]["papers"]
        mp_n = len(annotations.catalog_mp_terms(rec))
        ref_n = len(rec.get("catalog_pmids", []))
        mgi = st["channel_counts"].get("mgi_curated", 0)
        tiab = st["channel_counts"].get("name_title_abstract", 0)
        card = '<span class="chip draft">card</span>' if m.id in ctx.cards else ""
        fill = f'<i style="flex:{cited / top:.4f};background:var(--t1)"></i>' if cited else ""
        bar = f'<span class="stack" style="width:110px;display:inline-flex;vertical-align:middle;margin-right:8px">{fill}<i style="flex:{1 - cited / top:.4f};background:transparent;min-width:0"></i></span>'
        rows.append(
            f'<tr><td><a href="#{view_id(m.id)}">{h(s.label)}</a> {card}<span class="sub mono">{h(s.stock_id)}</span></td>'
            f'<td class="num">{fmt(s.orders_3y)}</td><td class="num">{fmt(ref_n)}</td>'
            f'<td class="num{" flag" if not mp_n else ""}">{fmt(mp_n)}</td>'
            f'<td class="num" data-tip="{h(s.label)}: {fmt(cited)} papers cite this stock by number">{bar}{fmt(cited)}</td>'
            f'<td class="num">{fmt(mgi) if mgi else "–"}</td><td class="num">{fmt(tiab) if tiab else "–"}</td>'
            f'<td class="num">{fmt(st["papers_total"])}</td></tr>'
        )
    out.append(
        '<div class="block"><h2>Strain by strain</h2>'
        "<p>The first three number columns are the catalog record. The rest is what the harvest found. Counts to the right of "
        "the bar are for the model (the allele under its common name), which several stocks can share.</p>"
        '<div class="figure"><div class="scroll"><table><thead><tr><th>Strain</th><th class="num">Orders, 3 years</th>'
        '<th class="num">Catalog references</th><th class="num">Catalog phenotype terms</th>'
        '<th class="num">Papers citing this stock</th><th class="num">MGI-curated papers</th>'
        '<th class="num">Named in title or abstract</th><th class="num">All papers, model</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div></div></div>'
    )

    # identifiability
    blocks = []
    rows = []
    for m in models:
        ident = ctx.stats[m.id]["identifiability"]
        if ident["named_in_pmc_body"] >= 30:
            share = 100 * ident["citing_a_stock"] / ident["named_in_pmc_body"]
            rows.append(
                {
                    "label": m.label,
                    "value": round(share, 1),
                    "note": f'{fmt(ident["citing_a_stock"])} of {fmt(ident["named_in_pmc_body"])}',
                    "tip": f'{m.label}: {fmt(ident["citing_a_stock"])} of {fmt(ident["named_in_pmc_body"])} full-text papers naming the model cite a stock number',
                }
            )
    rows.sort(key=lambda r: -r["value"])
    if rows:
        blocks.append(
            figure(
                "How often a paper that names the model also identifies the stock",
                "Share of full-text papers in PMC naming the model that give an MMRRC number, RRID or equivalent stock number. Models with at least 30 such papers.",
                charts.hbars(rows, var="--c1", unit="%", max_value=100),
            )
        )
    kind_year: dict[int, Counter] = defaultdict(Counter)
    for m in models:
        try:
            papers = harvest.read_papers(m.id)
        except FileNotFoundError:
            continue
        for p in papers:
            if p["year"].isdigit() and p["stock_citations"]:
                kinds = set(p["stock_citations"].values())
                kind = next(k for k in ("rrid", "repository_id", "vendor_number", "unverified_strict") if k in kinds)
                kind_year[int(p["year"])][kind] += 1
    if kind_year:
        last = min(max(kind_year), ctx.last_full_year + 1)
        xs = list(range(max(min(kind_year), last - 15), last + 1))
        values = {y: dict(kind_year.get(y, {})) for y in xs}
        series = [(k, KIND_LABEL[k], KIND_VAR[k]) for k in ("rrid", "repository_id", "vendor_number", "unverified_strict")]
        chart = charts.stacked_columns(xs, series, values, y_title="Papers citing a stock, per year", width=470, height=250)
        table = charts.data_table(["Year"] + [s[1] for s in series], [[str(y)] + [values[y].get(k, 0) for k, _, _ in series] for y in xs])
        partial = f" {last} is incomplete." if last > ctx.last_full_year else ""
        blocks.append(
            figure(
                "How stocks are cited, by year",
                f"Papers citing any of the 20 stocks, by the most specific identifier they give.{partial}",
                charts.legend([(s[1], s[2]) for s in series]) + chart,
                table,
            )
        )
    out.append(
        '<div class="block"><h2>Can a paper be traced to a stock?</h2>'
        "<p>A strain is an allele on a background. Most papers name the allele and leave out the stock, so the "
        "background and the repository cannot be recovered from the text. Only a stock number or RRID ties a result to one catalog record.</p>"
        f'<div class="cols2">{"".join(blocks)}</div></div>'
    )

    # tier composition per model
    rows = []
    for m in sorted(models, key=lambda m: -ctx.stats[m.id]["papers_total"]):
        tv = tier_values(ctx.stats[m.id]["tier_counts"])
        segs = [(label, var, tv[key]) for key, label, var, _ in TIER_GROUPS]
        rows.append(
            f'<tr><td><a href="#{view_id(m.id)}">{h(m.label)}</a></td><td style="min-width:220px;width:55%">{charts.stacked_hbar(segs)}</td>'
            f'<td class="num">{fmt(ctx.stats[m.id]["papers_total"])}</td></tr>'
        )
    out.append(
        '<div class="block"><h2>Where each model\'s papers come from</h2>'
        "<p>Each paper is placed in the most specific group it qualifies for. Bars show the mix; the number is the total.</p>"
        f'<div class="figure">{charts.legend([(label, var) for _, label, var, _ in TIER_GROUPS])}'
        '<div class="scroll"><table><thead><tr><th>Model</th><th>Mix of evidence</th><th class="num">Papers</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div></div></div>'
    )

    # alignment matrices
    by_entry: dict[str, list[tuple[Model, dict]]] = defaultdict(list)
    for m in ctx.models:
        card = ctx.cards.get(m.id)
        for entry in {link["dismech_entry"] for link in (card or {}).get("human_alignment") or []}:
            by_entry[entry].append((m, card))
    for entry, pairs in by_entry.items():
        idx = ctx.dismech.get(entry)
        if not idx:
            continue
        head = "".join(f'<th class="model"><a href="#{view_id(m.id)}">{h(m.label)}</a></th>' for m, _ in pairs)
        rows = []
        for node in idx["pathophysiology"]:
            cells = []
            hit = False
            for m, card in pairs:
                link = next((x for x in card["human_alignment"] if x["dismech_entry"] == entry and x["target"] == node["name"]), None)
                if link:
                    hit = True
                    label, glyph = REL_LABEL[link["relationship"]]
                    tip = f'{m.label} · {node["name"]}: {label}. {link.get("limitations") or link["description"]}'
                    cells.append(f'<td class="cell" data-tip="{h(tip[:300])}"><span class="glyph {h(link["relationship"])}" aria-label="{h(label)}">{glyph}</span></td>')
                else:
                    cells.append('<td class="cell"><span class="glyph none" aria-label="Not assessed">·</span></td>')
            if hit or len(idx["pathophysiology"]) <= 16:
                rows.append(f'<tr><td>{h(node["name"])}</td>{"".join(cells)}</tr>')
        skipped = len(idx["pathophysiology"]) - len(rows)
        key = "".join(
            f'<span class="status"><span class="glyph {k}">{g}</span>{h(label)}</span>' for k, (label, g) in REL_LABEL.items()
        ) + '<span class="status"><span class="glyph none">·</span>Not assessed</span>'
        out.append(
            f'<div class="block"><h2>Models against the human disease: {h(idx["name"].replace("_", " "))}</h2>'
            f'<p>Rows are the mechanism nodes of the <a href="{h(idx["page"])}">dismech entry</a>; columns are the models with a card. '
            "Hover a mark for the caveat. This is the view a researcher choosing between strains needs."
            + (f" {skipped} nodes that no card assesses are left out." if skipped else "")
            + f'</p><div class="figure"><div class="chips">{key}</div><div class="scroll"><table class="matrix"><thead><tr><th>Human mechanism node</th>{head}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div></div></div>'
        )

    # cards at a glance
    if ctx.cards:
        rows = []
        for m in ctx.models:
            if m.id not in ctx.cards:
                continue
            c = ctx.validation[m.id]["counts"]
            ok = not ctx.validation[m.id]["errors"]
            rows.append(
                f'<tr><td><a href="#{view_id(m.id)}">{h(m.label)}</a></td><td class="num">{c["mechanisms"]}</td><td class="num">{c["phenotypes"]}</td>'
                f'<td class="num">{c["causal_edges"]}</td><td class="num">{c["human_alignment_links"]}</td><td class="num">{c["modifiers"]}</td>'
                f'<td class="num">{c["catalog_suggestions"]}</td><td class="num">{c["evidence_items"]}</td><td class="num">{c["distinct_references"]}</td>'
                f'<td>{"All checks pass" if ok else str(len(ctx.validation[m.id]["errors"])) + " problems"}</td></tr>'
            )
        out.append(
            '<div class="block"><h2>Prototype mechanism cards</h2>'
            "<p>Each card is an AI draft: curated by an agent from a bounded evidence pack, then machine-checked. Every quote is "
            "verified word for word against the cited abstract. None has been reviewed by a domain expert.</p>"
            '<div class="figure"><div class="scroll"><table><thead><tr><th>Model</th><th class="num">Mechanisms</th><th class="num">Phenotypes</th>'
            '<th class="num">Causal links</th><th class="num">Human-disease links</th><th class="num">Modifiers</th>'
            '<th class="num">Catalog suggestions</th><th class="num">Quotes</th><th class="num">Papers quoted</th><th>Validation</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div></div></div>'
        )
    out.append("</section>")
    return "".join(out)


# -------------------------------------------------------------------- methods


def methods_view(ctx: Context) -> str:
    models = [m for m in ctx.models if m.id in ctx.stats]
    ver = Counter()
    rows = []
    for m in models:
        for s in m.strains:
            v = ctx.stats[m.id]["stock_verification"][str(s.mmrrc_id)]
            ver.update(v)
            eq = ", ".join(f'{e["repository"]} {e["stock"]}' for e in s.equivalent_stocks) or "–"
            rows.append(
                f'<tr><td>{h(s.label)}<span class="sub mono">{h(s.stock_id)}</span></td><td class="mono">{h(eq)}</td>'
                f'<td class="num">{fmt(v["candidates"])}</td><td class="num">{fmt(v["verified"])}</td><td class="num">{fmt(v["rejected"])}</td>'
                f'<td class="num">{fmt(v["strict_unverifiable"])}</td><td class="num">{fmt(v["loose_unverifiable"])}</td></tr>'
            )
    checked = ver["verified"] + ver["rejected"]
    precision = 100 * ver["verified"] / checked if checked else 0
    total = sum(ctx.stats[m.id]["papers_total"] for m in models)
    out = [
        '<section class="view" id="view-methods">',
        '<div class="block"><span class="eyebrow">Methods</span><h1>How the corpus and the cards were built</h1>'
        f'<p class="lede">Two stages. The first finds and grades every paper tied to a strain; it is fully programmatic. '
        "The second turns a bounded selection of those papers into a mechanism card; an AI agent writes it and a validator checks it.</p></div>",
        '<div class="block"><h2>Stage 1: find the papers</h2><ol class="steps">'
        "<li><div><h3>Snapshot the catalog</h3><p>Each strain's MMRRC Strain Detail Sheet and its row in the bulk catalog file give the strain name, "
        "RRID, allele identifiers, other repositories' stock numbers, listed references, phenotype terms and the GQC summary.</p></div></li>"
        "<li><div><h3>Collect the existing phenotype annotations</h3><p>The Mammalian Phenotype terms in the catalog, and the terms MGI curators "
        "have annotated to every genotype carrying the model's alleles (from the files MGI submits to the Alliance of Genome Resources), are stored "
        "side by side with their dates. Each term is placed in its top-level MP systems using the ontology, so the sources can be compared by system "
        "and matched as broader or narrower as well as exactly.</p></div></li>"
        "<li><div><h3>Search five ways</h3><p>(a) References listed in the catalog. (b) Stock identifiers in the full text of PubMed Central: "
        "the MMRRC number, the RRID, and the equivalent stock number at another repository. (c) References MGI curators have attached to the allele. "
        "(d) The model's name in PubMed titles and abstracts. (e) The model's name in PMC full text.</p></div></li>"
        f"<li><div><h3>Verify stock numbers in context</h3><p>A bare number such as <code>034848</code> can be a grant or a catalog number for something else. "
        f"Each candidate's full text is downloaded and the number is accepted only inside an RRID or next to the repository's name or the model's name. "
        f"Across all strains, {fmt(ver['candidates'])} candidates were checked: {fmt(ver['verified'])} confirmed, {fmt(ver['rejected'])} rejected "
        f"({precision:.0f}% of those that could be read), and {fmt(ver['strict_unverifiable'] + ver['loose_unverifiable'])} could not be downloaded "
        "(kept only when the search itself required the repository name).</p></div></li>"
        "<li><div><h3>Grade each paper once</h3><p>A paper found several ways is placed in the most specific group: cites the stock, curated by MGI, "
        f"named in title or abstract, named only in full text. {fmt(total)} papers across {len(models)} models.</p></div></li>"
        "</ol></div>",
        '<div class="block"><h3>Stock-number verification, strain by strain</h3><div class="figure"><div class="scroll"><table><thead><tr><th>Strain</th>'
        '<th>Equivalent stock</th><th class="num">Candidates</th><th class="num">Confirmed</th><th class="num">Rejected</th>'
        '<th class="num">Unreadable, kept</th><th class="num">Unreadable, dropped</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div></div></div>',
        '<div class="block"><h2>Stage 2: from papers to a mechanism card</h2><ol class="steps">'
        "<li><div><h3>Build an evidence pack</h3><p>About 120 abstracts per model, chosen by recorded rules: catalog references, the most cited papers "
        "naming the model in the title, characterisation papers, papers citing each stock, papers about what changes the phenotype "
        "(background, sex, age, transgene behaviour, passenger variants, environment), recent work, and a spread of topics.</p></div></li>"
        "<li><div><h3>Curate</h3><p>An AI agent reads the pack and writes the card to a fixed data model: genetic components, mechanism nodes with causal "
        "links, phenotypes with Mammalian Phenotype terms, links to the human disease's mechanism nodes in dismech, modifiers, and suggestions for the catalog. "
        "Every statement carries a quote and a PMID.</p></div></li>"
        "<li><div><h3>Validate</h3><p>Four checks, none of which trusts the agent: the card matches the schema; every quote occurs word for word in the "
        "cited abstract; every ontology identifier exists and carries the stated label; every link points at a node that exists, in the card or in dismech.</p></div></li>"
        "</ol></div>",
        '<div class="block"><h2>What this does not do</h2>'
        "<p>Cards are curated from abstracts, so detail found only in full text is missing, and silence in a card is not evidence of absence. "
        "Name searches depend on a hand-kept list of aliases per model; names shared with other alleles (for example <code>Ifnar1-/-</code>) are counted but not harvested, "
        "so those models rest on stock citations and MGI curation alone. Full-text search covers only PubMed Central. "
        "Validation shows that a card is traceable to its sources. Whether it is right, and what it leaves out, is for someone who works with the strain to judge.</p></div>",
        '<div class="block"><h2>Run it</h2><pre>'
        "strainmech catalog            # snapshot the MMRRC records\n"
        "strainmech harvest            # build the corpus for every model\n"
        "strainmech stats              # statistics per model and overall\n"
        "strainmech pack 5xfad         # evidence pack for one model\n"
        "strainmech validate           # check the cards in kb/models/\n"
        "strainmech render             # write this report</pre></div>",
        "</section>",
    ]
    return "".join(out)


# --------------------------------------------------------------------- README


def write_findings(ctx: Context) -> None:
    """Refresh the findings block of the README from the run's numbers."""
    readme = ROOT / "README.md"
    start, end = "<!-- findings:start -->", "<!-- findings:end -->"
    text = readme.read_text(encoding="utf-8")
    if start not in text or end not in text:
        return
    models = [m for m in ctx.models if m.id in ctx.stats]
    strains = [(m, s) for m in models for s in m.strains]
    cat_refs = sum(len(ctx.catalog[s.mmrrc_id].get("catalog_pmids", [])) for _, s in strains)
    cited = sum(ctx.stats[m.id]["stock"][str(s.mmrrc_id)]["papers"] for m, s in strains)
    total = sum(ctx.stats[m.id]["papers_total"] for m in models)
    named = sum(ctx.stats[m.id]["identifiability"]["named_in_pmc_body"] for m in models)
    named_cited = sum(ctx.stats[m.id]["identifiability"]["citing_a_stock"] for m in models)
    no_mp = sum(not annotations.catalog_mp_terms(ctx.catalog[s.mmrrc_id]) for _, s in strains)
    ver = Counter()
    for m, s in strains:
        ver.update(ctx.stats[m.id]["stock_verification"][str(s.mmrrc_id)])
    checked = ver["verified"] + ver["rejected"]
    lines = [
        f"- The catalog records of the {len(strains)} strains list **{fmt(cat_refs)}** references. The harvest found "
        f"**{fmt(cited)}** papers that cite one of the stocks by number and **{fmt(total)}** papers tied to the "
        f"{len(models)} models in some way (harvested {ctx.harvested}).",
        f"- Of {fmt(named)} full-text papers that name a model, **{100 * named_cited / max(named, 1):.0f}%** also give a stock "
        "number or RRID. For the rest, the stock and background cannot be recovered from the text.",
        f"- {no_mp} of {len(strains)} strains have no Mammalian Phenotype terms in the catalog.",
        f"- Stock-number verification read {fmt(checked)} full texts and rejected {fmt(ver['rejected'])} "
        f"({100 * ver['rejected'] / max(checked, 1):.0f}%) where the number was not a stock number.",
        "",
        "| Strain | Orders, 3 y | Catalog refs | Catalog MP terms | Papers citing the stock | Papers, model |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for m, s in sorted(strains, key=lambda ms: -ms[1].orders_3y):
        rec = ctx.catalog[s.mmrrc_id]
        lines.append(
            f"| {s.label} (`{s.stock_id}`) | {fmt(s.orders_3y)} | {len(rec.get('catalog_pmids', []))} | "
            f"{len(annotations.catalog_mp_terms(rec))} | {fmt(ctx.stats[m.id]['stock'][str(s.mmrrc_id)]['papers'])} | "
            f"{fmt(ctx.stats[m.id]['papers_total'])} |"
        )
    if ctx.cards:
        lines += ["", "Prototype mechanism cards (AI drafts, machine-validated, not expert-reviewed):", ""]
        lines += ["| Model | Mechanisms | Phenotypes | Human-disease links | Modifiers | Catalog suggestions | Quotes | Validation |", "|---|---:|---:|---:|---:|---:|---:|---|"]
        for m in ctx.models:
            if m.id in ctx.cards:
                c = ctx.validation[m.id]["counts"]
                ok = "passes" if not ctx.validation[m.id]["errors"] else f"{len(ctx.validation[m.id]['errors'])} problems"
                lines.append(
                    f"| [{m.label}](kb/models/{m.id}.yaml) | {c['mechanisms']} | {c['phenotypes']} | {c['human_alignment_links']} | "
                    f"{c['modifiers']} | {c['catalog_suggestions']} | {c['evidence_items']} | {ok} |"
                )
    block = start + "\n" + "\n".join(lines) + "\n" + end
    head, rest = text.split(start, 1)
    readme.write_text(head + block + rest.split(end, 1)[1], encoding="utf-8")


# ----------------------------------------------------------------------- shell


def run(model_ids: list[str] | None = None) -> Path:
    ctx = Context()
    curated = [m for m in ctx.models if m.id in ctx.cards]
    others = [m for m in ctx.models if m.id not in ctx.cards]

    def link(m: Model) -> str:
        n = ctx.stats.get(m.id, {}).get("papers_total")
        return f'<a href="#{view_id(m.id)}">{h(m.label)}<span class="n">{fmt(n) if n is not None else ""}</span></a>'

    nav = ['<a href="#overview">Overview</a>', '<a href="#methods">How it was built</a>']
    if curated:
        nav.append('<span class="group">Mechanism cards</span>' + "".join(link(m) for m in curated))
    if others:
        nav.append('<span class="group">Literature profiles</span>' + "".join(link(m) for m in others))
    views = [overview_view(ctx), methods_view(ctx)] + [model_view(m, ctx) for m in ctx.models]
    title = "MMRRC Strain Evidence Atlas"
    description = (
        "A report on the 20 most-ordered MMRRC mouse strains that compares each catalog record with the published literature. "
        "It shows how many papers cite each stock, how the papers are tied to a strain, and prototype mechanism cards with quoted evidence, "
        "causal graphs and links to human disease mechanisms. Readers browse an overview, a methods page and one page per model."
    )
    html = (
        "<!DOCTYPE html>\n"
        f'<html lang="en"><head><meta charset="utf-8"><title>{title}</title>'
        f'<meta name="claude:search" content="{h(description)}">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&display=swap" rel="stylesheet">'
        f"<style>{(TEMPLATES / 'report.css').read_text()}</style></head><body>"
        '<div class="shell"><aside class="side">'
        f'<a class="brand" href="#overview">{title}<small>Catalog records against the literature · harvested {h(ctx.harvested)}</small></a>'
        f'<nav aria-label="Views">{"".join(nav)}</nav></aside>'
        f'<main>{"".join(views)}'
        f"<footer>Generated by strainmech from PubMed, PubMed Central, MGI, the MMRRC catalog and dismech. Mechanism cards are AI drafts and have not been expert-reviewed.</footer>"
        '</main></div><div id="tip" role="tooltip"></div>'
        f"<script>{(TEMPLATES / 'report.js').read_text()}</script></body></html>\n"
    )
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "index.html"
    path.write_text(html, encoding="utf-8")
    write_findings(ctx)
    print(f"report -> {path} ({len(html) / 1024:.0f} KB, {len(ctx.cards)} cards, {len(ctx.stats)} literature profiles)")
    return path
