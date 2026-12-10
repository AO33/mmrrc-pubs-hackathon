"""Build the evidence pack a curator (human or AI agent) reads for one model.

A model's corpus can hold thousands of papers; nobody curates from all of
them. The pack is a ranked, bounded selection (120 abstracts by default)
chosen to cover what a mechanism card needs: the founding papers, the most
used characterisations, the papers resolved to a specific stock, the papers
about what changes the phenotype, and a spread across research topics.

Selection is rule-based and recorded: every paper in the pack lists the
reasons it was picked, so the selection can be audited and re-run.
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict

from . import annotations, harvest, ncbi, references
from .registry import DATA, Model
from .stats import CENTRAL, GENERIC_MESH

PACKS = DATA / "evidence_packs"

# What changes the phenotype: the questions a catalog reader asks before ordering.
MODIFIER_LEXICON = {
    "genetic background": r"genetic background|strain background|background strain|background[- ]dependent|"
    r"congenic|substrain|mixed background|modifier (gene|loc)|C57BL/6[JN]?\b.{0,60}\b(SJL|129|C3H|DBA|FVB)",
    "sex": r"sex differences?|sex[- ](specific|dependent|biased|linked)|sexual dimorphism|sexually dimorphic|"
    r"male and female|females? (mice )?(show|exhibit|display|had|have|were more)|in females but not|in males but not",
    "age / time course": r"age[- ]dependent|longitudinal|time[- ]course|natural history|progression with age|"
    r"as early as|age of onset|across the lifespan|life expectancy|survival",
    "transgene / allele behaviour": r"copy number|transgene (integration|insertion|array|silencing|copy|expression level)|"
    r"insertion site|integration site|maternal(ly)? inherit|paternal(ly)? inherit|parent[- ]of[- ]origin|"
    r"homozygo|hemizygous|gene dosage|genetic drift|germline (recombination|deletion)|"
    r"ectopic (recombination|expression)|off[- ]target|leaky|recombination efficiency|cre (activity|expression|specificity)",
    "passenger / linked variants": r"retinal degeneration|Pde6b|\brd1\b|passenger (mutation|gene|variant)|"
    r"flanking (gene|region)|\bNnt\b|Crb1|\brd8\b",
    "environment": r"microbiom|germ[- ]free|housing|enriched environment|high[- ]fat diet|specific pathogen",
}
CHARACTERISATION = (
    r"characteri[sz]ation|characteri[sz]e|phenotyp|comprehensive|systematic|"
    r"longitudinal|time[- ]course|natural history|validation|novel (mouse|model|transgenic)|generation of|"
    r"neuron loss|neurodegeneration|deficits"
)


def _recent_cut(prov: dict, years: int = 4) -> int:
    return int(prov["harvested"][:4]) - years


def _name_pattern(model: Model, catalog: dict[int, dict]) -> re.Pattern:
    """Matches the model's name in a title, tolerant of x/× and hyphenation."""
    names = set(model.aliases) | {g["phrase"] for g in model.guarded_aliases}
    names |= set(harvest.allele_spellings([catalog[s.mmrrc_id] for s in model.strains]))
    parts = ["[^0-9a-z]*".join(map(re.escape, ncbi.tokens(n))) for n in names if ncbi.tokens(n)]
    return re.compile("|".join(sorted(parts, key=len, reverse=True)) or r"(?!)", re.I)


def select(model: Model, catalog: dict[int, dict], size: int = 120) -> list[dict]:
    papers = harvest.read_papers(model.id)
    abstracts = harvest.read_abstracts(model.id)
    prov = json.loads((harvest.corpus_dir(model.id) / "harvest.json").read_text())
    central = [p for p in papers if set(p["channels"]) & CENTRAL and abstracts.get(p["key"], {}).get("abstract")]
    name = _name_pattern(model, catalog)
    # Papers that name the model in their title are about the model; rank them first.
    by_cites = sorted(central, key=lambda p: -p["cited_in_pmc"])
    about = [p for p in by_cites if name.search(p["title"])]
    reasons: dict[str, list[str]] = defaultdict(list)
    order: list[str] = []

    def take(candidates, reason: str, n: int) -> None:
        added = 0
        for p in candidates:
            if added >= n:
                break
            if reason not in reasons[p["key"]]:
                if p["key"] not in order:
                    order.append(p["key"])
                    added += 1
                reasons[p["key"]].append(reason)

    def text(p) -> str:
        return f"{p['title']} {abstracts[p['key']]['abstract']}"

    take([p for p in central if "catalog" in p["channels"]], "listed in the MMRRC catalog", 99)
    take(about, "most cited paper naming the model in its title", 14)
    take(by_cites, "most cited", 10)
    take(
        [p for p in about if re.search(CHARACTERISATION, p["title"], re.I) and not p["is_review"]],
        "characterisation of the model",
        16,
    )
    take([p for p in about if p["is_review"]] + [p for p in by_cites if p["is_review"]], "review", 6)
    for strain in model.strains:
        cited = [p for p in by_cites if str(strain.mmrrc_id) in p["stock_citations"]]
        take([p for p in cited if name.search(p["title"])] + cited, f"cites stock {strain.stock_id}", 8)
    for topic, pattern in MODIFIER_LEXICON.items():
        rx = re.compile(pattern, re.I)
        in_title = [p for p in by_cites if rx.search(p["title"])]
        in_text = [p for p in about if rx.search(text(p))] + [p for p in by_cites if rx.search(text(p))]
        take(in_title + in_text, f"modifier: {topic}", 8)
    recent = [p for p in by_cites if p["year"].isdigit() and int(p["year"]) >= _recent_cut(prov)]
    take([p for p in recent if name.search(p["title"])] + recent, "recent and cited", 10)
    mesh = Counter(m for p in central for m in set(p["mesh_major"]) if m not in GENERIC_MESH)
    for term, _ in mesh.most_common(12):
        take([p for p in by_cites if term in p["mesh_major"]], f"topic: {term}", 2)
    take(about + by_cites, "most cited", size)  # fill any remaining room

    index = {p["key"]: p for p in central}
    out = []
    for key in order[:size]:
        p = dict(index[key])
        p["abstract"] = abstracts[key]["abstract"]
        p["reasons"] = reasons[key]
        out.append(p)
    return out


