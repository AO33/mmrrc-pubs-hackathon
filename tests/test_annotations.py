import pytest

from strainmech import annotations

duckdb = pytest.importorskip("duckdb")


def test_genotype_label_splits_into_composition_and_background():
    con = duckdb.connect()
    con.execute(annotations.MACROS)
    name = "Scn1a<sup>tm1Kea</sup>/Scn1a<sup>+</sup>  [background:] 129S6/SvEvTac-Scn1a<sup>tm1Kea</sup>"
    row = con.execute("SELECT composition(?), background(?)", [name, name]).fetchone()
    assert row == ("Scn1a<tm1Kea>/Scn1a<+>", "129S6/SvEvTac-Scn1a<tm1Kea>")


def test_stock_designation_is_plain_text():
    con = duckdb.connect()
    con.execute(annotations.MACROS)
    name = "B6.Cg-<i>Mapt<sup>tm1(EGFP)Klt</sup></i> Tg(APPSwFlLon)6799Vas/Mmjax"
    assert con.execute("SELECT plain(?)", [name]).fetchone()[0] == "B6.Cg-Mapt<tm1(EGFP)Klt> Tg(APPSwFlLon)6799Vas/Mmjax"
    assert con.execute("SELECT plain(NULL), background('no marker')").fetchone() == ("", "")
