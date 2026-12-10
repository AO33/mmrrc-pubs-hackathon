"""A strain research spec must fill every placeholder its template has.

Ported from dismech's tests/test_mmrrc_strain_specs.py, which guards the same
prompt where it is driven by `just mmrrc-strain-research`. The reason the checks
exist is the same: substitution leaves any placeholder it was not handed a value
for in place, so a spec missing `candidate_nodes` would send a provider a
template with the literal text `{candidate_nodes}` where the nodes should be. The
run still costs a provider call and real minutes, and the report it returns looks
like a report. `render()` refuses that outright; these tests find it before a
command is even typed.

Three of the checks are about this repository rather than about the template.

A spec names a `model` and a `stock` instead of restating the strain's
nomenclature and holding centre, because `config/strains.yaml` and the catalog
snapshot already carry them. So the spec has to resolve against the registry: a
stock that is not one of that model's strains is a spec pointed at another mouse,
which is the one error here that would look right while being wrong.

`candidate_nodes` must name nodes that exist. The prompt asks a run to propose
`modeled_mechanisms` links against that list, and in dismech a link's `target`
resolves against bare node names within one file. A spec naming a node the
destination entry does not carry asks for a link nobody can curate, and wastes
the run's whole section 7. Non-resolving bullets fail here, in milliseconds,
rather than after a provider call.

The link definitions must be dismech's. They are generated from dismech's own
emitter by scripts/build_dismech_index.py and committed under
data/dismech_schema/, so the prompt describes the object a dismech curator has to
fill in dismech's words. A paraphrase would be a second definition of every slot,
free to drift from the first.

A strain, in the MMRRC's usage, is an allele (or allele set) on a genetic
background, and `stock` is the stock number that picks one out. A spec with no
`stock` is genotype-level: it renders templates/genotype_research.md, about the
allele set in every strain that carries it, and its derived values describe all
of the model's strains. The checks that are about one strain run over the
strain-level specs only; the rest run over both.

One consequence for whoever writes the next spec: inside `candidate_nodes`,
list-items are node names and nothing else. Put commentary about the nodes in a
paragraph under the list, as the committed specs do.
"""

from __future__ import annotations

import json
import re

import pytest
import yaml

from strainmech import research
from strainmech.registry import DATA

SPECS = research.spec_slugs()

# e.g. MMRRC:034848-JAX. The holding-centre suffix is part of the identifier the
# MMRRC publishes and the form the Monarch KG carries.
STOCK_ID = re.compile(r"^MMRRC:\d{4,6}-[A-Za-z]+$")


def read_spec(slug: str) -> dict:
    return yaml.safe_load((research.SPECS / f"{slug}.yaml").read_text(encoding="utf-8"))


GENOTYPE_SPECS = [slug for slug in SPECS if research.is_genotype_level(read_spec(slug))]
STOCK_SPECS = [slug for slug in SPECS if slug not in GENOTYPE_SPECS]


def listed_nodes(candidate_nodes: str) -> list[str]:
    return [line.strip()[2:].strip() for line in candidate_nodes.splitlines() if line.strip().startswith("- ")]


def test_at_least_one_spec_of_each_level_is_committed():
    """A passing sweep over zero specs would prove nothing."""
    assert STOCK_SPECS
    assert GENOTYPE_SPECS


def test_the_template_and_the_module_agree_on_every_variable():
    """Every placeholder must be collected by one of the three tuples.

    If the template gains a placeholder nothing collects, every run goes out with
    that placeholder unsubstituted.
    """
    collected = {*research.HAND_WRITTEN, *research.DERIVED, *research.GENERATED}
    in_template = set(research.PLACEHOLDER.findall(research.TEMPLATE.read_text()))
    assert collected == in_template


def test_the_genotype_template_and_the_module_agree_on_every_variable():
    collected = {*research.HAND_WRITTEN, *research.GENOTYPE_DERIVED, *research.GENERATED}
    in_template = set(research.PLACEHOLDER.findall(research.GENOTYPE_TEMPLATE.read_text()))
    assert collected == in_template


