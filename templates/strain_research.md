# MMRRC Strain Phenotype Research Template

## The strain

<!--
Rendered by `strainmech prompt <slug>` from a spec in
templates/strain_research/. Ported from dismech's
templates/mmrrc_strain_research.md, where a run is driven by
`just mmrrc-strain-research`; here the strain's identifiers, its catalog
record and the harvest counts in section 1 are read from this repository's
own pipeline rather than written by hand.
-->


- **MMRRC stock number:** {stock_id}
- **RRID:** {rrid}
- **Equivalent stock numbers at other repositories:** {equivalent_stocks}
- **Common name:** {common_name}
- **Full strain nomenclature:** `{strain_nomenclature}`
- **Holding centre:** {holding_centre}
- **MMRRC catalogue record:** {mmrrc_url}
- **Alleles and how they were made:** {allele_notes}

**Terms.** In the MMRRC's usage, and throughout this prompt, a **strain** is an
allele (or allele set) on a genetic background. The same allele on a different
background is a different strain; so is a different allele of the same gene on
the same background. A **stock number** is the catalogue number under which a
repository distributes one strain. The **common name** names the allele and
usually covers several strains, so it does not identify this one.

## Target question

dismech records animal models and links each one to the mechanism nodes of a
human disease it informs. This strain is distributed and orderable, so a
curator can state exactly which animals a claim is about — but only if the
literature can be tied to *this* strain, this allele on this background, rather
than to a family of strains sharing its common name.

Report **what has been observed in this strain, at what age, in which sex, on
which background, and with what reproducibility** — and separately, **what has
been looked for in it and not found.**

A negative or failed result is as useful as a positive one. Report it with the
same care and the same citation.

### Citation discipline

Every claim MUST cite a primary-literature source by PMID (or DOI) and include a
short verbatim quote from the cited paper that contains the claim. Do not
paraphrase a quote. Do not invent an identifier. If a claim rests on full text
rather than the abstract, say so. If a claim rests on a database record (MGI, the
MMRRC catalogue, a vendor datasheet) rather than on a paper, say which record and
do not present it as literature.

Where the literature is empty, write that it is empty. Do not fill a gap with a
plausible finding from a related strain.

---

### 1. Is the published work actually about this strain?

This is the first question and it governs every answer after it. The same common
name is routinely applied to strains that differ in background, in transgene copy
number, in which alleles are present, or in whether a floxed allele has been
crossed to a driver.

- Which publications name this strain's stock number, its RRID, an equivalent
  stock number listed above, or its exact nomenclature? Quote the sentence in which they do.
- Which publications study the same allele(s) but **cannot** be shown to use this
  strain? List them separately, and say what distinguishes them — a different
  background, a different sub-line, a different donating investigator, a
  different copy number, a different driver.
- Name the originating publication for the allele, and the publication that
  describes the strain as deposited, if they differ.
- Report the MGI allele identifier for each allele, and the MGI genotype or
  strain identifier for this strain if one exists. Give the identifier only if you
  read it from MGI; otherwise say it was not found.

{anchors_to_avoid}

{harvest_findings}

### 2. What the allele does

- For each allele: the construction (targeted deletion, knock-in, transgene,
  conditional, reporter, driver), what it removes, replaces or adds, and whether
  any selection cassette or tag remains.
- Is the allele reported to be null, hypomorphic, gain-of-function, dominant
  negative, or a reporter with no functional consequence? Quote the evidence.
- For a transgene: insertion site if known, copy number, and the promoter driving
  it. For a conditional allele: which driver lines it has been used with, and the
  reported recombination efficiency and off-target recombination in each.
- For a driver or reporter line: what it is *for*. A Cre or DTR line is a tool,
  and the phenotypes reported in it are often driver artefacts rather than models
  of anything.
- Does the allele itself carry a phenotype in the absence of any cross — Cre
  toxicity, transgene insertional disruption, reporter overexpression?

### 3. Zygosity, background and the other factors that move the result

#### What has to be done to the animal before anything is seen

{intervention_required}

Where the strain needs an intervention — a toxin, a tamoxifen course, a driver
cross, an injury model, an infection, a diet — that intervention is part of
every phenotype it has, and a phenotype reported without it is a different
claim. Report, with citations:

- The protocol itself, each time it varies: agent, dose, route, schedule, and
  the age at which it was given. Where published protocols differ, give the
  range and say which findings used which.
- How completely it did what it was meant to do, measured rather than assumed —
  the depletion efficiency, the recombination efficiency, the knockdown — in
  each tissue examined, and in which tissues it was never measured.
- Whether the effect is transient. If the depleted or recombined population
  recovers, give the time course, and say which findings were made inside that
  window.
- What the intervention does on its own. The agent given to a wild-type or
  non-carrier littermate is the control that matters, and a reported effect of
  the agent alone belongs here.
- Where the intervention is reported to be lethal, toxic or to need a reduced
  dose, say so: that is the practical limit on what the strain can be asked.

Keep the strain's own phenotype apart from the consequence of the intervention.
An unmanipulated carrier may be entirely normal; that is a finding, and it is
not the same finding as what happens after the intervention.

#### The same allele on another background

A phenotype belongs to a strain — an allele *on a background* — not to the
allele alone. Section 1 keeps other strains that carry this allele out of this
strain's findings; that rule stands. Here they come back in as the comparator:
what the same allele does on a different background is the only evidence of
which findings travel with the allele and which belong to the background.

Where the allele exists on more than one background — as another distributed
strain (the harvest findings in section 1 name any), or as a strain made by
backcross in an individual laboratory — report the contrast phenotype by phenotype:

| field | content |
|---|---|
| phenotype | as named in section 4 |
| readout / assay | the same measurement on both sides, or say how the two differ |
| age and sex | for each side; a contrast across different ages or sexes is not a background contrast |
| in this strain | direction and value, with reference and quote |
| in the other strain | which background, direction and value, with reference and quote |
| kind of comparison | `head-to-head` (both backgrounds in one study, under one protocol) or `cross-study` (two papers set side by side) |
| attributed cause | the named variant or locus the authors hold responsible, `background, unspecified`, or `not discussed` |

A head-to-head comparison is evidence of a background effect. A cross-study
contrast is a lead, and a difference between two laboratories' numbers must not
be reported as a background effect on its own. Search specifically for the
head-to-head papers: those that cite both stock numbers, or that name both backgrounds.

Where the allele has been studied on three or more backgrounds, open this
subsection with a matrix instead: one row per phenotype, one column per
background, headed by the background, with `X` where the phenotype is reported
present in that strain, `–` where it was looked for and reported absent or
unchanged, and `?` where it was never measured. Leave no cell empty, so that
"absent" and "never looked for" stay apart. Give the table above underneath it
for the rows where the strains differ.

Keep three things apart, because they are different claims:

- **The background changes what the allele does** — onset, severity or
  penetrance of the allele's phenotype differs between carriers on the two
  backgrounds.
- **The background has a phenotype of its own** — a variant it carries produces
  or masks a readout in carriers and non-carriers alike (a retinal degeneration
  allele in a visual task, a hearing-loss allele in a startle task). Report the
  non-carrier result on each background wherever it is given.
- **The background is not uniform within the strain** — on a mixed or
  incompletely backcrossed background, background alleles segregate from animal to
  animal, so two carriers from one colony can differ at a locus that matters.
  Report which loci are known to segregate, and whether the studies genotyped
  for them or controlled for them.

For every phenotype in section 4 that has been reported on only one background,
write `not compared`. That absence is a finding: it marks a phenotype that
cannot yet be attributed to the allele rather than to the background it was
measured on. Where no other background of this allele has been studied at all,
say so in one sentence and leave the table out.

#### Everything else that moves the result

{background_and_confounds}

Cover each of the following too, and say where the literature is silent:

- **Zygosity.** Which findings are homozygous, which heterozygous, which
  hemizygous for a transgene? Where the strain is maintained hemizygous, what is
  the reported phenotype of homozygotes?
- **Background.** Which findings are on which background, and how is that known
  for each paper — see the placement field in section 4? The comparison between
  backgrounds is reported above; here,
  name any passenger mutation or segregating variant the background carries that
  bears on the readouts (retinal degeneration alleles confounding visual and
  behavioural tasks, strain differences in seizure threshold, complement or
  immune-locus variants).
