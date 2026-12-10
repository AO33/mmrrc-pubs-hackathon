# Citations for Research Query

**Query:** # MMRRC Strain Phenotype Research Template

## The strain

<!--
Rendered by `strainmech prompt <slug>` from a spec in
templates/strain_research/. Ported from dismech's
templates/mmrrc_strain_research.md, where a run is driven by
`just mmrrc-strain-research`; here the strain's identifiers, its catalog
record and the harvest counts in section 1 are read from this repository's
own pipeline rather than written by hand.
-->


- **MMRRC stock:** MMRRC:032050-JAX
- **Common name:** DEREG (depletion of regulatory T cell) mice
- **Full strain nomenclature:** `B6J.B6NCrl-Tg(Foxp3-HBEGF/EGFP)23.2Spar/Mmjax`
- **Holding centre:** The Jackson Laboratory (JAX)
- **MMRRC catalogue record:** https://www.mmrrc.org/catalog/sds.php?mmrrc_id=32050
- **Alleles and how they were made:** A bacterial artificial chromosome transgene, Tg(Foxp3-HBEGF/EGFP)23.2Spar, carrying a simian diphtheria toxin receptor (HBEGF) fused to eGFP targeted into the first exon of the Foxp3 locus on the BAC, so that DTR-eGFP is expressed under Foxp3's own promoter and enhancers. Establish from the originating publication rather than from the catalogue: that the BAC's own Foxp3 is disabled and the transgene therefore does not make the animal a Foxp3 mutant; which other genes the BAC carries and whether any was reported to be affected; the founder line (23.2) and why it was selected; copy number and integration site if either is known; and whether the mouse DTR ortholog's insensitivity to diphtheria toxin is what makes the system selective. Report the MGI allele identifier. Say explicitly what the untreated carrier is: viable, fertile, and distinguishable from a non-carrier only by eGFP, or something more than that.

## Target question

dismech records animal models and links each one to the mechanism nodes of a
human disease it informs. This strain is a distributed, orderable mouse line,
so a curator can state exactly which animals a claim is about — but only if the
literature can be tied to *this* line rather than to a family of lines sharing
its name.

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
plausible finding from a related line.

---

### 1. Is the published work actually about this stock?

This is the first question and it governs every answer after it. The same common
name is routinely applied to lines that differ in background, in transgene copy
number, in which alleles are present, or in whether a floxed allele has been
crossed to a driver.

- Which publications name this stock number, this MMRRC identifier, or this exact
  nomenclature? Quote the sentence in which they do.
- Which publications study the same allele(s) but **cannot** be shown to use this
  stock? List them separately, and say what distinguishes them — a different
  background, a different sub-line, a different donating investigator, a
  different copy number, a different driver.
- Name the originating publication for the allele, and the publication that
  describes the line as deposited, if they differ.
- Report the MGI allele identifier for each allele, and the MGI genotype or
  strain identifier for the line if one exists. Give the identifier only if you
  read it from MGI; otherwise say it was not found.

This line's name is shared with a genetically different mouse, which is the
single most likely source of a wrong attribution here:

- **The Foxp3^DTR knock-in (Foxp3-DTR, Foxp3^DTR-GFP, allele tm3Ayr).** A
  separate line, made by knocking the DTR into the endogenous Foxp3 locus
  rather than onto a BAC, and routinely called "Foxp3-DTR" in print. It depletes
  more completely and its consequences are more severe. Findings in it are not
  findings in DEREG, and the difference between the two is itself a finding
  worth reporting. Every paper you use must be placed on one line or the other,
  by nomenclature, by citation of the originating paper, or by stock number; a
  paper you cannot place must be reported as unplaced.
- **Scurfy (Foxp3^sf) and other Foxp3-mutant mice.** These are genetic loss of
  Foxp3. DEREG is the depletion experiment that was run to ask whether losing
  the cells is sufficient for that phenotype. Keep the two apart: a scurfy
  phenotype is the comparator, not a DEREG result.
