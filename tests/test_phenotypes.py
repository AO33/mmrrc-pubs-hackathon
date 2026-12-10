"""Offline tests for the phenotype tables: parsers, term checks and the conflict finder."""

from strainmech import catalog, gqc, mp, pheno_pack, pheno_sources, phenotypes

OBO = """format-version: 1.2
data-version: releases/test

[Term]
id: MP:0000001
name: mammalian phenotype

[Term]
id: MP:0005386
name: behavior/neurological phenotype
is_a: MP:0000001 ! mammalian phenotype

[Term]
id: MP:0002064
name: seizures
alt_id: MP:0000946
synonym: "convulsions" EXACT []
is_a: MP:0005386 ! behavior/neurological phenotype

[Term]
id: MP:0000947
name: convulsive seizures
is_a: MP:0002064 ! seizures

[Term]
id: MP:0001262
name: decreased body weight
is_a: MP:0000001 ! mammalian phenotype

[Term]
id: MP:0001260
name: increased body weight
is_a: MP:0000001 ! mammalian phenotype

[Term]
id: MP:0002169
name: no abnormal phenotype detected
is_a: MP:0000001 ! mammalian phenotype

[Term]
id: MP:0009999
name: old term
is_obsolete: true
"""


def ontology() -> mp.Ontology:
    terms, version = mp.parse_obo(OBO)
    assert version == "releases/test"
    return mp.Ontology(terms, version)


def test_mp_label_and_identifier_checks():
    onto = ontology()
    assert onto.check("MP:0002064", "seizures") is None
    assert onto.check("MP:0002064", "Seizures") is None  # case is not a wording change
    assert "should be 'seizures'" in onto.check("MP:0002064", "convulsions")
    assert "not found" in onto.check("MP:1234567", "seizures")
    assert "obsolete" in onto.check("MP:0009999", "old term")
    assert "MP:0002064" in onto.check("MP:0000946", "seizures")  # a merged identifier names its replacement
    assert onto.primary("MP:0000946") == "MP:0002064"


def test_mp_hierarchy_and_search():
    onto = ontology()
    assert onto.relation("MP:0000947", "MP:0002064") == "narrower"
    assert onto.relation("MP:0002064", "MP:0000947") == "broader"
    assert onto.relation("MP:0002064", "MP:0001262") == ""
    assert onto.systems("MP:0000947") == ["behavior/neurological phenotype"]
    assert onto.search("seizures")[0]["id"] == "MP:0002064"
    assert onto.search("convulsions")[0]["id"] == "MP:0002064"  # found through a synonym
    assert [t["id"] for t in onto.grep("body weight")] == ["MP:0001260", "MP:0001262"]


def test_gqc_summary_is_read_into_fields():
    summary = (
        "Incipient congenic strain carrying the tm1.1Nesh allele of the Nras gene on mixed C57BL/6 background. "
        "The allele of interest present on chromosome 3 is on the donor background (129P2/OlaHsd). "
        "The donor background is also present on chromosomes 2, 8, and 9. 129P2/OlaHsd, C57BL/6J, and C57BL/6NTac "
        "were detected with diagnostic alleles. The genome of this strain is not fully replicable because up to 0.4% "
        "of the genome is segregating for the donor background and at least 8.0% of the genome is segregating for the "
        "substrains of the primary background. This GQC report is based on the MiniMUGA G3 2024 pipeline using 2 samples genotyped in 2019."
    )
    parsed = gqc.parse_summary(summary)
    assert parsed["strain_class"] == "Incipient congenic"
    assert parsed["allele_chromosome"] == "3"
    assert parsed["donor_also_on"] == ["2", "8", "9"]
    assert parsed["donor_backgrounds"] == ["129P2/OlaHsd"]
    assert parsed["replicability"] == "not fully replicable"
    assert (parsed["segregating_donor_pct"], parsed["segregating_substrain_pct"]) == (0.4, 8.0)