- **Sex.** Was the phenotype measured in both sexes? Report any sex difference in
  onset, magnitude or penetrance, and say when only one sex was studied.
- **Age.** Give an age or age range for every phenotype. Where a phenotype is
  progressive, give the earliest age at which it is detectable and the age at
  which it is reported as established.
- **Drift and copy-number loss.** Is there published or vendor-documented genetic
  drift, transgene silencing, or copy-number loss in this strain over passages or
  between colonies? Does the literature report a change in phenotype severity
  attributed to it?
- **Husbandry and environment.** Diet, housing, handling, pathogen status,
  microbiome, breeding scheme, or anaesthesia reported to change a readout in
  this strain.
- **Penetrance and variability.** Where reported, give penetrance and
  between-animal variability, and the cohort sizes behind the main findings.

### 4. The phenotype catalogue

This is the body of the report. For each distinct phenotype, give:

| field | content |
|---|---|
| phenotype | what was observed, in the paper's own words |
| readout / assay | the measurement, named specifically (not "behaviour") |
| direction | increased, decreased, unchanged, abolished, restored, or altered |
| value | the quantitative result where one is reported, with units |
| age | age or age range at measurement |
| sex | sexes studied |
| zygosity | homozygous, heterozygous or hemizygous, as the paper states it |
| background | the background as the paper states it, in the paper's own words — not the background this strain is catalogued on |
| background placed by | `stock number` (the paper cites this strain's stock number or its equivalent), `nomenclature` (the full strain name is given), `stated` (described in words: "congenic on", "backcrossed N generations to", "mixed"), `inferred` (from the vendor or the originating laboratory, with nothing said) or `unplaced` |
| control | the comparison animals: non-carrier littermates, or purchased or separately bred wild-type of a named inbred strain. Wild-type animals bought in are not background-matched to a strain on a mixed background; say so where it applies |
| intervention | the protocol from section 3 that this result required, with dose and timing, or `none` where the phenotype is constitutive |
| reference | PMID or DOI |
| quote | the verbatim sentence carrying the result |

Group the phenotypes by organ system or domain. Include biochemical,
histological, electrophysiological, imaging and molecular readouts, not only
organ-level or behavioural ones. Include survival and body weight where
reported.

Mark separately any phenotype that is reported **only** in a review, a
conference abstract, a vendor datasheet, or a database annotation with no
primary citation behind it.

### 5. What was looked for and not found

- Phenotypes explicitly reported as absent, unchanged, or not detected in this
  strain, with the assay used and its sensitivity where stated.
- Phenotypes of the human disease that this strain is reported **not** to
  reproduce.
- Published failures to replicate a phenotype previously reported in this strain,
  and any stated explanation.

### 6. Interventions and rescue

- Treatments, genetic crosses, dietary or environmental manipulations tested in
  this strain, and what each changed. Give the direction and the timing of
  initiation.
- Where a treatment effective in humans was tested, say whether it worked here.
  Where a treatment that worked here failed in humans, say that too.
- A rescue is a mechanistic claim about which step is load-bearing; report what
  was rescued and what was not.

### 7. Mechanism links

The dismech entry this strain would be curated into:

{dismech_target}

The mechanism nodes a link may target:

{candidate_nodes}

For each node, report what this strain shows that bears on it, and then propose
the link field by field using the definitions below. Where this strain bears on
no node in that list, say so rather than stretching one to fit. Where it bears
on a mechanism the list does not contain, describe the mechanism in words — do
not invent a node name.

{link_slot_definitions}

### 8. What this strain does not model

{does_not_model}

Beyond those, name what the strain structurally cannot show: compartments the
mouse lacks, human-specific biology absent from it, quantities the readouts
stand in for rather than measure, and features the organism could express that
this strain simply does not. Keep those two apart — an organism that cannot have
the feature and a strain that merely does not show it are different claims and are
recorded differently.

### 9. Assessment

- In one paragraph: what this strain is good evidence for, what it is weak
  evidence for, and what it is no evidence for.
- The caveats a curator must attach to any link between this strain and a
  mechanism of the disease.
- The single most important thing a curator would get wrong by reading the
  strain's common name and assuming the rest.