- **Foxp3-GFP and Foxp3-RFP reporter lines with no DTR.** They share the
  labelling but cannot deplete, so they carry no depletion phenotype.
- **Anti-CD25 (PC61) and other antibody depletion of Tregs.** A large
  literature, frequently in the same papers and often the method actually used
  where an abstract says only "Treg depletion". It depletes a different cell
  set with different completeness. Do not report it as this line.
- **DEREG crosses.** DEREG × Foxp3^GFP, DEREG on a NOD or other susceptible
  background, DEREG crossed to a TCR-transgenic or tumour model. A cross is a
  different model; report it separately and say what the cross was for, because
  in at least one case the cross exists specifically to defeat the rebound
  described below.

Do not land this strain on a node that merely shares a word with "regulatory T
cell" or "autoimmunity". The entry's nodes are listed below; nothing outside
that list is a target.

### What this repository's harvest already found

A programmatic harvest of this stock and this model ran on 2026-12-09, searching PubMed by name, PubMed Central full text for the stock number and for the RRID, and MGI's curated reference list for the allele. Its counts are a floor rather than an answer: full-text search reaches PubMed Central only, so a paper outside it that cites the stock was never seen. Take them as the starting point for section 1 and report what you find beyond them. Where your own count is lower, say which papers you excluded and why.

- **24 papers cite this stock** (MMRRC:032050-JAX, RRID:MMRRC_032050-JAX), found as: 12 by the equivalent stock number at the originating repository; 7 by an MMRRC stock number in a stock context; 4 by an RRID; 1 by a bare number that could not be confirmed as a stock number.
- **598 papers are tied to the model Foxp3-DTR (DEREG) in some way** — by name, by MGI curation or by a stock citation — published 2007–2026.
- Of the 487 full-text papers that name this model, 21 (4%) give any stock number or RRID at all. For the rest neither the stock nor the background can be recovered from the text, which is why section 1 comes first.
- Verification read the sentence around 31 candidate mentions of this stock's number in full text, and rejected 7 where the number turned out to be a grant, an accession or a page rather than a stock, leaving 1 it could not resolve either way. Do not count a bare number as a stock citation without reading its sentence.
- Names shared with other alleles of the same gene were counted but deliberately not harvested: `Foxp3-DTR` (536 full texts), `Foxp3DTR` (569 full texts). Those counts are context, not this line's literature — a paper found only under one of those names has not been placed on this allele, let alone on this stock. If you use such a paper, say which allele it studied.
- The catalog record itself lists 0 Mammalian Phenotype terms and 1 reference (PMID:17200412). What the record is missing is part of what this report is for: section 4 is read by a catalog curator deciding what to add.

A ranked selection of the abstracts behind these counts is in this repository at `data/evidence_packs/foxp3_dtr.md`, and every paper with the channel it was found through is in `data/corpus/foxp3_dtr/papers.tsv`. You are not limited to them: they are abstracts, and the ages, effect sizes, cohort sizes and negative results this report asks for mostly live in full text.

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

Diphtheria toxin, and nothing happens without it. This is the field to spend
the most care on, because essentially every phenotype attributed to this line
is a phenotype of a DT protocol applied to it, and the protocols differ in ways
that change the answer.

- **The protocol.** Report dose (per animal or per gram), route, number of
  injections and interval, and the age at which the course began. Separate the
  neonatal protocol from the adult one: the originating paper's scurfy-like
  disease followed depletion in newborns, and adult depletion is reported to
  give something different. Where papers disagree on dose, give the range and
  say which findings came from which.
- **How complete the depletion was, measured.** Report the efficiency by
  tissue — blood, spleen, lymph node, and any organ examined — and name the
  tissues in which it was never measured. Report what was used to measure it,
  since eGFP and Foxp3 staining do not count the same cells.