def test_the_three_variable_kinds_do_not_overlap():
    """A spec must not be able to override a derived or generated value."""
    hand, generated = set(research.HAND_WRITTEN), set(research.GENERATED)
    derived = set(research.DERIVED) | set(research.GENOTYPE_DERIVED)
    assert not hand & derived
    assert not hand & generated
    assert not derived & generated


def test_link_definitions_are_dismechs_own_and_name_the_commit():
    rendered = research.link_slot_definitions()
    for value in ("RECAPITULATES", "PARTIALLY_RECAPITULATES", "PERTURBS", "MEASURES"):
        assert f"`{value}`" in rendered, f"a run cannot pick {value} if it is never shown it"
    source = json.loads((DATA / "dismech_schema" / "source.json").read_text())
    assert source["class"] == "ModelMechanismLink"
    assert re.fullmatch(r"[0-9a-f]{40}", source["dismech_commit"])


@pytest.mark.parametrize("slug", SPECS)
def test_spec_renders_with_no_placeholder_left(slug):
    assert research.prompt(slug)


@pytest.mark.parametrize("slug", SPECS)
def test_spec_renders_the_template_for_its_level(slug):
    """A genotype spec sent out on the stock template would ask about no stock."""
    title = research.prompt(slug).splitlines()[0]
    assert ("Genotype" in title) == (slug in GENOTYPE_SPECS)


@pytest.mark.parametrize("slug", GENOTYPE_SPECS)
def test_genotype_prompt_names_every_strain_by_stock_number_and_background(slug):
    spec = research.load_spec(slug)
    model = research.get_model(spec["model"])
    stats = json.loads((DATA / "corpus" / model.id / "stats.json").read_text())
    values = research.variables(spec)
    for strain in model.strains:
        assert strain.curie in values["distributed_strains"]
        assert strain.rrid in values["distributed_strains"]
        for equivalent in strain.equivalent_strains:
            assert f"IMSR_JAX:{equivalent['number']}" in values["distributed_strains"]
        assert strain.background in values["distributed_strains"]
        assert research.mmrrc_url(strain) in values["distributed_strains"]
        assert f"{stats['stock'][str(strain.mmrrc_id)]['papers']:,} " in values["harvest_findings"]
    for allele in model.mgi_alleles:
        assert allele in values["genotype"]
    assert stats["harvested"] in values["harvest_findings"]


@pytest.mark.parametrize("slug", GENOTYPE_SPECS)
def test_papers_citing_several_stocks_agree_with_the_harvest_statistics(slug):
    """The list a run is told to read first is counted twice, by two routes."""
    model = research.get_model(read_spec(slug)["model"])
    stats = json.loads((DATA / "corpus" / model.id / "stats.json").read_text())
    several = research.papers_citing_several_stocks(model)
    assert len(several) == stats["papers_citing_more_than_one_stock"]
    findings = research.genotype_harvest_findings(model)
    for row in several:
        assert f"PMID:{row['pmid']}" in findings


@pytest.mark.parametrize("slug", GENOTYPE_SPECS)
def test_genotype_prompt_seeds_the_backgrounds_mgi_has_already_curated(slug):
    """MGI's genotype records are strains a curator has read out of the literature."""
    from strainmech import annotations

    model = research.get_model(read_spec(slug)["model"])
    findings = research.genotype_harvest_findings(model)
    records = [
        g
        for g in annotations.load()["genotypes"]
        if g["model_id"] == model.id and g["source"] == "MGI" and g["carries_all_model_alleles"]
    ]
    assert records, "a genotype spec for a model MGI has no genotype for proves nothing here"
    for record in records:
        assert record["genotype_id"] in findings
        assert f"`{record['background']}`" in findings
    crosses = [r for r in records if r["n_other_alleles"]]
    for record in crosses:
        for symbol in record["other_allele_symbols"]:
            assert f"`{symbol}`" in findings, "a cross must be shown as a cross"


def test_a_genotype_spec_has_no_single_stock_to_resolve():
    with pytest.raises(SystemExit) as excinfo:
        research.resolve_strain({"model": "5xfad"})
    assert "genotype-level" in str(excinfo.value)


