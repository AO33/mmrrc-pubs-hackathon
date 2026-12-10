"""Render everything into one self-contained HTML report (``reports/index.html``).

One file, three kinds of view switched by the URL hash:

* ``#overview``  the 20 strains side by side: catalog record against literature
* ``#methods``   how the corpus and the cards were built, with the run's numbers
* ``#<model>``   one view per model, the same sections for every model: catalog
                 record, phenotype annotations, mechanism card (or a note that
                 none has been curated yet) and the literature

Everything shown is read from ``data/`` and ``kb/``; nothing is typed in here.
"""

from __future__ import annotations

import datetime as dt
import json
from collections import Counter, defaultdict
from html import escape as h
from pathlib import Path

import yaml

from . import annotations, charts, harvest, pathograph, references, research, tips, validate
from .charts import TIER_GROUPS, fmt
from .registry import DATA, ROOT, Model, Strain, load_models

# How each strain's background was made: StrainTypeEnum in the schema, one definition for site and data.
STRAIN_TYPES = {
    k: " ".join((v or {}).get("description", "").split())
    for k, v in yaml.safe_load((Path(__file__).parent / "schema" / "strainmech.yaml").read_text())["enums"]["StrainTypeEnum"][
        "permissible_values"
    ].items()
}


def strain_type_label(key: str) -> str:
    return key.replace("_", " ").lower() if key else "type not recorded"