- **The rebound, which is the central limitation of this line.** The literature
  reports that the Treg compartment refills, and that the cells that refill it
  are Foxp3+ but DTR-negative and so cannot be depleted again. Report the time
  course, where those cells are held to come from, whether further DT has any
  effect, and — this is the part that decides how a reader should treat every
  other result — which findings were made inside the depleted window and which
  after it had closed. A finding made after rebound is a finding in a mouse
  with Tregs.
- **What DT does on its own.** DT is reported to be toxic to mice irrespective
  of genotype, with at least one report of high mortality in DT-treated
  wild-type animals under infection. Report the DT-treated non-carrier control
  for every finding, and say where a paper did not run one. Report also the
  neutralising anti-DT antibody response described after repeated long-term
  administration, and what it does to the depletion.
- **The practical ceiling.** Where a protocol is reported as lethal, as needing
  a reduced dose, or as not achievable in a particular setting, say so plainly:
  that is the limit on what can be asked of this line, and a curator choosing
  it needs it.

Where the line needs an intervention — a toxin, a tamoxifen course, a driver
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
  dose, say so: that is the practical limit on what the line can be asked.

Keep the line's own phenotype apart from the consequence of the intervention.
An unmanipulated carrier may be entirely normal; that is a finding, and it is
not the same finding as what happens after the intervention.

#### Everything else that moves the result

Two confounds here are unusual and both bear on whether a claim transfers.

- **The transgene is a BAC, not a targeted allele.** Expression is positional
  and copy-number dependent, so report any published evidence of variegated or
  incomplete DTR expression across Foxp3+ cells, and across tissues, in this
  founder line. The DTR-negative Foxp3+ population that drives the rebound is
  the clearest consequence; say whether the literature treats it as pre-existing
  or as induced.
- **The background is not fully fixed.** The MMRRC's own GQC report calls this
  an incipient congenic: the C57BL/6NCrl donor background is still present on
  other chromosomes and up to 2.3% of the genome is segregating, so the catalogue
  states the genome is not fully replicable. The catalogue also records that the
  allele is on a different background from the one it was first characterised on.
  Report whether any published finding is attributed to background, and say
  plainly that a 2.3% segregating fraction is a reason to expect colony-to-colony
  variation in an autoimmunity readout. Where the host background is a
  susceptibility background in its own right — NOD, for instance — that is a
  cross, not this stock.

Then the usual axes, each with a citation or an explicit silence:

- **Zygosity.** The line is maintained hemizygous. The catalogue records that
  homozygous females breed normally while homozygous males appear infertile;
  report whether the literature addresses that at all, and whether any finding
  is in homozygotes.
- **Sex.** Autoimmune readouts are frequently sex-dependent. Report the sexes
  used and any difference in onset, severity or penetrance.
- **Age.** Keep neonatal, juvenile and adult depletion separate throughout.
- **Microbiome, housing and pathogen status.** For an autoimmunity and
  intestinal-inflammation readout this is not a footnote. Report any published
  effect of facility, diet, antibiotics or co-housing, and say where it is
  unaddressed.
- **Penetrance and cohort size.** Give the cohort sizes behind the severe
  phenotypes, and the fraction of animals affected where it is reported.

Cover each of the following too, and say where the literature is silent:

- **Zygosity.** Which findings are homozygous, which heterozygous, which
  hemizygous for a transgene? Where the line is maintained hemizygous, what is
  the reported phenotype of homozygotes?
- **Background.** Which findings are on which background? Where a congenic and a
  mixed-background version of the same line both exist, report any published
  comparison between them, and any phenotype reported to be background-dependent.
  Name any passenger mutation or segregating variant the background carries that
  bears on the readouts (retinal degeneration alleles confounding visual and
  behavioural tasks, strain differences in seizure threshold, complement or
  immune-locus variants).
- **Sex.** Was the phenotype measured in both sexes? Report any sex difference in
  onset, magnitude or penetrance, and say when only one sex was studied.
- **Age.** Give an age or age range for every phenotype. Where a phenotype is
  progressive, give the earliest age at which it is detectable and the age at
  which it is reported as established.