@pytest.mark.parametrize("slug", STOCK_SPECS)
def test_stock_is_a_real_identifier_and_a_strain_of_the_model(slug):
    spec = read_spec(slug)
    assert STOCK_ID.match(str(spec["strain"])), f"{spec['strain']!r} is not of the form MMRRC:034848-JAX"
    model, strain = research.resolve_strain(spec)
    assert strain.curie == spec["strain"]
    assert strain in model.strains


@pytest.mark.parametrize("slug", STOCK_SPECS)
def test_prompt_header_carries_every_identifier_a_paper_could_cite(slug):
    """The RRID and the equivalent stock number are how most papers cite a strain."""
    _, strain = research.resolve_strain(read_spec(slug))
    header = research.prompt(slug).split("## Target question")[0]
    assert strain.curie in header and strain.rrid in header
    assert research._catalog_record(strain)["rrid"] == strain.rrid
    for equivalent in strain.equivalent_strains:
        assert equivalent["number"] in header


@pytest.mark.parametrize("slug", STOCK_SPECS)
def test_catalogue_url_carries_this_strains_own_number(slug):
    """A URL built from the wrong number links to another strain and looks right."""
    _, strain = research.resolve_strain(read_spec(slug))
    url = research.mmrrc_url(strain)
    assert url.endswith(f"mmrrc_id={strain.mmrrc_id}")
    record = research._catalog_record(strain)
    assert record["sds_url"] == url, "the catalog snapshot disagrees with the composed URL"


@pytest.mark.parametrize("slug", SPECS)
def test_every_candidate_node_resolves_in_the_indexed_entry(slug):
    """A proposed link's target has to exist in the entry it would be written to."""
    spec = read_spec(slug)
    index = research._dismech_index(str(spec["entry"]))
    available = {n["name"] for n in index["pathophysiology"]} | set(index.get("phenotypes") or [])
    listed = listed_nodes(str(spec["candidate_nodes"]))
    assert listed, f"{slug}: candidate_nodes lists no nodes"
    unresolved = [node for node in listed if node not in available]
    assert not unresolved, f"{slug}: not a node of {spec['entry']}: {'; '.join(unresolved)}"


@pytest.mark.parametrize("slug", STOCK_SPECS)
def test_harvest_findings_quote_the_harvest_and_not_the_spec(slug):
    """Section 1's counts must come from data/corpus, which the spec cannot set."""
    spec = research.load_spec(slug)
    model, strain = research.resolve_strain(spec)
    stats = json.loads((DATA / "corpus" / model.id / "stats.json").read_text())
    findings = research.harvest_findings(model, strain)
    assert strain.curie in findings and strain.rrid in findings
    assert str(stats["stock"][str(strain.mmrrc_id)]["papers"]) in findings
    assert stats["harvested"] in findings


# ---------------------------------------------------------------- scopes
#
# A run's cost is in the number of literature questions it is asked, not in the
# length of the text asking them, so a spec can drop blocks that send a provider
# after a literature the report is not about. The machinery is two optional spec
# keys and `<!-- scope:NAME -->` markers in the template. What these checks
# guard is the failure that would be invisible: a marker left in the rendered
# text goes to a provider as if it were part of the prompt, and a block dropped
# with a cross-reference still pointing at it sends the run to a section that is
# no longer there.


@pytest.mark.parametrize("template", [research.TEMPLATE, research.GENOTYPE_TEMPLATE])
def test_every_scope_marker_is_known_and_balanced(template):
    text = template.read_text()
    assert not set(research.SCOPE_BLOCK.findall(text)) - set(research.SCOPES)
    assert len(research.SCOPE_BLOCK.findall(text)) == text.count("<!-- /scope -->")
    assert len(research.SCOPE_SPAN.findall(text)) == text.count("<!-- /scope -->")


@pytest.mark.parametrize("slug", SPECS)
def test_no_scope_marker_reaches_the_rendered_prompt(slug):
    """A leaked marker is sent to the provider as part of the prompt."""
    rendered = research.prompt(slug)
    assert "<!-- scope:" not in rendered
    assert "<!-- /scope -->" not in rendered


