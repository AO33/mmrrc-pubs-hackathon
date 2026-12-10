# mmrrc-pubs-hackathon

**`strainmech`** — literature-grounded evidence for MMRRC mouse strains: find
every paper tied to a strain, grade how specifically it is tied, and turn that
body of work into a mechanism card that a catalog curator can check line by line.

Built as a prototype for the 20 most-ordered MMRRC strains that have a released
Genetic Quality Control (GQC) report. It borrows its data model and its
evidence discipline from [dismech](https://github.com/monarch-initiative/dismech)
but is a separate project about strains, not diseases.

> **Status.** Hackathon prototype. The seven mechanism cards are AI-drafted and
> machine-validated (every quote and ontology term is checked) but **not yet
> reviewed by someone who works with the strains** (`status: AI_DRAFT`). This repo
> is standalone and makes no changes to dismech.

**Start with the report:** <https://monarch-initiative.github.io/mmrrc-pubs-hackathon/>,
or open `reports/index.html` in a browser. It is one self-contained file with an
overview, a methods page and a page per model. The site is rebuilt and published
by GitHub Actions on every push to `main`.

## What it does

```
MMRRC catalog ──► literature corpus ──► evidence pack ──► mechanism card ──► report
   (catalog)        (harvest, stats)        (pack)        (curate, validate)   (render)
```

**Stage 1, programmatic.** For each model the harvester searches five ways and
keeps the provenance of every hit:

| Group | How a paper gets in | What it tells you |
|---|---|---|
| Cites the stock | The MMRRC number, the RRID, or the equivalent stock number at another repository appears in PubMed Central full text, confirmed by reading the sentence around it | This paper used this stock, on this background |
| MGI-curated | MGI curators attached the paper to the allele | About the allele, background unknown |
| Named in title or abstract | The model's name is in the PubMed title or abstract | About the model |
| Named in full text only | The name appears somewhere in the PMC body | Uses or mentions the model |
| Catalog reference | Listed on the MMRRC Strain Detail Sheet | What the catalog already has |

Two units are kept apart on purpose. A **model** is an allele set under its
common name ("5XFAD"); a **strain**, in the MMRRC's usage, is an allele (or
allele set) on a genetic background, which the catalog distributes under one
stock number. The same alleles on two backgrounds are two strains. The
literature is harvested per model, because that is how papers name things. Only
a stock citation resolves a paper to a strain.

**Stage 2, AI-curated and machine-checked.** A rule-based selection of about 120
abstracts (the evidence pack) goes to a curator, human or AI agent, who writes a
mechanism card to a LinkML schema: genetic components, mechanism nodes with
causal links (the pathograph), phenotypes with Mammalian Phenotype terms, links
to the human disease's mechanism nodes in dismech, modifiers (background, sex,
age, parental origin, transgene behaviour), and concrete suggestions for the
catalog record. The validator then checks, without trusting the curator:

1. the card matches the schema;
2. every quoted snippet occurs word for word in the cited abstract or catalog record;
3. every ontology identifier exists and carries the stated label;
4. every link points at a node that exists, in the card or in dismech.

A card that passes is traceable. It is still an `AI_DRAFT` until someone who
works with the strain has read it.

## Findings from the December 2026 run

See `reports/index.html` for the figures. The numbers below are filled in by
the run; `data/corpus/overview.json` holds them in machine-readable form.

<!-- findings:start -->
- The catalog records of the 20 strains list **51** references. The harvest found **2,307** papers that cite one of the stocks by number and **28,180** papers tied to the 18 models in some way (harvested 2026-12-08 to 2026-12-09).
- Of 23,502 full-text papers that name a model, **8%** also give a stock number or RRID. For the rest, the stock and background cannot be recovered from the text.
- 10 of 20 strains have no Mammalian Phenotype terms in the catalog.
- Stock-number verification read 2,364 full texts and rejected 206 (9%) where the number was not a stock number.