- **Drift and copy-number loss.** Is there published or vendor-documented genetic
  drift, transgene silencing, or copy-number loss in this line over passages or
  between colonies? Does the literature report a change in phenotype severity
  attributed to it?
- **Husbandry and environment.** Diet, housing, handling, pathogen status,
  microbiome, breeding scheme, or anaesthesia reported to change a readout in
  this line.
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
| zygosity and background | as above |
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
  line, with the assay used and its sensitivity where stated.
- Phenotypes of the human disease that this line is reported **not** to
  reproduce.
- Published failures to replicate a phenotype previously reported in this line,
  and any stated explanation.

### 6. Interventions and rescue

- Treatments, genetic crosses, dietary or environmental manipulations tested in
  this line, and what each changed. Give the direction and the timing of
  initiation.
- Where a treatment effective in humans was tested, say whether it worked here.
  Where a treatment that worked here failed in humans, say that too.
- A rescue is a mechanistic claim about which step is load-bearing; report what
  was rescued and what was not.

### 7. Mechanism links

The dismech entry this strain would be curated into:

IPEX syndrome (MONDO:0010580), dismech kb/disorders/IPEX_Syndrome.yaml. Its
nodes are indexed in this repository at data/dismech_index/IPEX_Syndrome.json.

The entry is the human disease caused by germline FOXP3 loss of function:
regulatory T cell deficiency, failure of peripheral tolerance, and multi-organ
autoimmune attack presenting in infancy as enteropathy, early diabetes and
dermatitis. It carries no animal, experimental or computational model today, so
every link proposed here is a first link and will be read as the entry's account
of what a mouse can show about this disease.

The scope mismatch is the point and must be stated rather than smoothed over.
IPEX is a congenital, constitutive, cell-intrinsic defect in FOXP3 itself.
DEREG has an intact endogenous Foxp3 and normal Tregs until a toxin removes
them, acutely and reversibly, at an age the experimenter chooses. So this line
is evidence about the *consequence* of lacking the cells, not about the genetic
lesion that causes the human disease, and it is evidence about an acute absence
rather than a lifelong one. Say what that buys — the originating paper's claim
that losing the cells is sufficient for the phenotype, which no Foxp3-mutant
mouse can establish on its own, since in a mutant the cells and the factor are
lost together — and what it costs.

Expect PERTURBS for the upstream node and, at most, PARTIALLY_RECAPITULATES
downstream with limitations stated. Do not propose RECAPITULATES for a
depletion protocol. If a finding supports MEASURES or RESCUES instead — a
Treg transfer that corrects the phenotype would be a RESCUES claim — say which
finding supports it.

The mechanism nodes a link may target:

Pathophysiology nodes in the entry, in cascade order:

- FOXP3 Loss and Regulatory T Cell Deficiency
- Loss of Peripheral Immune Tolerance
- Multi-Organ Autoimmune Attack

Phenotype nodes in the entry that this line's reported readouts may bear on:

- Autoimmune Enteropathy with Secretory Diarrhea
- Type 1 Diabetes Mellitus
- Eczematous Dermatitis
- Lymphadenopathy
- Splenomegaly
- Autoimmune Thyroiditis
- Failure to Thrive
- Increased IgE
- Eosinophilia

The upstream node is where the care is needed. It names two things at once —
FOXP3 loss and Treg deficiency — and this line produces the second without the
first. Say so explicitly in the link's description and its divergences rather
than letting the node's name carry the claim.

For the phenotype nodes, the discipline is that a mouse readout and a human
clinical feature are not the same observation: insulitis is not type 1
diabetes, skin inflammation in a neonatal mouse is not eczematous dermatitis,
and splenomegaly in a lymphoproliferative mouse is not the splenomegaly of an
infant with IPEX. Propose a link only where the mouse readout is reported, name
the readout, and say in `limitations` what the gap to the human feature is.
Where a phenotype node has no mouse counterpart in this line, leave it out:
nine candidates do not mean nine links.

