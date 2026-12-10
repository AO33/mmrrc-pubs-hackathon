# MMRRC Genotype Phenotype Research Template

## The genotype

<!--
Rendered by `strainmech prompt <slug>` from a spec in
templates/strain_research/ that names a `model` and no `strain`. The sibling of
templates/strain_research.md: that prompt asks about one strain — the allele
set on one background — and treats the other strains as comparators; this one
asks about every strain that carries the allele set, and treats the background
as the variable. Sections 2, 5, 6 and 8, the intervention block and
the "everything else" block are the strain template's text; keep them in step
when either changes.
-->

- **Common name:** {common_name}
- **Genotype:** {genotype}
- **Alleles and how they were made:** {allele_notes}

**Terms.** In the MMRRC's usage, and throughout this prompt, a **strain** is an
allele (or allele set) on a genetic background. **Genotype** here means the
allele set alone, with no background implied: this genotype on two backgrounds
is two strains. A **stock number** is the catalogue number under which a
repository distributes one strain. The **common name** names the genotype and
does not say which strain a paper used.

The MMRRC distributes this genotype as the following strains:

{distributed_strains}

## Target question

dismech records animal models and links each one to the mechanism nodes of a
human disease it informs. A phenotype belongs to a strain — a genotype *on a
background*: the same alleles carried on a different background are a different
strain, and can differ in the onset, severity or presence of what they show.

This report is about **every strain that carries this genotype** — the
distributed strains listed above, and any strain made by backcross or intercross
in an individual laboratory. Report **what has been observed in
carriers of this genotype, on which background, at what age, in which sex, and
with what reproducibility**, so that a reader can see which findings travel with
the genotype and which belong to one background. Report separately **what has
been looked for and not found**, with the background it was looked for on.

**The findings this report exists for are the mechanism-level differences
between strains**: a step in the disease mechanism — a molecular, cellular or
tissue event, of the kind the nodes in section 7 name — that the same genotype
reaches earlier, later, more strongly, more weakly or not at all depending on
the background. An organism-level difference matters here for what it says
about such a step, and a difference that turns out to be the background acting
on the *measurement* rather than on the mechanism must be reported as that.
Everything else in the report is here to establish those differences or to rule
them out.

A negative or failed result is as useful as a positive one. Report it with the
same care and the same citation. "The two strains were compared at this step and
did not differ" is a finding of the first rank.

### Citation discipline

Every claim MUST cite a primary-literature source by PMID (or DOI) and include a
short verbatim quote from the cited paper that contains the claim. Do not
paraphrase a quote. Do not invent an identifier. If a claim rests on full text
rather than the abstract, say so. If a claim rests on a database record (MGI, the
MMRRC catalogue, a vendor datasheet) rather than on a paper, say which record and
do not present it as literature.

Where the literature is empty, write that it is empty. Do not fill a gap with a
plausible finding from a different genotype.

---

### 1. Which strain is each paper about?

This is the first question and it governs every answer after it. Most papers
name this model by its common name and say nothing else; a finding from such a
paper is a finding about the genotype on an unknown background — a strain that
cannot be identified — and must be carried through the report as that.

The genotype is fixed, so placing a paper on a background identifies its
strain. Place every paper you use on a background, and say how:

- `stock number` — the paper cites an MMRRC number, an RRID, or the equivalent
  stock number at another repository. Quote the sentence. This places the paper
  on the strain that stock number is distributed as.
- `nomenclature` — the paper gives the full strain name.
- `stated` — the paper describes the background in words ("congenic on",
  "backcrossed N generations to", "maintained on a mixed"). Quote it, with the
  number of backcross generations where given.
- `inferred` — nothing is said, and the background is assumed from the vendor
  or the originating laboratory. Say what the inference rests on.
- `unplaced` — none of the above. Do not assign it.

Then report:

- Every distinct strain — every background this genotype has been studied on —
  with the papers on each. Include strains no repository distributes — a laboratory's own
  backcross to another inbred strain, an F1 or F2 cross, a collaborative-cross
  or diversity panel.
- The papers that study the genotype on **more than one background in the same
  study**. These are the strongest evidence this report has, and section 4
  depends on them; find them deliberately rather than in passing.
- A stock number and a stated background that disagree in the same paper (a
  congenic stock number described as mixed, or the reverse). Report the
  disagreement; do not resolve it silently.