| Strain | Orders, 3 y | Catalog refs | Catalog MP terms | Papers citing the stock | Papers, model |
|---|---:|---:|---:|---:|---:|
| 5XFAD, C57BL/6J congenic (`034848-JAX`) | 1,141 | 2 | 0 | 467 | 10,746 |
| 5XFAD, B6;SJL mixed (`034840-JAX`) | 562 | 1 | 0 | 483 | 10,746 |
| 3xTg-AD (`034830-JAX`) | 341 | 6 | 24 | 248 | 8,100 |
| APP/PS1, B6;C3H mixed (`034829-JAX`) | 270 | 1 | 0 | 413 | 5,291 |
| APP/PS1, C57BL/6J congenic (`034832-JAX`) | 174 | 1 | 0 | 401 | 5,291 |
| Ifnar1 KO, C57BL/6J congenic (`032045-JAX`) | 114 | 15 | 63 | 141 | 1,856 |
| Tg-SwDI (`034843-JAX`) | 90 | 1 | 0 | 30 | 584 |
| Lrat-cre (`069595-JAX`) | 62 | 1 | 0 | 5 | 169 |
| Scn1a KO, 129S (`037107-JAX`) | 60 | 2 | 3 | 48 | 98 |
| Twist1 flox (`016842-UNC`) | 47 | 2 | 2 | 10 | 62 |
| Smarca4 flox (`036548-UNC`) | 18 | 1 | 68 | 2 | 126 |
| Itga8-CreERT2 (`069930-UNC`) | 18 | 3 | 0 | 1 | 37 |
| Foxp3-DTR (DEREG) (`032050-JAX`) | 17 | 1 | 0 | 24 | 598 |
| Mrgprd-cre (`036118-UNC`) | 12 | 1 | 3 | 4 | 14 |
| Nras Q61R + Tyr-creERT2 (`043604-UNC`) | 12 | 2 | 4 | 3 | 224 |
| F2rl3 KO (`015231-UNC`) | 10 | 2 | 2 | 1 | 24 |
| Klf4 flox (`029877-MU`) | 8 | 2 | 55 | 17 | 129 |
| Sst1 congenic (`043908-UNC`) | 8 | 5 | 0 | 9 | 88 |
| APOL1 G0 transgene (`069638-UCD`) | 8 | 1 | 0 | 0 | 29 |
| Ugcg flox (`043532-UCD`) | 6 | 1 | 4 | 0 | 5 |

Prototype mechanism cards (AI drafts, machine-validated, not expert-reviewed):

| Model | Mechanisms | Phenotypes | Human-disease links | Modifiers | Catalog suggestions | Quotes | Validation |
|---|---:|---:|---:|---:|---:|---:|---|
| [5XFAD](kb/models/5xfad.yaml) | 14 | 14 | 17 | 10 | 8 | 91 | passes |
| [3xTg-AD](kb/models/3xtg_ad.yaml) | 14 | 13 | 11 | 7 | 8 | 79 | passes |
| [APP/PS1 (APPswe/PS1dE9, line 85)](kb/models/app_ps1.yaml) | 14 | 14 | 12 | 6 | 7 | 101 | passes |
| [Ifnar1 knockout (tm1Agt)](kb/models/ifnar1_ko.yaml) | 10 | 8 | 3 | 7 | 6 | 73 | passes |
| [Tg-SwDI](kb/models/tg_swdi.yaml) | 11 | 11 | 10 | 8 | 7 | 87 | passes |
| [Lrat-cre](kb/models/lrat_cre.yaml) | 6 | 1 | 3 | 3 | 5 | 36 | passes |
| [Scn1a knockout (tm1Kea)](kb/models/scn1a_ko.yaml) | 11 | 12 | 5 | 12 | 7 | 67 | passes |
| [Foxp3-DTR (DEREG)](kb/models/foxp3_dtr.yaml) | 7 | 12 | 7 | 7 | 5 | 52 | passes |
<!-- findings:end -->

## Run it

```bash
uv sync
```