For each node, report what this strain shows that bears on it, and then propose
the link field by field using the definitions below. Where this strain bears on
no node in that list, say so rather than stretching one to fit. Where it bears
on a mechanism the list does not contain, describe the mechanism in words — do
not invent a node name.

Links an experimental (NAM), animal, or computational model to a specific
pathophysiology mechanism node, recording which facet of that mechanism the
model recapitulates, perturbs, or reads out; how faithfully it does so; and
the outcome measures that ground the claim.

> Two evidence layers, deliberately separate. Evidence on the link attests
> that the model is informative for the node; evidence on each readout attests
> that a specific measurement was made, in a specific direction.

> Readouts belong on the link rather than on the model, because one model
> typically measures different things for different mechanism nodes.

> A FAILS_TO_RECAPITULATE link is a substantive negative claim and should
> carry both `limitations` and `evidence`; it usually pairs with a
> HUMAN_MODEL_MISMATCH discussion.

> A link is a *context-of-use* statement in the sense of the model-credibility
> literature: it asserts that this model is informative for this specific
> mechanism, which is a narrower and more checkable claim than "this model is
> good". `divergences` is the corresponding applicability analysis. The
> framing is borrowed from ASME V&V 40 and the FDA credibility guidance (both
> written for medical-device submissions) and from the healthcare-wide ten
> rules of credible practice, whose rule 1 is "define context clearly" and
> rule 4 "list limitations explicitly".

> `model_scale` records the scale the model observes, against which the target
> node's own `biological_scale` can be compared. The comparison is directional
> and the two directions mean different things: a model BELOW its target's
> scale is extrapolating upward — it cannot observe the outcome it is cited
> for — whereas a model ABOVE its target's scale contains that scale and is
> normally unremarkable (a whole animal can report a molecular readout). Do
> not store the comparison; derive it.

### `relationship`

What this model does to the linked mechanism: reproduces it, manipulates it,
measures it, rescues it, or fails to reproduce it.

One of:
  - `RECAPITULATES` — The model reproduces the linked mechanism, such that observations in the model are taken to be informative about the human mechanism.
  - `PARTIALLY_RECAPITULATES` — The model reproduces some but not all of the linked mechanism. Use `limitations` to state which facets are and are not reproduced.
  - `FAILS_TO_RECAPITULATE` — The model does NOT reproduce the linked mechanism. This is a substantive negative claim and the structural signal for a HUMAN_MODEL_MISMATCH discussion; it requires `limitations` and supporting `evidence`.
  - `PERTURBS` — The model manipulates the linked mechanism (knockout, knockdown, overexpression, chemical challenge) without itself being a claim that the full mechanism is reproduced.
  - `MEASURES` — The model provides a readout of the linked mechanism without claiming to reproduce or perturb it.
  - `RESCUES` — The model demonstrates reversal or correction of the linked mechanism, typically a genetic-correction, drug-rescue, or isogenic-repair arm.

### `description`

Brief assertion-level note describing what facet of the linked mechanism the
model captures or assays.

### `readouts`

Outcome measures through which this model reports on the linked mechanism,
each optionally grounded to an OBI assay, an HP phenotype, a biomarker, or a
GO process, with a measured direction and its own evidence. Each readout's own
`target` is required and must repeat the link's `target`, so a readout stays
self-describing when lifted out of its link by the graph and KGX exporters.

A structured readout or outcome measured in an experiment or reported by a
model. Use descriptor slots to ground readouts to phenotypes, biomarkers,
biological processes, and assays.

> Reached from Experiment.readouts for a proposed or executed experiment, and
> from ModelMechanismLink.readouts for the outcome measures a curated model
> reports on a pathophysiology node. Reusing one class keeps a proposed
> experiment and a realized model directly comparable.

