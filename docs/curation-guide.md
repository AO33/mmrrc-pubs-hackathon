# Curating a mechanism card

A mechanism card (`kb/models/<model id>.yaml`) is a structured, quoted summary of
what the literature says about one mouse model: what the genetic alteration does,
step by step; which phenotypes follow; which parts of the human disease it does
and does not reproduce; and what changes the result (background, sex, age,
transgene behaviour). It is written by an AI agent or a person from a bounded
evidence pack, then machine-checked.

The card is for two readers: a researcher choosing a strain from the MMRRC
catalog, and a curator deciding what to add to the catalog record. Write for
them. A card that says less but is right is better than a longer one that
overstates.

## Inputs

| File | What it is |
|---|---|
| `data/evidence_packs/<id>.md` | Catalog text for each strain, the human-disease mechanism nodes from dismech (alignment targets), and 120 selected abstracts with the reason each was selected |
| `src/strainmech/schema/strainmech.yaml` | The data model. Slot names, required fields and permitted values |
| `uv run strainmech find <id> "<regex>"` | Search every abstract in the model's corpus, for questions the pack does not answer |
| `uv run strainmech term <CURIE>` / `uv run strainmech term --search mp "<label>"` | Look up an ontology term; search by label |
| `uv run strainmech validate <id>` | Check the card. Run it until it reports `OK` |

## Rules that the validator enforces