@pytest.mark.parametrize("slug", SPECS)
def test_every_numbered_section_survives_whatever_a_spec_drops(slug):
    """Specs and template cross-refer to sections by number, so none may vanish."""
    rendered = research.prompt(slug)
    for n in range(1, 10):
        assert re.search(rf"^#+ {n}\. ", rendered, re.M), f"section {n} is missing"


def test_a_spec_that_sets_neither_key_keeps_every_block():
    assert research.active_scopes({}) == set(research.SCOPES)


def test_focus_drops_the_link_apparatus_and_intervention_drops_the_protocol():
    full = research.drop_scopes(research.GENOTYPE_TEMPLATE.read_text(), set(research.SCOPES))
    focused = research.drop_scopes(
        research.GENOTYPE_TEMPLATE.read_text(),
        research.active_scopes({"focus": "background_contrast", "intervention": "none"}),
    )
    assert "{link_slot_definitions}" in full and "{link_slot_definitions}" not in focused
    assert "depletion efficiency" in full and "depletion efficiency" not in focused
    # The spec's own statements are not in a dropped block.
    for kept in ("{intervention_required}", "{does_not_model}", "{background_and_confounds}"):
        assert kept in focused
    assert len(focused.split()) < len(full.split())


@pytest.mark.parametrize("key,value", [("focus", "background-contrast"), ("intervention", "None")])
def test_a_scope_key_with_an_unknown_value_is_refused(key, value):
    """Silently keeping the block would make the spec read as if it had dropped it."""
    with pytest.raises(SystemExit) as excinfo:
        research.active_scopes({key: value})
    assert key in str(excinfo.value)


def test_unknown_slug_is_refused_and_names_the_available_ones():
    with pytest.raises(SystemExit) as excinfo:
        research.load_spec("no_such_slug")
    message = str(excinfo.value)
    assert "no_such_slug" in message
    for slug in SPECS:
        assert slug in message


def test_spec_missing_a_field_is_refused(tmp_path, monkeypatch):
    """A partly filled spec must fail rather than render a holed prompt."""
    monkeypatch.setattr(research, "SPECS", tmp_path)
    (tmp_path / "incomplete.yaml").write_text(
        "model: 5xfad\nstrain: MMRRC:034848-JAX\nentry: Alzheimer_Disease\ncommon_name: x\n"
    )
    with pytest.raises(SystemExit) as excinfo:
        research.load_spec("incomplete")
    assert "candidate_nodes" in str(excinfo.value)


def test_spec_overriding_a_derived_value_is_refused(tmp_path, monkeypatch):
    """Including the harvest counts, which a spec could otherwise contradict."""
    monkeypatch.setattr(research, "SPECS", tmp_path)
    spec = {k: "x" for k in research.REQUIRED}
    spec |= {"model": "5xfad", "strain": "MMRRC:034848-JAX", "harvest_findings": "none to speak of"}
    spec["distributed_strains"] = "just the one"
    (tmp_path / "overriding.yaml").write_text(yaml.safe_dump(spec))
    with pytest.raises(SystemExit) as excinfo:
        research.load_spec("overriding")
    assert "harvest_findings" in str(excinfo.value)
    assert "distributed_strains" in str(excinfo.value)


def test_a_stock_that_is_not_a_strain_of_the_model_is_refused():
    with pytest.raises(SystemExit) as excinfo:
        research.resolve_strain({"model": "5xfad", "strain": "MMRRC:015231-UNC"})
    assert "MMRRC:034848-JAX" in str(excinfo.value), "the message should offer the stocks it does have"


def test_an_unindexed_dismech_entry_is_refused_before_a_run():
    with pytest.raises(SystemExit) as excinfo:
        research._dismech_index("Not_An_Entry")
    assert "build_dismech_index" in str(excinfo.value)


def test_render_refuses_to_leave_a_placeholder_behind():
    with pytest.raises(SystemExit) as excinfo:
        research.render({"a": "1"}, template="{a} and {candidate_nodes}")
    assert "candidate_nodes" in str(excinfo.value)