- **`direction`** — Direction of the measured or expected effect. Accepts ModelReadoutDirectionEnum (INCREASED, DECREASED, UNCHANGED, RESTORED, ABOLISHED, ALTERED) for an experimental measurement relative to its comparator, and BiomarkerReadoutDirectionEnum for a readout expressed as the direction of association with an endpoint. Prefer the model enum for a measurement made in a model system.
- **`interpretation`** — Curator-facing explanation of how this readout would be interpreted relative to the experiment's decision criterion, or of what the measured value says about the linked mechanism.

### `fidelity`

Curator assessment of how faithfully this model captures the linked human
mechanism. A translational-validity caveat, not a metric.

One of:
  - `HIGH` — Human-derived or otherwise closely matched system reproducing the mechanism with well-characterized correspondence to human disease.
  - `MODERATE` — Reproduces the mechanism with known and material divergences from human biology (species differences, supraphysiological expression, reduced cellular complexity).
  - `LOW` — Informative but with divergences substantial enough that findings should not be transferred to human disease without corroboration.
  - `UNKNOWN` — Correspondence to the human mechanism has not been established. Prefer this over guessing a tier.

### `limitations`

Specific caveats on transferring findings from this model to the human
mechanism: species divergence, supraphysiological expression, absent cell
types, missing immune or vascular compartments, and similar.

### `model_scale`

Biological scale at which this model actually represents or measures the
linked target — molecular, cellular, tissue/organ, or organism. Records what
the model *observes*, which is not always the scale of the mechanism it is
cited for: a signalling-network model whose output node is named for a tissue-
level outcome still observes only molecular state. Compared against the target
node's own `biological_scale`, this makes the scale gap computable rather than
leaving it buried in `limitations` prose. Reuses BiologicalScaleEnum so the
two are directly comparable.

One of:
  - `MOLECULAR` — Molecular scale — molecular activities (kinase activity, transcription factor binding, ion transport, catalysis) or molecular states (a fusion protein exists, a chemical accumulates, an enzyme is functionally deficient, a gene carries a variant burden). Substrate is a molecule, complex, or genetic element.
  - `CELLULAR` — Cellular scale — cellular processes (differentiation, apoptosis, autophagy, intracellular signaling) or cellular states (a cell population is in a maintained aberrant condition, an organelle is structurally disrupted, a cell type has accumulated). Substrate is a single cell or cell type.
  - `TISSUE` — Tissue / organ scale — tissue processes (inflammation, fibrosis, granuloma formation, neoplastic outgrowth) or tissue states (an ectopic tissue persists, an organ is malformed, a structural lesion exists). Substrate is a tissue, organ, or anatomical structure.
  - `ORGANISM` — Organism scale — systemic / multi-organ / whole-body processes (DIC, cytokine storm, fever, cachexia) or systemic states (a metabolite is chronically elevated, the microbiome is dysbiotic, a syndromic developmental phenotype bundles multi-organ features). Substrate is the whole organism.

### `divergences`

Typed, individually explained ways in which this model departs from the
mechanism it is linked to. The structured counterpart of the free-text
`limitations` summary: each entry names a kind from a fixed taxonomy, says in
the curator's own words why that kind of gap applies *here*, and optionally
records whether it bears on this link's claim. Multivalued because a real
caveat is usually several kinds at once.

One typed way in which a model departs from the mechanism node it is linked
to, with the curator's explanation of why that gap applies to this particular
claim.

> The point of the type is queryability -- "which models are limited by
> calibration provenance rather than by species" is not answerable against a
> prose `limitations` string. The point of the required `description` is that
> the type alone is never the argument: BOUNDARY_OMISSION says a component is
> missing, not which one or why it matters here.

> Orthogonal to `relationship` and `fidelity`. A link can be RECAPITULATES
> with several QUALIFYING divergences, or PARTIALLY_RECAPITULATES for a reason
> that is not a divergence in this taxonomy at all.

