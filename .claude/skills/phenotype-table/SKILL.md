---
name: phenotype-table
description: Build or update the phenotype table of an MMRRC mouse model in this repo - Mammalian Phenotype (MP) terms from the MMRRC catalog, MGI and IMPC, plus phenotypes mined from the model's papers with a verbatim quote and a link for each, then list phenotypes that conflict between papers, stocks or backgrounds. Use when asked to curate phenotypes for a strain, add a strain or a set of papers to the phenotype tables, re-run the phenotype curation, or look for discordant phenotypes.
---

# Phenotype table for an MMRRC model

The result is one table per model (`data/phenotypes/<model>/phenotype_table.tsv`,
shown in `reports/index.html`). Each row is one phenotype statement:

| phenotype (MP label) | MP id | status | genotype, background, sex, age | quote | paper link | source |

Rows come from four sources. Three are gathered by code; you curate the fourth.

| Source | What it is | Who fills it |
|---|---|---|
| MMRRC catalog | the record's phenotype table, term list and free-text description | code (terms), you (free text) |
| MGI | genotype-level annotations for the model's alleles | code |
| IMPC (mousephenotype.org) | calls for a knockout of the same gene: another allele, on C57BL/6N | code |
| Literature | abstracts of the model's papers | you |

The research question behind the table: **where do phenotype reports for the
same model disagree, and does the genetics of the stock explain it?** The MMRRC
Genetic Quality Control (GQC) report says what each stock really is (strain
class, donor regions, how much of the genome still segregates). So while you
curate, the context of a phenotype (which stock, which background, which sex,
what age) matters as much as the term.

## Steps

Run everything from the repository root. `uv sync` once if `.venv/` is missing.

1. **The model must be in `config/strains.yaml` and harvested.**
   `data/evidence_packs/<model>.selection.json` exists for a harvested model.
   For a new strain, add it to `config/strains.yaml` (README, "Adding a model"),
   then run `uv run strainmech catalog`, then `harvest`, `stats` and `pack`
   with the model id.
2. **Gather what exists and build the pack.**

   ```bash
   uv run strainmech gqc <model>
   uv run strainmech phenopack <model>
   ```

   `gqc` reads each stock's Genetic Quality Control report, including the
   ideogram: `data/catalog/gqc_segments.tsv` has one row per chromosome
   segment (GRCm38, Mb) with the background of each haplotype.

   The pack reuses the papers already selected for the model (no new search)
   and writes `data/phenotype_packs/<model>.partN.md`, about 40 papers a part.
   To curate other papers, add them:
   `--add-pmids 12345 67890` (any PubMed ids) or `--stock-cited 20` (up to 20
   more papers per stock that cite its number). Rebuilding the pack keeps
   existing curation only if the papers stay in the same parts, so add papers
   before curating, or accept that later parts shift.
3. **Curate each part** into `kb/phenotypes/<model>/partN.yaml`, following
   "Curating a part" below. Parts are independent: with subagents available,
   give each part to one agent and run them in parallel. Tell each agent to
   read this file and name its model and part; nothing else is needed. A part
   of 40 papers takes an agent about ten minutes and roughly 200,000 tokens,
   so a large model (three parts) is not free: start with the parts you need.
   Have each agent write its file early and add to it, so that an interrupted
   run leaves something behind.
4. **Validate and build.**

   ```bash
   uv run strainmech phenotypes <model>
   ```

   It must end with `OK` for the model. It writes the table, the discordance
   candidates and `data/phenotypes/overview.json`.
5. **Render and test.** `uv run strainmech render` then `uv run pytest`.
6. **Report** to the user: rows per source, how many literature terms are new
   to the catalog, the discordance candidates worth reading (open
   `data/phenotypes/<model>/discordance_candidates.json` and
   `observations.json`, and judge them: many candidates are explained by
   genotype, age or an induction, and you should say which are not), and next
   to each the GQC facts of the stocks involved (`data/catalog/gqc.json`).

## Curating a part

Read the whole part file first. Then write the YAML file, check it, and fix
what the check reports until it prints `OK`:

```bash
uv run strainmech phenotypes <model> --part partN
```

Find terms in bulk. Each query is free text; the tool ranks labels and synonyms:

