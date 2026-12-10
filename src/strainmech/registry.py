"""Load the strain registry (``config/strains.yaml``)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config" / "strains.yaml"
DATA = ROOT / "data"


@dataclass
class Strain:
    """An allele (or allele set) on one genetic background, as the MMRRC uses the word.

    The alleles are the model's; the strain adds the ``background`` and the
    stock number (``mmrrc_id`` and ``center``) the catalog distributes it under.
    Two strains of one model carry the same alleles on different backgrounds.
    """

    mmrrc_id: int
    center: str
    label: str
    background: str = ""
    strain_type: str = ""
    orders_3y: int = 0
    equivalent_strains: list[dict] = field(default_factory=list)

    @property
    def stock_id(self) -> str:
        return f"{self.mmrrc_id:06d}-{self.center}"

    @property
    def curie(self) -> str:
        return f"MMRRC:{self.stock_id}"

    @property
    def rrid(self) -> str:
        return f"RRID:MMRRC_{self.stock_id}"


@dataclass
class Model:
    id: str
    label: str
    disease_area: str
    model_type: str
    strains: list[Strain]
    aliases: list[str] = field(default_factory=list)
    loose_aliases: list[str] = field(default_factory=list)
    guarded_aliases: list[dict] = field(default_factory=list)
    first_report_year: int | None = None
    mgi_alleles: list[str] = field(default_factory=list)
    dismech_entries: list[str] = field(default_factory=list)

    @property
    def orders_3y(self) -> int:
        return sum(s.orders_3y for s in self.strains)


def load_models(path: Path = CONFIG) -> list[Model]:
    raw = yaml.safe_load(path.read_text())
    models = []
    for entry in raw["models"]:
        entry = dict(entry)
        strains = [Strain(**s) for s in entry.pop("strains")]
        models.append(Model(strains=strains, **entry))
    return models


def get_model(model_id: str) -> Model:
    for model in load_models():
        if model.id == model_id:
            return model
    raise KeyError(f"unknown model id: {model_id}")