def test_catalog_phenotype_table_is_read_with_genotype_and_background():
    # Markup as the Strain Detail Sheet serves it: a term is repeated under each body system.
    link = "[<a href='x'>MP:0002064</a>] [<a href='x'>PMID:24152123</a>] (<a href='x'>J:203040</a>)"
    html = (
        "<div class='mp-div'><div class='title'><img src='a.gif'> Allelic Composition: Scn1a<sup>tm1Kea</sup>/Scn1a<sup>+</sup> "
        "(Genetic Background: (C57BL/6J x 129S6/SvEvTac-Scn1a<sup>tm1Kea</sup>)F1 )</div><hr><ul class='mp-list'>"
        f"<li><b>behavior/neurological</b></li><ul><li>seizures {link}</li></ul>"
        f"<li><b>nervous system</b></li><ul><li>seizures {link}</li></ul></ul></div>"
    )
    rows = catalog.parse_mp_annotations(html)
    assert len(rows) == 1  # one term, kept once
    row = rows[0]
    assert (row["mp_id"], row["mp_label"], row["pmid"]) == ("MP:0002064", "seizures", "24152123")
    assert row["allelic_composition"] == "Scn1a<tm1Kea>/Scn1a<+>"
    assert row["genetic_background"] == "(C57BL/6J x 129S6/SvEvTac-Scn1a<tm1Kea>)F1"
    assert row["systems"] == ["behavior/neurological", "nervous system"]


def test_genotype_scope_ignores_wild_type_and_sees_second_mutations():
    own = ["Scn1a<tm1Kea>", "Tg(APPswe,PSEN1dE9)85Dbo"]
    assert pheno_sources.alleles_in("Scn1a<tm1Kea>/Scn1a<+>") == ["Scn1a<tm1Kea>"]
    assert pheno_sources.alleles_in("Tg(APPswe,PSEN1dE9)85Dbo/0") == ["Tg(APPswe,PSEN1dE9)85Dbo"]
    assert pheno_sources.scope_of("Scn1a<tm1Kea>/Scn1a<+>", own) == "MODEL"
    assert pheno_sources.scope_of("Tg(APPswe,PSEN1dE9)85Dbo/0", own) == "MODEL"
    assert pheno_sources.scope_of("Fas<lpr>/Fas<lpr>,Scn1a<tm1Kea>/Scn1a<tm1Kea>", own) == "COMPOUND"


def test_strain_statements_need_a_strain_and_a_reason():
    import re

    context = re.compile("5XFAD|34840", re.I)
    text = (
        "Mice were housed on a 12 h light cycle. 5XFAD mice were maintained on a B6SJL hybrid background by crossing to B6SJLF1/J. "
        "Figure 3 shows C57BL/6J values. Statistics used ANOVA."
    )
    found = pheno_sources.find_statements(text, context)
    assert [s["sentence"][:10] for s in found] == ["5XFAD mice"]
    assert "B6SJL" in found[0]["strains"]


def test_background_tokens_are_compared_as_strain_names():
    stated = pheno_pack.strain_tokens("Mice were backcrossed to C57BL/6J for ten generations (N10).")
    assert pheno_pack.strain_tokens("C57BL/6J") <= stated
    assert not pheno_pack.strain_tokens("B6SJL") <= stated
    assert pheno_pack.strain_tokens("mixed background") == set()  # plain words are not strain names


def _row(**values) -> dict:
    row = dict.fromkeys(phenotypes.TABLE_COLUMNS, "")
    row.update(source="literature", status="PRESENT", attribution="MODEL", source_detail="abstract")
    row.update(values)
    return row


def test_conflicts_are_found_within_one_genotype_scope():
    onto = ontology()
    rows = [
        _row(mp_id="MP:0002064", mp_label="seizures", background="(C57BL/6J x 129S6)F1", reference="PMID:1"),
        _row(mp_id="MP:0002064", mp_label="seizures", status="ABSENT", background="129S6/SvEvTac", reference="PMID:2"),
        _row(mp_id="MP:0001262", mp_label="decreased body weight", reference="PMID:3", stocks="034829-JAX"),
        _row(mp_id="MP:0001260", mp_label="increased body weight", reference="PMID:4", stocks="034832-JAX"),
        # a second mutation is another scope: its absence of seizures does not contradict the model's seizures
        _row(mp_id="MP:0000947", mp_label="convulsive seizures", status="ABSENT", attribution="CONDITIONAL", genotype="X; Y-cre", reference="PMID:5"),
    ]
    found = phenotypes.discordance(None, rows, onto)
    kinds = {(c["type"], c["scope"]): c for c in found}
    conflict = kinds[("present_vs_absent", "MODEL")]
    assert conflict["sides_differ_in"] == ["background"]
    assert kinds[("opposite_direction", "MODEL")]["sides_differ_in"] == ["stock"]
    assert len(found) == 2


def test_one_paper_reporting_both_directions_is_not_a_conflict():
    onto = ontology()
    rows = [
        _row(mp_id="MP:0001262", mp_label="decreased body weight", reference="PMID:3"),
        _row(mp_id="MP:0001260", mp_label="increased body weight", reference="PMID:3"),
    ]
    assert phenotypes.discordance(None, rows, onto) == []