- The originating publication for the allele, the background it was made and
  first characterised on, and how each distributed strain was derived from it.
- The MGI allele identifier for each allele. Give an identifier only if you
  read it from MGI; otherwise say it was not found.

Carriers of this genotype that also carry something else — a cross to a
knockout, a driver, a humanised locus or a second disease transgene — are a
different genotype. Report them only in section 6, and say what the cross added.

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
<!-- scope:curation -->
- For a driver or reporter line: what it is *for*. A Cre or DTR line is a tool,
  and the phenotypes reported in it are often driver artefacts rather than models
  of anything.
<!-- /scope -->
- Does the allele itself carry a phenotype in the absence of any cross — Cre
  toxicity, transgene insertional disruption, reporter overexpression?

### 3. Background, zygosity and the other factors that move the result

#### What has to be done to the animal before anything is seen

{intervention_required}

<!-- scope:intervention -->
Where the genotype needs an intervention — a toxin, a tamoxifen course, a driver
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
  dose, say so: that is the practical limit on what the genotype can be asked.

Keep the genotype's own phenotype apart from the consequence of the intervention.
An unmanipulated carrier may be entirely normal; that is a finding, and it is
not the same finding as what happens after the intervention.
<!-- /scope -->

#### What each background brings

For each strain from section 1, report what its background contributes independently of
this genotype. Keep three things apart, because they are different claims:

- **The background changes what the genotype does** — onset, severity or
  penetrance differs between carriers on two backgrounds. The evidence for this
  is section 4's.
- **The background has a phenotype of its own** — a variant it carries produces
  or masks a readout in carriers and non-carriers alike (a retinal degeneration
  allele in a visual task, a hearing-loss allele in a startle task). Report the
  non-carrier result on each background wherever it is given, and name the
  variant.
- **The background is not uniform** — on a mixed or incompletely backcrossed
  background, alleles segregate from animal to animal, so two carriers from one
  colony can differ at a locus that matters. Report which loci are known to
  segregate on each background, and whether the studies genotyped for them or
  controlled for them.

Report the control each study used. Non-carrier littermates share the carriers'
background; wild-type animals bought in or bred separately do not, and on a
mixed background the difference between them and the carriers is partly a
background difference.

#### Everything else that moves the result

{background_and_confounds}

Cover each of the following too, and say where the literature is silent:

- **Zygosity.** Which findings are homozygous, which heterozygous, which
  hemizygous for a transgene? Where the genotype is maintained hemizygous, what is
  the reported phenotype of homozygotes?
- **Background variants.** The comparison between backgrounds is reported above; here,
  name, for each background, any passenger mutation or segregating variant it carries that
  bears on the readouts (retinal degeneration alleles confounding visual and
  behavioural tasks, strain differences in seizure threshold, complement or
  immune-locus variants).
- **Sex.** Was the phenotype measured in both sexes? Report any sex difference in
  onset, magnitude or penetrance, and say when only one sex was studied.
- **Age.** Give an age or age range for every phenotype. Where a phenotype is
  progressive, give the earliest age at which it is detectable and the age at
  which it is reported as established.
<!-- scope:curation -->
- **Drift and copy-number loss.** Is there published or vendor-documented genetic
  drift, transgene silencing, or copy-number loss in carriers of this genotype over passages or
  between colonies? Does the literature report a change in phenotype severity
  attributed to it?
- **Husbandry and environment.** Diet, housing, handling, pathogen status,
  microbiome, breeding scheme, or anaesthesia reported to change a readout in
  carriers of this genotype.
<!-- /scope -->
- **Penetrance and variability.** Where reported, give penetrance and
  between-animal variability, and the cohort sizes behind the main findings.

### 4. The phenotype catalogue, by strain

This is the body of the report. Give one block per distinct phenotype, grouped
by organ system or domain, and within each block one row per strain — per
background on which it was measured — including a row for `unplaced` papers:

| field | content |
|---|---|
| phenotype | what was observed, in the paper's own words |
| mechanism step | the node from section 7 this readout bears on, by its exact name; a mechanism in words where no node fits; or `none` |
| level | `molecular`, `cellular`, `tissue`, `circuit` or `organism` — the level of the thing measured, not of the conclusion drawn from it |
| readout / assay | the measurement, named specifically (not "behaviour") |
| background | the background as the paper states it, in the paper's own words |
| background placed by | `stock number`, `nomenclature`, `stated`, `inferred` or `unplaced`, as in section 1 |
| direction | increased, decreased, unchanged, abolished, restored, or altered |
| value | the quantitative result where one is reported, with units |
| age | age or age range at measurement |
| sex | sexes studied |
| zygosity | homozygous, heterozygous or hemizygous, as the paper states it |
| control | non-carrier littermates, or purchased or separately bred wild-type of a named inbred strain |
| intervention | the protocol from section 3 that this result required, with dose and timing, or `none` where the phenotype is constitutive |
| reference | PMID or DOI |
| quote | the verbatim sentence carrying the result |

Close each block with a verdict, one of:

- `consistent across backgrounds` — measured on two or more placed backgrounds
  with the same direction at comparable ages. Name them.
- `differs by background` — say how (onset, magnitude, penetrance, presence),
  whether the comparison is `head-to-head` (both backgrounds in one study,
  under one protocol) or `cross-study` (two papers set side by side), and the
  cause the authors attribute it to: a named variant or locus,
  `background, unspecified`, or `not discussed`. Then say where the difference
  sits, which is the distinction this report turns on:
  - `in the mechanism` — the step itself runs differently. The readout is a
    direct measurement of the step, and nothing between the step and the
    measurement is known to differ between the strains.
  - `in the measurement` — the step may be identical and the background changes
    what the assay can see: a blind strain in a maze, a deaf strain in a startle
    test, pigmentation in an imaging readout, a muscle allele in a motor task.
    Name the variant and the assay.
  - `cannot be told apart` — the readout is downstream of, or a proxy for, the
    step, and no measurement upstream of it was made on both strains. Say what
    would separate them.
- `one background only` — name it. The phenotype cannot yet be attributed to
  the genotype rather than to the background it was measured on.
- `background unknown` — reported only in unplaced papers.

A head-to-head comparison is evidence of a background effect. A cross-study
contrast is a lead: two laboratories' numbers differ for many reasons, and a
difference between them must not be reported as a background effect on its own.
A contrast across different ages or sexes is not a background contrast at all.

Give the molecular, cellular and tissue readouts in full — biochemical,
histological, electrophysiological, imaging and molecular. These are where a
mechanism step is observed directly, and so where a difference between strains
can be located in the mechanism rather than inferred from an outcome.

Organism-level readouts — behaviour, survival, body weight, breeding
performance — get a block of their own where they are the readout of a node in
section 7, or where they are reported to differ between strains. List the rest
in one line each at the end of the section, with a reference, so a reader knows
they exist.

Mark separately any phenotype that is reported **only** in a review, a
conference abstract, a vendor datasheet, or a database annotation with no
primary citation behind it. A repository's own statement that a phenotype is
weaker or stronger on one background is such a record: report it, say whose
observation it is, and say whether any publication supports it.

### 5. What was looked for and not found

- Phenotypes explicitly reported as absent, unchanged, or not detected in this
  genotype, with the background they were looked for on, the assay used and its
  sensitivity where stated. A phenotype absent on one background and present on
  another belongs in section 4 as `differs by background`, not here.
- Phenotypes of the human disease that this genotype is reported **not** to
  reproduce.
- Published failures to replicate a phenotype previously reported in this genotype,
  and any stated explanation.

### 6. Interventions and rescue

A cross to another mutant allele, a drug, a diet, an immunisation or an injury
model makes a different animal. Those findings do not belong in the phenotype
catalogue, and the earlier sections send them here. List them, with references,
and keep them out of the matrix.

<!-- scope:curation -->
Then, for each:

- Treatments, genetic crosses, dietary or environmental manipulations tested in
  carriers of this genotype, and what each changed. Give the direction and the timing of
  initiation.
- Where a treatment effective in humans was tested, say whether it worked here.
  Where a treatment that worked here failed in humans, say that too.
- A rescue is a mechanistic claim about which step is load-bearing; report what
  was rescued and what was not.
<!-- /scope -->

### 7. Mechanism links

The dismech entry this genotype would be curated into:

{dismech_target}

The mechanism nodes a link may target:

{candidate_nodes}

#### Where in the cascade the strains diverge

Two tables, built from section 4 before any link is proposed. They are the
report's answer to the question it was run to ask.

**First, the matrix: which strain shows which step.** One row per node, in the
cascade order given above. One column per background from section 1, headed by
the background as section 1 names it, the distributed strains first, and a last
column for findings that could not be placed on a background.