- **`divergence_type`** — Kind of departure between the model and the mechanism it is linked to
    - `BOUNDARY_OMISSION` — A component, cell type, compartment, or process the mechanism requires lies outside the model boundary. The commonest kind. Contrast PROXY_QUANTITY, where the thing is in the model but stands in for something else.
    - `PROXY_QUANTITY` — The model's variable is a stand-in of a different quantity from the one the mechanism node describes -- transcriptional regulation of dopamine synthesis for striatal dopamine concentration, an imaging signal for the tissue property it correlates with. Can occur at the same biological scale, so it is not recoverable from `model_scale`.
    - `CALIBRATION_PROVENANCE` — Parameters, training data, or validation derive from a system, cohort, or measurement type that does not match the claim -- fitted to cultured epithelia, parameterized from mouse fibroblasts, validated against aggregate rather than individual outcomes.
    - `CAUSE_UNREPRESENTED` — The disease lesion is not encoded; the mechanism is imposed phenomenologically instead of arising from the allele, exposure, or perturbation that causes it. Also covers a perturbation that cannot be applied in isolation.
    - `STRUCTURAL_IDEALIZATION` — Geometry, topology, or spatial organisation is idealized rather than anatomically or patient-derived -- a symmetric airway tree, a one-dimensional strand standing for a reconstructed outflow tract, spatially uniform fields.
    - `TEMPORAL_SCOPE` — The model's time horizon or dynamic resolution does not match the mechanism's: an acute-injury window standing for chronic progression, or a parameter-free qualitative model that reaches reachability but not magnitude or timing.
    - `CONTESTED_ASSUMPTION` — The model encodes a mechanistic assumption that independent or later evidence disputes, or that rests on a structure not experimentally known. Distinct from the other kinds in that the model may be internally sound and still wrong about the biology.
    - `SCALE_EXTRAPOLATION` — The model observes below the biological scale of the node it is cited for and infers the higher-scale outcome. Derivable from `model_scale` versus the target's `biological_scale`; record it explicitly when the curator wants to state why it matters here.
    - `SPECIES_MISMATCH` — The model, or the data behind it, derives from a non-human system. Marginal among computational models and dominant among animal models, where it is the principal translational caveat. Use it when the organism structurally cannot express the node -- a mouse has no IgG4 subclass, Drosophila has no thalamus. Contrast INCOMPLETE_PHENOTYPE, where the organism could express it and the model does not.
    - `INCOMPLETE_PHENOTYPE` — The model reproduces part of the disease phenotype and not the rest, and nothing about the organism explains the missing part. A mouse can have seizures; a model that does not show them is incomplete rather than species-mismatched. It also covers a feature the model's reports are simply silent on, which is the commoner case: "not shown" and "not looked for" are rarely separable from a publication, and both leave the phenotype incomplete. The distinction from SPECIES_MISMATCH carries a consequence for a reader deciding what the model is worth: a species-structural gap will never close in that organism, while an incomplete phenotype may be a matter of background strain, age at assay, penetrance, or an assay nobody ran. Both can apply to one model for different features, which is why `divergences` is multivalued -- record each against the feature it concerns rather than choosing between them.
    - `POPULATION_MISMATCH` — The modelled cohort, subtype, or indication is not the one this entry describes -- a generic model standing for a genotype-defined disorder, or a cohort that mixes in cases outside the entry's molecular criteria.
    - `OTHER` — A divergence that does not fit the values above. Requires a `description` that states the kind plainly, and is a signal the taxonomy may need a value.
- **`description`** — Why this kind of divergence applies to this link, in specific terms -- which component is outside the boundary, which quantity is standing in for which, which cohort the calibration came from. Never a restatement of the enum value.
- **`materiality`** — Whether this specific divergence bears on the specific claim the link makes. Per-divergence, where `fidelity` is per-link.
    - `INVALIDATING` — The claim should not be transferred to human disease on this model alone. Usually pairs with PARTIALLY_RECAPITULATE or FAILS_TO_RECAPITULATE and a low fidelity tier.
    - `QUALIFYING` — The claim holds, but in a narrower form than the link's `description` would suggest on its own. The commonest value.
    - `IMMATERIAL` — A real divergence that does not bear on this particular claim. Worth recording precisely because it stops a reader inferring that a known limitation of the model undermines this use of it.
    - `UNKNOWN` — Bearing on the claim has not been assessed. Prefer this over guessing.