def build(model: Model, catalog: dict[int, dict], size: int = 120) -> str:
    selection = select(model, catalog, size=size)
    # Cache the exact PubMed text for every paper in the pack, for snippet checks.
    references.cache_pubmed(ncbi.pubmed_records([p["pmid"] for p in selection if p["pmid"]]))
    PACKS.mkdir(parents=True, exist_ok=True)
    prov = json.loads((harvest.corpus_dir(model.id) / "harvest.json").read_text())

    lines = [
        f"# Evidence pack: {model.label}",
        "",
        f"Model id `{model.id}` · literature harvested {prov['harvested']} · "
        f"{prov['papers_total']:,} papers in the corpus · {len(selection)} abstracts selected below.",
        "",
        "Quote abstracts exactly as printed here. Cite as `PMID:<n>`; catalog text as `MMRRC:<stock id>`.",
        "",
        "## 1. What the MMRRC catalog says today",
        "",
    ]
    for strain in model.strains:
        record = catalog[strain.mmrrc_id]
        reference = references.cache_catalog(record)
        mp = annotations.catalog_mp_terms(record)
        lines += [
            f"### {reference} — {record['strain_name']}",
            "",
            f"- RRID: `{record['rrid']}` · background: {strain.background} · orders (3 years): {strain.orders_3y}",
            f"- Equivalent strains: {', '.join(s['repository'] + ':' + s['number'] for s in strain.equivalent_strains) or 'none listed'}",
            f"- MGI alleles on the page: {', '.join(record['mgi_alleles_on_page']) or 'none'}",
            f"- Research applications listed: {', '.join(record.get('research_applications') or []) or 'none'}",
            f"- Mammalian Phenotype terms listed: {len(mp)}"
            + (" — " + "; ".join(f"{t['label']} ({t['id']})" for t in mp[:40]) if mp else ""),
            f"- References listed: {', '.join('PMID:' + p for p in record.get('catalog_pmids', [])) or 'none'}",
            f"- GQC report: {record.get('gqc_report_url') or 'n/a'}",
            "",
        ]
        for title, key in references.CATALOG_SECTIONS:
            if record.get(key):
                lines += [f"**{title}.** {record[key]}", ""]
    if model.dismech_entries:
        lines += ["## 2. Human disease mechanism nodes in dismech (alignment targets)", ""]
        for entry in model.dismech_entries:
            path = DATA / "dismech_index" / f"{entry}.json"
            if not path.exists():
                continue
            idx = json.loads(path.read_text())
            lines += [f"### `{entry}` — {idx['name']} ({(idx.get('disease_term') or {}).get('id', '')})", ""]
            for node in idx["pathophysiology"]:
                lines.append(f"- **{node['name']}** — {node['description'][:260]}")
            lines.append("")
    lines += ["## 3. Selected abstracts", ""]
    for i, p in enumerate(selection, 1):
        stock = ", ".join(f"{k} ({v})" for k, v in p["stock_citations"].items())
        lines += [
            f"### [{i}] PMID:{p['pmid']} — {p['title']}",
            "",
            f"{p['authors']} · *{p['journal']}* {p['year']} · cited in PMC: {p['cited_in_pmc']} · "
            f"tier: {p['tier']}" + (f" · stock cited: {stock}" if stock else ""),
            "",
            f"Selected because: {'; '.join(p['reasons'])}",
            "",
            p["abstract"],
            "",
        ]
    path = PACKS / f"{model.id}.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    manifest = [
        {"pmid": p["pmid"], "year": p["year"], "tier": p["tier"], "cited_in_pmc": p["cited_in_pmc"], "reasons": p["reasons"]}
        for p in selection
    ]
    (PACKS / f"{model.id}.selection.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return str(path)