```bash
uv run strainmech mp "amyloid plaques" "impaired spatial learning" "gliosis" "premature death"
uv run strainmech mp --grep "microglia"        # regular expression over labels and synonyms
uv run strainmech mp MP:0003329                # label, parents and definition of a term
```

### File format

```yaml
model: scn1a_ko
part: part1
curation:
  status: AI_DRAFT
  curated_by: "AI curation agent (unreviewed)"
  date: "2026-12-09"            # today
annotations:
  - mp_id: MP:0002064
    mp_label: seizures
    status: PRESENT             # PRESENT | ABSENT
    attribution: MODEL          # MODEL | CONDITIONAL | DRIVER
    genotype: "heterozygous (Scn1a+/-)"
    background: "(C57BL/6J x 129S6/SvEvTac)F1"   # only if the source states it
    sex: both                   # male | female | both; leave out if not stated
    age: "from postnatal day 18"                  # leave out if not stated
    condition: ""               # induction or challenge it depends on; leave out if none
    reference: PMID:24152123
    snippet: "exact words from the title or abstract"
    note: ""                    # optional, one short clarification
no_phenotype:
  - reference: PMID:12345678
    reason: REVIEW              # REVIEW | NO_PHENOTYPE_STATED | INTERVENTION_ONLY | DIFFERENT_MODEL | NO_ABSTRACT
observations:
  - kind: BACKGROUND_EFFECT     # DISCORDANCE | BACKGROUND_EFFECT | SEX_EFFECT | AGE_EFFECT | CONDITION_EFFECT | DRIFT_OR_COPY_NUMBER | CATALOG_MISMATCH | OTHER
    summary: "Seizures and early death in F1 hybrids; no overt phenotype on 129S6 (PMID:24152123)."
    phenotypes: [MP:0002064, MP:0002083]
    references: [PMID:24152123]
```

The schema is `src/strainmech/schema/phenotypes.yaml`.

### What is a row

One row = one phenotype of **this model's mouse**, in one genotype and context,
as one paper (or the catalog text) states it.

- Annotate every phenotype of the model the abstract reports: typically one to
  six rows a paper. Different phenotypes get different rows. The same
  phenotype at two ages or in two sexes with different outcomes gets two rows.