| mechanistic phenotype | <background A> | <background B> | ... | unplaced | differs |
|---|---|---|---|---|---|
| <first node in cascade> | X | X |  | X | onset |
| <second node> | X | – |  | ? | presence |
| <third node> | ? | X |  | ? | not compared |

Mark each cell with one of:

- `X` — reported present in that strain, with a direct readout of the step.
- `–` — looked for in that strain and reported absent or unchanged.
- `?` — never measured in that strain.

Leave no cell empty. An empty cell cannot be told from an unmeasured one, and
the difference between "absent" and "never looked for" is the distinction this
report must not lose. Where a step is reported only in a review or a database
record with no primary citation, mark it `X` in parentheses.

The `differs` column says whether the strains differ where more than one carries
an `X`: `presence`, `onset`, `magnitude`, `penetrance`, `no` (compared and the
same), or `not compared`. Two `X` marks do not mean the step runs the same way
in both, and this column is what keeps the matrix from implying that.

**Then the detail table**, one row for each node whose `differs` column is
anything but `no` or `not compared`:

| field | content |
|---|---|
| node | the exact node name |
| readout | the measurement compared, and whether it is the same assay on both sides |
| how it differs | onset, magnitude, penetrance or presence, with the numbers from each strain and the ages they were measured at |
| where the difference sits | `in the mechanism`, `in the measurement` or `cannot be told apart`, as in section 4 |
| attributed cause | the named variant or locus, `background, unspecified`, or `not discussed`, and whether the attribution was tested or asserted |
| evidence | `head-to-head` or `cross-study`, with references |

Then read the matrix as a cascade and say:

- The **earliest node** at which the strains are reported to differ, and whether
  anything upstream of it was measured on both. A difference at a late node with
  no upstream measurement does not locate where the cascade diverged.
- Whether a difference at one node accounts for the differences below it, or
  whether the strains differ independently at several steps.
- Whether the differences the matrix shows point to one background variant or
  to several, taking the attributed causes together.
- The nodes whose row is `?` for every strain. A run of them in the middle of
  the cascade means the mechanism between the transgene and the phenotypes that
  were measured has not been observed in any strain — say so, rather than
  reading the cascade through it.
- The nodes where the strains have never been compared. Say which comparison
  would be most informative and which readout it would need.

<!-- scope:curation -->
#### Proposing the links

For each node, report what this genotype shows that bears on it, **and on which
strains that was shown**, and then propose the link field by field using the
definitions below. A link is curated against a strain, so say for each proposed
link whether the evidence supports it for every distributed strain, for one of
them only, or only for animals whose background could not be placed. Where this genotype bears on
no node in that list, say so rather than stretching one to fit. Where it bears
on a mechanism the list does not contain, describe the mechanism in words — do
not invent a node name.

{link_slot_definitions}
<!-- /scope -->

### 8. What this genotype does not model

{does_not_model}

<!-- scope:curation -->
Beyond those, name what the genotype structurally cannot show: compartments the
mouse lacks, human-specific biology absent from it, quantities the readouts
stand in for rather than measure, and features the organism could express that
this genotype simply does not. Keep those two apart — an organism that cannot have
the feature and a genotype that merely does not show it are different claims and are
recorded differently.
<!-- /scope -->

### 9. Assessment

Open with the answer to the question the report was run to ask: the matrix from
section 7, repeated here as it stands, and then

- **The mechanism steps at which this genotype behaves differently depending on
  the background.** One short paragraph per step: the step, the strains, the
  direction and size of the difference, whether it sits in the mechanism or in
  the measurement, and how strong the evidence is. Order them by where they fall
  in the cascade, earliest first. Where there is no such step — where every
  comparison made found the strains the same — say so plainly, and say how many
  steps have actually been compared.

Then:

- In one paragraph: what this genotype is good evidence for on any background,
  what it is good evidence for on one background only, and what it is no
  evidence for.
- The findings that travel with the genotype, the findings that belong to a
  background, and the findings that cannot yet be told apart. Three lists.
- For each distributed strain: what a curator may claim about that strain
  specifically, and what they may claim only about the genotype.
- The comparison between backgrounds that has not been made and most needs to
  be.
- The single most important thing a curator would get wrong by reading the
  common name and assuming the background did not matter.