1. **Quotes are exact.** `snippet` is copied word for word from the title or
   abstract of the cited PubMed record as printed in the pack (or from the
   catalog text for `MMRRC:` references). Join two passages of the same abstract
   with ` ... `. Do not fix spelling, expand abbreviations or change tense.
   Most failed checks are a quote that opens on a tidied-up subject ("we found
   ..." where the abstract reads "We backcrossed ... and found"): copy one
   unbroken span and start it where the abstract's own words start.
2. **One reference per evidence item.** The quote must come from the record its
   `reference` names.
3. **Ontology terms are looked up, not recalled.** Every `{id, label}` pair is
   checked at its source; the label must be the term's own label. Use
   `uv run strainmech term --search`. If no term fits, give `preferred_term` only and
   leave `term` out. Labels printed in the catalog text can be older synonyms
   (the catalog's "hypoactivity" is MP:0001402 "decreased locomotor activity"),
   so look those up too.
4. **Names are keys.** `downstream[].target`, `modifiers[].affects` and
   `human_alignment[].model_mechanisms` must repeat the `name` of a mechanism or
   phenotype in the same card exactly. `human_alignment[].target` must repeat a
   dismech node name exactly as listed in section 2 of the pack.

## Rules the validator cannot enforce

- **Say only what the quote says.** A `description` may connect and summarise,
  but each factual claim in it needs a quote that states it. If the abstracts
  only imply something, leave it out or say it is implied.
- **Only this model.** Many abstracts compare several models. Quote the part
  about this one. Do not transfer a finding from another model.
- **Keep the strain in view.** Most papers name the model and not the strain or
  background. When a statement is known to apply to one strain (the paper cites
  its number, or names the background), say so in the text and list the strain in
  `strains` where the slot exists. Never guess which background a paper used.
- **Mouse and human stay separate.** `mechanisms` and `phenotypes` describe the
  mouse. Statements about the human disease belong in `human_alignment`.
- **Report disagreement.** Where papers conflict, include both with
  `supports: SUPPORT` and `supports: REFUTE` on the same node.
- **Prefer primary reports.** Use a review's abstract only when no primary
  abstract states the point, and set `evidence_source: OTHER`.

## What goes in each section

**`summary`** Two to four sentences. What the model is, what it reproduces, and
the single caveat a buyer most needs.

**`strains`** One entry per MMRRC strain, copied from the pack: CURIE, RRID,
full designation, background, strain type, equivalent repository numbers, the GQC summary quoted
from the catalog, the GQC report link.

**`genetic_components`** One entry per engineered element. Transgenes: human
genes carried (`hgnc:`), the variants in the paper's notation, the promoter.
Knockouts and floxed alleles: the mouse gene (`MGI:`), what was removed. Give
the MGI allele where the catalog lists one, written `Gene<allele>`.

**`modeled_conditions`** What the model is used to study, with a MONDO term
and the dismech entry name where one is given in the pack. A Cre driver is
`TOOL_FOR`, an infection-permissive host is `SUSCEPTIBLE_HOST`.

**`mechanisms`** The model's own causal chain, typically 6 to 14 nodes, from
the genetic alteration to tissue-level change. One node per distinct step.
Give `onset` where an abstract states an age. Link nodes with `downstream` only
where a paper shows or states the dependency; an edge with its own evidence is
best. For a tool strain the "mechanism" is how the tool works: where the driver
is expressed, what is recombined or depleted, how completely, and where it is
active outside the intended cell type.

**`phenotypes`** Observable outcomes with a Mammalian Phenotype term, the age
at onset and the genotype in which it was seen. Phenotype nodes can be targets
of `downstream` edges.

**`human_alignment`** One entry per dismech node the literature lets you
judge. Use the relationship that fits:

| Relationship | Use when |
|---|---|
| `RECAPITULATES` | The mouse shows the same process |
| `PARTIALLY_RECAPITULATES` | Some of it, or with a stated difference; `limitations` required |
| `FAILS_TO_RECAPITULATE` | Papers report it absent; `limitations` and evidence required |
| `PERTURBS` | The model manipulates the node (a knockout of the gene the node is about) |
| `MEASURES` | The model is used as a readout of the node |
| `RESCUES` | An intervention in the model corrects the node |

Do not force a link for every node. A node with no entry means "the pack does
not say", which is itself useful to a reader.

**`modifiers`** What changes the phenotype: genetic background, sex, age,
parental origin, zygosity, transgene copy-number loss or drift, passenger
variants (for example a retinal degeneration allele carried by the background),
housing or microbiome. State direction and size where the abstract does. This
section matters most to the catalog, because it is what distinguishes one strain
from another.

**`applications`** and **`limitations`** What the model is used for in
practice; what it cannot show.

**`catalog_suggestions`** Concrete proposals for the MMRRC record, each ready
for a curator to accept or reject: Mammalian Phenotype terms to add (give the
terms), references to list, a phenotype description, special considerations
(a background-specific caveat), suggested controls, disease annotation. Compare
with section 1 of the pack so that you propose what is missing, not what is
already there. List the supporting PMIDs in `supported_by`.

**`curation`** `status: AI_DRAFT` for an agent-written card,
`curated_by`, today's date, the harvest date from the pack header, the dismech
commit from `data/dismech_index/`.

## Evidence item

```yaml
evidence:
  - reference: PMID:17021169
    supports: SUPPORT            # SUPPORT | REFUTE | NO_EVIDENCE
    evidence_source: MODEL_ORGANISM   # MODEL_ORGANISM | IN_VITRO | HUMAN_CLINICAL | COMPUTATIONAL | OTHER
    snippet: "exact words from the abstract"
    explanation: One sentence on why the quote supports the statement.
```

## Limits to state plainly

Cards are curated from titles and abstracts. Details that live only in full
text (exact ages, effect sizes, methods) are under-represented, and the absence
of a statement in the pack is not evidence that something does not happen. A
card stays `AI_DRAFT` until someone who works with the strain has read it.

## Going past the pack: a strain research prompt

A pack is a bounded set of abstracts, and the limit above is a property of that
boundary rather than of the literature. `uv run strainmech prompt <slug>` renders a
deep-research prompt that asks a provider for what abstracts do not carry: the
ages and sexes behind each phenotype, the background each finding is on, the
cohort sizes, the things looked for and not found, and the published failures to
replicate. It asks about **one strain**, not one model, and it asks the identity
question first, which is the one a name-based pack cannot answer.

Where the question is about the genotype rather than one strain — what the same
alleles show in each strain that carries them — write a spec with no
`strain`. It renders `templates/genotype_research.md`, which asks first which
strain each paper is about, catalogues each phenotype with a row per
strain, and closes each with a verdict on whether it travels with the
genotype. A head-to-head comparison in one study is treated as evidence of a
background effect; two papers set side by side are treated as a lead.

`scripts/run_research.sh <slug> <provider>` sends it and writes the report, the
citation list and a log to `research/`, resolving every reference and ontology
term the report cites on the way. Print the prompt first, read it, and spend the
run deliberately: the prompt is the experiment.

A report that comes back is a source to curate a card from, with the same
discipline as any other. An abstract quoted in a report still has to be quoted
from the record itself, and a claim the report makes without a quote is a claim
with no evidence. This matters more than it sounds: `strainmech validate` checks
every snippet against the cited *abstract*, so a statement a report marks as
coming from full text cannot be carried as evidence at all. Put it in
`description`, `notes` or `intervention` instead.

### Authoring a spec

One YAML in `templates/strain_research/`, named `<MMRRC number>_<short name>`.
It carries three keys that tie it to this repository, and eight that are the
curator's judgement:

| Key | What it is |
|---|---|
| `model` | A model id in `config/strains.yaml` |
| `strain` | One of that model's strains, as `MMRRC:034848-JAX`. Omit it for a genotype-level spec, which covers every strain of the model and is named `<model>_genotype` |
| `entry` | A dismech entry indexed in `data/dismech_index/` |
| `common_name` | What the line is called in papers, with the background if it distinguishes it |
| `allele_notes` | The alleles, and what the run must establish about them from the originating publication rather than from memory |
| `anchors_to_avoid` | The sibling lines, other alleles of the same gene, crosses and human-genetics literature a finding must not be transferred from. The field that earns its place: matching a node or a line on its name is the failure these runs actually produce |
| `intervention_required` | What has to be done to the animal before anything is seen — the agent or challenge, the dose, the route, the schedule and the age at which it starts — and what is measured to show it worked. For a depletion, Cre-dependent or injury line this governs every phenotype the line has, so the run must report it per finding rather than once. Write `None` and say why where the phenotype is constitutive |
| `background_and_confounds` | The confounds that bear on *these* readouts — a passenger variant, a species difference in the receptor repertoire, an assay whose result depends on the agonist |
| `dismech_target` | The entry in prose: what it covers, what it already carries, and what the scope mismatch with this strain is |
| `candidate_nodes` | The nodes a link may target, as a bare list in cascade order, with commentary in a paragraph *under* the list |
| `does_not_model` | What the strain cannot show, each item to be answered explicitly. Keep "the organism cannot have this feature" apart from "this line does not show it" |

Two optional keys drop blocks of the template, because what a run costs is the
number of literature questions it is asked rather than the length of the text
asking them. `focus: background_contrast` drops the dismech link-slot
definitions and the link proposal, the treatment-and-rescue asks, and the
generic model-fidelity prose, so the report stops at the cascade matrix.
`intervention: none` drops the protocol asks — dose, route, schedule, depletion
efficiency — for a genotype whose phenotype is constitutive, where each of them
searches for something that is not there. Both keep the spec's own prose and the
numbering of all nine sections; leave them out and the whole template renders.

Everything else is derived and a spec may not set it: the nomenclature, holding
centre and catalog URL (for a genotype-level spec, the alleles and the list of
strains with their backgrounds) come from the catalog snapshot, the harvest counts in
section 1 from `data/corpus/`, and the definition of the link object from
dismech's schema. `uv run pytest tests/test_research_prompt.py` checks that the strain
belongs to the model, that the catalog URL carries that strain's own number, and
that every node listed exists in the indexed entry — which is cheaper than
finding out from a finished report that section 7 targeted nothing.

The three committed specs are three shapes rather than three examples.
`034848_5xfad_b6` is a disease model aimed at a disorder entry, expecting
`PARTIALLY_RECAPITULATES`. `015231_f2rl3_par4` is a tool line aimed at a node
inside a mechanism module, expecting `PERTURBS`: a receptor knockout in an injury
model is a reagent, and a prompt that asks it to recapitulate a disease invites a
report that obliges. `032050_foxp3_dtr` is a tool line aimed at a disorder entry
that carried no model at all, expecting `PERTURBS` upstream and nothing above
`PARTIALLY_RECAPITULATES` downstream, because the line has no phenotype of its
own and every finding belongs to a toxin protocol.

`032050_foxp3_dtr` is also the one with a report and a card to read beside it:
`research/032050_foxp3_dtr-deep-research-openscientist.md` and
`kb/models/foxp3_dtr.yaml`. The spec, the prompt it rendered, the report it
produced and the curation drawn from it are the worked example of this loop.