def test_normal_next_to_abnormal_is_listed_as_context():
    onto = ontology()
    rows = [
        _row(mp_id="MP:0002169", mp_label="no abnormal phenotype detected", background="129S6/SvEvTac", reference="PMID:1"),
        _row(mp_id="MP:0002064", mp_label="seizures", background="(C57BL/6J x 129S6/SvEvTac)F1", reference="PMID:1"),
    ]
    found = phenotypes.discordance(None, rows, onto)
    assert [c["type"] for c in found] == ["normal_vs_abnormal"]
    assert found[0]["sides_differ_in"] == ["background"]


def test_one_candidate_per_absent_finding_and_triage():
    onto = ontology()
    stated = "stated in the paper"
    rows = [
        # one broad absent statement against two specific present ones: a single candidate
        _row(mp_id="MP:0002064", mp_label="seizures", status="ABSENT", background="129S6/SvEvTac", background_basis=stated, age="2 months", reference="PMID:1"),
        _row(mp_id="MP:0002064", mp_label="seizures", background="(C57BL/6J x 129S6)F1", background_basis=stated, reference="PMID:2"),
        _row(mp_id="MP:0000947", mp_label="convulsive seizures", background="(C57BL/6J x 129S6)F1", background_basis=stated, reference="PMID:3"),
    ]
    found = phenotypes.discordance(None, rows, onto)
    assert len(found) == 1
    assert [t["relation"] for t in found[0]["present_terms"]] == ["same", "narrower"]
    assert found[0]["sides_differ_in"] == ["background"] and found[0]["triage"] == "read first"

    # the same background written two ways is not a difference; B6J against B6N is one, of substrain
    rows[0].update(background="B6;129S6 F1", age="")
    assert phenotypes.discordance(None, rows, onto)[0]["triage"] == "read"
    rows[0].update(background="C57BL/6NTac")
    rows[1].update(background="C57BL/6J")
    rows[2].update(background="C57BL/6J")
    assert phenotypes.discordance(None, rows, onto)[0]["sides_differ_in"] == ["substrain"]

    # a background only inferred from the stock a paper cites does not count as stated
    rows[0].update(background="129S1;129S6", background_basis="catalog background of the stock the paper cites")
    assert phenotypes.discordance(None, rows, onto)[0]["sides_differ_in"] == []

    # absent at 2 months, present from 6 months: an age of onset, set aside
    rows[0].update(age="2 months")
    rows[1].update(age="6 months")
    rows[2].update(age="by 9 months")
    item = phenotypes.discordance(None, rows, onto)[0]
    assert item["triage"] == "probably explained" and "age of onset" in item["explained_by"][0]
    # absent at an older age than the present reports is not explained by onset
    rows[0].update(age="12 months")
    assert phenotypes.discordance(None, rows, onto)[0]["triage"] == "read"


def test_ages_and_backgrounds_are_read_from_free_text():
    assert phenotypes.age_months("4-5 months") == (4.0, 5.0)
    assert phenotypes.age_months("22 weeks") == (5.07, 5.07)
    assert phenotypes.age_months("from postnatal day 18") == (0.59, 0.59)
    assert phenotypes.age_months("six months (full-text methods line)") == (6.0, 6.0)
    assert phenotypes.age_months("age-dependent") is None
    assert phenotypes.background_families("B6SJL") == phenotypes.background_families("C57BL/6 x SJL/J") == {"C57BL/6", "SJL"}
    assert phenotypes.background_families("B6C3-Tg(APPswe,PSEN1dE9)85Dbo/Mmjax") == {"C57BL/6", "C3H"}
    assert phenotypes.background_families("129S6/SvEvTac") == {"129"}


def test_curated_files_pass_offline():
    """Every committed annotation file must validate against the committed references and term subset."""
    from strainmech.registry import load_models

    onto = mp.load(online=False)
    models = {m.id: m for m in load_models()}
    for model_id in phenotypes.curated_models():
        for path in phenotypes.files(model_id):
            result = phenotypes.validate_file(path, models[model_id], onto, online=False)
            assert not result["errors"], f"{path}: {result['errors'][:3]}"


# ---------------------------------------------------------------- ideogram


def _bar(y0, y1, colour, z):
    return {"y0": y0, "y1": y1, "colour": colour, "z": z}