This is a [uv](https://docs.astral.sh/uv/) project: `uv sync` creates `.venv` from
`uv.lock`, with the test dependencies. The entry point lives in that venv rather
than on `PATH`, so a bare `strainmech` gives `command not found`. Every command
below carries its `uv run` prefix; `source .venv/bin/activate` once per shell
drops the need for it.

```bash
uv run strainmech catalog      # snapshot the 20 MMRRC records        -> data/catalog/
uv run strainmech harvest      # build the corpus for every model     -> data/corpus/<model>/
uv run strainmech stats        # per-model and overall statistics     -> stats.json, overview.json
uv run strainmech pack 5xfad   # evidence pack for one model          -> data/evidence_packs/
uv run strainmech prompt       # list the strain research prompts; name one to print it
uv run strainmech validate     # check every card in kb/models/
uv run strainmech export       # dismech `animal_models` blocks       -> exports/dismech/
uv run strainmech render       # the report                           -> reports/index.html
uv run strainmech annotations  # MMRRC and MGI phenotype annotations  -> data/annotations/*.parquet
```

Every stage takes model ids (`uv run strainmech harvest scn1a_ko lrat_cre`). Records are
cached per identifier under `.cache/`, so a re-run only fetches what is new.

Copy `.env.example` to `.env`, which is gitignored, before harvesting. NCBI asks
automated clients for a contact address and throttles traffic that gives none, so
`NCBI_EMAIL` is sent as the `email` parameter on E-utilities requests and passed
to reference validation; `NCBI_API_KEY` is optional and raises the rate limit
from 3 to 10 requests per second, which is the difference between an hour and
twenty minutes for a full harvest. Neither value is committed.

Curating a card is described in [docs/curation-guide.md](docs/curation-guide.md).
Two helpers support it: `uv run strainmech find <model> "<regex>"` searches a
model's abstracts, and `uv run strainmech term --search mp "<label>"` looks up
ontology terms.

## Going past abstracts: the strain research prompt

A card is curated from abstracts, so the ages, effect sizes, cohort sizes and
negative results that live only in full text are the gap in every one of them.
`strainmech prompt <slug>` renders a deep-research prompt that asks for exactly
those, for **one strain** rather than one model, and asks the identity question
first: which publications are about this strain rather than about another strain
sharing its common name.

```bash
uv run strainmech prompt                        # the strains a prompt exists for
uv run strainmech prompt 034848_5xfad_b6        # print it; pipe it to a provider
uv run strainmech prompt 034848_5xfad_b6 --vars # the variables, as JSON
uv run strainmech prompt 5xfad_genotype         # the same transgene on every background
```

A spec that names a model and no stock number renders the **genotype-level**
prompt instead. It asks what the allele set shows in every strain that carries
it — the distributed strains, and any strain made by a laboratory's own
backcross — and makes identifying each paper's strain the first question. Its
phenotype catalogue has a row per strain and closes each phenotype with a verdict:
consistent across backgrounds, differs by background, one background only, or
background unknown. Use it to learn which findings travel with the genotype, and
the strain-level prompt to learn what may be claimed about one orderable strain.

### Making a strain promptable

A prompt exists for a strain only once someone has written it a spec, and a spec
can only target a dismech entry this repository has indexed. Nothing about a
strain makes it ineligible; the gate is the index, which holds nine of dismech's
4,500-odd disorders and modules because it grows an entry at a time.

1. **Choose the dismech entry the strain informs.** Depth is not the thing to
   optimise: `IPEX_Syndrome` is the thinnest entry indexed, at three
   pathophysiology nodes, and a run against it still produced seven links. What
   decides a run's worth is whether the entry is the right biology — a tool line
   aimed at a disease it merely reports on yields a report that obliges.
2. **Register the entry in `config/strains.yaml`**, as `dismech_entries` on the
   model, or in top-level `extra_dismech_entries` where only a research spec
   targets it. Naming an entry on the indexer's command line writes it too, but
   an unregistered entry is dropped from every later no-argument run and from
   `--all`, so it silently falls out of maintenance.
3. **Index it**, which pins it to one dismech commit:
   `uv run python scripts/build_dismech_index.py ../dismech --rev origin/main`
4. **Write the spec** in `templates/strain_research/<stock number>_<short name>.yaml`.
   Three keys tie it to this repository (`model`, `stock`, `entry`) and eight are
   judgement. Leave `stock` out, and name the file `<model>_genotype.yaml`, for a
   genotype-level spec. Write the three, run `uv run strainmech prompt <slug>`, and the
   refusal lists the eight still owed — the authoring checklist, free.
   [docs/curation-guide.md](docs/curation-guide.md) describes each field.
5. **Check it before paying for a run:** `uv run pytest tests/test_research_prompt.py`
   verifies the stock belongs to the model, the catalog URL carries that stock's
   own number, and every node in `candidate_nodes` exists in the indexed entry.
   Cheaper than learning from a finished report that section 7 targeted nothing.
6. **Render and read it**, then dry-run it, then spend the run.

Print it before spending a run — the prompt is the whole experiment. To send it:

```bash
uv sync --group research                     # deep-research-client, from PyPI
export OPENSCIENTIST_API_KEY=...            # or the provider's own variable
scripts/run_research.sh 032050_foxp3_dtr openscientist
```

Dry-run it first. It costs nothing and exercises the whole path — render,
provider call, citation split, reference resolution, term lookup:

```bash
ENABLE_MOCK_PROVIDER=true scripts/run_research.sh 032050_foxp3_dtr mock
```

`deep-research-client providers` lists what is available and what each
unavailable one is missing. Nothing here stores a credential. Pass provider
parameters straight after the provider, with no `--` separator —
`--param max_iterations=3` is the one that governs what a run costs. Output
goes to `research/` and **is
committed**: a report is the evidence behind whatever a card later claims, and
the rendered prompt beside it is exactly what was sent.

Set `DISMECH_DIR` to a dismech checkout to reuse its reference and term caches,
which are large and already resolve most of what these reports cite. Without it
the caches here start empty under `.cache/` and fill as runs resolve citations.
Either way the client gets its own cache directory and never writes to
`references_cache/`, which is what `strainmech validate` checks every quote in
every card against. dismech's `just mmrrc-strain-research openscientist <slug>`
is the same run driven from that side, against the specs committed there.

### Running it from Claude Code on the web

The runner needs no dismech checkout, which matters in a cloud session where
cloning 160,000 files to borrow a cache is not worth it. In the session:

1. `uv sync --group research`
2. Give it `OPENSCIENTIST_API_KEY` as a secret. Optionally `NCBI_EMAIL`, so
   reference validation identifies itself to NCBI, and `NCBI_API_KEY`.
3. `scripts/run_research.sh 032050_foxp3_dtr openscientist`
4. Commit `research/` and push. A cloud session is not durable; the report
   exists only once it is on a branch.

A run can take the better part of an hour — the provider's default is five
research iterations and a 3600-second timeout — so start it before you need it
and expect to wait. `strainmech prompt` works on a fresh clone with no cache and
no network, because everything it reads is committed.

Term validation uses this repository's [conf/dr_ontologies.yaml](conf/dr_ontologies.yaml)
rather than dismech's, for two reasons the dry run found. dismech curates human
disease and so lists HP but not **MP** — and a report about a mouse asked for
human phenotype terms will either give the wrong vocabulary or none, when every
phenotype in `kb/models/` carries a Mammalian Phenotype term because that is what
the catalog records. And the stock registries have to be named: left out, a
report's own `MMRRC:032050` comes back `NOT_CONFIGURED` and sets `needs_review`,
so every run would be flagged over the identifier it was asked to carry.

The prompt comes from dismech, where `just mmrrc-strain-research` drives it
against a provider (branch `research/mmrrc-strain-phenotype-template`, issue
[#19899](https://github.com/monarch-initiative/dismech/issues/19899)). What this
repository adds is that most of it is no longer typed: the stock's nomenclature,
holding centre and catalog URL come from `data/catalog/`, the mechanism nodes a
link may target from `data/dismech_index/`, the definition of the link itself
from dismech's own schema, and section 1 carries what the harvest here already
found — how many papers cite this stock and by what kind of citation, how many
name the model without placing it, how many candidate numbers were rejected, and
how many papers cite the sibling stock instead.

What stays hand-written is the judgement a run cannot be given any other way, in
`templates/strain_research/<slug>.yaml`: which sub-lines the strain is confused
with (`anchors_to_avoid`), what has to be done to the animal before anything is
seen (`intervention_required`), which background confounds bear on its readouts,
which nodes are worth testing against, and what the strain cannot show.

Three strain-level specs are committed, as three shapes rather than three
examples, and one genotype-level spec, `5xfad_genotype`, for the model whose two
strains differ only in background:

| Spec | Shape | Target | Expected link |
|---|---|---|---|
| `034848_5xfad_b6` | Disease model; phenotype is constitutive and age-driven | `Early-Onset_Autosomal_Dominant_Alzheimer_Disease` | `PARTIALLY_RECAPITULATES` |
| `015231_f2rl3_par4` | Tool line; phenotype needs an injury model | A node inside the `thrombogenesis` module | `PERTURBS` |
| `032050_foxp3_dtr` | Tool line; phenotype needs a toxin, and reverses | `IPEX_Syndrome` | `PERTURBS`, at most `PARTIALLY_RECAPITULATES` downstream |

The third is why `intervention_required` exists. DEREG has almost no phenotype
until diphtheria toxin is given, so the protocol is the independent variable
rather than a method detail: the dose, the age, how completely the depletion
worked, whether it reversed, and what the toxin does to a non-carrier are all
part of every phenotype the line has. The phenotype table carries an
`intervention` column for the same reason.

`strainmech prompt` refuses to render a prompt with a placeholder left in it, and
`pytest` checks every committed spec: that its stock is one of that model's
stocks, that its catalog URL carries that stock's own number, and that every node
it lists exists in the indexed entry.

## Layout

| Path | Contents |
|---|---|
| `config/strains.yaml` | The 20 strains grouped into 18 models: names searched, MGI alleles, equivalent stock numbers, dismech entries. The one file a curator edits to change what is harvested |
| `src/strainmech/` | The pipeline. `harvest.py` (search and verification), `stats.py`, `evidence_pack.py`, `validate.py`, `render.py`, `schema/strainmech.yaml` (the card data model) |
| `kb/models/` | Mechanism cards, one YAML file per model |
| `conf/dr_ontologies.yaml` | The ontologies a research report is asked to cite and checked against |
| `templates/strain_research.md` | The deep-research prompt for one strain, with `{placeholders}` |
| `templates/genotype_research.md` | The deep-research prompt for one genotype across every strain that carries it |
| `templates/strain_research/` | One spec per strain or per genotype: the judgement the prompt cannot derive |
| `data/catalog/` | Snapshot of the MMRRC records used for the run |
| `data/corpus/<model>/` | `papers.tsv` (every paper, its group and how it was found), `stock_contexts.tsv` (the sentence around each stock number), `harvest.json` (queries and counts), `stats.json` |
| `data/evidence_packs/` | The abstracts each card was curated from, and why each was selected |
| `data/dismech_index/` | The human-disease mechanism nodes cards align to, with the dismech commit they were read from |
| `data/dismech_schema/` | dismech's definition of a model-to-mechanism link, slot by slot, generated from its schema by its own emitter |
| `references_cache/` | The exact PubMed and catalog text every quote is checked against |
| `exports/dismech/` | Cards re-arranged as dismech `animal_models` entries |
| `reports/index.html` | The report |

## Limits

- Cards are curated from titles and abstracts. Detail that lives only in full
  text is missing, and silence in a card is not evidence of absence. The strain
  research prompt is the intended way past this, and no report from it has been
  run yet, so no card has been improved by one.
- Name searches depend on the alias lists in `config/strains.yaml`. Names shared
  with other alleles (`Ifnar1-/-`, `Klf4 flox`) are counted but not harvested,
  so those models rest on stock citations and MGI curation.
- Full-text search covers PubMed Central only, roughly the open and
  funder-deposited literature. Stock-citation counts are a floor.
- A paper that cites a stock number bought the mice there or says so; it does
  not prove the colony was still on the catalog background when the work was done.
- Disease areas and dismech links in the config were assigned quickly and are a
  starting point.

## Relation to dismech

Nothing here writes to dismech. Cards reuse dismech's evidence item, term
descriptor and model-to-mechanism link shapes, read dismech's mechanism nodes
as alignment targets (`scripts/build_dismech_index.py`), and can be exported as
`animal_models` entries for a dismech curator to review.

What is copied in from dismech is copied at one commit and committed here, so
this repository needs no dismech clone to run:

```bash
uv run python scripts/build_dismech_index.py ../dismech --rev origin/main
```

That writes `data/dismech_index/<entry>.json` for each entry named in
`config/strains.yaml` (as `dismech_entries` on a model, or in the top-level
`extra_dismech_entries`, which is where an entry only a research spec targets
goes), and `data/dismech_schema/link_slot_definitions.md` by running dismech's
own emitter. Each records the commit it was read from.

An entry already indexed is left at its commit unless you name it or pass
`--all`, because re-reading one re-pins the alignment targets of every card
curated against it, and each card records the dismech commit it was curated
against. When you do re-read one, re-run `strainmech validate`: a node that was
renamed upstream breaks the cards that link to it, which is the point of
checking.

Two entries are indexed for the research prompts rather than for the cards:
`Early-Onset_Autosomal_Dominant_Alzheimer_Disease` and the `thrombogenesis`
module, which dismech issue
[#19899](https://github.com/monarch-initiative/dismech/issues/19899) names as the
destinations for 5XFAD and for the F2rl3 knockout. The cards in `kb/models/` are
still aligned to the broader `Alzheimer_Disease` entry; where a card and a
research spec disagree about the destination, the spec is the later judgement.
