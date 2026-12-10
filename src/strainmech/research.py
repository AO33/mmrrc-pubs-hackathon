"""Render the deep-research prompt that mines one strain's literature.

An evidence pack (``strainmech pack``) hands a curator about 120 abstracts and
asks for a card. This prompt asks a different question of a different worker: it
sends a deep-research provider at the whole literature of one *strain*, starting
from the question the pack cannot answer from abstracts — which publications are
about this strain rather than about a sibling line sharing its name — and comes
back with the ages, sexes, backgrounds and negative results that a card needs and
that abstracts under-report.

The prompt is ``templates/strain_research.md``. Its variables come from three
places, kept apart so that each is checkable:

``HAND_WRITTEN``
    The curator's judgement, in ``templates/strain_research/<slug>.yaml``: which
    sub-lines the strain is confused with, which background confounds bear on its
    readouts, which curated mechanism nodes are worth testing against, and what
    the strain cannot show. Nothing in this repository can derive these.

``DERIVED``
    Read from what the pipeline already has. ``config/strains.yaml`` and the
    catalog snapshot give the strain's identifiers, nomenclature and holding
    centre; ``data/corpus/`` gives ``harvest_findings``, the counts this
    repository's own harvest found for that strain. A spec that restated any of
    them could disagree with the run's own evidence, so a spec cannot set them.

``GENERATED``
    ``link_slot_definitions``: dismech's definition of the model-to-mechanism
    link, slot by slot, in dismech's words. Written by
    ``scripts/build_dismech_index.py`` from dismech's own emitter and committed
    under ``data/dismech_schema/``, so this prompt and the dismech prompts
    describe the same object the same way.

A spec that names a ``model`` and no ``strain`` asks the other question: not what
one strain shows, but what the allele set shows on every background it has been
studied on. It renders ``templates/genotype_research.md``, in which the
background is the variable rather than the thing held fixed, and its derived
values describe every strain of the model instead of one.

Rendering is plain ``{name}`` substitution and refuses to leave a placeholder
behind, because a provider handed a template with ``{candidate_nodes}`` still in
it costs a run and returns something that looks like a report.
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

import yaml

from .registry import DATA, ROOT, Model, Strain, get_model

TEMPLATE = ROOT / "templates" / "strain_research.md"
GENOTYPE_TEMPLATE = ROOT / "templates" / "genotype_research.md"
SPECS = ROOT / "templates" / "strain_research"
LINK_DEFINITIONS = DATA / "dismech_schema" / "link_slot_definitions.md"

# The template is plain text with {name} placeholders, not a Jinja template.
PLACEHOLDER = re.compile(r"\{([a-z_]+)\}")

# Blocks a spec can drop, written in the template as
# ``<!-- scope:curation -->`` ... ``<!-- /scope -->``. A comment, so the
# template still reads as markdown with every block in place.
SCOPES = ("curation", "intervention")
SCOPE_SPAN = re.compile(
    r"[ \t]*<!-- scope:(?P<name>[a-z_]+) -->\n(?P<body>.*?)[ \t]*<!-- /scope -->\n",
    re.DOTALL,
)
SCOPE_BLOCK = re.compile(r"<!-- scope:([a-z_]+) -->")
# The optional spec key that drops each scope, and the one value it takes.
SCOPE_KEYS = {
    "focus": ("background_contrast", "curation"),
    "intervention": ("none", "intervention"),
}

HAND_WRITTEN = (
    "common_name",
    "allele_notes",
    "anchors_to_avoid",
    "intervention_required",
    "background_and_confounds",
    "dismech_target",
    "candidate_nodes",
    "does_not_model",
)
DERIVED = (
    "stock_id",
    "rrid",
    "equivalent_numbers",
    "strain_nomenclature",
    "holding_centre",
    "mmrrc_url",
    "harvest_findings",
)
# What the genotype-level prompt derives instead: no single strain, so no single
# nomenclature, centre or URL, but the alleles and every strain that carries them.
GENOTYPE_DERIVED = (
    "genotype",
    "distributed_strains",
    "harvest_findings",
)
GENERATED = ("link_slot_definitions",)
# `strain` is deliberately not here: a spec without one is a genotype-level spec.
REQUIRED = ("model", "entry", *HAND_WRITTEN)

CATALOGUE = "https://www.mmrrc.org/catalog/sds.php?mmrrc_id={}"

# The holding centres, spelled out. The catalog gives only the suffix, and a
# prompt that says "UNC" invites a run to guess at which UNC.
CENTRES = {
    "JAX": "The Jackson Laboratory (JAX)",
    "UNC": "University of North Carolina at Chapel Hill (UNC)",
    "MU": "University of Missouri (MU)",
    "UCD": "University of California, Davis (UCD)",
}

# How a strain citation was recognised in full text, worst evidence last. The
# wording is the prompt's, not the harvester's: a run is being told what kind of
# sentence each count rests on.
CITATION_KINDS = {
    "rrid": "an RRID",
    "repository_id": "an MMRRC MMRRC number in a strain context",
    "vendor_number": "the equivalent MMRRC number at the originating repository",
    "unverified_strict": "a bare number that could not be confirmed as a MMRRC number",
}


def _plural(count: int, singular: str, plural: str | None = None) -> str:
    """``3 papers``, ``1 paper`` — a strain with one citation is the common case."""
    return f"{count:,} {singular if count == 1 else (plural or singular + 's')}"


def spec_slugs() -> list[str]:
    return sorted(p.stem for p in SPECS.glob("*.yaml"))


def reports() -> list[Path]:
    """The reports a run has written to ``research/``.

    A run leaves the report, a citations file and a log beside each other, all
    named from the report, so match the report and drop what sits next to it.
    """
    out = (ROOT / "research").glob("*-deep-research-*.md")
    return sorted(p for p in out if not p.name.endswith(".citations.md"))


def load_spec(slug: str) -> dict:
    """Load one strain spec, insisting on every variable the template needs."""
    path = SPECS / f"{slug}.yaml"
    if not path.is_file():
        available = ", ".join(spec_slugs()) or "none"
        raise SystemExit(f"no strain spec {slug!r}. Available: {available}")
    spec = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    missing = [k for k in REQUIRED if not spec.get(k)]
    if missing:
        raise SystemExit(f"{path} is missing: {', '.join(missing)}")
    overridden = [k for k in sorted({*DERIVED, *GENOTYPE_DERIVED, *GENERATED}) if k in spec]
    if overridden:
        raise SystemExit(
            f"{path} sets {', '.join(overridden)}, which is derived from the "
            "catalog snapshot, the harvest or dismech and cannot be overridden"
        )
    return spec


def is_genotype_level(spec: dict) -> bool:
    """A spec with no ``strain`` is about the allele set on every background."""
    return not spec.get("strain")


def template_for(spec: dict) -> Path:
    return GENOTYPE_TEMPLATE if is_genotype_level(spec) else TEMPLATE


def resolve_strain(spec: dict) -> tuple[Model, Strain]:
    """The model and the one strain a spec is about, from config/strains.yaml."""
    model = get_model(str(spec["model"]))
    if is_genotype_level(spec):
        raise SystemExit(f"the spec for model {model.id!r} names no strain: it is genotype-level")
    wanted = str(spec["strain"])
    for strain in model.strains:
        if wanted in (strain.curie, strain.stock_id, str(strain.mmrrc_id)):
            return model, strain
    offered = ", ".join(s.curie for s in model.strains)
    raise SystemExit(f"strain {wanted!r} is not a strain of model {model.id!r}. Has: {offered}")


def equivalent_numbers(strain: Strain) -> str:
    """The same strain's stock numbers at other repositories, as a paper would cite them.

    Most papers that cite a JAX-held strain give the JAX number rather than the
    MMRRC one, so a run that knows only the MMRRC identifier misses them. The
    RRID is given for JAX, whose form the catalog itself uses; for any other
    repository only the number is, rather than a guessed RRID.
    """
    out = []
    for e in strain.equivalent_strains:
        text = f"{e['repository']}:{e['number']}"
        if e["repository"] == "JAX":
            text += f" (RRID:IMSR_JAX:{e['number']})"
        out.append(text)
    return ", ".join(out)


def mmrrc_url(strain: Strain) -> str:
    """The catalog page for a strain.

    The catalog keys on the bare number without its leading zeros or its
    holding-centre suffix, so the URL is composed from the number rather than
    stored; a pasted catalog URL is one more string that can point at another
    mouse and look right doing it.
    """
    return CATALOGUE.format(strain.mmrrc_id)


def _catalog_record(strain: Strain) -> dict:
    path = DATA / "catalog" / "snapshot.json"
    if not path.exists():
        raise SystemExit("no catalog snapshot yet: run `strainmech catalog` first")
    record = json.loads(path.read_text()).get(str(strain.mmrrc_id))
    if not record:
        raise SystemExit(f"{strain.curie} is not in the catalog snapshot: re-run `strainmech catalog`")
    return record


def _model_stats(model: Model) -> dict:
    path = DATA / "corpus" / model.id / "stats.json"
    if not path.exists():
        raise SystemExit(f"no statistics for {model.id}: run `strainmech harvest {model.id}` then `strainmech stats {model.id}`")
    return json.loads(path.read_text())


def _dismech_index(entry: str) -> dict:
    path = DATA / "dismech_index" / f"{entry}.json"
    if not path.exists():
        indexed = ", ".join(sorted(p.stem for p in (DATA / "dismech_index").glob("*.json")))
        raise SystemExit(
            f"dismech entry {entry!r} is not indexed. Indexed: {indexed}. "
            "Add it to `extra_dismech_entries` in config/strains.yaml and run "
            "scripts/build_dismech_index.py."
        )
    return json.loads(path.read_text())


def harvest_findings(model: Model, strain: Strain) -> str:
    """What this repository's own harvest found for this strain.

    The prompt's first section asks which publications are about this strain. The
    harvest has already answered part of that mechanically, by reading full text
    around each strain-number mention, and a run that is not told so will either
    repeat the work or contradict it. These counts are also a floor the run's own
    answer can be checked against: PubMed Central is the only full text searched,
    so a run reporting fewer strain-citing papers than this has missed some.
    """
    stats = _model_stats(model)
    record = _catalog_record(strain)
    sid = str(strain.mmrrc_id)
    citations = (stats.get("stock") or {}).get(sid) or {}
    by_kind = citations.get("by_kind") or {}

    found_as = (
        "; ".join(
            f"{count:,} by {CITATION_KINDS.get(kind, kind)}"
            for kind, count in sorted(by_kind.items(), key=lambda kv: -kv[1])
        )
        or "no citation found"
    )
    lines = [
        "### What this repository's harvest already found",
        "",
        "A programmatic harvest of this strain and this model ran on "
        f"{stats.get('harvested', 'an unrecorded date')}, searching PubMed by name, "
        "PubMed Central full text for the MMRRC number and for the RRID, and MGI's "
        "curated reference list for the allele. Its counts are a floor rather than an "
        "answer: full-text search reaches PubMed Central only, so a paper outside it "
        "that cites the strain was never seen. Take them as the starting point for "
        "section 1 and report what you find beyond them. Where your own count is "
        "lower, say which papers you excluded and why.",
        "",
        f"- **{_plural(citations.get('papers', 0), 'paper')} cite this strain** "
        f"({strain.curie}, {strain.rrid}), found as: {found_as}.",
        f"- **{stats.get('papers_total', 0):,} papers are tied to the model "
        f"{model.label} in some way** — by name, by MGI curation or by a strain "
        f"citation — published {stats.get('first_year', '?')}–{stats.get('last_year', '?')}.",
    ]

    siblings = [s for s in model.strains if str(s.mmrrc_id) != sid]
    for sibling in siblings:
        other = (stats.get("stock") or {}).get(str(sibling.mmrrc_id)) or {}
        lines.append(
            f"- The same allele is also distributed as a different strain, {sibling.curie} — "
            f"{sibling.label}, background {sibling.background or 'unstated'} — which "
            f"{_plural(other.get('papers', 0), 'paper')} cite. Papers citing that strain "
            "are not evidence about this one, and a paper citing neither is unplaced."
        )

    identifiability = stats.get("identifiability") or {}
    named = identifiability.get("named_in_pmc_body") or 0
    if named:
        citing = identifiability.get("citing_a_stock", 0)
        lines.append(
            f"- Of the {named:,} full-text papers that name this model, {citing:,} "
            f"({round(100 * citing / named)}%) give any MMRRC number or RRID at all. "
            "For the rest neither the strain nor the background can be recovered from "
            "the text, which is why section 1 comes first."
        )

    verification = (stats.get("stock_verification") or {}).get(sid) or {}
    if verification.get("candidates"):
        sentence = (
            "- Verification read the sentence around "
            f"{_plural(verification['candidates'], 'candidate mention')} of this "
            "strain's number in full text"
        )
        rejected, unresolved = verification.get("rejected", 0), verification.get("strict_unverifiable", 0)
        if rejected:
            sentence += (
                f", and rejected {rejected:,} where the number turned out to be a grant, "
                "an accession or a page rather than a strain"
            )
        if unresolved:
            sentence += f", leaving {unresolved:,} it could not resolve either way"
        lines.append(
            sentence + ". Do not count a bare number as a strain citation without "
            "reading its sentence."
        )

    loose = [a for a in stats.get("loose_alias_counts") or [] if a.get("pmc_body_hits")]
    if loose:
        counted = ", ".join(f"`{a['alias']}` ({a['pmc_body_hits']:,} full texts)" for a in loose[:4])
        lines.append(
            "- Names shared with other alleles of the same gene were counted but "
            f"deliberately not harvested: {counted}. Those counts are context, not this "
            "line's literature — a paper found only under one of those names has not "
            "been placed on this allele, let alone on this strain. If you use such a "
            "paper, say which allele it studied."
        )

    catalog_pmids = record.get("catalog_pmids") or []
    mp_terms = (record.get("bulk") or {}).get("mp_terms") or []
    lines += [
        f"- The catalog record itself lists {_plural(len(mp_terms), 'Mammalian Phenotype term')} "
        f"and {_plural(len(catalog_pmids), 'reference')}"
        + (" (" + ", ".join(f"PMID:{p}" for p in catalog_pmids) + ")" if catalog_pmids else "")
        + ". What the record is missing is part of what this report is for: section 4 "
        "is read by a catalog curator deciding what to add.",
        "",
        "A ranked selection of the abstracts behind these counts is in this repository "
        f"at `data/evidence_packs/{model.id}.md`, and every paper with the channel it "
        f"was found through is in `data/corpus/{model.id}/papers.tsv`. You are not "
        "limited to them: they are abstracts, and the ages, effect sizes, cohort sizes "
        "and negative results this report asks for mostly live in full text.",
    ]
    return "\n".join(lines)


def genotype(model: Model) -> str:
    """The alleles every strain of the model carries, as the catalog names them.

    Read from the catalog records rather than cut out of a strain name: the
    part of a designation before the hyphen is the background, but where that
    part ends is not something a string split gets right for every strain.
    """
    alleles: dict[str, dict] = {}
    for strain in model.strains:
        for allele in (_catalog_record(strain).get("bulk") or {}).get("alleles") or []:
            if allele.get("symbol"):
                alleles.setdefault(allele["symbol"], allele)
    if not alleles:
        raise SystemExit(f"the catalog snapshot lists no allele for any strain of {model.id}")
    parts = []
    for symbol, allele in alleles.items():
        detail = ", ".join(x for x in (allele.get("id"), allele.get("name")) if x)
        parts.append(f"`{symbol}`" + (f" ({detail})" if detail else ""))
    return "; ".join(parts)


def distributed_strains(model: Model) -> str:
    """Every strain of the model: one allele set, and the background that tells them apart."""
    lines = []
    for strain in model.strains:
        record = _catalog_record(strain)
        equivalents = equivalent_numbers(strain)
        lines.append(
            f"- **Stock number {strain.curie}** — `{record.get('strain_name') or strain.label}`\n"
            f"  - RRID: {strain.rrid}\n"
            f"  - Background: {strain.background or 'unstated'}\n"
            f"  - Holding centre: {CENTRES.get(strain.center, strain.center)}\n"
            + (f"  - Equivalent stock number: {equivalents}\n" if equivalents else "")
            + f"  - Catalogue record: {mmrrc_url(strain)}"
        )
    if len(model.strains) == 1:
        lines.append(
            "\nOnly one strain is distributed. Any other background in the literature "
            "is a strain made in a laboratory, and can be placed only by what the paper says."
        )
    return "\n".join(lines)


def papers_citing_several_stocks(model: Model) -> list[dict]:
    """Papers whose full text cites the stock numbers of more than one strain of the model.

    These are where a comparison of the same genotype on two backgrounds in one
    study is most likely to be, though a review or a methods list that names
    both strains is counted here too.
    """
    corpus = DATA / "corpus" / model.id
    contexts, papers = corpus / "strain_contexts.tsv", corpus / "papers.tsv"
    if not contexts.exists() or not papers.exists():
        return []
    stocks: dict[str, set[str]] = {}
    with contexts.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            stocks.setdefault(row["pmid"], set()).add(row["strain"])
    several = {pmid for pmid, cited in stocks.items() if len(cited) > 1}
    with papers.open(encoding="utf-8", newline="") as handle:
        rows = [row for row in csv.DictReader(handle, delimiter="\t") if row["pmid"] in several]
    return sorted(rows, key=lambda row: (row.get("year") or "", row["pmid"]))


def mgi_genotype_findings(model: Model) -> list[str]:
    """MGI's own genotype records for the model's alleles, as lines for the prompt.

    An MGI genotype is the allele pairs and the background of the mice in one
    paper, which is the MMRRC's definition of a strain reached from the other
    side: these records are the backgrounds a curator has already read out of
    the literature, each with the phenotype terms and the paper it was read
    from. They are a seed for the catalogue, not its extent — MGI curates a
    fraction of what is published.
    """
    from . import annotations

    if not (annotations.OUT / "genotypes.parquet").exists():
        return []
    store = annotations.load()
    genotypes = [
        g for g in store["genotypes"] if g["model_id"] == model.id and g["source"] == "MGI" and g["carries_all_model_alleles"]
    ]
    if not genotypes:
        return []
    terms: dict[str, set[str]] = {}
    papers: dict[str, set[str]] = {}
    for row in store["phenotype_annotations"]:
        if row["model_id"] == model.id and row["subject_type"] == "genotype":
            terms.setdefault(row["subject_id"], set()).add(row["phenotype_label"])
            papers.setdefault(row["subject_id"], set()).add(row["publication"])

    def line(g: dict, *, with_terms: bool) -> str:
        gid = g["genotype_id"]
        text = f"  - {gid} — background as MGI records it: `{g['background'] or 'unspecified'}`"
        if g.get("names_mmrrc_stock"):
            text += f" (the distributed strain {g['names_mmrrc_stock']})"
        others = list(g.get("other_allele_symbols") or [])
        if others:
            text += "; also carries " + ", ".join(f"`{s}`" for s in others)
        text += "; " + (", ".join(sorted(papers.get(gid, []))) or "no publication recorded")
        if with_terms and terms.get(gid):
            text += ". Annotated: " + "; ".join(sorted(terms[gid]))
        return text + "."

    alone = sorted((g for g in genotypes if not g["n_other_alleles"]), key=lambda g: g["genotype_id"])
    crossed = sorted((g for g in genotypes if g["n_other_alleles"]), key=lambda g: g["genotype_id"])
    lines = []
    if alone:
        lines.append(
            f"- **MGI has curated {_plural(len(alone), 'genotype record')} that carry this genotype "
            "and no other mutant allele.** Each is the background of the mice in one paper, with "
            "the Mammalian Phenotype terms a curator annotated from it. They are a seed for "
            "sections 1 and 4, not their extent: read each paper for the age, sex, zygosity and "
            "values the annotation does not carry, and expect most of the literature to be "
            "uncurated. \"involves:\" is MGI's wording for a mixed background whose proportions "
            "are not stated."
        )
        lines += [line(g, with_terms=True) for g in alone]
    if crossed:
        lines.append(
            f"- {_plural(len(crossed), 'further MGI genotype record')} carry this genotype together "
            "with another mutant allele. Those are crosses: a different genotype, for section 6."
        )
        lines += [line(g, with_terms=False) for g in crossed]
    return lines


def genotype_harvest_findings(model: Model) -> str:
    """What the harvest found for the model as a whole, strain by strain.

    The harvest is already organised by allele set, so the genotype-level prompt
    can be told how much of that literature is placed on a background by a stock
    citation, and how much names the model and nothing more.
    """
    stats = _model_stats(model)
    tiers = stats.get("tier_counts") or {}
    lines = [
        "### What this repository's harvest already found",
        "",
        f"A programmatic harvest of this model ran on {stats.get('harvested', 'an unrecorded date')}, "
        "searching PubMed by the model's names, PubMed Central full text for each "
        "strain's stock number and RRID, and MGI's curated reference list for the allele. "
        "It did not search for the allele symbol as text, and its full-text search "
        "reaches PubMed Central only, so its counts are a floor rather than an answer. "
        "Take them as the starting point for section 1 and report what you find beyond them.",
        "",
        f"- **{stats.get('papers_total', 0):,} papers are tied to {model.label}** — by "
        f"name, by MGI curation or by a stock citation — published "
        f"{stats.get('first_year', '?')}–{stats.get('last_year', '?')}.",
    ]
    for strain in model.strains:
        stock = (stats.get("stock") or {}).get(str(strain.mmrrc_id)) or {}
        lines.append(
            f"- **{_plural(stock.get('papers', 0), 'paper')} cite {strain.curie}**, the "
            f"strain on {strain.background or 'an unstated background'}. A stock citation is "
            "the only thing the harvest treats as identifying a paper's strain."
        )
    several = papers_citing_several_stocks(model)
    if several:
        lines.append(
            f"- **{_plural(len(several), 'paper')} cite the stock numbers of more than one of these strains.** "
            "Read these first: a study that used two strains of this genotype is "
            "among them, and so are reviews and methods lists that merely name both. "
            "Say which is which."
        )
        lines += [
            f"  - PMID:{row['pmid']} ({row.get('year') or 'undated'}) {row.get('title', '').strip()}"
            for row in several
        ]
    if tiers.get("mgi_curated"):
        lines.append(
            f"- {_plural(tiers['mgi_curated'], 'paper')} reached the corpus through MGI's "
            "curated list for the allele and through no stock citation. MGI ties a paper "
            "to the allele, not to a background."
        )
    lines += mgi_genotype_findings(model)
    mp_terms = sum(
        len((_catalog_record(strain).get("bulk") or {}).get("mp_terms") or []) for strain in model.strains
    )
    lines.append(
        f"- The MMRRC catalog records for these strains list {_plural(mp_terms, 'Mammalian Phenotype term')} "
        "between them. What the records are missing is part of what this report is for: section 4 "
        "is read by a catalog curator deciding what to add, and to which strain."
    )
    identifiability = stats.get("identifiability") or {}
    named = identifiability.get("named_in_pmc_body") or 0
    if named:
        citing = identifiability.get("citing_a_stock", 0)
        lines.append(
            f"- Of the {named:,} full-text papers that name this model, {citing:,} "
            f"({round(100 * citing / named)}%) give any stock number or RRID. The rest "
            "can be placed on a background only by what their methods say in words, "
            "which the harvest did not read. That is the placement work section 1 asks for."
        )
    loose = [a for a in stats.get("loose_alias_counts") or [] if a.get("pmc_body_hits")]
    if loose:
        counted = ", ".join(f"`{a['alias']}` ({a['pmc_body_hits']:,} full texts)" for a in loose[:4])
        lines.append(
            "- Names shared with other alleles of the same gene were counted but "
            f"deliberately not harvested: {counted}. A paper found only under one of "
            "those names has not been placed on this allele. If you use such a paper, "
            "say which allele it studied."
        )
    lines += [
        "",
        f"Every paper, with the channel it was found through and the stock numbers it cites, "
        f"is in this repository at `data/corpus/{model.id}/papers.tsv`; the sentence "
        f"around each stock citation is in `data/corpus/{model.id}/strain_contexts.tsv`; "
        f"and a ranked selection of abstracts is at `data/evidence_packs/{model.id}.md`. "
        "You are not limited to them: backgrounds, backcross generations, ages, cohort "
        "sizes and negative results mostly live in full-text methods.",
    ]
    return "\n".join(lines)


def genotype_variables(spec: dict) -> dict[str, str]:
    """Every template variable for a spec that names a model and no stock number."""
    model = get_model(str(spec["model"]))
    _dismech_index(str(spec["entry"]))  # fail here rather than after a provider call
    values = {k: str(spec[k]).rstrip() for k in HAND_WRITTEN}
    values["genotype"] = genotype(model)
    values["distributed_strains"] = distributed_strains(model)
    values["harvest_findings"] = genotype_harvest_findings(model)
    values["link_slot_definitions"] = link_slot_definitions()
    return values


def variables(spec: dict) -> dict[str, str]:
    """Every template variable for one spec, at the level the spec is written at."""
    if is_genotype_level(spec):
        return genotype_variables(spec)
    model, strain = resolve_strain(spec)
    _dismech_index(str(spec["entry"]))  # fail here rather than after a provider call
    record = _catalog_record(strain)
    values = {k: str(spec[k]).rstrip() for k in HAND_WRITTEN}
    values["stock_id"] = strain.curie
    values["rrid"] = strain.rrid
    values["equivalent_numbers"] = equivalent_numbers(strain) or "none listed in the catalog"
    values["strain_nomenclature"] = record.get("strain_name") or strain.label
    values["holding_centre"] = CENTRES.get(strain.center, strain.center)
    values["mmrrc_url"] = mmrrc_url(strain)
    values["harvest_findings"] = harvest_findings(model, strain)
    values["link_slot_definitions"] = link_slot_definitions()
    return values


def link_slot_definitions() -> str:
    if not LINK_DEFINITIONS.exists():
        raise SystemExit(
            f"{LINK_DEFINITIONS} not found. Run scripts/build_dismech_index.py "
            "against a dismech checkout."
        )
    return LINK_DEFINITIONS.read_text(encoding="utf-8").rstrip()


def active_scopes(spec: dict) -> set[str]:
    """Which optional blocks of the template this spec keeps.

    A run's cost is in the number of questions it is asked, not in the length
    of the text asking them, so the blocks worth dropping are the ones that
    send a provider after a literature that is not this report's subject. Two
    optional spec keys drop one each; both default to keeping the block, so a
    spec that sets neither renders the whole template as before.
    """
    scopes = set(SCOPES)
    for key, (value, scope) in SCOPE_KEYS.items():
        given = spec.get(key)
        if given is None:
            continue
        if str(given) != value:
            raise SystemExit(f"{key}: {given!r} is not a value this prompt knows. Use {value!r}, or leave the key out.")
        scopes.discard(scope)
    return scopes


def drop_scopes(text: str, keep: set[str]) -> str:
    """Remove the optional blocks not in ``keep``, and unwrap those that are.

    Runs before substitution, so a placeholder inside a dropped block goes with
    it rather than being reported as unsubstituted.
    """
    unknown = sorted(set(SCOPE_BLOCK.findall(text)) - set(SCOPES))
    if unknown:
        raise SystemExit(f"the template marks a block with an unknown scope: {', '.join(unknown)}")

    def replace(match: re.Match) -> str:
        return match.group("body") if match.group("name") in keep else ""

    text = SCOPE_SPAN.sub(replace, text)
    # Dropping a block leaves the blank line on each side of it, so collapse.
    return re.sub(r"\n{3,}", "\n\n", text)


def render(values: dict[str, str], template: str | None = None, keep: set[str] | None = None) -> str:
    """Substitute every placeholder, and refuse to leave one behind."""
    text = template if template is not None else TEMPLATE.read_text(encoding="utf-8")
    text = drop_scopes(text, set(SCOPES) if keep is None else keep)
    for name, value in values.items():
        text = text.replace("{" + name + "}", value)
    leftover = sorted(set(PLACEHOLDER.findall(text)))
    if leftover:
        raise SystemExit(f"unsubstituted placeholder(s): {', '.join(leftover)}")
    return text


def prompt(slug: str) -> str:
    spec = load_spec(slug)
    return render(
        variables(spec),
        template_for(spec).read_text(encoding="utf-8"),
        keep=active_scopes(spec),
    )