def test_ideogram_later_rectangles_paint_over_earlier_ones():
    from strainmech import ideogram

    black, red = (0.0, 0.0, 0.0), (1.0, 0.0, 0.0)
    # A full-width black bar, then a red rectangle over part of the right haplotype.
    left = [_bar(0, 100, black, 1)]
    right = [_bar(0, 100, black, 1), _bar(40, 60, red, 2)]
    runs = ideogram._column_segments(left, right)
    assert [(lo, hi) for lo, hi, _, _ in runs] == [(0, 40), (40, 60), (60, 100)]
    assert [(a, b) for _, _, a, b in runs] == [(black, black), (black, red), (black, black)]


def test_ideogram_colours_are_named_from_the_composition_table():
    from strainmech import ideogram

    hatch = "hatch:#000000+#0033ff"
    drawn = {
        "segments": [
            {"chr": "1", "start_mb": 0, "end_mb": 80, "a": "#000000", "b": "#000000"},
            {"chr": "1", "start_mb": 80, "end_mb": 90, "a": "#0033ff", "b": "#0033ff"},
            {"chr": "2", "start_mb": 0, "end_mb": 8, "a": "#000000", "b": "#0033ff"},
            {"chr": "2", "start_mb": 8, "end_mb": 10, "a": hatch, "b": "#ff0000"},
        ]
    }
    legend = [("#000000", "#000000"), ("#0033ff", "#0033ff"), ("#000000", "#0033ff"), ("#ffffff", "#ffffff"), (hatch, "#ff0000")]
    composition = [
        {"background": "C57BL/6NTac and C57BL/6J", "zygosity": "N/A", "genome_pct": 98.0},
        {"background": "C57BL/6NTac", "zygosity": "Homozygous", "genome_pct": 80.0},
        {"background": "C57BL/6J", "zygosity": "Homozygous", "genome_pct": 10.0},
        {"background": "C57BL/6NTac X C57BL/6J", "zygosity": "Heterozygous", "genome_pct": 8.0},
        {"background": "(mixed C57BL/6) X FVB/NCrl", "zygosity": "Heterozygous", "genome_pct": 2.0},
    ]
    names, checks, how = ideogram.name_paints(drawn, legend, composition)
    assert how.startswith("legend order")
    assert names["#000000"] == "C57BL/6NTac" and names["#0033ff"] == "C57BL/6J" and names["#ff0000"] == "FVB/NCrl"
    assert names[hatch] == "C57BL/6J or C57BL/6NTac (not resolved)"
    assert all(abs(c["table_pct"] - c["ideogram_pct"]) < 0.01 for c in checks)
    # A legend that does not fit the table is not trusted: the genome shares decide.
    _, _, how = ideogram.name_paints(drawn, legend[:2], composition)
    assert how == "genome share"
    # And when the shares do not reproduce the table either, nothing is named.
    composition[1]["genome_pct"] = 60.0
    assert ideogram.name_paints(drawn, legend, composition)[2] == "unresolved"


def test_committed_ideograms_reproduce_the_reports_own_numbers():
    """Every stored ideogram ends each chromosome at its length and matches the composition table."""
    from strainmech import gqc, ideogram

    read = 0
    for record in gqc.load().values():
        ideo = record.get("ideogram")
        if not ideo:
            assert record["strain_class"] in ("Cross", "Stock")  # the only reports without a drawing
            continue
        read += 1
        assert ideo["naming"] != "unresolved"
        assert ideo["max_length_deviation_mb"] < 0.5
        assert {s["chr"] for s in ideo["segments"]} == set(ideogram.CHROMS)
        for check in ideo["composition_check"]:
            assert abs(check["table_pct"] - check["ideogram_pct"]) <= 0.1, (record["stock_number"], check)
        # The allele marker of a congenic lies in a segment that is not the majority genotype.
        if record["strain_class"] == "Congenic" and ideo["markers"]:
            marker = ideo["markers"][0]
            others = [s for s in ideogram.other_segments(ideo) if s["chr"] == marker["chr"]]
            assert any(s["start_mb"] - 1 <= marker["mb"] <= s["end_mb"] + 1 for s in others), record["stock_number"]
    assert read >= 14


def test_half_written_file_is_reported_not_raised(tmp_path, monkeypatch):
    """A curation run that was cut off leaves truncated YAML; the check has to say so."""
    from strainmech import registry

    model = registry.load_models()[0]
    folder = tmp_path / model.id
    folder.mkdir()
    broken = folder / "part1.yaml"
    broken.write_text('model: x\nannotations:\n  - note: "cut off in the mid')
    monkeypatch.setattr(phenotypes, "ROOT", tmp_path)
    result = phenotypes.validate_file(broken, model, mp.Ontology(*mp.parse_obo(OBO)), online=False)
    assert result["errors"] and "not valid YAML" in result["errors"][0]
    assert phenotypes.load_file(broken, strict=False) == {}