def strain_type_chip(strain: Strain) -> str:
    key = strain.strain_type
    tip = f"{strain_type_label(key).capitalize()}: {STRAIN_TYPES.get(key, '')}" if key else "Strain type not recorded."
    return f'<span class="chip stype" data-tip="{h(tip)}">{h(strain_type_label(key))}</span>'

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
    "repository_id": "MMRRC number",
    "vendor_number": "Other repository's number",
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
        self.symbols = {a["allele_id"]: a["allele_symbol"] for a in store["genotype_alleles"] if a.get("allele_symbol")}
        self.genotypes: dict[str, list[dict]] = {}
        for g in store["genotypes"]:
            self.genotypes.setdefault(g["model_id"], []).append(g)
        self.tips = tips.Tips()
        missing = sorted(
            {t for c in self.cards.values() for p in c.get("phenotypes") or []
             if (t := ((p.get("phenotype_term") or {}).get("term") or {}).get("id", "")).startswith("MP:") and t not in self.terms}
        )  # fmt: skip
        if missing:
            print(f"warning: {len(missing)} curated MP term(s) not in the annotation store ({', '.join(missing[:5])}); "
                  "run `strainmech annotations` to place them in the MP hierarchy")  # fmt: skip
        self.annotations: dict[str, list[dict]] = {}
        for row in store["phenotype_annotations"]:
            self.annotations.setdefault(row["model_id"], []).append(row)
        # Models are harvested per model, so a re-harvest of one leaves the rest
        # on their earlier date. Report the span rather than the latest date,
        # which would claim a freshness most of the corpus does not have.
        dates = sorted({s["harvested"] for s in self.stats.values() if s.get("harvested")})
        self.harvested = dates[-1] if len(dates) < 2 else f"{dates[0]} to {dates[-1]}"
        self.last_full_year = int(dates[-1][:4]) - 1 if dates else 0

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
                        chips += f'<span class="chip" data-tip="The paper cites this strain by number, so its findings can be tied to this background.">cites {h(strain.stock_id)} · {h(strain.background)}</span>'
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
    out = ['<div class="block">', '<h2 class="part">Literature</h2>']
    cat_n = len(s["catalog"]["pmids_listed"])
    stock_n = tiers["stock"]
    out.append(
        f'<p>The harvest on {h(s["harvested"])} found <b>{fmt(s["papers_total"])}</b> papers. '
        f'{fmt(stock_n)} cite {"one of the strains" if len(model.strains) > 1 else "the strain"} by MMRRC number; '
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
                "Publications by year",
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
            f'<tr><td>{h(strain.label)}<span class="sub mono">{h(strain.curie)}</span></td>'
            f'<td class="num">{fmt(st["papers"])}</td><td style="min-width:150px">{charts.stacked_hbar(segs)}</td></tr>'
        )
    legend = charts.legend([(KIND_LABEL[k], KIND_VAR[k]) for k in KIND_LABEL])
    share = 100 * ident["citing_a_stock"] / ident["named_in_pmc_body"] if ident["named_in_pmc_body"] else 0
    ident_text = (
        f'Of {fmt(ident["named_in_pmc_body"])} full-text papers that name the model, {fmt(ident["citing_a_stock"])} '
        f"({share:.0f}%) also give an MMRRC number or RRID that resolves to "
        f'{"one of these strains" if len(model.strains) > 1 else "this strain"}. For the rest, the strain and '
        "background used cannot be told from the text."
        if ident["named_in_pmc_body"]
        else "The model's name was not searched in full text (it is shared with other alleles), so only papers citing the strain by number are tied to it."
    )
    blocks.append(
        figure(
            "Strain citations",
            ident_text,
            legend
            + '<div class="scroll"><table><thead><tr><th>Strain</th><th class="num">Papers</th><th>How the strain is cited</th>'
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
        extra = {("Share citing a strain", y): f'{by_year[y]["cited"]} of {by_year[y]["named"]}' for y in xs if y in by_year}
        chart = charts.line_chart(
            xs, [("Share citing a strain", "--c1", vals)], percent=True, tip_extra=extra, y_title="Share", width=470, height=230
        )
        table = charts.data_table(
            ["Year", "Papers naming the model", "Citing a strain"],
            [[str(y), by_year[y]["named"], by_year[y]["cited"]] for y in xs if y in by_year],
        )
        blocks.append(
            figure(
                "Strain identification rate",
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
                "Topics",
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
                "Growing topics",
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
                "Most cited papers",
                f"Citations counted from articles in PubMed Central. {missing} of these 10 are not among the catalog's references.",
                f'<div class="scroll"><table><thead><tr><th>Paper</th><th class="num">Cited by</th><th>Tied to the model by</th></tr></thead><tbody>{rows}</tbody></table></div>',
            )
        )
    names = ", ".join(f"<code>{h(n)}</code>" for n in s["names_searched"]) or "none (MMRRC numbers and curated references only)"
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
            f'<tr><td><a href="{h(rec["sds_url"])}">{h(strain.label)}</a><span class="sub mono">{h(strain.curie)}</span></td>'
            f'<td>{strain_type_chip(strain)}</td><td class="num">{fmt(strain.orders_3y)}</td>'
            f'<td class="num">{fmt(ref_n)}</td><td class="num">{fmt(cited) if cited is not None else "–"}</td>'
            f'<td class="num">{fmt(mp_n)}</td><td class="num">{fmt(proposed_mp) if card else "–"}</td>'
            f'<td>{h(", ".join(apps)) or "<span class=dim>none</span>"}</td></tr>'
        )
    return (
        '<div class="figure"><h3>MMRRC strains</h3>'
        '<div class="scroll"><table><thead><tr><th>Strain</th><th>Type</th><th class="num">Orders, 3 years</th>'
        '<th class="num">References in catalog</th><th class="num">Papers citing the strain</th>'
        '<th class="num">Phenotype terms in catalog</th><th class="num">Phenotype terms proposed</th>'
        f'<th>Research applications in catalog</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div></div>'
    )


# How an MGI genotype lines up with the model's MMRRC stocks (annotations.py documents the rules).
ALIGN = {
    "stock": ("Same as the MMRRC strain", "same strain",
              "Carries every model allele and nothing else, and MGI records the MMRRC strain's designation as its background."),
    "same_alleles": ("Model alleles only, another background", "same alleles",
                     "Carries every model allele and nothing else, on a background other than the MMRRC strain's."),
    "with_other_alleles": ("Model alleles plus other alleles", "plus alleles",
                           "Carries every model allele and other mutant alleles too, such as a Cre driver or a second disease model, "
                           "so its phenotypes may come from the combination."),
    "partial": ("Missing a model allele: not used", "",
                "Lacks at least one of the model's alleles, so its phenotypes are not counted for this model."),
}
ALIGN_ORDER = ["stock", "same_alleles", "with_other_alleles", "partial"]
BACKGROUND_KIND = {
    "stock": "the MMRRC strain's designation", "mmrrc_distribution": "another MMRRC distribution", "named_strain": "named strain",
    "mixed": "mixed background", "unspecified": "background not given",
}  # fmt: skip


SOURCE_TIP = {
    "mmrrc": "MMRRC catalog: listed on the strain's catalog record.",
    "mgi": "MGI: annotated by MGI curators to genotypes carrying every one of the model's alleles.",
    "sm": tips.AI_NOTE,
}


def node_tip(model: Model, card: dict, ctx: Context, name: str) -> str:
    """Hover card for a mechanism or phenotype node of the model's pathograph."""
    papers = ctx.paper_index(model.id)
    varies = sorted({x["name"] for x in card.get("modifiers") or [] if name in (x.get("affects") or [])})
    for m in card.get("mechanisms") or []:
        if m["name"] == name:
            facts = [(m.get("biological_scale") or "").lower(), f'from {m["onset"]}' if m.get("onset") else ""]
            return ctx.tips.attr(
                tips.node_card(
                    "Mechanism", name, description=m.get("description", ""), facts=facts,
                    term_groups=[("Biological processes", m.get("biological_processes")), ("Cell types", m.get("cell_types")),
                                 ("Locations", m.get("locations"))],
                    items=m.get("evidence"), papers=papers,
                    note=("Varies with: " + "; ".join(varies)) if varies else "",
                )  # fmt: skip
            )
    for p in card.get("phenotypes") or []:
        if p["name"] == name:
            facts = [f'from {p["onset"]}' if p.get("onset") else "", p.get("genotype") or ""]
            groups = [("Mammalian Phenotype term", [p["phenotype_term"]])] if p.get("phenotype_term") else []
            return ctx.tips.attr(
                tips.node_card(
                    "Phenotype", name, description=p.get("description", ""), facts=facts, term_groups=groups,
                    items=p.get("evidence"), papers=papers, note=("Varies with: " + "; ".join(varies)) if varies else "",
                    intervention=p.get("intervention") or "",
                )  # fmt: skip
            )
    return ""


def edge_tip(model: Model, card: dict, ctx: Context, a: str, b: str) -> str:
    for m in card.get("mechanisms") or []:
        if m["name"] != a:
            continue
        for e in m.get("downstream") or []:
            if e["target"] == b:
                return ctx.tips.attr(
                    tips.node_card(
                        "Causal link", f"{a} → {b}", description=e.get("description", ""), items=e.get("evidence"),
                        papers=ctx.paper_index(model.id),
                        note="" if e.get("evidence") else "No quote for this link itself; it is asserted from the two nodes' evidence.",
                    )  # fmt: skip
                )
    return ""


def phenotype_table(model: Model, card: dict | None, ctx: Context) -> str:
    """One row per phenotype across the MMRRC catalog, MGI and strainmech curation, as monarch-app does it.

    A curated phenotype corroborates an existing row when it has the same MP
    term or a more specific one; otherwise it gets a row of its own.
    """
    vid = view_id(model.id)
    papers = ctx.paper_index(model.id)
    catalog: dict[str, set[str]] = {}  # term -> stock CURIEs listing it
    mgi: dict[str, list[dict]] = {}  # term -> annotation rows
    for row in ctx.annotations.get(model.id, []):
        if row["source"] == "MMRRC":
            catalog.setdefault(row["phenotype_id"], set()).add(row["subject_id"])
        elif row["subject_type"] == "genotype" and row["alignment"] in annotations.ALIGNED:
            mgi.setdefault(row["phenotype_id"], []).append(row)
    existing = set(catalog) | set(mgi)

    def label(term: str) -> str:
        return (ctx.terms.get(term) or {}).get("label") or term

    def systems(term: str) -> list[str]:
        return (ctx.terms.get(term) or {}).get("system_labels") or ["no MP system"]

    # Attach each curated phenotype to the most specific existing rows it equals or refines.
    curated: dict[str, list[tuple[dict, str]]] = {}  # row key -> [(phenotype, how)]
    kinds: list[str] = []
    for p in (card or {}).get("phenotypes") or []:
        term = ((p.get("phenotype_term") or {}).get("term") or {}).get("id", "")
        if term in existing:
            curated.setdefault(term, []).append((p, "same"))
            kinds.append("same")
            continue
        broader = {o for o in existing if term and o in ctx.ancestors.get(term, set())}
        broader -= {o for o in broader for x in broader if x != o and o in ctx.ancestors.get(x, set())}
        if broader:
            for o in broader:
                curated.setdefault(o, []).append((p, "refines"))
            kinds.append("refines")
        else:
            curated.setdefault(term or f"name:{p['name']}", []).append((p, "only"))
            kinds.append("only")

    keys = sorted(existing | set(curated), key=lambda k: (k[5:] if k.startswith("name:") else label(k)).lower())
    if not keys:
        return (
            '<div class="figure phenotable"><h3>Phenotype annotations</h3><p>No Mammalian Phenotype annotations from the MMRRC '
            "catalog, MGI or literature curation for this model.</p></div>"
        )

    def stock_link(stock: str) -> str:
        sds = {s.curie: ctx.catalog[s.mmrrc_id]["sds_url"] for s in model.strains}
        return f'<a class="mono" href="{h(sds.get(stock, ""))}">{h(stock.removeprefix("MMRRC:"))}</a>'

    def mmrrc_card(term: str) -> str:
        stocks = sorted(catalog[term])
        dates = {g["genotype_id"]: g.get("mmrrc_accepted_date") for g in ctx.genotypes.get(model.id, [])}
        items = "".join(
            f"<li>{stock_link(s)}" + (f' <span class="dim">record accepted {dates[s].year}</span>' if dates.get(s) else "") + "</li>"
            for s in stocks
        )
        return (
            f'<div class="kind">MMRRC catalog</div><div class="title">{h(label(term))}</div>'
            f'<ul class="plain">{items}</ul><div class="more">Listed on the strain\'s catalog record. The catalog gives no paper '
            "or date for individual terms.</div>"
        )

    geno = {g["genotype_id"]: g for g in ctx.genotypes.get(model.id, [])}

    def best_alignment(term: str) -> str:
        return min((geno[r["subject_id"]]["alignment"] for r in mgi[term]), key=ALIGN_ORDER.index)

    def mgi_card(term: str) -> str:
        by_genotype: dict[str, list[dict]] = {}
        for row in mgi[term]:
            by_genotype.setdefault(row["subject_id"], []).append(row)
        groups = []
        for kind in ALIGN_ORDER:
            members = sorted(g for g in by_genotype if geno[g]["alignment"] == kind)
            if not members:
                continue
            items = []
            for g in members:
                info = geno[g]
                refs = []
                for row in sorted(by_genotype[g], key=lambda r: r["date_assigned"] or dt.date.min):
                    pub = row["publication"] or ""
                    title = tips.reference_title(pub, papers)
                    refs.append(
                        f'<div class="evi">{tips.reference_link(pub)}'
                        + (f' <span class="dim">— {h(tips.truncate(title, 90))}</span>' if title else "")
                        + (f'<div class="dim">annotated {row["date_assigned"].isoformat()}</div>' if row["date_assigned"] else "")
                        + "</div>"
                    )
                others = info.get("other_allele_symbols") or []
                items.append(
                    f'<li><a class="mono" href="https://www.informatics.jax.org/accession/{h(g)}">{h(g)}</a>'
                    f'<div>{h(info.get("allelic_composition") or "")}</div>'
                    + (f'<div class="dim">plus {h(", ".join(others))}</div>' if others else "")
                    + f'<div class="dim">{h(info.get("background") or "")} · {h(BACKGROUND_KIND.get(info.get("background_match"), ""))}</div>'
                    + f'{"".join(refs)}</li>'
                )
            groups.append(f'<div class="group">{h(ALIGN[kind][0])}</div><ul class="plain">{"".join(items)}</ul>')
        return (
            f'<div class="kind">MGI</div><div class="title">{h(label(term))}</div>{"".join(groups)}'
            '<div class="more">Only MGI genotypes carrying every one of the model\'s alleles are counted; an MGI genotype '
            "is not necessarily the MMRRC strain. “MMRRC strains and MGI genotypes” below lists every genotype and how it matched.</div>"
        )

    def curated_card(entries: list[tuple[dict, str]]) -> str:
        parts = []
        for p, how in entries:
            term = (p.get("phenotype_term") or {}).get("term") or {}
            facts = [f'from {p["onset"]}' if p.get("onset") else "", p.get("genotype") or ""]
            if how == "refines":
                facts.insert(0, f'records the more specific {term.get("label", "")}')
            parts.append(
                tips.node_card("StrainPheno: curated from the literature", p["name"], description=p.get("description", ""), facts=facts,
                               items=p.get("evidence"), papers=papers, intervention=p.get("intervention") or "")  # fmt: skip
            )
        return "<hr>".join(parts) + f'<div class="more">{h(tips.AI_NOTE)}</div>'

    # A phenotype refining two unrelated rows sits on both; its anchor goes on the first only.
    first_row: dict[str, str] = {}
    for key in keys:
        for p, _ in curated.get(key, []):
            first_row.setdefault(p["name"], key)
    system_names: dict[str, int] = {}
    rows = []
    for i, key in enumerate(keys):
        by_name = key.startswith("name:")
        entries = curated.get(key, [])
        row_systems = ["no MP term"] if by_name else systems(key)
        for name in row_systems:
            system_names[name] = system_names.get(name, 0) + 1
        sources, chips = [], []
        if key in catalog:
            sources.append("mmrrc")
            chips.append(f'<span class="chip src mmrrc" {ctx.tips.attr(mmrrc_card(key))}>MMRRC</span>')
        if key in mgi:
            sources.append("mgi")
            best = best_alignment(key)
            n = len({r["subject_id"] for r in mgi[key]})
            chips.append(
                f'<span class="chip src mgi align-{best}" {ctx.tips.attr(mgi_card(key))}>MGI <span class="n">{n}</span>'
                f'<span class="align">{h(ALIGN[best][1])}</span></span>'
            )
        if entries:
            sources.append("sm")
            if key not in existing:
                sources.append("smonly")
            chips.append(f'<span class="chip src ai" {ctx.tips.attr(curated_card(entries))}>StrainPheno</span>')
        refined = [p for p, how in entries if how == "refines"]
        subline = "; ".join(n.removesuffix(" phenotype") for n in row_systems)
        if refined:
            subline += " · curated as the more specific " + ", ".join(
                (p.get("phenotype_term") or {}).get("term", {}).get("label", p["name"]) for p in refined
            )
        name_cell = (
            (f'{h(key[5:])} <span class="dim">(no MP term)</span>' if by_name else f'{h(label(key))} <span class="mono dim">{h(key)}</span>')
            + "".join(
                f'<span class="anchor node" id="{h(pathograph.slug(vid, p["name"]))}"></span>' for p, _ in entries if first_row[p["name"]] == key
            )
            + f'<span class="sub">{h(subline)}</span>'
        )
        detail = ""
        if entries:
            graphs, quotes = [], []
            for j, (p, _) in enumerate(entries):
                svg = pathograph.build(
                    pathograph.upstream(card, p["name"]), vid, marker_id=f"{vid}-p{i}-{j}",
                    node_tip=lambda n: node_tip(model, card, ctx, n), edge_tip=lambda a, b: edge_tip(model, card, ctx, a, b),
                )  # fmt: skip
                if svg:
                    graphs.append(f'<div class="small dim">Mechanism chain leading to <b>{h(p["name"])}</b></div><div class="pg-wrap mini">{svg}</div>')
                quotes.append(
                    f'<div class="small"><b>{h(p["name"])}</b>'
                    + (f' <span class="dim">{h(p.get("description", ""))}</span>' if p.get("description") else "")
                    + "</div>"
                    + evidence_block(p.get("evidence"), model, ctx)
                )
            no_chain = '<div class="small dim">No mechanism chain curated.</div>'
            detail = f'<tr class="detail" hidden><td colspan="2">{"".join(graphs) or no_chain}{"".join(quotes)}</td></tr>'
        # Rows with curated evidence open in place: marked by a dashed edge, as monarch-app marks Dismech rows.
        opener = ' class="pheno opens" tabindex="0" aria-expanded="false"' if entries else ' class="pheno"'
        tags = " ".join(f"s{hash_key(n)}" for n in row_systems)
        rows.append(
            f'<tr{opener} data-systems="{tags}" data-sources="{" ".join(sources)}">'
            f'<td>{name_cell}</td><td class="chips">{"".join(chips)}</td></tr>{detail}'
        )

    ordered = sorted(system_names, key=lambda n: (-system_names[n], n))
    system_buttons = [f'<button type="button" class="chip filter" data-group="system" data-value="all" aria-pressed="true">All systems <span class="n">{len(keys)}</span></button>'] + [
        f'<button type="button" class="chip filter" data-group="system" data-value="s{hash_key(n)}" aria-pressed="false">'
        f'{h(n.removesuffix(" phenotype"))} <span class="n">{system_names[n]}</span></button>'
        for n in ordered
    ]
    n_by_source = {s: sum(s in r for r in [r.split('data-sources="')[1].split('"')[0].split() for r in rows]) for s in ("mmrrc", "mgi", "sm", "smonly")}
    source_buttons = [
        f'<button type="button" class="chip filter" data-group="source" data-value="{v}" aria-pressed="{"true" if v == "all" else "false"}">'
        f'{h(text)} <span class="n">{len(keys) if v == "all" else n_by_source[v]}</span></button>'
        for v, text in (("all", "All sources"), ("mmrrc", "MMRRC"), ("mgi", "MGI"), ("sm", "StrainPheno"), ("smonly", "StrainPheno only"))
        if v == "all" or n_by_source[v]
    ]

    best = Counter(best_alignment(t) for t in mgi)
    mgi_parts = ", ".join(f"{fmt(best[k])} {ALIGN[k][1]}" for k in ALIGN_ORDER[:3] if best[k])
    stats = [f"MMRRC <b>{fmt(len(catalog))}</b>", f"MGI <b>{fmt(len(mgi))}</b>" + (f' <span class="dim">(best match: {mgi_parts})</span>' if mgi else "")]
    if card:
        stats.append(
            f"StrainPheno <b>{fmt(len(kinds))}</b>"
            + (f' <span class="dim">({kinds.count("same")} same term, {kinds.count("refines")} more specific, {kinds.count("only")} only here)</span>' if kinds else "")
        )
    else:
        stats.append('StrainPheno <span class="dim">not yet</span>')
    return (
        f'<div class="figure phenotable"><h3>Phenotype annotations</h3>'
        f'<p class="stats-line"><span class="dim">Phenotypes by source:</span> {" · ".join(stats)}</p>'
        f'<div class="chips" role="group" aria-label="Filter by source">{"".join(source_buttons)}</div>'
        f'<div class="chips" role="group" aria-label="Filter by MP system">{"".join(system_buttons)}</div>'
        + ('<p class="small dim">Rows with a dashed edge have curated evidence: select one to see the mechanism chain and quotes.</p>' if curated else "")
        + '<table class="pheno-table"><colgroup><col><col class="c-sources"></colgroup>'
        '<thead><tr><th>Phenotype</th><th>Sources</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table>'
        '<div class="pager"><button type="button" class="chip page-prev" aria-label="Previous page">‹ Previous</button>'
        f'<span class="dim count" aria-live="polite">Showing all {fmt(len(keys))} phenotypes.</span>'
        '<button type="button" class="chip page-next" aria-label="Next page">Next ›</button></div></div>'
    )


def mgi_alignment(model: Model, ctx: Context) -> str:
    """How the model's MMRRC strains and the MGI genotypes carrying its alleles line up."""
    stocks = [g for g in ctx.genotypes.get(model.id, []) if g["source"] == "MMRRC"]
    found = [g for g in ctx.genotypes.get(model.id, []) if g["source"] == "MGI"]
    allele_ids = sorted({a for g in stocks for a in g["model_alleles"]} | set(model.mgi_alleles))

    def allele(a: str) -> str:
        return f'{h(ctx.symbols.get(a, a))} <a class="mono dim" href="https://www.informatics.jax.org/accession/{h(a)}">{h(a)}</a>'

    stock_rows = "".join(
        f'<tr><td class="mono">{h(g["genotype_id"].removeprefix("MMRRC:"))}</td><td>{h(g["background"] or "")}</td>'
        f'<td>{"<br>".join(allele(a) for a in g["model_alleles"]) or "<span class=dim>none listed</span>"}</td></tr>'
        for g in stocks
    )
    intro = (
        f'<p class="small"><b>Model alleles:</b> {", ".join(allele(a) for a in allele_ids)}</p>' if allele_ids else ""
    )
    if not allele_ids:
        return (
            f'<div class="figure"><h3>MMRRC strains and MGI genotypes</h3>'
            f'<table><thead><tr><th>Strain</th><th>Strain designation</th><th>MGI alleles</th></tr></thead><tbody>{stock_rows}</tbody></table>'
            '<p class="small">The MMRRC catalog lists no MGI allele for this model, so there is nothing to match MGI genotypes on.</p></div>'
        )
    groups = []
    for kind in ALIGN_ORDER:
        members = [g for g in found if g["alignment"] == kind]
        if not members:
            continue
        body = "".join(
            f'<tr><td><a class="mono" href="https://www.informatics.jax.org/accession/{h(g["genotype_id"])}">{h(g["genotype_id"])}</a></td>'
            f'<td>{h(g["allelic_composition"] or "")}'
            + (f'<div class="dim small">missing {h(", ".join(x for x in g["missing_model_alleles"] if x))}</div>' if kind == "partial" else "")
            + f'</td><td>{h(g["background"] or "")}<div class="dim small">{h(BACKGROUND_KIND.get(g["background_match"], ""))}'
            + (f' {h(g["names_mmrrc_stock"].removeprefix("MMRRC:"))}' if g.get("names_mmrrc_stock") else "")
            + f'</div></td><td class="num">{fmt(g["n_phenotype_terms"])}</td><td class="num">{fmt(g["n_publications"])}</td></tr>'
            for g in members
        )
        open_attr = " open" if kind == "stock" else ""
        groups.append(
            f'<details class="align-group align-{kind}"{open_attr}><summary><b>{h(ALIGN[kind][0])}</b> '
            f'<span class="n">{len(members)}</span> <span class="dim small">{h(ALIGN[kind][2])}</span></summary>'
            '<table class="align-table"><colgroup><col class="c-id"><col><col><col class="c-n"><col class="c-n"></colgroup>'
            '<thead><tr><th>MGI genotype</th><th>Alleles</th><th>Background</th><th class="num">MP terms</th><th class="num">Papers</th></tr></thead>'
            f"<tbody>{body}</tbody></table></details>"
        )
    if not groups:
        groups.append('<p class="small dim">MGI has no genotype carrying these alleles.</p>')
    return (
        '<div class="figure"><h3>MMRRC strains and MGI genotypes</h3>'
        f'<table><thead><tr><th>Strain</th><th>Strain designation</th><th>MGI alleles</th></tr></thead><tbody>{stock_rows}</tbody></table>'
        f'{intro}{"".join(groups)}</div>'
    )


def hash_key(text: str) -> str:
    """A short, stable class-safe key for a label."""
    import hashlib

    return hashlib.sha1(text.encode()).hexdigest()[:8]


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
        f'<div class="notice"><b>Curated from the literature with AI assistance; not expert-reviewed.</b> Written by an AI agent from '
        f'{counts["distinct_references"]} abstracts and the catalog record. {status} '
        f"{traced} of the {len(refs)} cited papers give an MMRRC number, so their findings can be tied to a background. "
        "The checks show it is traceable to its sources, not that it is complete or correct.</div>"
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
        out.append(f'<div class="block"><h2>Genetic components</h2><div class="cards">{"".join(comps)}</div></div>')

    # pathograph
    svg = pathograph.build(
        card, vid, node_tip=lambda n: node_tip(model, card, ctx, n), edge_tip=lambda a, b: edge_tip(model, card, ctx, a, b)
    )
    if svg:
        legend = charts.legend([("Mechanism", "--c1"), ("Phenotype", "--c2")])
        out.append(
            '<div class="block"><h2>Pathograph</h2>'
            "<p>The model's causal chain as curated from the literature, read left to right. Solid arrows carry their own "
            "quote; dashed arrows are asserted from the node descriptions. Hover a node or an arrow for its evidence; select a node to go to it.</p>"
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

    # human alignment
    if card.get("human_alignment"):
        by_entry = defaultdict(list)
        for link in card["human_alignment"]:
            by_entry[link["dismech_entry"]].append(link)
        for entry, links in by_entry.items():
            idx = ctx.dismech.get(entry, {})
            order = {n["name"]: i for i, n in enumerate(idx.get("pathophysiology", []))}
            # Phenotype nodes of the entry are linkable too; they follow the
            # cascade, in the entry's own order, rather than sorting as unknown.
            pheno_order = {name: i for i, name in enumerate(idx.get("phenotypes") or [])}
            links.sort(key=lambda link: (
                (0, order[link["target"]]) if link["target"] in order
                else (1, pheno_order.get(link["target"], 999))
            ))  # fmt: skip
            rows = []
            for link in links:
                label, glyph = REL_LABEL[link["relationship"]]
                fid = f' <span class="dim small">fidelity {h(link["fidelity"].lower())}</span>' if link.get("fidelity") else ""
                lim = f'<span class="sub"><b>Caveat.</b> {h(link["limitations"])}</span>' if link.get("limitations") else ""
                req = (
                    f'<div class="requires"><span>Requires</span> {h(link["intervention"])}</div>'
                    if link.get("intervention")
                    else ""
                )
                kind = (
                    '<div class="dim small">phenotype node</div>'
                    if link["target"] not in order
                    else ""
                )
                rows.append(
                    f'<tr><td><b>{h(link["target"])}</b>{kind}</td>'
                    f'<td><span class="status"><span class="glyph {h(link["relationship"])}">{glyph}</span>{h(label)}</span>{fid}</td>'
                    f'<td>{req}{h(link["description"])}{lim}{evidence_block(link.get("evidence"), model, ctx)}</td></tr>'
                )
            assessed = {link["target"] for link in links}
            unassessed = [n["name"] for n in idx.get("pathophysiology", []) if n["name"] not in assessed]
            note = (
                f'<p class="small dim">Not assessed from the evidence pack ({len(unassessed)} of {len(order)} nodes): {h("; ".join(unassessed))}.</p>'
                if unassessed
                else ""
            )
            out.append(
                f'<div class="block"><h2>Human disease alignment: {h(idx.get("name", entry).replace("_", " "))}</h2>'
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
            '<div class="block"><h2>Modifiers</h2>'
            "<p>Factors reported to shift what the model shows. Where a statement is known to apply to one strain, the strain is named.</p>"
            f'<div class="cards">{"".join(items)}</div></div>'
        )

    # applications + limitations
    for key, title in (("applications", "Applications"), ("limitations", "Limitations")):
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
            who = ", ".join(strain_label[c].stock_id if c in strain_label else c for c in sug.get("strains") or []) or "all strains"
            support = " ".join(pubmed(p.split(":")[1]) for p in sug.get("supported_by") or [])
            rows.append(
                f'<tr><td><b>{h(FIELD_LABEL[sug["field"]])}</b><span class="sub mono">{h(who)}</span></td>'
                f'<td>{h(sug["suggestion"])}<div class="terms" style="margin-top:6px">{terms}</div></td>'
                f'<td>{h(sug["rationale"])}<span class="sub">{support}</span></td></tr>'
            )
        out.append(
            '<div class="block"><h2>Catalog suggestions</h2>'
            "<p>Proposals for a curator to accept, edit or reject. None has been applied anywhere.</p>"
            '<div class="figure"><div class="scroll"><table><thead><tr><th>Catalog field</th><th>Proposed</th><th>Why</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div></div></div>'
        )
    return "".join(out)


def model_view(model: Model, ctx: Context) -> str:
    vid = view_id(model.id)
    card = ctx.cards.get(model.id)
    strains = "".join(
        f'<span class="chip mono" data-tip="{h(s.label)} · {h(s.background)} · {h(strain_type_label(s.strain_type))}: '
        f'{h(STRAIN_TYPES.get(s.strain_type, ""))}">{h(s.curie)} <span class="stype-tag">{h(strain_type_label(s.strain_type))}</span></span>'
        for s in model.strains
    )
    head = (
        f'<div class="block"><span class="eyebrow"><a href="#models">Models</a> › {h(MODEL_TYPE[model.model_type])} · {h(model.disease_area)}</span>'
        f"<h1>{h(model.label)}</h1>"
        f'<div class="chips">{strains}<span class="chip">{fmt(model.orders_3y)} orders in 3 years</span>'
        + ('<span class="chip draft">StrainPheno: AI draft</span>' if card else '<span class="chip">Not yet curated</span>')
        + "</div></div>"
    )
    body = [head, catalog_gap(model, card, ctx), mgi_alignment(model, ctx), phenotype_table(model, card, ctx), '<hr class="rule">']
    body.append('<div class="block"><h2 class="part">Mechanism</h2></div>')
    if card:
        body.append(card_section(model, card, ctx))
    else:
        body.append(
            '<div class="notice plain">Not yet curated. Literature curation reads a selection of the papers below and records, '
            "each with quoted evidence: the genetic components, the causal chain from the genetic change to what is observed "
            "(the pathograph), the phenotypes, how the model lines up with the human disease, what changes the results "
            "(background, sex, age, parental origin), what the model is used for and cannot show, and suggested additions to "
            f"the catalog record.</div>"
        )
    body.append('<hr class="rule">')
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
        "<h1>Catalog vs Literature</h1>"
        f'<p class="lede">The catalog records for these {len(strains)} strains list {fmt(cat_refs)} references between them. '
        f"A programmatic search of PubMed, PubMed Central and MGI found {fmt(stock_cited)} papers that cite one of the "
        f"strains by MMRRC number, and {fmt(total_papers)} papers tied to the {len(models)} underlying models in some way. "
        f"{len(ctx.cards)} model{'s have' if len(ctx.cards) != 1 else ' has'} a prototype literature curation built from those papers.</p></div>",
        '<div class="tiles">'
        f'<div class="tile"><b>{fmt(cat_refs)}</b><span>references listed in the catalog records of the {len(strains)} strains</span></div>'
        f'<div class="tile"><b>{fmt(stock_cited)}</b><span>papers citing one of the strains by MMRRC number, RRID or equivalent repository number</span></div>'
        f'<div class="tile"><b>{100 * named_cited / named:.0f}%</b><span>of {fmt(named)} full-text papers naming a model also identify the strain</span></div>'
        f'<div class="tile"><b>{no_mp} of {len(strains)}</b><span>strains have no Mammalian Phenotype terms in the catalog</span></div>'
        "</div>",
    ]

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
                    "tip": f'{m.label}: {fmt(ident["citing_a_stock"])} of {fmt(ident["named_in_pmc_body"])} full-text papers naming the model cite an MMRRC number',
                }
            )
    rows.sort(key=lambda r: -r["value"])
    if rows:
        blocks.append(
            figure(
                "Strain Identification Rate by Model",
                "Share of full-text papers in PMC naming the model that give an MMRRC number, RRID or another repository's number for the strain. Models with at least 30 such papers.",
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
        chart = charts.stacked_columns(xs, series, values, y_title="Papers citing a strain, per year", width=470, height=250)
        table = charts.data_table(["Year"] + [s[1] for s in series], [[str(y)] + [values[y].get(k, 0) for k, _, _ in series] for y in xs])
        partial = f" {last} is incomplete." if last > ctx.last_full_year else ""
        blocks.append(
            figure(
                "Strain Citations Over Time",
                f"Papers citing any of the 20 strains, by the most specific identifier they give.{partial}",
                charts.legend([(s[1], s[2]) for s in series]) + chart,
                table,
            )
        )
    out.append(
        '<div class="block"><h2>Strain Traceability</h2>'
        "<p>A strain is a gene's allele on a genetic background. Most papers name the allele and leave out the strain, so the "
        "background and the repository cannot be recovered from the text. Only an MMRRC number or RRID ties a result to one strain.</p>"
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
        '<div class="block"><h2>Sources of Evidence by Model</h2>'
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
    tabs, panels = [], []
    for entry, pairs in by_entry.items():
        idx = ctx.dismech.get(entry)
        if not idx:
            continue
        n = len(tabs)
        name = idx["name"].replace("_", " ")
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
        tabs.append(
            f'<button type="button" role="tab" class="chip filter" id="dz-tab-{n}" aria-controls="dz-panel-{n}" '
            f'aria-selected="{"true" if n == 0 else "false"}" aria-pressed="{"true" if n == 0 else "false"}" tabindex="{0 if n == 0 else -1}">'
            f'{h(name)} <span class="n">{len(pairs)}</span></button>'
        )
        panels.append(
            f'<div role="tabpanel" id="dz-panel-{n}" aria-labelledby="dz-tab-{n}"{" hidden" if n else ""}>'
            f'<p class="small">Rows are the mechanism nodes of the <a href="{h(idx["page"])}">dismech entry for {h(name)}</a>; '
            f"columns are the curated models of it ({len(pairs)})."
            + (f" {skipped} nodes that no curated model assesses are left out." if skipped else "")
            + f'</p><div class="scroll"><table class="matrix"><thead><tr><th>Human mechanism node</th>{head}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div></div>'
        )
    if tabs:
        out.append(
            '<div class="block"><h2>Disease Mechanism Coverage</h2>'
            "<p>For each human disease with a curated model, which of its mechanisms each model reproduces. Hover a mark for "
            "the caveat. This is the view a researcher choosing between strains needs.</p>"
            f'<div class="figure dz-tabs"><div class="chips" role="tablist" aria-label="Human disease">{"".join(tabs)}</div>'
            f'<div class="chips">{key}</div>{"".join(panels)}</div></div>'
        )

    out.append("</section>")
    return "".join(out)


# --------------------------------------------------------------------- models


def glossary(ctx: Context) -> str:
    """The terms the site uses, with every strain type and how many of the strains have it."""
    counts = Counter(s.strain_type for m in ctx.models for s in m.strains)
    rows = "".join(
        f"<tr><td>{strain_type_chip(Strain(0, '', '', strain_type=k))}</td><td>{h(d)}</td>"
        f'<td class="num">{fmt(counts.get(k, 0))}</td></tr>'
        for k, d in STRAIN_TYPES.items()
    )
    return (
        '<div class="block"><h2>Glossary</h2><dl class="glossary">'
        "<dt>Strain</dt><dd>A gene's allele on one genetic background. Gene, allele and background together are the "
        "natural key: the same allele on another background is another strain. Each MMRRC strain has one MMRRC number "
        "(for example <code>MMRRC:034848-JAX</code>) and one RRID. This site uses “strain” for nothing else.</dd>"
        "<dt>Strain type</dt><dd>How the strain's background was made, read from its designation in MGI/JAX nomenclature "
        "(<code>B6.Cg-</code> congenic, <code>B6;SJL-</code> a cross, <code>STOCK</code> a stock).</dd>"
        "<dt>Model</dt><dd>An allele or allele set under its common name, such as 5XFAD. A model can be distributed as "
        "several strains; most papers name the model without saying which strain they used.</dd>"
        "<dt>MGI genotype</dt><dd>The allele pairs on a stated background that MGI attaches phenotype annotations to. "
        "It is matched to a model's strains by its alleles, then by its background.</dd>"
        "<dt>StrainPheno</dt><dd>This site's literature curation: phenotypes and mechanisms drafted by an AI agent from "
        "abstracts, each with a quote checked against its source. Not expert-reviewed.</dd></dl>"
        '<div class="figure"><h3>Strain types</h3><table><thead><tr><th>Type</th><th>Definition</th>'
        f'<th class="num">Strains here</th></tr></thead><tbody>{rows}</tbody></table></div></div>'
    )


def models_view(ctx: Context) -> str:
    """Search and browse every model: one row each, filterable and sortable."""
    rows = []
    types: Counter = Counter()
    for m in sorted(ctx.models, key=lambda m: m.label.lower()):
        card = ctx.cards.get(m.id)
        st = ctx.stats.get(m.id, {})
        stocks = [g for g in ctx.genotypes.get(m.id, []) if g["source"] == "MMRRC"]
        allele_ids = sorted({a for g in stocks for a in g["model_alleles"]} | set(m.mgi_alleles))
        alleles = [ctx.symbols.get(a, a) for a in allele_ids]
        ann = ctx.annotations.get(m.id, [])
        mmrrc_n = len({r["phenotype_id"] for r in ann if r["source"] == "MMRRC"})
        mgi_n = len({r["phenotype_id"] for r in ann if r["source"] == "MGI" and r["alignment"] in annotations.ALIGNED})
        papers = st.get("papers_total")
        cited = sum(st.get("stock", {}).get(str(s.mmrrc_id), {}).get("papers", 0) for s in m.strains)
        types[m.model_type] += 1
        search = " ".join(
            [m.label, m.id, m.disease_area, MODEL_TYPE[m.model_type], *m.aliases, *alleles, *allele_ids]
            + [x for s in m.strains for x in (s.stock_id, s.curie, s.rrid, s.label, s.background, strain_type_label(s.strain_type))]
        ).lower()
        if card:
            c = ctx.validation[m.id]["counts"]
            problems = len(ctx.validation[m.id]["errors"])
            tip = (
                f'{c["mechanisms"]} mechanisms, {c["phenotypes"]} phenotypes, {c["causal_edges"]} causal links, '
                f'{c["human_alignment_links"]} human-disease links, {c["modifiers"]} modifiers, {c["catalog_suggestions"]} catalog suggestions; '
                f'{c["evidence_items"]} quotes from {c["distinct_references"]} papers. '
                + ("All validation checks pass." if not problems else f"{problems} validation problems.")
                + " AI draft, not expert-reviewed."
            )
            curation = f'<span class="chip draft" data-tip="{h(tip)}">StrainPheno</span><span class="sub">{c["mechanisms"]} mech · {c["phenotypes"]} phen</span>'
        else:
            curation = '<span class="dim small">not yet</span>'
        rows.append(
            f'<tr data-search="{h(search)}" data-curated="{"yes" if card else "no"}" data-type="{h(m.model_type)}">'
            f'<td data-sort="{h(m.label.lower())}"><a href="#{view_id(m.id)}"><b>{h(m.label)}</b></a>'
            + (f'<span class="sub">{h(", ".join(m.aliases[:3]))}</span>' if m.aliases else "")
            + (f'<span class="sub mono">{h(" · ".join(alleles))}</span>' if alleles else "")
            + f'</td><td data-sort="{h(m.disease_area.lower())}">{h(m.disease_area)}<span class="sub">{h(MODEL_TYPE[m.model_type])}</span></td>'
            f'<td data-sort="{h(m.strains[0].stock_id)}">'
            + "".join(
                f'<div class="mono small">{h(s.stock_id)} <span class="stype-tag" data-tip="{h(STRAIN_TYPES.get(s.strain_type, ""))}">'
                f'{h(strain_type_label(s.strain_type))}</span></div>'
                for s in m.strains
            )
            + f'</td><td class="num" data-sort="{m.orders_3y}">{fmt(m.orders_3y)}</td>'
            f'<td class="num" data-sort="{papers or 0}">{fmt(papers) if papers is not None else "–"}'
            f'<span class="sub">{fmt(cited)} cite a strain</span></td>'
            f'<td class="num" data-sort="{mmrrc_n}">{fmt(mmrrc_n)}</td><td class="num" data-sort="{mgi_n}">{fmt(mgi_n)}</td>'
            f'<td data-sort="{"0" if card else "1"}">{curation}</td></tr>'
        )
    n = len(ctx.models)
    curated_n = sum(m.id in ctx.cards for m in ctx.models)
    buttons = [
        ("curation", "all", f"All models <span class=\"n\">{n}</span>"),
        ("curation", "yes", f"StrainPheno <span class=\"n\">{curated_n}</span>"),
        ("curation", "no", f"Not yet curated <span class=\"n\">{n - curated_n}</span>"),
    ]
    type_buttons = [("type", "all", "All types")] + [
        ("type", t, f'{h(MODEL_TYPE[t])} <span class="n">{types[t]}</span>') for t in MODEL_TYPE if types[t]
    ]

    def group(items: list[tuple[str, str, str]], label: str) -> str:
        return f'<div class="chips" role="group" aria-label="{label}">' + "".join(
            f'<button type="button" class="chip filter" data-group="{g}" data-value="{v}" aria-pressed="{"true" if v == "all" else "false"}">{text}</button>'
            for g, v, text in items
        ) + "</div>"

    head = [("Model", ""), ("Disease area", ""), ("MMRRC strains", ""), ("Orders, 3 years", "num"), ("Papers", "num"),
            ("MP terms, MMRRC", "num"), ("MP terms, MGI", "num"), ("Curation", "")]  # fmt: skip
    return (
        '<section class="view" id="view-models">'
        '<div class="block"><span class="eyebrow">Browse</span><h1>Models</h1>'
        f"<p class=\"lede\">{n} mouse models behind the 20 most-ordered MMRRC strains. Search by name, alias, allele, gene, "
        "MMRRC number, RRID or disease, or filter by curation and model type. Select a column heading to sort.</p>"
        "<p class=\"small dim\">Curations are AI drafts: written by an agent from a bounded evidence pack, then machine-checked, with every "
        "quote verified word for word against the cited abstract. None has been reviewed by a domain expert. Hover “StrainPheno” for the counts.</p></div>"
        '<div class="figure modelbrowse"><h3>All models</h3>'
        '<input type="search" class="model-search" placeholder="Search models, alleles, strains, diseases…" aria-label="Search models">'
        + group(buttons, "Filter by curation") + group(type_buttons, "Filter by model type")
        + '<table class="model-table"><colgroup><col class="c-model"><col><col class="c-stock"><col class="c-n"><col class="c-n">'
        '<col class="c-n"><col class="c-n"><col class="c-cur"></colgroup><thead><tr>'
        + "".join(f'<th class="sortable {cls}" tabindex="0" aria-sort="none">{h(t)}</th>' for t, cls in head)
        + f'</tr></thead><tbody>{"".join(rows)}</tbody></table>'
        f'<p class="dim count" aria-live="polite">Showing all {n} models.</p></div></section>'
    )


# -------------------------------------------------------------------- methods


def methods_view(ctx: Context) -> str:
    models = [m for m in ctx.models if m.id in ctx.stats]
    n_specs, n_reports = len(research.spec_slugs()), len(research.reports())
    ver = Counter()
    rows = []
    for m in models:
        for s in m.strains:
            v = ctx.stats[m.id]["stock_verification"][str(s.mmrrc_id)]
            ver.update(v)
            eq = ", ".join(f'{e["repository"]} {e["number"]}' for e in s.equivalent_strains) or "–"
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
        '<div class="block"><span class="eyebrow">Methods</span><h1>How the corpus and the curation were built</h1>'
        f'<p class="lede">Two stages. The first finds and grades every paper tied to a strain; it is fully programmatic. '
        "The second curates a bounded selection of those papers into a structured account of the model; an AI agent writes it and a validator checks it.</p></div>",
        glossary(ctx),
        '<div class="block"><h2>Stage 1: find the papers</h2><ol class="steps">'
        "<li><div><h3>Snapshot the catalog</h3><p>Each strain's MMRRC Strain Detail Sheet and its row in the bulk catalog file give the strain name, "
        "RRID, allele identifiers, other repositories' numbers for the same strain, listed references, phenotype terms and the GQC summary.</p></div></li>"
        "<li><div><h3>Collect the existing phenotype annotations</h3><p>The Mammalian Phenotype terms in the catalog, and the terms MGI curators "
        "have annotated to every genotype carrying the model's alleles (from the files MGI submits to the Alliance of Genome Resources), are stored "
        "side by side with their dates. Each term is placed in its top-level MP systems using the ontology, so the sources can be compared by system "
        "and matched as broader or narrower as well as exactly.</p></div></li>"
        "<li><div><h3>Search five ways</h3><p>(a) References listed in the catalog. (b) Strain identifiers in the full text of PubMed Central: "
        "the MMRRC number, the RRID, and the equivalent number at another repository. (c) References MGI curators have attached to the allele. "
        "(d) The model's name in PubMed titles and abstracts. (e) The model's name in PMC full text.</p></div></li>"
        f"<li><div><h3>Verify MMRRC numbers in context</h3><p>A bare number such as <code>034848</code> can be a grant or a catalog number for something else. "
        f"Each candidate's full text is downloaded and the number is accepted only inside an RRID or next to the repository's name or the model's name. "
        f"Across all strains, {fmt(ver['candidates'])} candidates were checked: {fmt(ver['verified'])} confirmed, {fmt(ver['rejected'])} rejected "
        f"({precision:.0f}% of those that could be read), and {fmt(ver['strict_unverifiable'] + ver['loose_unverifiable'])} could not be downloaded "
        "(kept only when the search itself required the repository name).</p></div></li>"
        "<li><div><h3>Grade each paper once</h3><p>A paper found several ways is placed in the most specific group: cites the strain, curated by MGI, "
        f"named in title or abstract, named only in full text. {fmt(total)} papers across {len(models)} models.</p></div></li>"
        "</ol></div>",
        '<div class="block"><h3>MMRRC-number verification, strain by strain</h3><div class="figure"><div class="scroll"><table><thead><tr><th>Strain</th>'
        '<th>Equivalent strain</th><th class="num">Candidates</th><th class="num">Confirmed</th><th class="num">Rejected</th>'
        '<th class="num">Unreadable, kept</th><th class="num">Unreadable, dropped</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div></div></div>',
        '<div class="block"><h2>Stage 2: from papers to a curated model</h2><ol class="steps">'
        "<li><div><h3>Build an evidence pack</h3><p>About 120 abstracts per model, chosen by recorded rules: catalog references, the most cited papers "
        "naming the model in the title, characterisation papers, papers citing each strain, papers about what changes the phenotype "
        "(background, sex, age, transgene behaviour, passenger variants, environment), recent work, and a spread of topics.</p></div></li>"
        "<li><div><h3>Curate</h3><p>An AI agent reads the pack and writes the curation to a fixed data model: genetic components, mechanism nodes with causal "
        "links, phenotypes with Mammalian Phenotype terms, links to the human disease's mechanism nodes in dismech, modifiers, and suggestions for the catalog. "
        "Every statement carries a quote and a PMID.</p></div></li>"
        "<li><div><h3>Validate</h3><p>Four checks, none of which trusts the agent: the curation matches the schema; every quote occurs word for word in the "
        "cited abstract; every ontology identifier exists and carries the stated label; every link points at a node that exists, in the curation or in dismech.</p></div></li>"
        "</ol></div>",
        '<div class="block"><h2>Stage 3: past the abstracts</h2>'
        "<p>The limit of a curation is the limit of its pack: an abstract rarely gives the age, the sex, the background, the cohort size or the thing "
        "looked for and not found. <code>strainmech prompt &lt;strain&gt;</code> renders a deep-research prompt that asks for those, about one "
        "<em>strain</em> rather than one model, and asks first which publications are about that strain rather than about a sibling line sharing its "
        "name. It carries the counts above into the prompt, so a run starts from what the harvest already established and is asked to go beyond it. "
        f"{n_specs} strain{'s have' if n_specs != 1 else ' has'} a prompt today, and "
        f"{n_reports} report{'s' if n_reports != 1 else ''} "
        f"{'sit' if n_reports != 1 else 'sits'} in <code>research/</code>. "
        "Foxp3-DTR is the curation built from one, and it is the reason a phenotype on this site can now "
        "carry what has to be done to the animal before it is seen.</p></div>",
        '<div class="block"><h2>What this does not do</h2>'
        "<p>Cards are curated from abstracts, so detail found only in full text is missing, and silence in a curation is not evidence of absence. "
        "Name searches depend on a hand-kept list of aliases per model; names shared with other alleles (for example <code>Ifnar1-/-</code>) are counted but not harvested, "
        "so those models rest on strain citations and MGI curation alone. Full-text search covers only PubMed Central. "
        "Validation shows that a curation is traceable to its sources. Whether it is right, and what it leaves out, is for someone who works with the strain to judge.</p></div>",
        '<div class="block"><h2>Run it</h2><pre>'
        "strainmech catalog            # snapshot the MMRRC records\n"
        "strainmech harvest            # build the corpus for every model\n"
        "strainmech stats              # statistics per model and overall\n"
        "strainmech pack 5xfad         # evidence pack for one model\n"
        "strainmech prompt             # strain research prompts; name one to print it\n"
        "strainmech validate           # check the curations in kb/models/\n"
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
        f"**{fmt(cited)}** papers that cite one of the strains by MMRRC number and **{fmt(total)}** papers tied to the "
        f"{len(models)} models in some way (harvested {ctx.harvested}).",
        f"- Of {fmt(named)} full-text papers that name a model, **{100 * named_cited / max(named, 1):.0f}%** also give an "
        "MMRRC number or RRID. For the rest, the strain and background cannot be recovered from the text.",
        f"- {no_mp} of {len(strains)} strains have no Mammalian Phenotype terms in the catalog.",
        f"- MMRRC-number verification read {fmt(checked)} full texts and rejected {fmt(ver['rejected'])} "
        f"({100 * ver['rejected'] / max(checked, 1):.0f}%) where the number was not an MMRRC number.",
        "",
        "| Strain | Orders, 3 y | Catalog refs | Catalog MP terms | Papers citing the strain | Papers, model |",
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
    views = [overview_view(ctx), models_view(ctx), methods_view(ctx)] + [model_view(m, ctx) for m in ctx.models]
    title = "MMRRC Strain Evidence Atlas"
    description = (
        "A report on the 20 most-ordered MMRRC mouse strains that compares each catalog record with the published literature. "
        "It shows how many papers cite each strain, how the papers are tied to a strain, and prototype mechanism cards with quoted evidence, "
        "causal graphs and links to human disease mechanisms. Readers browse an overview, a searchable list of models, a methods page and one page per model."
    )
    html = (
        "<!DOCTYPE html>\n"
        f'<html lang="en"><head><meta charset="utf-8"><title>{title}</title>'
        f'<meta name="claude:search" content="{h(description)}">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link href="https://fonts.googleapis.com/css2?family=Courier+Prime&family=Poppins:wght@400;500;600&display=swap" rel="stylesheet">'
        f"<style>{(TEMPLATES / 'report.css').read_text()}</style></head><body>"
        '<header class="top">'
        f'<a class="brand" href="#overview">{title}<small>Catalog records against the literature · harvested {h(ctx.harvested)}</small></a>'
        '<nav class="views" aria-label="Sections of the site"><a href="#overview">Overview</a><a href="#models">Models</a>'
        '<a href="#methods">How it was built</a></nav>'
        '<input type="search" class="top-search" placeholder="Find a model…" aria-label="Find a model"></header>'
        '<div class="shell"><aside class="side"><nav class="toc" aria-label="On this page"></nav></aside>'
        f'<main>{"".join(views)}'
        f"<footer>Generated from PubMed, PubMed Central, MGI, the MMRRC catalog and dismech. Literature curation is AI-assisted and has not been expert-reviewed.</footer>"
        '</main></div><div id="tip" role="tooltip"></div><div id="tipcard" role="tooltip"></div>'
        f"<div hidden>{ctx.tips.templates()}</div>"
        f"<script>{(TEMPLATES / 'report.js').read_text()}</script></body></html>\n"
    )
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "index.html"
    path.write_text(html, encoding="utf-8")
    write_findings(ctx)
    print(f"report -> {path} ({len(html) / 1024:.0f} KB, {len(ctx.models)} models, {len(ctx.cards)} curated)")
    return path