- **Baseline, not intervention.** In a treatment paper, annotate what the
  abstract says about the untreated model ("5XFAD mice show memory deficits,
  which X rescued": the memory deficit is a row, the rescue is not). If the
  abstract reports only the effect of the treatment or of a second mutation,
  list the paper under `no_phenotype` with `INTERVENTION_ONLY`. A baseline
  that is only implied ("X reduced seizures") is not stated: no row.
- **Compound strains.** A paper about the model crossed to another mutant, even
  one with its own name (Tg-SwDI x Nos2-/- "CVN-AD", a humanised APOE cross), is
  `INTERVENTION_ONLY` unless it also reports the model alone. A paper about only
  one of the model's alleles (the Psen1 knock-in parent of 3xTg-AD) may be
  annotated if `genotype` spells that out, which keeps it apart from the model.
- **Mouse only.** Not human data, not cell lines, not another model named in
  the same abstract. A paper about another allele is `DIFFERENT_MODEL`.
- **Reviews** go under `no_phenotype` with `REVIEW`. Annotate a review only
  when it states a phenotype of this model that no primary paper in the part
  states, and say `note: from a review`. The pack's "review" flag comes from
  PubMed and is sometimes wrong: go by the abstract.
- A preprint and its published version are two papers of the pack: annotate
  both and say `note: preprint of PMID:...` on the preprint's rows.
- A change in the level of one gene or protein is not a phenotype unless MP
  has a term for it (amyloid beta, tau, cytokines and many others do: search).
- **The catalog text** (part 1 only, section 1 of the pack): one row per
  phenotype statement in each stock's Phenotype / Special considerations /
  Breeding considerations text, with `reference: MMRRC:<stock id>` and the
  quote copied from that stock's text. Skip the "Mammalian Phenotype Terms"
  list at the end of that text; code already has it.

### `status`

- `PRESENT`: the phenotype was observed.
- `ABSENT`: the paper looked for it and reports it not found, normal or
  unchanged ("did not exhibit seizures", "no neuronal loss", "normal
  lifespan"). Use the term for the phenotype that was looked for (`seizures`,
  `neuron degeneration`, `premature death`) with `status: ABSENT`. These rows
  are what makes conflicts findable, so do not skip them.
- A general statement that the mice are normal ("no overt phenotype", "viable
  and fertile, indistinguishable from wild type") is
  `MP:0002169 no abnormal phenotype detected` with `status: PRESENT`. Use it
  only when normal is the source's overall verdict for that genotype: "viable
  and fertile" followed by a list of defects is not.
- A finding that only a "Strain statement in the full text" line reports can
  be a row: quote that sentence (or part of it) and say `note: from the full
  text`. The table marks such rows. Prefer the abstract when both say it.

### `attribution`

- `MODEL`: caused by the model's own alleles, alone or after the induction the
  model is built for (tamoxifen for an inducible allele, diphtheria toxin for a
  DTR allele, infection of a susceptible host). Put the induction in `condition`.
- `CONDITIONAL`: the model is a floxed allele and the phenotype is that of
  deleting it with a Cre driver. Name the driver in `genotype`
  ("Klf4 fl/fl; Tagln-cre").
- `DRIVER`: the model is a tool (Cre, CreERT2, DTR) and the phenotype comes
  from the other allele it acts on. Name that allele in `genotype`
  ("Lrat-cre; Yap1 fl/fl"). Keep these few: annotate the phenotypes the
  abstract highlights, since they describe the other gene more than this stock.
- A phenotype due only to a second mutation crossed onto the model is not a
  row. The model's own phenotype in that paper still is.

### `mp_id` and `mp_label`

- Search; do not recall identifiers. The check compares each pair with the
  ontology and tells you the right label.
- Take the most specific term the quote supports, and no more specific than
  that. "Memory deficits" is `abnormal learning/memory/conditioning` or
  `impaired learning`, not `impaired spatial learning`, unless the abstract
  names a spatial task.
- Prefer the terms the catalog and MGI already use for the same finding (they
  are printed in section 1 and under each paper), so that the comparison lines
  up. This holds only where the quote supports their term: if the quote says
  more, or something else, the quote decides.
- The catalog sometimes prints an older label for a term. Use the label the
  check gives you.
- If nothing fits after two or three searches, leave `mp_id` out and write a
  short plain name in `mp_label`. The check reports it as a warning, which is
  fine; it marks a gap in MP coverage.

### `snippet`

- Copied word for word from the title or abstract as printed in the pack, from
  one of the full-text sentences printed under the paper, or from the catalog
  text. Do not fix spelling, expand abbreviations or change
  tense. One unbroken span of at least four words, ideally one sentence or
  clause (under about 50 words). Two spans of the same abstract may be joined
  with ` ... `.
- The quote must state the phenotype in the row. A quote that only names the
  model does not count.
- Most failed checks are a quote whose start or end was tidied. Copy from the
  pack file.

### `genotype`, `background`, `sex`, `age`, `condition`

- `genotype`: zygosity or genotype in the source's words ("hemizygous",
  "homozygous", "Scn1a+/-", "5XFAD; Trem2-/-"). If the abstract only names the
  model, write the model's usual name ("5XFAD", "3xTg-AD").
- `background`: **only what the source states**, in the abstract, in the
  catalog text, or in the "Strain statement in the full text" lines printed
  under the paper. Check that such a line is about this model's mice and not a
  control or another line. If nothing states it, leave it out. Never infer the
  background from the model's name, the lab or the stock. The table fills in
  the catalog background of the cited stock by itself and labels it as such.
  Write it as the source does ("backcrossed to C57BL/6J for 10 generations"
  is fine, and so is the source's own spelling, "C57-BL6/J"); the check only
  looks at the strain names in it. A full strain designation the paper prints
  for its mice ("B6C3-Tg(APPswe,PSEN1dE9)85Dbo/Mmjax") is a stated background:
  copy it as written. MGI's background lines are not: they are MGI's reading.
- A trait the source itself blames on the background and not on the allele
  (a tail change "due to the mixed background") stays a `MODEL` row with a
  `note`, plus a `BACKGROUND_EFFECT` observation.
- `sex`: only when the source says which sex was studied or affected. Sex and
  zygosity may be taken from a strain statement line that is plainly about
  this model's mice; then say so in `note` ("sex from the full text").
- `age`: as stated ("4 months", "P21", "by 6 months").
- `condition`: the induction or challenge the phenotype needs ("tamoxifen",
  "diphtheria toxin", "Mycobacterium tuberculosis infection", "high-fat diet",
  "ischemia-reperfusion"), including an ex vivo stimulus ("platelets
  stimulated with thrombin").

### `no_phenotype`

Every paper of the part is either annotated or listed here. The check enforces
this, so nothing is skipped silently. Which reason:

| The abstract... | Reason |
|---|---|
| is a review | `REVIEW` |
| reports only what a drug, diet or other treatment did | `INTERVENTION_ONLY` |
| reports only what crossing the model to another mutant did, or uses the model to rescue or modify another model | `INTERVENTION_ONLY` |
| is about another allele or another model; this one is absent or only named | `DIFFERENT_MODEL` |
| uses the model as a tool or reports methods, expression or molecular detail with no phenotype of the mouse | `NO_PHENOTYPE_STATED` |
| reports human or cell-culture data only | `NO_PHENOTYPE_STATED` |
| has nothing to do with the model (a false match on the stock number) | `DIFFERENT_MODEL` |
| is missing | `NO_ABSTRACT` |

### `observations`

This is where you record what bears on the research question. Add one when:

- two papers (or a paper and the catalog) report the same phenotype
  differently: `DISCORDANCE`, or `CATALOG_MISMATCH` when the catalog is one side;
- a paper itself says the phenotype depends on background, substrain or
  breeding scheme (`BACKGROUND_EFFECT`), on sex (`SEX_EFFECT`), on age
  (`AGE_EFFECT`), on the challenge, assay or disease stage
  (`CONDITION_EFFECT`: protective in one injury model, harmful in another), or
  changes with transgene copy number, colony or generation
  (`DRIFT_OR_COPY_NUMBER`);
- a paper used the model on a background other than the catalog's, even if it
  reports no difference (`BACKGROUND_EFFECT`, and say that it is only a
  difference in provenance);
- a paper cites a stock number but states a background that is not that
  stock's (`CATALOG_MISMATCH`). The catalog text of every stock is printed in
  section 1 of the part 1 pack only; read it there when curating a later part.

Write what differs, between which references, and what the papers say about
why, in two or three sentences. Give the MP ids and the references. Only
report what the texts in the pack support; an observation is a lead for a
person to check, so say when it rests on one sentence. If you add a lead from
your own knowledge (a strain known to carry a modifier allele), put it last
and mark it "(curator's note, not from the pack)".

## What the check enforces

- the file matches the schema, and `model` / `part` match the path;
- every quote occurs word for word in the cited record or in one of its
  full-text sentences printed in the pack (case, punctuation and spacing are
  ignored; words are not);
- every `mp_id` exists, is current, and carries its own label;
- every reference is a paper of the pack or one of the model's stocks;
- a `background` names only strains that the abstract, the catalog text or the
  paper's strain statements name;
- every paper of the part is accounted for, once;
- no row is given twice.

## What it cannot check, and you must

- that the quote supports the term chosen, the status and the genotype;
- that the phenotype belongs to this model and not to a treatment or a second
  mutation;
- that a strain statement used for `background` is about this model's mice.

## Reading the result

`data/phenotypes/<model>/discordance_candidates.json` lists, within one
genotype scope: a phenotype reported present and absent; opposite directions of
the same measure; and "no abnormal phenotype" next to abnormal findings. Each
candidate says in which of background, stock, sex and genotype the two sides
differ. It is a list to read, not a verdict: most candidates are explained by
age, zygosity or an induction. The ones that are not, and whose sides differ in
stock or background, are the cases to take to the GQC report
(`data/catalog/gqc.json`: strain class, donor chromosomes, percentage of the
genome segregating, estimated segregating SNPs, substrains and constructs
detected; `data/catalog/gqc_segments.tsv`: where each donor or substrain
segment lies, in Mb on GRCm38, read from the report's ideogram).

Limits to state when you report: quotes come from titles and abstracts, plus
the few full-text sentences that name a strain;
most papers do not say which stock or background they used; IMPC rows describe
a different allele of the gene on C57BL/6N; the GQC segments describe the
few mice the repository genotyped, at the resolution of the MiniMUGA array, and
reports for crosses and stocks have no ideogram at all, so for those stocks no
part of the genome can be placed.
