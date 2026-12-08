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
| `data/evidence_packs/<id>.md` | Catalog text for each stock, the human-disease mechanism nodes from dismech (alignment targets), and 120 selected abstracts with the reason each was selected |
| `src/strainmech/schema/strainmech.yaml` | The data model. Slot names, required fields and permitted values |
| `strainmech find <id> "<regex>"` | Search every abstract in the model's corpus, for questions the pack does not answer |
| `strainmech term <CURIE>` / `strainmech term --search mp "<label>"` | Look up an ontology term; search by label |
| `strainmech validate <id>` | Check the card. Run it until it reports `OK` |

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
   `strainmech term --search`. If no term fits, give `preferred_term` only and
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
- **Keep the stock in view.** Most papers name the model and not the stock or
  background. When a statement is known to apply to one stock (the paper cites
  its number, or names the background), say so in the text and list the stock in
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

**`strains`** One entry per MMRRC stock, copied from the pack: CURIE, RRID,
full designation, background, equivalent stock numbers, the GQC summary quoted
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
section matters most to the catalog, because it is what distinguishes one stock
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
