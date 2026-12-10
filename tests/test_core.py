"""Offline tests for the parts whose mistakes would be silent."""

from strainmech import charts, ncbi, references, validate
from strainmech.harvest import classify_stock_mention

ABSTRACT = (
    "5XFAD mice develop cerebral amyloid plaques at 2 months of age. "
    "Intraneuronal Aβ42 accumulates before plaques form; neuron loss follows in layer 5."
)


def test_snippet_must_be_verbatim():
    assert references.snippet_in("develop cerebral amyloid plaques at 2 months", ABSTRACT)
    assert not references.snippet_in("develop amyloid plaques at 2 months", ABSTRACT)  # a word dropped
    assert not references.snippet_in("plaques at 3 months", ABSTRACT)  # a number changed


def test_snippet_tolerates_typography_not_wording():
    assert references.snippet_in("intraneuronal Aβ42 accumulates before plaques form", ABSTRACT)  # case
    assert references.snippet_in("plaques form; neuron loss", ABSTRACT.replace(";", " —"))  # punctuation


def test_snippet_parts_must_come_in_order():
    assert references.snippet_in("amyloid plaques ... neuron loss follows", ABSTRACT)
    assert not references.snippet_in("neuron loss follows ... amyloid plaques", ABSTRACT)
    assert references.snippet_in("[The] 5XFAD mice develop", ABSTRACT)  # editorial brackets ignored


def test_stock_number_needs_a_stock_context():
    rrid = "Mice (RRID:MMRRC_034848-JAX) were bred in house."
    assert classify_stock_mention(rrid, "MMRRC:034848-JAX")[0] == "rrid"
    repo = "5XFAD mice (MMRRC stock 34848) were used."
    assert classify_stock_mention(repo, "MMRRC:034848-JAX")[0] == "repository_id"
    jax = "5XFAD mice were purchased from The Jackson Laboratory (stock no. 008730)."
    assert classify_stock_mention(jax, "JAX:008730")[0] in {"repository_id", "vendor_number"}
    grant = "This work was supported by grant 34848 from the foundation."
    assert classify_stock_mention(grant, "MMRRC:034848-JAX")[0] == ""
    longer = "Accession 1034848 was deposited."
    assert classify_stock_mention(longer, "MMRRC:034848-JAX")[0] == ""


def test_full_text_survives_a_repack(tmp_path, monkeypatch):
    """A re-pack rewrites a PubMed record; cached full text must outlive it.

    ``cache_pubmed`` runs whenever a pack is rebuilt. If it dropped the full-text
    section, every card quote taken from a body would start failing validation
    for a reason unrelated to the card -- the silent kind of breakage.
    """
    monkeypatch.setattr(references, "CACHE", tmp_path)
    record = {
        "pmid": "33023670",
        "title": "Chd8 haploinsufficiency",
        "abstract": "Chd8V986*/+ mutant mice displayed macrocephaly.",
        "journal": "Mol Autism",
        "year": "2020",
        "authors": "Jimenez JA",
        "doi": "10.1186/x",
        "pmcid": "PMC7537101",
    }
    references.cache_pubmed([record])
    body_only = "CHD8 protein levels were reduced by half in the brain of Chd8V986*/+ mice"
    assert not references.snippet_in(body_only, references.load("PMID:33023670", online=False)["text"])

    references.cache_pmc_fulltext("33023670", "PMC7537101", body_only)
    loaded = references.load("PMID:33023670", online=False)
    assert references.snippet_in(body_only, loaded["text"])
    assert loaded["meta"]["full_text"] == "PMC7537101"

    references.cache_pubmed([record])  # a later pack
    reloaded = references.load("PMID:33023670", online=False)
    assert references.snippet_in(body_only, reloaded["text"]), "full text was lost on re-cache"
    assert references.snippet_in("displayed macrocephaly", reloaded["text"])
    assert reloaded["text"].index("## Abstract") < reloaded["text"].index("## Full text")


def test_query_builders():
    assert ncbi.pubmed_tiab("5XFAD") == "5xfad[tiab]"
    assert ncbi.pubmed_tiab("3xTg-AD") == '"3xtg ad"[tiab:~0]'
    guarded = ncbi.pmc_guarded("5 FAD", ["mice|mouse", "amyloid"])
    assert guarded == '("5 FAD"[body] AND (mice[body] OR mouse[body]) AND (amyloid[body]))'


def test_link_checks_catch_dangling_names():
    card = {
        "strains": [{"mmrrc_id": "MMRRC:034848-JAX"}],
        "mechanisms": [{"name": "A", "downstream": [{"target": "B"}, {"target": "Missing"}]}],
        "phenotypes": [{"name": "B"}],
        "modifiers": [{"name": "sex", "affects": ["Nope"], "strains": ["MMRRC:000001-JAX"]}],
    }
    errors = validate.check_links(card)
    assert any("'Missing' is not a node" in e for e in errors)
    assert any("'Nope' is not a node" in e for e in errors)
    assert any("MMRRC:000001-JAX" in e for e in errors)
    assert len(errors) == 3


def test_ticks_cover_the_data():
    for top in (3, 47, 480, 1860, 12000):
        ticks = charts.nice_ticks(top)
        assert ticks[0] == 0 and ticks[-1] >= top and len(ticks) <= 8