### 8. What this strain does not model

State the position on each explicitly, with a citation or with an explicit
statement that the literature does not address it:

- The human genetics. There is no FOXP3 variant here, and no variant of any
  kind in the animal's own genome that causes the phenotype. Name what a model
  of the genetic lesion would have to carry.
- A constitutive, lifelong deficiency, against an acute depletion that the
  rebound then partly reverses. Say what a transient absence cannot show about a
  disease whose course runs from birth.
- Cell-intrinsic FOXP3 dysfunction, as distinct from the cells' absence. Where
  the human disease is caused by a Treg that is present but defective, this line
  is silent, and some human variants are of that kind.
- The clinical syndrome: the infant presentation, the course under
  immunosuppression, and the outcome after haematopoietic transplant. Where the
  literature reports Treg transfer or transplant in this line, report it, and
  say what it does and does not license.
- Anything that requires the toxin to be harmless. Report what DT alone does,
  and keep "this strain does not show it" apart from "the protocol prevented it
  being seen".

Then name what the strain structurally cannot show: compartments the mouse
lacks, human-specific immune biology absent from it, quantities the readouts
stand in for rather than measure, and features the organism could express that
this line simply does not. Keep the last two apart — an organism that cannot
have the feature and a line that merely does not show it are different claims
and are recorded differently.

Beyond those, name what the strain structurally cannot show: compartments the
mouse lacks, human-specific biology absent from it, quantities the readouts
stand in for rather than measure, and features the organism could express that
this line simply does not. Keep those two apart — an organism that cannot have
the feature and a line that merely does not show it are different claims and are
recorded differently.

### 9. Assessment

- In one paragraph: what this strain is good evidence for, what it is weak
  evidence for, and what it is no evidence for.
- The caveats a curator must attach to any link between this strain and a
  mechanism of the disease.
- The single most important thing a curator would get wrong by reading the
  strain's common name and assuming the rest.



## Ontology terms

Where a concept you discuss belongs to one of these ontologies, give its term as a CURIE followed by the term's label in brackets, in the form `PREFIX:ID (term label)`: MP, MONDO, HP, GO, CL, UBERON, CHEBI, NCIT, NCBITaxon, HGNC, MMRRC, MGI, RRID, JAX. Put only the term's own label in the brackets, and any comment outside them. Use no other ontologies for this. Give only identifiers you have looked up, not ones recalled from memory, and leave a concept without a term rather than guess one.
**Provider:** openscientist
**Generated:** 2026-12-10T01:07:47.776625

1. PMID:17200412
2. PMID:24642426
3. PMID:25042334
4. PMID:25050936
5. PMID:25505550
6. PMID:28074191
7. PMID:34447385
8. PMID:35148827
9. PMID:33497365
10. PMID:39932794
11. PMID:37614669
12. PMID:40478534
13. PMID:41034192
14. PMID:17136045
15. PMID:24210095
16. PMID:23182710
17. PMID:31729760
18. PMID:34584204
19. PMID:18390696
20. PMID:19923467
21. PMID:30425092
22. PMID:37676910
23. PMID:31336883
24. PMID:38177096
25. PMID:37817276
26. PMID:37092551
27. PMID:40113758
28. PMID:40820379
29. PMID:40352719
30. PMID:34675812
31. PMID:36761723
32. PMID:37734370
33. PMID:35898604
34. PMID:35790742
35. PMID:31755554
36. PMID:42826480
37. PMID:29045819
38. PMID:20544727
39. PMID:41645247
40. PMID:30446566
41. PMID:36631247
42. PMID:35922425
43. PMID:35693780
44. PMID:23160472
45. PMID:25461400
46. PMID:25391297
47. PMID:28125674
48. PMID:26059660
49. PMID:42459657
50. PMID:36317128
51. PMID:25558978