---
provider: openscientist
model: openscientist-autonomous
cached: false
start_time: '2026-12-09T22:52:45.307860'
end_time: '2026-12-10T01:07:47.776625'
duration_seconds: 8102.47
template_file: /Users/virginiakhench/Developer/mmrrc-pubs-hackathon/research/032050_foxp3_dtr.prompt.md
provider_config:
  timeout: 7200
  max_retries: 3
  parameters:
    allowed_domains: []
    save_artifacts: true
    artifact_max_bytes: 5242880
    artifact_keep_runtime: false
    artifact_extra_extensions: []
    artifact_include_globs: []
    artifact_exclude_globs: []
    max_iterations: 2
    use_hypotheses: false
    investigation_mode: autonomous
    poll_interval: 30
    timeout: 7200
provider_instance_url: https://www.openscientist.io
provider_job_id: c7ed155a-5356-4c91-885d-070a9e952a47
provider_job_url: https://www.openscientist.io/job/c7ed155a-5356-4c91-885d-070a9e952a47
run_metadata:
  job_id: c7ed155a-5356-4c91-885d-070a9e952a47
citation_count: 51
reference_validation:
  total_references: 51
  verified: 51
  not_found: 0
  unverifiable: 0
  confabulation_rate: 0.0
  quotes_checked: 22
  quotes_valid: 17
  quotes_unsupported: 5
  unsupported_quote_references:
  - PMID:40478534
  - PMID:41034192
  - PMID:35148827
  - PMID:17200412
  relevance_assessed: 51
  on_topic: 32
  needs_review: true
  validator_version: 0.10.0
term_validation:
  total_terms: 41
  verified: 33
  not_found: 0
  obsolete: 0
  unverifiable: 8
  confabulation_rate: 0.0
  labels_checked: 23
  labels_matching: 20
  labels_variant: 3
  needs_review: true
  adapter: 'ols:'
  validator_version: 0.4.5
artifact_count: 9
artifact_sources:
  openscientist_artifacts_zip: 9
artifacts:
- filename: final_report.html
  path: 032050_foxp3_dtr-deep-research-openscientist_artifacts/final_report.html
  media_type: text/html
  source: openscientist_artifacts_zip
  data_storage_id: null
  description: OpenScientist final report
- filename: final_report.pdf
  path: 032050_foxp3_dtr-deep-research-openscientist_artifacts/final_report.pdf
  media_type: application/pdf
  source: openscientist_artifacts_zip
  data_storage_id: null
  description: OpenScientist final report
- filename: provenance.json
  path: 032050_foxp3_dtr-deep-research-openscientist_artifacts/provenance.json
  media_type: application/json
  source: openscientist_artifacts_zip
  data_storage_id: null
  description: OpenScientist provenance
- filename: provenance_plot_1.json
  path: 032050_foxp3_dtr-deep-research-openscientist_artifacts/provenance_plot_1.json
  media_type: application/json
  source: openscientist_artifacts_zip
  data_storage_id: null
  description: OpenScientist plot 1
- filename: provenance_plot_1.png
  path: 032050_foxp3_dtr-deep-research-openscientist_artifacts/provenance_plot_1.png
  media_type: image/png
  source: openscientist_artifacts_zip
  data_storage_id: null
  description: OpenScientist plot 1
- filename: provenance_plot_2.json
  path: 032050_foxp3_dtr-deep-research-openscientist_artifacts/provenance_plot_2.json
  media_type: application/json
  source: openscientist_artifacts_zip
  data_storage_id: null
  description: OpenScientist plot 2
- filename: provenance_plot_2.png
  path: 032050_foxp3_dtr-deep-research-openscientist_artifacts/provenance_plot_2.png
  media_type: image/png
  source: openscientist_artifacts_zip
  data_storage_id: null
  description: OpenScientist plot 2
- filename: provenance_plot_3.json
  path: 032050_foxp3_dtr-deep-research-openscientist_artifacts/provenance_plot_3.json
  media_type: application/json
  source: openscientist_artifacts_zip
  data_storage_id: null
  description: OpenScientist plot 3
- filename: provenance_plot_3.png
  path: 032050_foxp3_dtr-deep-research-openscientist_artifacts/provenance_plot_3.png
  media_type: image/png
  source: openscientist_artifacts_zip
  data_storage_id: null
  description: OpenScientist plot 3
---

## Question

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

## Output

# MMRRC:032050-JAX, DEREG, `B6J.B6NCrl-Tg(Foxp3-HBEGF/EGFP)23.2Spar/Mmjax`

Strain phenotype report for curation into the dismech entry MONDO:0010580 (IPEX syndrome).

## How to read the sourcing

Three markers are used throughout and they mean different things.

- **[abstract]** The quoted sentence is in the PubMed abstract, re-fetched verbatim from NCBI efetch.
- **[full text]** The quoted sentence is in the body of the paper, retrieved through NCBI efetch `db=pmc`. It is not in the abstract, so it cannot be validated against a stored abstract, and it is marked as such everywhere it appears.
- **[database record]** The statement comes from MGI, the MMRRC catalogue page or the MMRRC genetic quality control summary. It is a database record and is not presented as literature.

The evidence pack and corpus named in the research template (`data/evidence_packs/foxp3_dtr.md`, `data/corpus/foxp3_dtr/papers.tsv`) were not present: the job's `data/` directory is empty. The corpus behind this report was rebuilt from PubMed, Europe PMC full text, NCBI PMC, MGI report files, EBI OLS4 and HGNC. Every ontology term below was looked up during the run. Concepts for which no term was found are left without a CURIE. Where the literature is empty, this report says it is empty.

---

## Summary

**MMRRC:032050-JAX has no phenotype of its own.** The transgene Tg(Foxp3-HBEGF/EGFP)23.2Spar, MGI:3849080, is a reporter plus a toxin receptor with no reported functional consequence. An untreated hemizygous carrier has normal Treg frequency and number, normal Foxp3 protein per cell, normal CD4, CD8, B220 and CD11c compartments, and normal in vitro suppression, and differs from a non-carrier by eGFP. All 13 Mammalian Phenotype terms that MGI annotates to this transgene trace to one paper, [PMID: 17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/), and every one of them required diphtheria toxin. The MMRRC catalogue record carries 0 MP terms and that same single reference. A curator who reads "decreased regulatory T cell number" or "insulitis" off MGI without attaching the toxin protocol would misstate what the animal is.

**Age at injection, not genotype, decides whether an IPEX-like phenotype appears.** Toxin on days 1 and 7 after birth gives scurfy-like multi-organ disease by day 21: splenomegaly, lymphadenopathy, epidermal hyperplasia with dermal infiltrate, peribronchial and perivascular lung infiltrate, insulitis. The same toxin in an adult, 1 µg per day for four to six days, depletes up to 90 to 95 percent of Foxp3+ cells and causes no autoimmunity, because a DTR-negative Foxp3+ population appears by day 4, refills the niche, and resists further toxin. Two crosses exist to work around this: DEREG × Foxp3^GFP, which cripples the rebound and so converts adult depletion into autoimmunity, and NOD.DEREG, which supplies a susceptible host and so converts a two-day depletion into 71.4 percent hyperglycaemia (15/21, p < 0.001). Neither cross is this stock. The toxin is itself pathogenic in non-carriers, with nearly 100 percent mortality in both wild-type and DEREG mice treated during chronic viral infection, and repeated long-term dosing raises a neutralising anti-DT antibody response.

**Seven of the twelve IPEX nodes support a first link, none above PARTIALLY_RECAPITULATES.** Three pathophysiology nodes take PERTURBS or PARTIALLY_RECAPITULATES at MODERATE fidelity; four phenotype nodes (splenomegaly, lymphadenopathy, dermatitis, type 1 diabetes) take PARTIALLY_RECAPITULATES at LOW fidelity, each resting on one descriptive histology experiment "representative of 1 out of 10 independently analyzed mice". Five nodes support no link, and in every case the reason is that nobody took the measurement in this line. A second result bears on curation before any phenotype is read: the founder designation `23.2Spar` places 41 papers on the allele, 2.6 times what every stock-number, RRID and official-symbol channel finds together, while the bare number 032050 is printed in the literature for two different mice.

{{figure:plot_1.png|caption=Left: the 13 Mammalian Phenotype terms MGI annotates to Tg(Foxp3-HBEGF/EGFP)23.2Spar, all from PMID 17200412 and all requiring diphtheria toxin. Right: the depleted window in an adult, with the DTR-negative Foxp3+ rebound population appearing from day 4 and resisting further toxin.}}

---

## Key findings

### Every database phenotype for this line is a phenotype of a toxin protocol

The MGI allele report for `Tg(Foxp3-HBEGF/EGFP)23.2Spar`, retrieved 2026-12-10, gives MGI:3849080, allele type Transgenic, attribute "Inserted expressed sequence", chromosome "UN" (integration site not determined), and synonyms DEREG, Foxp3-IRES-DTR-GFP BAC-Tg, Tg(Foxp3-DTR/EGFP)1Ebe, Tg(Foxp3-DTR/EGFP)23.2Spar [database record]. `MGI_PhenoGenoMP.rpt` contains exactly 13 rows for this allele. All 13 are for genotype MGI:4421415, hemizygous (Tg/0), background "involves: C57BL/6NCrl", and all 13 carry one reference, [PMID: 17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/) [database record]. MGI lists no human disease model for the allele.

Twelve of the 13 terms are the neonatal depletion phenotype. The thirteenth, MP:0005617 (increased susceptibility to type IV hypersensitivity reaction), is an adult result and also required toxin. The originating paper states the neonatal outcome in one sentence [abstract]:

> "Ablation of Foxp3+ T reg cells in newborn DEREG mice led to the development of scurfy-like symptoms with splenomegaly, lymphadenopathy, insulitis, and severe skin inflammation." ([PMID: 17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/))

The number that matters for a curator is 13 of 13: no annotated phenotype in this line exists without the toxin, and the untreated carrier is normal on every measure the originating paper reports.

### Neonatal and adult toxin courses give opposite outcomes, and the rebound explains why

In adults the depletion is near-complete and temporary. The originating paper reports "The daily dose of 1 µg DT depleted up to 90% of Foxp3+ T reg cells after 7 d" and "within 2 wk after the last DT injection, we observed a significant rebound of Foxp3+ T reg cells in adult but not neonatal DEREG mice" [full text]. An independent group timed the rebound to day 4 [abstract]:

> "However, by day 4 post-DT administration, a GFP(-) Foxp3(+) Treg population emerged that lacked expression of the DTR transgene and was resistant to further depletion by additional DT treatment." ([PMID: 24642426](https://pubmed.ncbi.nlm.nih.gov/24642426/))

The originating laboratory later gave the ceiling and the adult negative result in the same abstract [abstract]:

> "Around 95% of Foxp3(+) Treg cells can be specifically depleted in bacterial artifical chromosome (BAC)-transgenic Depletion of REGulatory T cells (DEREG) mice through diphtheria toxin (DT) treatment." and "However, Treg-cell depletion fails to cause autoimmunity in adult DEREG mice for unclear reasons." ([PMID: 25042334](https://pubmed.ncbi.nlm.nih.gov/25042334/))

The refilling cells were named diTregs and characterised in [PMID: 25050936](https://pubmed.ncbi.nlm.nih.gov/25050936/): "the Treg niche is rapidly refilled by a population of DT-insensitive Tregs (diTregs)", carrying slightly higher Nrp-1 and Helios than eGFP+ Tregs [full text]. The operational consequence is blunt. The depleted window in an adult runs from the first injection to about day 4, and a finding made two weeks later is a finding in a mouse that has Tregs, of a kind that cannot be depleted a second time.

### The toxin is pathogenic on its own, and long dosing is neutralised

<i class="fa-triangle-exclamation"></i> Any phenotype reported in this line without a toxin-treated non-carrier arm is uninterpretable [abstract]:

> "Furthermore, following a chronic systemic viral infection, DT treatment resulted in nearly 100% mortality in both WT and DEREG mice while the PBS-treated controls survived." ([PMID: 24642426](https://pubmed.ncbi.nlm.nih.gov/24642426/))

> "highlights the critical need to include DT-treated WT mice when using DTR models to control for DT-mediated toxicity." ([PMID: 24642426](https://pubmed.ncbi.nlm.nih.gov/24642426/))

The originating laboratory makes the same point in its own methods review [abstract]:

> "We here provide a detailed overview about important considerations such as DT toxicity, which affects any mouse strain treated with DT, and Treg rebound after depletion." ([PMID: 25505550](https://pubmed.ncbi.nlm.nih.gov/25505550/))

That paper adds in full text that toxin alone causes weight loss and transient proteinuria, that toxin batches differ in toxicity, that combining toxin with pertussis toxin, complete Freund's adjuvant or CpG-ODN raises it, and that chronically LCMV-infected wild-type C57BL/6 mice needed dose titration [full text]. Repeated dosing raises an antibody that inactivates the toxin [abstract]:

> "We here provide a detailed overview about an important consideration that long-term administration of DT induces a humoral immune response with an appropriate production of anti-DT antibodies that can inactivate DT and thus abrogate its effect in the DEREG mouse." ([PMID: 28074191](https://pubmed.ncbi.nlm.nih.gov/28074191/))

### Two crosses defeat the stock's limits, and neither is this stock

DEREG × Foxp3^GFP defeats the rebound [abstract]:

> "Strikingly, DT treatment of DEREG × Foxp3(GFP) mice rapidly causes autoimmunity characterized by blepharitis, tissue damage, and autoantibody production." and "is caused by defective Treg-cell homeostasis, preventing few DT-insensitive Treg cells from repopulating the niche after Treg-cell depletion" ([PMID: 25042334](https://pubmed.ncbi.nlm.nih.gov/25042334/))

NOD.DEREG supplies the susceptible host [abstract]:

> "We show that the transient loss of Foxp3+ Treg cells in prediabetic NOD.DEREG mice is sufficient to precipitate severe insulitis and persistent hyperglycemia within 5 days after DT administration." ([PMID: 34447385](https://pubmed.ncbi.nlm.nih.gov/34447385/))

The quantitative incidence in that literature, 71.4 percent hyperglycaemia (15/21 across three experiments, log-rank p < 0.001, against 6 toxin-treated transgene-negative NOD controls that all stayed normoglycaemic), comes from [PMID: 25505550](https://pubmed.ncbi.nlm.nih.gov/25505550/) full text and belongs to NOD.DEREG after 12 backcross generations. It is the only penetrance figure anywhere in this literature, and it is not a figure for this stock.

### The founder designation is the search key, and the stock number collides

Europe PMC full-text search, run 2026-12-10. The official allele symbol, the RRID and every stock-number form together place 16 papers. The founder designation `23.2Spar` alone places 41, because the field writes the MGI synonym `Tg(Foxp3-DTR/EGFP)23.2Spar` and almost never the official `Tg(Foxp3-HBEGF/EGFP)23.2Spar`. Exactly 1 of the 41 contains the string "MMRRC".

{{figure:plot_3.png|caption=Sensitivity of each channel for placing a paper on this allele. The founder designation 23.2Spar returns 41 papers, 2.6 times the union of every stock-number, RRID and official-symbol channel, and the bare number 032050 is printed in the literature for two different mice.}}

The collision is documented in print. [PMID: 35148827](https://pubmed.ncbi.nlm.nih.gov/35148827/) writes "C57BL/6-Tg(Foxp3-DTR/EGFP)23.2Spar/Mmjax (DTR-Foxp3-GFP) The Jackson Laboratory Stock No: 032050" [full text], while [PMID: 33497365](https://pubmed.ncbi.nlm.nih.gov/33497365/) writes "The TREDT960I mice are available from The Jackson Laboratory (stock no. 032050)." and [PMID: 39932794](https://pubmed.ncbi.nlm.nih.gov/39932794/) writes "TREDT960I mice (stock no. 032050) were obtained from The Jackson Laboratory" [both full text], for a CUG-repeat myotonic dystrophy line.

### Tripling the corpus adds no IPEX-relevant readout

Reading the strain-provenance sentence in 23 of the 41 `23.2Spar` papers gives their subjects: myeloma and bone marrow transplant, graft-versus-host disease, vaccination, interleukin-6 biology, obesity and adipose tissue, chronic lymphocytic leukaemia, melanoma, drug hypersensitivity, experimental autoimmune encephalomyelitis, male fertility, 15-lipoxygenase biology, anxiety and depression-like behaviour, blast traumatic brain injury. None measures enteropathy, glycaemia, serum IgE, eosinophil count or thyroid histology. A representative case [abstract]:

> "depletion of Foxp3-expressing cells causally promotes transient anxiety- and depression-like behaviors associated with inflammasome activation in "depletion of regulatory T cell" (DEREG) mice" ([PMID: 37614669](https://pubmed.ncbi.nlm.nih.gov/37614669/))

The line is a reagent for asking what Tregs do inside some other disease model. That is why the evidence is deep on depletion efficiency and rebound and thin and single-sourced on everything resembling IPEX.

---

## 1. Is the published work actually about this stock?

### 1.1 Identifiers, each read from a database

| Item | Identifier | Source |
|---|---|---|
| Stock | MMRRC:032050-JAX | MMRRC catalogue record [database record] |
| RRID | RRID:MMRRC_032050-JAX | MMRRC catalogue record [database record] |
| Transgene allele | MGI:3849080, `Tg(Foxp3-HBEGF/EGFP)23.2Spar` | MGI allele report, 2026-12-10 |
| Genotype | MGI:4421415, `Tg(Foxp3-HBEGF/EGFP)23.2Spar/0`, "involves: C57BL/6NCrl" | MGI_PhenoGenoMP.rpt |
| Chromosome | UN (integration site not determined) | MGI allele report |
| Mouse gene | MGI:1891436 (Foxp3) | MGI |
| Human gene | HGNC:6106 (FOXP3) | HGNC REST |
| Human disease model in MGI | none listed for MGI:3849080 | MGI allele report |

Comparator alleles, read from MGI so a curator can keep them apart: MGI:3698131 `Foxp3<tm3(HBEGF/GFP)Ayr>`, the knock-in Foxp3-DTR; MGI:1857034 `Foxp3<sf>`, scurfy, which MGI does annotate to human disease models for IPEX and Wiskott-Aldrich; MGI:3574964 `Foxp3<tm2Ayr>`, a reporter carrying "No functional change" with "no abnormal phenotype observed".

### 1.2 Which channel finds which papers

| Channel | Hits | PMIDs |
|---|---|---|
| `"MMRRC:032050"` | **0** | none |
| `"MMRRC 032050"` | **0** | none |
| `"MMRRC_032050"` (the RRID) | 3 | 38877170, 28877454, 36705564 |
| `"Tg(Foxp3-HBEGF/EGFP)23.2Spar"` (official symbol) | 3 | 40478534, 39755583, 40100295 |
| `"032050-JAX"` | 5 | 40478534, 38226620, 41034192, 36803990, 30446387 |
| `"32050-JAX"` | 6 | 39707532, 32939327, 36002185, 34726065, 32028334, 30446387 |
| union of all number, RRID and official-symbol channels | **16** | the above plus 35148827 |
| **`"23.2Spar"` (founder designation)** | **41** | see 1.6 |
| `"23.2Spar" AND "Mmjax"` | 36 | see 1.6 |

Sentences that name this stock, quoted:

> "Seventeen-week-old genetically modified mice [C57BL/6-Tg(Foxp3-HBEGF/EGFP)23.2 Spar/Mmjax] in which Foxp3 + Tregs are fluorescently labeled were used in the study." ([PMID: 40478534](https://pubmed.ncbi.nlm.nih.gov/40478534/)) [abstract]

> "Female C57BL/6-Tg(Foxp3-DTR/EGFP)23.2Spar/Mmjax (032050-JAX, Foxp3-DTR mice) and male C57BL/6 WT mice were acquired from Jackson Laboratory" ([PMID: 41034192](https://pubmed.ncbi.nlm.nih.gov/41034192/)) [full text]

> "C57BL/6-Tg(Foxp3-DTR/EGFP)23.2Spar/Mmjax (DTR-Foxp3-GFP) The Jackson Laboratory Stock No: 032050" ([PMID: 35148827](https://pubmed.ncbi.nlm.nih.gov/35148827/)) [full text]

### 1.3 The originating publication and the deposited line

The originating publication is *Selective depletion of Foxp3+ regulatory T cells induces a scurfy-like disease*, [PMID: 17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/) [abstract]:

> "We describe the generation of bacterial artificial chromosome-transgenic mice termed "depletion of regulatory T cell" (DEREG) mice expressing a diphtheria toxin (DT) receptor-enhanced green fluorescent protein fusion protein under the control of the foxp3 gene locus, allowing selective and efficient depletion of Foxp3+ T reg cells by DT injection."

There is no separate publication describing the line as deposited. The MMRRC catalogue record is the only description of the deposited animal, and it is a database record. The originating paper cites no stock number, because the deposit postdates it.

### 1.4 Lines that must be kept apart

| Line | What distinguishes it | Status here |
|---|---|---|
| Foxp3^DTR knock-in, MGI:3698131 `Foxp3<tm3(HBEGF/GFP)Ayr>` | DTR knocked into the endogenous locus, not carried on a BAC. Reported in [PMID: 17136045](https://pubmed.ncbi.nlm.nih.gov/17136045/) | Different line. No finding below is taken from it |
| Scurfy, MGI:1857034 `Foxp3<sf>` | Genetic loss of Foxp3 | Comparator only. "Scurfy-like" in DEREG is a comparison, not a scurfy result |
| Foxp3-GFP and Foxp3-RFP reporters, for example MGI:3574964 `Foxp3<tm2Ayr>` | Labelling without DTR, so no depletion is possible | Never used as a depletion source here |
| Anti-CD25 (PC61) depletion | Different target cell set, different completeness. Present in the same papers, for instance [PMID: 24210095](https://pubmed.ncbi.nlm.nih.gov/24210095/) and [PMID: 23182710](https://pubmed.ncbi.nlm.nih.gov/23182710/) | Separated from transgene results throughout |
| DEREG × Foxp3^GFP | Cross made to defeat the rebound ([PMID: 25042334](https://pubmed.ncbi.nlm.nih.gov/25042334/), [PMID: 25050936](https://pubmed.ncbi.nlm.nih.gov/25050936/)) | Different model, reported separately in section 6 |
| NOD.DEREG | 12 to 13 backcross generations onto NOD, a susceptibility background ([PMID: 34447385](https://pubmed.ncbi.nlm.nih.gov/34447385/), [PMID: 25505550](https://pubmed.ncbi.nlm.nih.gov/25505550/)) | Different model, reported separately |
| BALB/c DEREG and C.DEREG | Different background colonies, for instance [PMID: 31729760](https://pubmed.ncbi.nlm.nih.gov/31729760/) and [PMID: 34584204](https://pubmed.ncbi.nlm.nih.gov/34584204/) | Excluded from this stock's count |

### 1.5 Unplaced papers

[PMID: 18390696](https://pubmed.ncbi.nlm.nih.gov/18390696/) challenged the Foxp3-promoter specificity of this class of model by reporting FoxP3 transcription in epithelial cells. The reply, [PMID: 19923467](https://pubmed.ncbi.nlm.nih.gov/19923467/), covers "two independent mouse models" together [abstract], so the specific allele behind each experiment cannot be separated from the abstract alone. It is reported here as covering both DEREG and the knock-in, and no finding rests on it alone.

A second class of unplaced paper is the large set that writes only "DEREG mice" with a citation to [PMID: 17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/) and gives no nomenclature, no background statement and no stock. These are placed on the allele by citation and are not placed on this stock. The repository's own harvest found the same thing: of 487 full-text papers naming this model, 21 (4 percent) give any stock number or RRID.

### 1.6 Reconciliation with the repository harvest

The harvest counted 24 papers citing this stock. My stock-number, RRID and official-symbol channels give 16. The difference is the channel mix: the harvest counted 12 by the originating repository's stock number, 7 by an MMRRC stock number in a stock context, 4 by an RRID and 1 by an unconfirmed bare number, and it verified 31 candidate mentions of which it rejected 7 and left 1 unresolved. My counts are lower because I read sentence context before counting, I excluded five papers that name the allele on a colony that is not this stock, and I refused to count any bare five-digit number without its sentence, which is how the myotonic dystrophy collision was caught.

The founder designation is what the field actually prints. "C57BL/6-Tg(Foxp3-DTR/EGFP)23.2Spar/Mmjax" appears in [PMID: 30425092](https://pubmed.ncbi.nlm.nih.gov/30425092/), [PMID: 37676910](https://pubmed.ncbi.nlm.nih.gov/37676910/), [PMID: 31336883](https://pubmed.ncbi.nlm.nih.gov/31336883/), [PMID: 38177096](https://pubmed.ncbi.nlm.nih.gov/38177096/), [PMID: 37817276](https://pubmed.ncbi.nlm.nih.gov/37817276/), [PMID: 37092551](https://pubmed.ncbi.nlm.nih.gov/37092551/), [PMID: 40113758](https://pubmed.ncbi.nlm.nih.gov/40113758/) and [PMID: 37614669](https://pubmed.ncbi.nlm.nih.gov/37614669/) [all full text]. Only three papers in the whole corpus use the official HBEGF form.

**What I excluded and why.** Five of the 41 name the allele on a colony that is not this stock:

- [PMID: 31729760](https://pubmed.ncbi.nlm.nih.gov/31729760/), BALB/c Tg(Foxp3DTR/EGFP)23.2Spar, Instituto Gulbenkian colony.
- [PMID: 34584204](https://pubmed.ncbi.nlm.nih.gov/34584204/), C.B6-Tg(Foxp3-DTR/EGFP)23.2Spar, C.DEREG on BALB/c.
- [PMID: 40820379](https://pubmed.ncbi.nlm.nih.gov/40820379/), C57BL/6 Tg(Foxp3DTR/EGFP)23.2Spar from TWINCORE, the donating investigator's own colony.
- [PMID: 40352719](https://pubmed.ncbi.nlm.nih.gov/40352719/), cites MGI:3849080 and a University of Duisburg-Essen colony, with no stock.
- The myotonic dystrophy papers found by the bare number, [PMID: 33497365](https://pubmed.ncbi.nlm.nih.gov/33497365/) and [PMID: 39932794](https://pubmed.ncbi.nlm.nih.gov/39932794/), are a different animal.

**A nomenclature contradiction.** [PMID: 34675812](https://pubmed.ncbi.nlm.nih.gov/34675812/) and [PMID: 36761723](https://pubmed.ncbi.nlm.nih.gov/36761723/) both print "C.B6-Tg(Foxp3-DTR/EGFP)23.2Spar/Mmjax" [full text], a BALB/c congenic prefix attached to the suffix of a C57BL/6 deposit, and [PMID: 34675812](https://pubmed.ncbi.nlm.nih.gov/34675812/) then calls the animal "B6-DEREG". The printed background is the authors' claim and is not verified provenance.

**An unresolved stock number.** [PMID: 37734370](https://pubmed.ncbi.nlm.nih.gov/37734370/) lists "C57BL/6-Tg(Foxp3-DTR/EGFP)23.2Spar/Mmjax Jackson Laboratories JAX #011003" [full text]. The MMRRC catalogue record carries no JAX stock number at all, and the JAX strain API returned HTTP 404 for 011003 and for 032050. This cannot be reconciled from the records available and is reported unresolved.

**Recommendation.** Harvest this line on `23.2Spar`, filter on `Mmjax`, and use the five-digit number only to confirm. Harvesting on the number alone misses most placeable literature and admits an unrelated strain.

---

## 2. What the allele does

**Construction.** BAC RP23-267C15 carrying the complete mouse foxp3 locus, about 150 kb. Twenty-four base pairs of exon I were replaced by DTR-eGFP with 1 kb 5' and 3' homology arms and an SV40 polyadenylation signal, then injected into pronuclei of fertilised C57BL/6 oocytes. Two high-expressing lines were established, 16.1 and 23.2 [PMID: 17200412, full text]. Founder 23.2 is the one deposited.

**The BAC's own Foxp3 and the other genes it carries.** The MMRRC catalogue record states that the BAC contains at least ten mouse genes, that "none of the other loci on the BAC were mutated", and that "transcription/translation from the BAC Foxp3 locus is disabled" [database record]. No publication examined the other BAC genes for an expression effect. That literature is empty.

**Why the system is selective.** The receptor is the simian HBEGF ortholog. The mouse ortholog does not bind diphtheria toxin, so only transgene-bearing cells die. The toxin comes from NCBITaxon:1717 (Corynebacterium diphtheriae); the host is NCBITaxon:10090 (Mus musculus).

**Copy number and insertion site.** Not reported. MGI gives chromosome "UN" [database record]. The MMRRC record gives no copy number. That literature is empty.

**Functional class.** Reporter plus toxin receptor, with no reported functional consequence. The originating paper reports similar frequencies and total numbers of CD25+CD4+ Treg cells in DEREG and wild type, Foxp3 levels comparable to wild type, "ruling out the possibility that the BAC transgene influences regulation of the endogenous foxp3 locus", no gross alteration in CD4+, CD8+, B220+ or CD11c+ numbers in lymph node and spleen, and similar in vitro suppressive capacity [full text]. DTR-eGFP was absent from thymic epithelium, B220+ and CD8+ cells [full text].

**What the untreated carrier is.** Viable, fertile, immunologically normal on every measure above, and distinguishable from a non-carrier by eGFP. That is a finding in its own right, and it is not the same finding as what happens after toxin.

**What the tool is for.** Timed, acute ablation of CL:0000815 (regulatory T cell) in a living neonate or adult, to ask what that population is doing at a chosen moment. The MP terms in MGI are consequences of using the tool.

---

## 3. Zygosity, background and what moves the result

### 3.1 The toxin protocol

| Setting | Dose | Route | Schedule | Age at start | Reference |
|---|---|---|---|---|---|
| Neonatal, scurfy-like disease | 500 ng, or 100 ng | i.p., or s.c. for the 100 ng arm | days 1 and 7 after birth, analysed day 21 | day 1 | [PMID: 17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/) [full text] |
| Adult depletion | 1 µg per animal per day | i.p. | 4 to 6 consecutive days | 6 weeks | [PMID: 17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/) [full text] |
| NOD.DEREG diabetes (a cross) | 0.5 µg | i.p. | days 0, 1, 7, 8 | 15 to 18 weeks | [PMID: 25505550](https://pubmed.ncbi.nlm.nih.gov/25505550/) [full text] |
| NOD.DEREG diabetes (a cross) | 0.5 µg | i.p. | two consecutive days | prediabetic | [PMID: 34447385](https://pubmed.ncbi.nlm.nih.gov/34447385/) [full text] |
| Wild-type toxicity control, influenza | 1 µg | i.p. | days 4 and 5 after 0.1 LD50 intranasal H1N1 PR8 | adult | [PMID: 25505550](https://pubmed.ncbi.nlm.nih.gov/25505550/) [full text] |

The 10-fold spread between the neonatal 100 ng subcutaneous arm and the adult 1 µg daily arm is a dose spread across ages. Findings in the neonatal row are the scurfy-like disease; findings in the adult row are depletion without autoimmunity.

### 3.2 Depletion efficiency, measured, and the tissues never measured

Measured in UBERON:0002106 (spleen) and UBERON:0000029 (lymph node), with thymus and Peyer's patches described as similar: "almost complete obliteration" of Foxp3+CD4+ cells after six days of 1 µg in 6-week-old mice, and "up to 90% of Foxp3+ T reg cells after 7 d" [PMID: 17200412, full text]. The later figure from the same laboratory is around 95 percent [PMID: 25042334, abstract]. [PMID: 35898604](https://pubmed.ncbi.nlm.nih.gov/35898604/) reports efficient depletion in spleen, lymph nodes and aorta in a hypercholesterolaemic cross [abstract].

Never measured in this line: the intestinal lamina propria Treg compartment as a depletion-efficiency readout, UBERON:0002097 (skin of body), thyroid, UBERON:0000006 (islet of Langerhans) and bone marrow. What counts the cells also matters: eGFP fluorescence counts transgene-expressing cells, Foxp3 antibody staining counts Foxp3+ cells, and after day 4 the two differ by exactly the population that decides the outcome.

### 3.3 The rebound

A GFP-negative Foxp3+ population by day 4 after toxin, resistant to further toxin [PMID: 24642426, abstract]; a significant rebound within two weeks of the last injection in adults but not neonates [PMID: 17200412, full text]. [PMID: 25050936](https://pubmed.ncbi.nlm.nih.gov/25050936/) names them diTregs and reports slightly higher Nrp-1 and Helios than eGFP+ Tregs [full text], consistent with a pre-existing DTR-negative subset expanding, and the paper does not settle the question. In NOD.DEREG, repeated toxin rounds at 5-day intervals accumulated DT-resistant CD25+ DTR/GFP-negative Treg cells while depletion efficiency of the GFP+ compartment fell [PMID: 34447385, full text].

**Which findings are inside the window.** The neonatal day-21 histology is 14 days after the second injection, and the rebound is reported as absent in neonates, so that histology sits inside a sustained depletion. Every adult result collected more than about 4 days after the last injection is a result in a mouse with Tregs.

### 3.4 What the toxin does on its own

Covered above. A toxin-treated non-carrier arm is present in [PMID: 24642426](https://pubmed.ncbi.nlm.nih.gov/24642426/) (where the mortality was seen), in [PMID: 25505550](https://pubmed.ncbi.nlm.nih.gov/25505550/) and in the NOD.DEREG transgene-negative control group. [PMID: 35790742](https://pubmed.ncbi.nlm.nih.gov/35790742/) makes the same point for a different DTR line, that motor deficits attributed to cell ablation can be non-specific damage from high-dose toxin. The originating paper's neonatal histology does include wild-type toxin-treated controls, and the number of control animals per organ is not separately stated.

### 3.5 The practical ceiling

In LCMV clone 13, low-dose toxin spared expanded GFP-negative Foxp3+ cells, gave only a 50 to 60 percent overall reduction in Foxp3+ cells, and still produced 100 percent mortality [PMID: 25505550, full text]. In a chronically infected adult the protocol cannot deplete fully and cannot be escalated.

### 3.6 Positional and variegated expression

The transgene is a BAC at an unmapped site with unknown copy number, so expression is positional in principle. The published evidence of incomplete DTR expression across Foxp3+ cells is the DTR-negative population itself ([PMID: 24642426](https://pubmed.ncbi.nlm.nih.gov/24642426/), [PMID: 25050936](https://pubmed.ncbi.nlm.nih.gov/25050936/)). No paper measured the fraction of Foxp3+ cells that are eGFP-negative in an untreated animal tissue by tissue, which is the measurement that would separate pre-existing from induced.

### 3.7 Background

The MMRRC genetic quality control summary calls this an incipient congenic on C57BL/6J with the C57BL/6NCrl donor still present on other chromosomes, states that "the genome of this strain is not fully replicable because up to 2.3% of the genome is segregating for the donor background", and records MiniMUGA G3 2024 genotyping of 2 samples in 2025. The record also states that the allele is on a genetic background different from the one on which it was first characterised [all database record]. MGI annotates the originating phenotype work as "involves: C57BL/6NCrl" [database record].

<i class="fa-triangle-exclamation"></i> A 2.3 percent segregating fraction is a reason to expect colony-to-colony variation in an autoimmunity readout. No published study in this line attributes a finding to background or compares colonies. That literature is empty. The one study addressing husbandry variance at all, [PMID: 31755554](https://pubmed.ncbi.nlm.nih.gov/31755554/), reports that "the variables cage, breeding and experiment number were associated with differences in the gut microbiota composition and these variables should be respected in murine studies" [abstract].

### 3.8 Zygosity, sex, age, housing, penetrance

- **Zygosity.** Maintained hemizygous. The MMRRC record states that homozygous females breed normally while homozygous males appear infertile, attributed to the donating investigator with no literature citation [database record]. The literature does not address homozygotes. Every MGI annotation is Tg/0.
- **Sex.** The originating paper does not state the sexes used in the neonatal experiments. The NOD.DEREG diabetes work used females [PMID: 25505550, full text]. [PMID: 40478534](https://pubmed.ncbi.nlm.nih.gov/40478534/) used 17-week-old animals and [PMID: 41034192](https://pubmed.ncbi.nlm.nih.gov/41034192/) used females [full text]. One paper reports a sex effect in a Treg-depletion model: "Disease occurred predominantly in females" [PMID: 42826480, abstract]. No sex comparison exists for the scurfy-like phenotype itself.
- **Age.** Kept separate throughout: neonatal (days 1 and 7, read at day 21) and adult (6 weeks and older).
- **Microbiome and housing.** [PMID: 31755554](https://pubmed.ncbi.nlm.nih.gov/31755554/) shows the depletion itself moves the microbiome: "Treg cell depletion in DEREG mice was accompanied by an increase in the relative abundance of the phylum Firmicutes and by intestinal inflammation in DEREG mice 20 days after Treg cell depletion" [abstract]. No paper reports a facility, diet or antibiotic effect on the scurfy-like phenotype.
- **Penetrance and cohort size.** The neonatal histology is "Data are representative of 1 out of 10 independently analyzed mice in which a total of 12 organs each ... was evaluated" [PMID: 17200412, full text]. No affected fraction is given for any organ.

### 3.9 Drift and copy-number loss

No published or vendor-documented report of transgene silencing, copy-number loss or a change in phenotype severity attributed to drift. That literature is empty. The 2025 MiniMUGA genotyping of 2 samples is the only genetic monitoring on record [database record].

---

## 4. The phenotype catalogue

Every row required diphtheria toxin, except the final block, which is what the untreated carrier is.

### 4.1 Haematopoietic and lymphoid

| phenotype | readout / assay | direction | value | age | sex | zygosity and background | intervention | reference | quote |
|---|---|---|---|---|---|---|---|---|---|
| Splenomegaly, MP:0000691 (enlarged spleen) | gross organ inspection and histology of UBERON:0002106 (spleen) | increased | not quantified | day 21 | not stated | Tg/0, involves C57BL/6NCrl | 500 ng DT i.p. or 100 ng s.c. on days 1 and 7 | [PMID: 17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/) | "Ablation of Foxp3+ T reg cells in newborn DEREG mice led to the development of scurfy-like symptoms with splenomegaly, lymphadenopathy, insulitis, and severe skin inflammation." [abstract] |
| Increased spleen red pulp, MP:0008476 | spleen histology | increased | not quantified | day 21 | not stated | Tg/0, involves C57BL/6NCrl | as above | [PMID: 17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/) | MGI annotation from this reference [database record] |
| Increased spleen white pulp, MP:0008478 | spleen histology | increased | not quantified | day 21 | not stated | Tg/0, involves C57BL/6NCrl | as above | [PMID: 17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/) | MGI annotation from this reference [database record] |
| Lymphadenopathy, MP:0000702 (enlarged lymph nodes) | gross inspection of UBERON:0000029 (lymph node) and cellularity | increased | not quantified in the abstract | day 21 | not stated | Tg/0, involves C57BL/6NCrl | as above | [PMID: 17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/) | same sentence as above [abstract] |
| Lymph node hyperplasia, MP:0008102 | lymph node histology | increased | not quantified | day 21 | not stated | Tg/0, involves C57BL/6NCrl | as above | [PMID: 17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/) | MGI annotation from this reference [database record] |
| Increased inflammatory response, MP:0001846 | histology across 12 organs | increased | not quantified | day 21 | not stated | Tg/0, involves C57BL/6NCrl | as above | [PMID: 17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/) | MGI annotation from this reference [database record] |
| Decreased regulatory T cell number, MP:0004974 | flow cytometry of CD4+Foxp3+ and eGFP+ cells, spleen and lymph node | decreased | up to 90 percent at 7 days; around 95 percent in the later report | 6 weeks | not stated | Tg/0 | 1 µg DT i.p. daily, 4 to 6 days | [PMID: 17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/), [PMID: 25042334](https://pubmed.ncbi.nlm.nih.gov/25042334/) | "The daily dose of 1 µg DT depleted up to 90% of Foxp3+ T reg cells after 7 d." [full text]; "Around 95% of Foxp3(+) Treg cells can be specifically depleted..." [abstract] |
| DTR-negative Foxp3+ rebound population | flow cytometry, GFP versus Foxp3 | increased | emerges by day 4 | adult | not stated | Tg/0 | DT, dose per the cited infection protocol | [PMID: 24642426](https://pubmed.ncbi.nlm.nih.gov/24642426/) | "by day 4 post-DT administration, a GFP(-) Foxp3(+) Treg population emerged that lacked expression of the DTR transgene and was resistant to further depletion" [abstract] |

### 4.2 Skin

| phenotype | readout / assay | direction | value | age | sex | zygosity and background | intervention | reference | quote |
|---|---|---|---|---|---|---|---|---|---|
| Severe skin inflammation, MP:0004947 | ear skin histology, dense dermal lymphocyte infiltrate | increased | not quantified | day 21 | not stated | Tg/0, involves C57BL/6NCrl | 500 ng DT days 1 and 7 | [PMID: 17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/) | "...and severe skin inflammation." [abstract] |
| Epidermal hyperplasia, MP:0001222 | ear skin histology | increased | not quantified | day 21 | not stated | Tg/0, involves C57BL/6NCrl | as above | [PMID: 17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/) | MGI annotation from this reference [database record] |
| Increased susceptibility to type IV hypersensitivity, MP:0005617 | contact hypersensitivity ear swelling | increased | not quantified | adult | not stated | Tg/0 | DT before sensitisation | [PMID: 17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/) | MGI annotation from this reference [database record] |
| Contact hypersensitivity suppression is Treg-dependent | contact hypersensitivity with adoptive transfer and depletion | abolished by depletion | not quantified in the abstract | adult | not stated | Tg/0 | DT | [PMID: 29045819](https://pubmed.ncbi.nlm.nih.gov/29045819/) | "This was due to the induction of antigen-specific Treg, as demonstrated in adoptive transfer and depletion experiments utilizing DEREG mice." [abstract] |
| Skin blistering, epidermolysis bullosa acquisita, in a resistant background | COL7 immunisation plus depletion, blistering score | increased | predominantly female; not quantified in the abstract | adult | both, effect in females | Tg/0, H2b | transient DT depletion before immunisation | [PMID: 42826480](https://pubmed.ncbi.nlm.nih.gov/42826480/) | "we show that transient Treg depletion breaks tolerance and induces skin blistering in otherwise PD-resistant H2b mice. Disease occurred predominantly in females" [abstract] |

### 4.3 Lung

| phenotype | readout / assay | direction | value | age | sex | zygosity and background | intervention | reference | quote |
|---|---|---|---|---|---|---|---|---|---|
| Lung inflammation, MP:0001861 | histology of UBERON:0002048 (lung), peribronchial and perivascular infiltrate | increased | not quantified | day 21 | not stated | Tg/0, involves C57BL/6NCrl | 500 ng DT days 1 and 7 | [PMID: 17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/) | MGI annotation from this reference [database record] |
| Abnormal pulmonary alveolus morphology, MP:0002270 | lung histology | altered | not quantified | day 21 | not stated | Tg/0, involves C57BL/6NCrl | as above | [PMID: 17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/) | MGI annotation from this reference [database record] |
| Aggravated allergic airway inflammation | bronchoalveolar lavage differential, serum IgE and IgG1, lymph node cytokines, lung histology | increased | not quantified in the abstract | adult | not stated | Tg/0 | DT during the sensitisation phase, OVA model | [PMID: 20544727](https://pubmed.ncbi.nlm.nih.gov/20544727/) | "we observed that depletion of Treg during the priming phase of an active immune response led to a dramatic exacerbation of allergic airway inflammation in mice" [abstract] |
| Increased airway resistance and lung tissue destruction | airway resistance, elastase-induced emphysema | increased | not quantified in the abstract | adult | not stated | Tg/0 | DT, elastase | [PMID: 41645247](https://pubmed.ncbi.nlm.nih.gov/41645247/) | "Treg deficient DEREG mice exhibited increased airway resistance at baseline and had greater lung tissue destruction post elastase treatment." [abstract] |

### 4.4 Pancreas and endocrine

| phenotype | readout / assay | direction | value | age | sex | zygosity and background | intervention | reference | quote |
|---|---|---|---|---|---|---|---|---|---|
| Insulitis, MP:0004031 | pancreas histology, islet infiltration and destruction, UBERON:0000006 (islet of Langerhans) | increased | not quantified | day 21 | not stated | Tg/0, involves C57BL/6NCrl | 500 ng DT days 1 and 7 | [PMID: 17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/) | "...with splenomegaly, lymphadenopathy, insulitis, and severe skin inflammation." [abstract] |
| Hyperglycaemia **in the NOD cross, not this stock** | blood glucose, diabetes called at >200 mg/dl twice or one >400 mg/dl | increased | 71.4 percent (15/21) within 2 weeks, p < 0.001 against 6 toxin-treated transgene-negative controls | 15 to 18 weeks | female | Tg/0 on NOD, 12 backcross generations | 0.5 µg DT i.p. days 0, 1, 7, 8 | [PMID: 25505550](https://pubmed.ncbi.nlm.nih.gov/25505550/) [full text], [PMID: 34447385](https://pubmed.ncbi.nlm.nih.gov/34447385/) | "the transient loss of Foxp3+ Treg cells in prediabetic NOD.DEREG mice is sufficient to precipitate severe insulitis and persistent hyperglycemia within 5 days after DT administration." [abstract] |

### 4.5 Gastrointestinal, liver and pancreas as a non-IPEX readout

| phenotype | readout / assay | direction | value | age | sex | zygosity and background | intervention | reference | quote |
|---|---|---|---|---|---|---|---|---|---|
| Intestinal inflammation with a shift in gut microbiota | 16S rRNA V3/V4 sequencing of stool, histology | increased Firmicutes, intestinal inflammation | not quantified in the abstract | adult | not stated | Tg/0 | DT, read at day 20 | [PMID: 31755554](https://pubmed.ncbi.nlm.nih.gov/31755554/) | "Treg cell depletion in DEREG mice was accompanied by an increase in the relative abundance of the phylum Firmicutes and by intestinal inflammation in DEREG mice 20 days after Treg cell depletion" [abstract] |
| Pathological condition of the liver during colitis | DSS colitis plus depletion, liver histology and Th17 counts | increased | not quantified in the abstract | adult | not stated | Tg/0 | DT during DSS colitis | [PMID: 30446566](https://pubmed.ncbi.nlm.nih.gov/30446566/) | "upon depletion of Treg in DEREG mice, DSS colitis promotes accumulation of Th17 cells and a pathological condition of the liver" [abstract] |
| Reduced bacterial translocation in acute pancreatitis | 16S sequencing, flow cytometry of lamina propria and intraepithelial lymphocytes | decreased translocation | not quantified in the abstract | adult | not stated | Tg/0 | DT i.p. before duct ligation | [PMID: 36631247](https://pubmed.ncbi.nlm.nih.gov/36631247/) | "Treg depleted animals developed less bacterial translocation to the pancreas." [abstract] |
| Pancreatic fibrosis and weight loss in chronic pancreatitis | stroma deposition, exocrine function, body weight | increased fibrosis, decreased weight | weight loss from day 14 | adult | not stated | Tg/0 | DT | [PMID: 35922425](https://pubmed.ncbi.nlm.nih.gov/35922425/) | "the induction of CP results in a significantly increased stroma deposition, the development of exocrine insufficiency and significant weight loss starting from day 14 after disease onset." [abstract] |

### 4.6 Reproductive

| phenotype | readout / assay | direction | value | age | sex | zygosity and background | intervention | reference | quote |
|---|---|---|---|---|---|---|---|---|---|
| Spontaneous autoimmune orchitis and anti-LDH3 antibody | testis histology, antibody titre | increased | not quantified in the abstract | adult | male | Tg/0 | DT | [PMID: 35693780](https://pubmed.ncbi.nlm.nih.gov/35693780/) | "Treg-depletion in the DEREG mice that express diphtheria toxin receptor on the Foxp3 promoter results in spontaneous experimental autoimmune orchitis (EAO) and Ab to LDH3." [abstract] |

### 4.7 Nervous system and vasculature, which are not IPEX readouts

| phenotype | readout / assay | direction | value | age | sex | zygosity and background | intervention | reference | quote |
|---|---|---|---|---|---|---|---|---|---|
| Smaller infarct and better neurological score after stroke | infarct volume, neurological scoring, 17.6 T MRI | reduced damage when Tregs are depleted | not quantified in the abstract | adult | not stated | Tg/0 | DT before ischaemia | [PMID: 23160472](https://pubmed.ncbi.nlm.nih.gov/23160472/) | "Selective depletion of Tregs in the DEREG mouse model dramatically reduced infarct size and improved neurologic function 24 hours after stroke" [abstract] |
| Increased mechanical pain hypersensitivity after nerve injury | von Frey mechanical threshold, serum cytokines | increased, transient | not quantified in the abstract | adult | not stated | Tg/0 | DT | [PMID: 25461400](https://pubmed.ncbi.nlm.nih.gov/25461400/) | "we observed a transient, though significant, increase in pain hypersensitivity for Treg-depleted DEREG mice compared to non-Treg-depleted mice" [abstract] |
| Anxiety and depression-like behaviour | behavioural testing, inflammasome markers | increased, transient | not quantified in the abstract | adult | not stated | Tg/0 | DT | [PMID: 37614669](https://pubmed.ncbi.nlm.nih.gov/37614669/) | "depletion of Foxp3-expressing cells causally promotes transient anxiety- and depression-like behaviors associated with inflammasome activation" [abstract] |
| Visual deficits after blast trauma | visual testing in a blast trauma model | altered | not quantified in the abstract | 17 weeks | not stated | Tg/0, named as `C57BL/6-Tg(Foxp3-HBEGF/EGFP)23.2 Spar/Mmjax` | DT | [PMID: 40478534](https://pubmed.ncbi.nlm.nih.gov/40478534/) | "Seventeen-week-old genetically modified mice [C57BL/6-Tg(Foxp3-HBEGF/EGFP)23.2 Spar/Mmjax] in which Foxp3 + Tregs are fluorescently labeled were used in the study." [abstract] |

### 4.8 The untreated carrier

| phenotype | readout / assay | direction | value | age | sex | zygosity and background | intervention | reference | quote |
|---|---|---|---|---|---|---|---|---|---|
| Normal Treg frequency and number | flow cytometry CD25+CD4+, Foxp3 level per cell | unchanged | similar frequencies and totals | adult | not stated | Tg/0 | none | [PMID: 17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/) | "ruling out the possibility that the BAC transgene influences regulation of the endogenous foxp3 locus" [full text] |
| Normal major leukocyte compartments | flow cytometry CD4, CD8, B220, CD11c in spleen and lymph node | unchanged | no gross alteration | adult | not stated | Tg/0 | none | [PMID: 17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/) | full text, Figure 1 |
| Normal in vitro suppression | in vitro suppression assay | unchanged | similar suppressive capacity | adult | not stated | Tg/0 | none | [PMID: 17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/) | full text |

### 4.9 Reported only in a database record, with no primary citation

- Homozygous females breed normally and homozygous males appear infertile. MMRRC catalogue record for 032050-JAX, attributed to the donating investigator [database record]. No publication addresses this.
- "None of the other loci on the BAC were mutated" and "transcription/translation from the BAC Foxp3 locus is disabled". MMRRC catalogue record [database record].
- Incipient congenic status and the 2.3 percent segregating fraction. MMRRC genetic quality control summary [database record].

---

## 5. What was looked for and not found

<i class="fa-circle-xmark"></i> **Adult depletion does not cause autoimmunity.** The central negative result in the line, reported by the originating laboratory [abstract]:

> "However, Treg-cell depletion fails to cause autoimmunity in adult DEREG mice for unclear reasons." ([PMID: 25042334](https://pubmed.ncbi.nlm.nih.gov/25042334/))

<i class="fa-circle-xmark"></i> **Depletion does not alter Theiler virus encephalitis in a resistant background.** "DEREG mice that are on a C57BL/6 background were resistant to TMEV infection and cleared the virus within days of infection, regardless of the presence or absence of Tregs", and the increased frequency of IFN-gamma-producing T cells "neither led to an augmented antiviral response nor enhanced inflammation-mediated tissue damage" [PMID: 25391297, abstract].

<i class="fa-circle-xmark"></i> **Depletion does not change pain sensitivity in oxaliplatin neuropathy.** "conditional depletion of T-reg cells in OXA-treated transgenic DEREG mice had no additional effect on pain sensitivity" [PMID: 28125674, abstract].

<i class="fa-circle-xmark"></i> **Depletion does not change cytokine levels or the course of late-phase sepsis.** "Treg cell depletion before secondary infection with P. aeruginosa 1 week after caecal ligation and puncture does not influence cytokine levels or the course of secondary infection" [PMID: 26059660, abstract], with the authors noting that a moderate Treg recurrence may interfere with the reading. The rebound is the stated reason the experiment may be unreadable.

<i class="fa-circle-xmark"></i> **Depletion at the onset of Heligmosomoides infection does not alter Th2 quality or parasite control** in BALB/c DEREG, a different colony: "transient Treg depletion at the onset of infection neither altered the quality of the Th2 effector response nor the extent of TFH and IgG1+ B cell responses, nor the control of parasite fitness" [PMID: 42459657, abstract].

<i class="fa-circle-xmark"></i> **Depletion does not change IFN-gamma induction by alpha-galactosylceramide.** "Since no profound effects on IFNγ induction were observed in DEREG mice, deficient in FoxP3(+) Tregs, our results indicate that the anti-CD25 antibody acts directly on CD25(+) effector cells" [PMID: 23182710, abstract]. This is also the clearest demonstration in the corpus that anti-CD25 and this transgene are not interchangeable.

<i class="fa-circle-xmark"></i> **Foxp3 is not expressed in epithelial cells of these models, and toxin does not break epithelial integrity.** "By using genetic, cellular, and immunohistochemical approaches, we do not find evidence for Foxp3-expression in nonhematopoietic cells. DT injection does not lead to a loss of epithelial integrity in our Foxp3-DTR models." [PMID: 19923467, abstract]. This answers the challenge in [PMID: 18390696](https://pubmed.ncbi.nlm.nih.gov/18390696/) and covers two models together, so it is unplaced in the sense of section 1.5.

**IPEX features never looked for in this line.** Serum IgE after depletion alone, blood eosinophil count, thyroid histology or thyroid autoantibody, growth curves or body weight as a failure-to-thrive readout, and secretory diarrhoea or stool output. That literature is empty. These are absences of measurement and are not reports that the animal is normal.

**Published failures to replicate.** None found. No paper in the corpus reports an attempt and failure to reproduce the scurfy-like neonatal phenotype.

---

## 6. Interventions and rescue

| Intervention | Timing | What it changed | Reference |
|---|---|---|---|
| Adoptive transfer of Tregs into depleted hosts | after depletion | reversed autoimmunity | [PMID: 19923467](https://pubmed.ncbi.nlm.nih.gov/19923467/): "Autoimmunity can be reversed by the adoptive transfer of Tregs into depleted hosts" [abstract] |
| Cross to Foxp3^GFP | genetic | cripples the rebound, so adult depletion now causes autoimmunity | [PMID: 25042334](https://pubmed.ncbi.nlm.nih.gov/25042334/) [abstract] |
| Backcross to NOD | genetic, 12 to 13 generations | converts a two-day depletion into 71.4 percent hyperglycaemia | [PMID: 25505550](https://pubmed.ncbi.nlm.nih.gov/25505550/) [full text], [PMID: 34447385](https://pubmed.ncbi.nlm.nih.gov/34447385/) |
| Anti-CD3 monoclonal antibody | after toxin, in NOD.DEREG | interfered with progression to overt diabetes | [PMID: 34447385](https://pubmed.ncbi.nlm.nih.gov/34447385/) [abstract] |
| Propionate | dietary, in an aneurysm model | expanded colonic Tregs and protected, in a Treg-dependent way | [PMID: 36317128](https://pubmed.ncbi.nlm.nih.gov/36317128/) [abstract] |
| IL-33 injection | before sensitisation | inhibited contact hypersensitivity and induced Tregs | [PMID: 29045819](https://pubmed.ncbi.nlm.nih.gov/29045819/) [abstract] |
| In vitro activated Treg transfer | after ischaemia-reperfusion | suppressed injury through CD39 | [PMID: 25558978](https://pubmed.ncbi.nlm.nih.gov/25558978/) [abstract] |

<i class="fa-circle-check"></i> The rescue that bears on IPEX is the Treg transfer in [PMID: 19923467](https://pubmed.ncbi.nlm.nih.gov/19923467/). It is a mechanistic claim that the missing cells, and not an off-target effect of the toxin or the transgene, are the load-bearing step. The paper covers two Foxp3-DTR models together and does not separate them in the abstract, so the claim is placed on the model class and not on this stock alone.

Anti-CD3 in NOD.DEREG is the closest thing in this literature to a human therapy tested in the model, and it moved in the same direction as teplizumab in human type 1 diabetes trials. That comparison belongs to a cross, not to this stock.

---

## 7. Mechanism links into IPEX syndrome, MONDO:0010580 (IPEX syndrome)

The entry carries no model today, so each of these is a first link. The scope mismatch stated plainly: IPEX is a congenital, constitutive, cell-intrinsic defect in HGNC:6106 (FOXP3). This line has an intact, normally regulated endogenous Foxp3, MGI:1891436, and normal Tregs until a toxin removes them, acutely and reversibly, at an age the experimenter chooses. What that buys is the originating paper's claim that losing the cells is sufficient for the phenotype, which a Foxp3 mutant cannot establish on its own, because in a mutant the cells and the factor are lost together. What it costs is everything in sections 3 and 5.

{{figure:plot_2.png|caption=The twelve IPEX nodes mapped onto the readouts this line reports. Seven support a first link, three upstream and four downstream, and five are empty because the measurement was never taken in this line.}}

### Link 1. FOXP3 Loss and Regulatory T Cell Deficiency

- **relationship:** `PERTURBS`
- **description:** Diphtheria toxin given to a carrier ablates Foxp3+ CL:0000815 (regulatory T cell) by up to 90 to 95 percent in spleen and lymph node, producing the Treg-deficiency half of this node on demand. It does not produce the FOXP3-loss half: the endogenous Foxp3 locus is intact, normally regulated, and expressed at wild-type levels in the cells that remain.
- **readouts:**
  - target: FOXP3 Loss and Regulatory T Cell Deficiency; readout: Foxp3+CD4+ cell frequency in spleen and lymph node by flow cytometry; direction: `DECREASED`; interpretation: 90 to 95 percent ablation inside the depleted window establishes the cellular deficiency, and the residual 5 to 10 percent is the DTR-negative fraction that drives the rebound.
  - target: FOXP3 Loss and Regulatory T Cell Deficiency; readout: Foxp3 protein level per Treg in an untreated carrier; direction: `UNCHANGED`; interpretation: the transgene does not perturb endogenous Foxp3, so the FOXP3-loss arm of this node is explicitly not modelled.
- **fidelity:** `MODERATE`
- **limitations:** The node names two things and this model produces only the second. The deficiency is partial (5 to 10 percent residual), reversible from day 4 in adults, and cannot be re-imposed because the refilling cells lack the receptor. The toxin is pathogenic in non-carriers, so the deficiency cannot be imposed in isolation.
- **model_scale:** `CELLULAR`
- **divergences:**
  - `CAUSE_UNREPRESENTED`, description: the human lesion is a germline loss-of-function variant in FOXP3; here the Treg deficiency is imposed by a toxin acting on a transgenic receptor, and no variant in the animal's own genome causes it. materiality: `QUALIFYING`
  - `TEMPORAL_SCOPE`, description: the human deficiency runs from conception; here it lasts days and in adults reverses from day 4 by DTR-negative diTregs. materiality: `QUALIFYING`
  - `SPECIES_MISMATCH`, description: mouse Foxp3 and mouse Treg biology stand in for human FOXP3 and human Tregs, and the receptor is a simian ortholog introduced for toxin sensitivity. materiality: `QUALIFYING`

### Link 2. Loss of Peripheral Immune Tolerance

- **relationship:** `PERTURBS`
- **description:** Removing Tregs releases self-reactive and allergen-reactive effector responses. Depletion during sensitisation aggravates allergic airway inflammation; depletion in an otherwise resistant C57BL/6 H2b background breaks tolerance to type VII collagen and produces blistering disease; depletion produces spontaneous autoimmune orchitis against a normally tolerated antigen.
- **readouts:**
  - target: Loss of Peripheral Immune Tolerance; readout: bronchoalveolar lavage infiltrate, serum IgE and IgG1, draining lymph node cytokines after OVA sensitisation under depletion; direction: `INCREASED`; interpretation: tolerance to an inhaled antigen fails when Tregs are absent at priming.
  - target: Loss of Peripheral Immune Tolerance; readout: skin blistering and anti-COL7 response in H2b mice after transient depletion; direction: `INCREASED`; interpretation: a resistant genotype becomes susceptible, a direct test of Treg-maintained peripheral tolerance.
  - target: Loss of Peripheral Immune Tolerance; readout: experimental autoimmune orchitis with anti-LDH3 antibody; direction: `INCREASED`; interpretation: tolerance to an exposed tissue antigen requires continuous Treg presence.
- **fidelity:** `MODERATE`
- **limitations:** Each demonstration needs an added challenge (immunisation, allergen, adjuvant) on top of depletion, so the model shows that Tregs are required for tolerance under challenge. In the unchallenged adult, tolerance holds, which is the negative result in [PMID: 25042334](https://pubmed.ncbi.nlm.nih.gov/25042334/).
- **model_scale:** `ORGANISM`
- **divergences:**
  - `CAUSE_UNREPRESENTED`, description: tolerance fails because the cells were killed by a toxin, not because a transcription factor is defective. materiality: `QUALIFYING`
  - `TEMPORAL_SCOPE`, description: tolerance is tested over days, against a human disease in which tolerance has never been established. materiality: `QUALIFYING`
  - `POPULATION_MISMATCH`, description: the readouts are experimental autoimmunities chosen for the mouse (COL7 immunisation, OVA sensitisation, orchitis), not the organ set that defines IPEX. materiality: `QUALIFYING`

### Link 3. Multi-Organ Autoimmune Attack

- **relationship:** `PARTIALLY_RECAPITULATES`
- **description:** Toxin on days 1 and 7 after birth produces, by day 21, simultaneous inflammatory disease in skin, lung, pancreatic islets, spleen and lymph node, which the originating paper calls scurfy-like. This is the single experiment in which this line produces a multi-organ autoimmune phenotype.
- **readouts:**
  - target: Multi-Organ Autoimmune Attack; readout: histology of 12 organs at day 21 after neonatal depletion; direction: `INCREASED`; interpretation: inflammation in several organs at once, from one perturbation, is the facet of the node that is reproduced.
  - target: Multi-Organ Autoimmune Attack; readout: the same protocol applied to a 6-week-old adult; direction: `UNCHANGED`; interpretation: the attack does not occur in adults, so the node is reproduced only in a neonatal window.
- **fidelity:** `MODERATE`
- **limitations:** One descriptive experiment, "representative of 1 out of 10 independently analyzed mice", with no penetrance fraction, no severity scoring and no statistics. The organ set is not the human one: no enteropathy readout, no thyroid readout. The adult result is the opposite result.
- **model_scale:** `ORGANISM`
- **divergences:**
  - `INCOMPLETE_PHENOTYPE`, description: enteropathy, thyroiditis, eosinophilia, raised IgE and failure to thrive were never measured in this line, and a mouse could express all of them. materiality: `QUALIFYING`
  - `CAUSE_UNREPRESENTED`, description: the attack follows toxin-mediated cell killing, and the toxin alone has systemic effects that were not quantified per organ in this experiment. materiality: `QUALIFYING`
  - `TEMPORAL_SCOPE`, description: the window is days 1 to 21 of life, read once; the human disease runs for years under treatment. materiality: `QUALIFYING`

### Link 4. Splenomegaly

- **relationship:** `PARTIALLY_RECAPITULATES`
- **description:** Enlarged spleen with increased red pulp and increased white pulp at day 21 after neonatal depletion, annotated as MP:0000691 (enlarged spleen), MP:0008476 and MP:0008478. The human node is HP:0001744 (Splenomegaly).
- **readouts:**
  - target: Splenomegaly; readout: gross spleen size and histology of UBERON:0002106 (spleen) at day 21; direction: `INCREASED`; interpretation: organ enlargement accompanies the lymphoproliferation that follows loss of Treg restraint.
- **fidelity:** `LOW`
- **limitations:** No spleen weight, no spleen-to-body-weight ratio and no cell count are reported, so the magnitude is unknown. Lymphoproliferative splenomegaly in a 21-day-old mouse is a different thing from the splenomegaly of an infant with IPEX, which accompanies a different systemic course.
- **model_scale:** `TISSUE`
- **divergences:**
  - `PROXY_QUANTITY`, description: gross organ enlargement stands in for a clinical finding assessed differently and in a different systemic context. materiality: `QUALIFYING`
  - `CAUSE_UNREPRESENTED`, description: the enlargement follows acute toxin-induced cell ablation. materiality: `QUALIFYING`
  - `INCOMPLETE_PHENOTYPE`, description: no quantitative organ measure was reported, so the comparison cannot be graded. materiality: `QUALIFYING`

### Link 5. Lymphadenopathy

- **relationship:** `PARTIALLY_RECAPITULATES`
- **description:** Enlarged lymph nodes with increased cellularity and nodal hyperplasia at day 21 after neonatal depletion, MP:0000702 (enlarged lymph nodes) and MP:0008102. The human node is HP:0002716 (Lymphadenopathy).
- **readouts:**
  - target: Lymphadenopathy; readout: gross size and cellularity of UBERON:0000029 (lymph node) at day 21; direction: `INCREASED`; interpretation: nodal expansion of CL:0000624 (CD4-positive, alpha-beta T cell) effectors follows removal of Treg restraint.
- **fidelity:** `LOW`
- **limitations:** No cell count value is given, and the full text reports the finding descriptively. The lymphoproliferation here is a 20-day consequence of acute ablation, against a chronic human finding.
- **model_scale:** `TISSUE`
- **divergences:**
  - `CAUSE_UNREPRESENTED`, description: nodal expansion follows toxin ablation rather than a FOXP3 variant. materiality: `QUALIFYING`
  - `INCOMPLETE_PHENOTYPE`, description: the readout is reported without quantification or penetrance. materiality: `QUALIFYING`

### Link 6. Eczematous Dermatitis

- **relationship:** `PARTIALLY_RECAPITULATES`
- **description:** Severe skin inflammation with epidermal hyperplasia and a dense dermal lymphocyte infiltrate at day 21 after neonatal depletion, MP:0004947 and MP:0001222, in UBERON:0002097 (skin of body). The human node is HP:0000964 (Eczematoid dermatitis).
- **readouts:**
  - target: Eczematous Dermatitis; readout: ear skin histology, epidermal thickness and dermal infiltrate at day 21; direction: `INCREASED`; interpretation: loss of Tregs in the neonate permits T cell-driven skin inflammation.
- **fidelity:** `LOW`
- **limitations:** <i class="fa-triangle-exclamation"></i> Skin inflammation in a 21-day-old mouse is a different thing from eczematous dermatitis. There is no barrier-function measurement, no transepidermal water loss, no pruritus readout, no IgE and no clinical eczema scoring, and the histological pattern is reported without scoring.
- **model_scale:** `TISSUE`
- **divergences:**
  - `PROXY_QUANTITY`, description: histological epidermal hyperplasia with infiltrate stands in for a clinical dermatitis defined by lesion morphology, distribution, itch and chronicity. materiality: `QUALIFYING`
  - `INCOMPLETE_PHENOTYPE`, description: serum IgE and eosinophils, which accompany the human feature, were never measured in this line. materiality: `QUALIFYING`
  - `CAUSE_UNREPRESENTED`, description: the lesion follows acute toxin-mediated Treg ablation. materiality: `QUALIFYING`

### Link 7. Type 1 Diabetes Mellitus

- **relationship:** `PARTIALLY_RECAPITULATES`
- **description:** Insulitis with islet infiltration and destruction at day 21 after neonatal depletion, MP:0004031, in UBERON:0000006 (islet of Langerhans). The human node is MONDO:0005147 (type 1 diabetes mellitus).
- **readouts:**
  - target: Type 1 Diabetes Mellitus; readout: pancreas histology at day 21 showing islet infiltration and destruction; direction: `INCREASED`; interpretation: loss of Tregs permits autoimmune attack on islets within three weeks of birth.
  - target: Type 1 Diabetes Mellitus; readout: blood glucose in this stock; direction: `UNKNOWN`; interpretation: never measured after neonatal depletion in this line, so overt diabetes is neither shown nor excluded.
- **fidelity:** `LOW`
- **limitations:** <i class="fa-triangle-exclamation"></i> Insulitis is not type 1 diabetes. No blood glucose, no insulin, no C-peptide and no diabetes incidence was measured in this stock. The 71.4 percent hyperglycaemia figure belongs to NOD.DEREG after 12 backcross generations, a different model with a susceptibility background, and must not be attributed here.
- **model_scale:** `TISSUE`
- **divergences:**
  - `PROXY_QUANTITY`, description: histological insulitis stands in for a disease defined clinically by hyperglycaemia and insulin dependence, and the glycaemic endpoint was never measured here. materiality: `INVALIDATING` for any claim about overt diabetes, `QUALIFYING` for a claim about islet autoimmunity.
  - `POPULATION_MISMATCH`, description: the only quantitative diabetes result in this literature comes from a NOD background carrying its own susceptibility loci. materiality: `QUALIFYING`
  - `CAUSE_UNREPRESENTED`, description: islet attack follows toxin-mediated Treg ablation rather than a FOXP3 variant. materiality: `QUALIFYING`

### Nodes that support no link

| Node | Human term | Why there is no link |
|---|---|---|
| Autoimmune Enteropathy with Secretory Diarrhea | HP:0002028 (Diarrhea) | Never measured in this line. The nearest readouts ([PMID: 31755554](https://pubmed.ncbi.nlm.nih.gov/31755554/), [PMID: 30446566](https://pubmed.ncbi.nlm.nih.gov/30446566/)) use added injury or report microbial composition, not spontaneous secretory diarrhoea after depletion. The defining human feature of IPEX has no counterpart measurement here |
| Autoimmune Thyroiditis | HP:0100646 (Thyroiditis) | No thyroid histology or thyroid autoantibody anywhere in the corpus |
| Failure to Thrive | HP:0001508 (Failure to thrive) | No growth curve or body weight after neonatal depletion. The one weight readout in the corpus is weight loss in a chronic pancreatitis model from day 14 ([PMID: 35922425](https://pubmed.ncbi.nlm.nih.gov/35922425/)), a different perturbation |
| Increased IgE | HP:0003212 | Serum IgE is measured in the allergic airway model ([PMID: 20544727](https://pubmed.ncbi.nlm.nih.gov/20544727/)) under OVA sensitisation, an allergen challenge. Never measured after depletion alone |
| Eosinophilia | HP:0001880 (Increased total eosinophil count) | No blood eosinophil count after depletion |

<i class="fa-triangle-exclamation"></i> In all five, the reason is that nobody took the measurement. None is a case of the mouse being tested and found normal, and none should be recorded as `FAILS_TO_RECAPITULATE`.

The process GO:0045066 (regulatory T cell differentiation) is the biology the transgene reports on. It is not an entry node and no link is proposed to it.

---

## 8. What this strain does not model

**The human genetics.** There is no FOXP3 variant here, and no variant of any kind in the animal's own genome causes the phenotype. The transgene is a BAC-borne reporter and toxin receptor whose own Foxp3 copy is disabled [database record], and the endogenous locus is normally regulated [PMID: 17200412, full text]. A model of the genetic lesion would carry a loss-of-function or hypomorphic change in the animal's own Foxp3, MGI:1891436, expressed from conception and cell-intrinsic to the Treg lineage. MGI:1857034 (`Foxp3<sf>`) is that model, and MGI annotates it to IPEX; this allele carries no human disease model annotation at all [database record].

**A constitutive, lifelong deficiency.** The depletion lasts days and reverses from day 4 in adults. A transient absence cannot show what cumulative lifelong loss of peripheral tolerance does: it cannot show disease progression, the organ sequence over years, the effect of chronic inflammation on growth, or relapse after partial treatment. It can show sufficiency, which is what the neonatal experiment claims.

**Cell-intrinsic FOXP3 dysfunction.** Where a human variant leaves Tregs present but defective, this line is silent by construction, because it removes the cells. Nothing in the corpus addresses a present-but-defective Treg state here.

**The clinical syndrome.** No paper in this corpus models the infant presentation, the course under immunosuppression, or haematopoietic transplant outcome. The one transfer experiment, Treg transfer reversing autoimmunity in [PMID: 19923467](https://pubmed.ncbi.nlm.nih.gov/19923467/), licenses the claim that restoring the cells restores tolerance. It does not license a claim about human haematopoietic stem cell transplantation, since it transfers a purified mature cell population into an otherwise genetically normal host with an intact thymus.

**Anything that requires the toxin to be harmless.** Two statements must be kept apart. "The strain does not show it" applies to adult autoimmunity after depletion ([PMID: 25042334](https://pubmed.ncbi.nlm.nih.gov/25042334/)). "The protocol prevented it being seen" applies to any long-duration readout, because the toxin kills, the antibody response neutralises it, and the rebound restores the cells.

**What the organism structurally cannot show.** A mouse does not carry the human FOXP3 gene, so the allelic series of human IPEX variants cannot be expressed here. Mouse Treg biology, mouse skin and mouse gut immunology differ from human, and the receptor used is a simian ortholog introduced because the mouse one is insensitive. These are SPECIES_MISMATCH gaps and will not close in this organism.

**What this line does not show, though a mouse could.** Enteropathy with secretory diarrhoea, thyroiditis, eosinophilia, raised IgE and failure to thrive. A mouse can express all five. They are absent here because no one measured them, which is an INCOMPLETE_PHENOTYPE gap and could close with an assay.

---

## 9. Assessment

This strain is good evidence for one proposition: acutely removing Foxp3+ regulatory T cells from a newborn mouse is sufficient to produce simultaneous inflammation of skin, lung, pancreatic islets and lymphoid organs within three weeks, which no Foxp3-mutant mouse can establish on its own, because in a mutant the cells and the factor are lost together. It is good evidence that Tregs are required continuously to hold peripheral tolerance under challenge, shown in three independent challenge systems. It is weak evidence for any individual IPEX clinical feature, because every organ-level phenotype comes from one descriptive histology experiment, "representative of 1 out of 10 independently analyzed mice", with no penetrance, no severity score and no statistics, and because the readouts are histological proxies for clinical features. It is no evidence at all for the genetics of IPEX, for cell-intrinsic FOXP3 dysfunction, for the chronic course of the disease, for enteropathy, thyroiditis, eosinophilia, raised IgE or failure to thrive, and no evidence about overt diabetes in this stock, since blood glucose was never measured here. The caveats a curator must attach to any link are four: the phenotype belongs to the toxin protocol and not to the allele, so dose, route, schedule and age at injection belong inside the link; the depletion is 90 to 95 percent and reverses from day 4 in adults through a DTR-negative Foxp3+ population that further toxin cannot touch, so the age at injection decides whether a phenotype appears at all; the toxin alone is pathogenic in non-carriers, with nearly 100 percent mortality under chronic viral infection, so a toxin-treated non-carrier arm is required before any finding is attributable to Treg loss; and the deposited stock is an incipient congenic with up to 2.3 percent of the genome segregating, on a background different from the one the phenotype was characterised on, so colony-to-colony variation in an autoimmunity readout should be expected and has never been tested.

**The single most important thing a curator would get wrong by reading the common name.** "Depletion of regulatory T cell mice" reads as a mouse that lacks Tregs. It is a mouse with a completely normal Treg compartment that can be emptied for a few days by a toxin that is itself harmful, after which the compartment refills with cells the toxin can no longer reach. Attributing the scurfy-like disease to the strain, instead of to a two-dose neonatal toxin protocol applied to it, is the error that the catalogue record's silence on phenotype makes easy.

**A second thing a curator would get wrong**, before reading a single phenotype, is the search. Harvesting this line on its stock number finds 16 papers and admits an unrelated myotonic dystrophy strain that shares Jackson number 032050. Harvesting on the founder designation `23.2Spar` finds 41 and excludes the Foxp3-DTR knock-in, scurfy and the DTR-free reporters by construction, because the field writes the MGI synonym `Tg(Foxp3-DTR/EGFP)23.2Spar` and almost never the official HBEGF symbol or the repository number.

---

## Mechanistic model

The causal chain this line instantiates, with the branch points that decide every reported outcome.

```dot
digraph dereg {
  rankdir=LR;
  node [shape=box, fontsize=10];
  bac [label="BAC Tg(Foxp3-HBEGF/EGFP)23.2Spar\nMGI:3849080"];
  dtr [label="DTR-eGFP in Foxp3+ cells\nendogenous Foxp3 intact"];
  untreated [label="Untreated carrier:\nnormal Treg number,\nnormal suppression"];
  dt [label="Diphtheria toxin"];
  tox [label="Toxin toxicity in non-carriers:\nweight loss, proteinuria,\n~100% mortality if infected"];
  abl [label="90-95% Treg ablation\nspleen, lymph node"];
  neo [label="Neonatal course\ndays 1 and 7"];
  adult [label="Adult course\n1 ug/day x 4-6 d"];
  scurfy [label="Scurfy-like disease at d21:\nspleen, LN, skin, lung, islets"];
  reb [label="diTreg rebound from d4\nDTR-negative, Foxp3+"];
  noauto [label="No autoimmunity\nin the adult"];
  gfpx [label="Cross to Foxp3-GFP\ndefeats the rebound"];
  autox [label="Adult autoimmunity:\nblepharitis, autoantibody"];
  nod [label="NOD background\n0.5 ug x 2-4"];
  diab [label="71.4% hyperglycaemia\n15/21, p<0.001"];
  up [label="IPEX links 1-2\nPERTURBS"];
  down [label="IPEX links 3-7\nPARTIALLY_RECAPITULATES"];
  bac -> dtr;
  dtr -> untreated;
  dtr -> dt;
  dt -> abl;
  dt -> tox;
  abl -> neo;
  abl -> adult;
  neo -> scurfy;
  adult -> reb;
  reb -> noauto;
  reb -> gfpx [style=dashed];
  gfpx -> autox;
  adult -> nod [style=dashed];
  nod -> diab;
  abl -> up;
  scurfy -> down;
}
```

Three departures from IPEX are structural. The toxin arm means the Treg deficiency can never be imposed cleanly. The rebound arm means the deficiency is a window and not a state. The two dashed crosses mean that the phenotypes most often attributed to "DEREG" in a curator's reading, adult autoimmunity and diabetes, belong to animals that are not this stock.

| What the model has | What IPEX has | Consequence for a link |
|---|---|---|
| Intact, normally regulated Foxp3 | Germline FOXP3 loss of function | `CAUSE_UNREPRESENTED` on every link |
| Tregs absent for days | Tregs deficient or defective for life | `TEMPORAL_SCOPE` on every link |
| Cells removed | Cells present but defective, in some variants | The model is silent on that class |
| Histology of skin, lung, islets | Clinical eczema, enteropathy, diabetes | `PROXY_QUANTITY` on the phenotype links |
| Neonatal window only | Onset in infancy, lifelong course | The adult result is the opposite result |

---

## Evidence base

| PMID | What it contributes | Supports or challenges |
|---|---|---|
| [17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/) | Originating publication. Construct, founder 23.2, untreated carrier normality, both toxin protocols, 90 percent depletion, the scurfy-like neonatal disease, the adult rebound. Sole reference behind all 13 MGI MP terms | Supports the first two key findings and links 1, 3, 4, 5, 6, 7 |
| [24642426](https://pubmed.ncbi.nlm.nih.gov/24642426/) | Independent group. Day-4 GFP-negative Foxp3+ rebound resistant to further toxin; nearly 100 percent mortality in both wild-type and carrier under chronic viral infection; explicit call for toxin-treated wild-type controls | Supports the rebound and toxicity findings, and caps every link's fidelity |
| [25042334](https://pubmed.ncbi.nlm.nih.gov/25042334/) | Around 95 percent depletion; adult depletion fails to cause autoimmunity; the Foxp3^GFP cross causes autoimmunity by defeating the rebound | The central negative result in section 5, and the mechanism behind it |
| [25050936](https://pubmed.ncbi.nlm.nih.gov/25050936/) | Names the diTreg population and its Nrp-1/Helios phenotype; impaired rebound improves pathogen control at the cost of autoimmune inflammation | Supports the rebound mechanism. Its stored abstract is truncated, so quotes from it are marked [full text] and are not used as validated citation snippets |
| [25505550](https://pubmed.ncbi.nlm.nih.gov/25505550/) | The originating laboratory's own account of the model's limits: genotype-independent toxin toxicity, batch variability, the NOD.DEREG protocol with the 15/21 figure, the LCMV dose ceiling | Supports the toxicity finding, the crosses finding and section 3.5 |
| [28074191](https://pubmed.ncbi.nlm.nih.gov/28074191/) | Neutralising anti-DT antibody after long-term dosing, which inactivates the toxin | Limits any protocol longer than a few doses |
| [34447385](https://pubmed.ncbi.nlm.nih.gov/34447385/) | NOD.DEREG: transient depletion precipitates insulitis and persistent hyperglycaemia within 5 days; anti-CD3 interferes with progression; repeated rounds accumulate DT-resistant Tregs | Supports the crosses finding and section 6. Challenges any attribution of diabetes to this stock |
| [19923467](https://pubmed.ncbi.nlm.nih.gov/19923467/) | Foxp3 is Treg-specific in these models; toxin does not break epithelial integrity; Treg transfer reverses autoimmunity | Supports section 5 and the one rescue relevant to IPEX. Unplaced between two models |
| [18390696](https://pubmed.ncbi.nlm.nih.gov/18390696/) | Reports FoxP3 locus transcription in epithelial cells and cautions against interpreting fatal inflammation after Foxp3+ cell depletion | Challenges the specificity premise. Answered by 19923467 |
| [17136045](https://pubmed.ncbi.nlm.nih.gov/17136045/) | The Foxp3^DTR knock-in, acute ablation in neonatal and adult mice | Comparator line, kept separate throughout |
| [31755554](https://pubmed.ncbi.nlm.nih.gov/31755554/) | Depletion shifts gut microbiota toward Firmicutes with intestinal inflammation at day 20; cage, breeding and experiment number affect microbiota | Nearest gut readout; supports the husbandry caveat in 3.7 |
| [20544727](https://pubmed.ncbi.nlm.nih.gov/20544727/) | Depletion during sensitisation dramatically exacerbates allergic airway inflammation; measures IgE and IgG1 under OVA | Supports link 2. The only IgE measurement in this corpus, and it is under allergen challenge |
| [42826480](https://pubmed.ncbi.nlm.nih.gov/42826480/) | Transient depletion breaks tolerance to COL7 in resistant H2b mice; disease predominantly in females | Supports link 2 and the only sex effect in the corpus |
| [35693780](https://pubmed.ncbi.nlm.nih.gov/35693780/) | Depletion causes spontaneous autoimmune orchitis with anti-LDH3 antibody | Supports link 2 |
| [24210095](https://pubmed.ncbi.nlm.nih.gov/24210095/) | Depletion by anti-CD25 in C57BL/6 and by toxin in DEREG, side by side, in HSV-2 flank infection | Used to keep the two depletion methods apart |
| [23182710](https://pubmed.ncbi.nlm.nih.gov/23182710/) | No effect of depletion on alpha-GalCer-induced IFN-gamma, while anti-CD25 does act | Negative result showing anti-CD25 and the transgene are not interchangeable |
| [25391297](https://pubmed.ncbi.nlm.nih.gov/25391297/), [28125674](https://pubmed.ncbi.nlm.nih.gov/28125674/), [26059660](https://pubmed.ncbi.nlm.nih.gov/26059660/), [42459657](https://pubmed.ncbi.nlm.nih.gov/42459657/) | Four independent negative results after depletion | Section 5 |
| [35790742](https://pubmed.ncbi.nlm.nih.gov/35790742/) | Motor deficits in a DTR ablation model attributable to high-dose toxin | Supports the toxicity caveat, in a different DTR line |
| [40478534](https://pubmed.ncbi.nlm.nih.gov/40478534/), [41034192](https://pubmed.ncbi.nlm.nih.gov/41034192/), [35148827](https://pubmed.ncbi.nlm.nih.gov/35148827/) | Name this stock explicitly by nomenclature and number | Section 1.2 |
| [33497365](https://pubmed.ncbi.nlm.nih.gov/33497365/), [39932794](https://pubmed.ncbi.nlm.nih.gov/39932794/) | Cite Jackson stock 032050 for the TREDT960I myotonic dystrophy line | The number collision |
| [37734370](https://pubmed.ncbi.nlm.nih.gov/37734370/) | Cites JAX #011003 for this nomenclature | The unresolved discrepancy in 1.6 |
| [31729760](https://pubmed.ncbi.nlm.nih.gov/31729760/), [34584204](https://pubmed.ncbi.nlm.nih.gov/34584204/), [40820379](https://pubmed.ncbi.nlm.nih.gov/40820379/), [40352719](https://pubmed.ncbi.nlm.nih.gov/40352719/) | Name the allele on a colony that is not this stock | The exclusions in 1.6 |

Database records used, and not presented as literature: the MGI allele report for MGI:3849080, `MGI_PhenoGenoMP.rpt` and `VOC_MammalianPhenotype.rpt` (retrieved 2026-12-10), the MGI allele reports for MGI:3698131, MGI:1857034 and MGI:3574964, the MMRRC catalogue record for 032050-JAX and its genetic quality control summary, HGNC for HGNC:6106 (FOXP3), and EBI OLS4 for every MONDO, HP, CL, UBERON, GO and NCBITaxon term used above.

---

## Limitations and knowledge gaps

<i class="fa-triangle-exclamation"></i> The evidence pack and corpus named in the template were absent, so the corpus was rebuilt by search. The `23.2Spar` channel raises coverage to 41 allele-placeable papers, and it still reaches Europe PMC full text only, so a paper outside that index that names the line was not seen.

<i class="fa-triangle-exclamation"></i> Sentence context was read for 23 of the 41 `23.2Spar` papers. The remaining 18 are counted on co-occurrence of `23.2Spar` and `Mmjax` in the same full text, which the 23 verified cases support and do not prove for each of the 18.

<i class="fa-triangle-exclamation"></i> Everything in section 4 that bears on IPEX rests on a single 2007 paper, and that paper used the donating investigator's colony rather than the MMRRC colony. The deposited animal has since been backcrossed to C57BL/6J and is an incipient congenic. No published work compares the two.

<i class="fa-triangle-exclamation"></i> Quotes taken from full text cannot be validated against a stored abstract, and the stored abstract for [PMID: 25050936](https://pubmed.ncbi.nlm.nih.gov/25050936/) is truncated. Full-text quotes are marked throughout and are never used as validated citation snippets.

<i class="fa-triangle-exclamation"></i> The JAX #011003 discrepancy is unresolved. The MMRRC record carries no JAX stock number, and the JAX strain API returned HTTP 404 for both numbers tried.

<i class="fa-circle-question"></i> Copy number and integration site are unknown, so positional and dosage effects cannot be assessed. The fraction of Foxp3+ cells that are eGFP-negative in an untreated animal, tissue by tissue, has never been reported, so whether the diTreg population is pre-existing or induced is open.

<i class="fa-circle-question"></i> Homozygotes have never been studied in print. The MMRRC statement that homozygous males appear infertile has no literature behind it.

---

## Proposed follow-up actions

<i class="fa-arrow-right"></i> **For the MMRRC catalogue curator.** Add the 13 MP terms from [PMID: 17200412](https://pubmed.ncbi.nlm.nih.gov/17200412/) to the 032050-JAX record, each with the toxin protocol attached as an intervention qualifier, and add the adult negative result from [PMID: 25042334](https://pubmed.ncbi.nlm.nih.gov/25042334/) as an explicit note. A record showing 0 MP terms and a record showing 13 unqualified MP terms are both misleading; the qualified version is the one a user needs.

<i class="fa-arrow-right"></i> **For the harvest pipeline.** Change the primary key from the stock number to the founder designation `23.2Spar`, filter on `Mmjax`, and treat the five-digit number as confirmatory only. Add a collision guard, so that a bare `032050` co-occurring with `TREDT960I` or `CUG` is not counted as this strain.

<i class="fa-arrow-right"></i> **For the dismech entry.** Enter the seven links as written in section 7, and record the five empty nodes as explicit coverage gaps rather than leaving them unmentioned, so a later curator can tell "never measured" from "measured and normal".

<i class="fa-flask"></i> **The single experiment that would most improve the entry.** Run the neonatal protocol exactly as published, days 1 and 7, and take the five never-measured IPEX readouts at day 21: stool output with small-intestinal histology, blood glucose, serum IgE, blood eosinophil count and thyroid histology, with body weight from day 1. With a toxin-treated non-carrier arm and n sufficient to report penetrance per organ, this converts five absent nodes into either links or `FAILS_TO_RECAPITULATE` claims, and attaches a penetrance fraction to the four existing phenotype links.

<i class="fa-flask"></i> **The experiment that would resolve the rebound.** Quantify the eGFP-negative fraction of Foxp3+ cells, tissue by tissue, in untreated carriers of this stock, and compare it with the diTreg fraction after toxin. If the untreated fraction matches, the population is pre-existing and the ceiling on this model is fixed by the BAC. If it does not, the population is induced, and a different dosing schedule might reach it.

<i class="fa-dna"></i> **Genetic monitoring.** The 2.3 percent segregating fraction has never been tested against a phenotype. Running the neonatal protocol on animals genotyped by MiniMUGA, and testing whether disease severity tracks donor-background segments, would tell a curator whether colony-to-colony variation in this line is a real risk or a theoretical one.


## Artifacts

- [OpenScientist final report](032050_foxp3_dtr-deep-research-openscientist_artifacts/final_report.html)
- [OpenScientist final report](032050_foxp3_dtr-deep-research-openscientist_artifacts/final_report.pdf)
- [OpenScientist provenance](032050_foxp3_dtr-deep-research-openscientist_artifacts/provenance.json)
- [OpenScientist plot 1](032050_foxp3_dtr-deep-research-openscientist_artifacts/provenance_plot_1.json)
![OpenScientist plot 1](032050_foxp3_dtr-deep-research-openscientist_artifacts/provenance_plot_1.png)
- [OpenScientist plot 2](032050_foxp3_dtr-deep-research-openscientist_artifacts/provenance_plot_2.json)
![OpenScientist plot 2](032050_foxp3_dtr-deep-research-openscientist_artifacts/provenance_plot_2.png)
- [OpenScientist plot 3](032050_foxp3_dtr-deep-research-openscientist_artifacts/provenance_plot_3.json)
![OpenScientist plot 3](032050_foxp3_dtr-deep-research-openscientist_artifacts/provenance_plot_3.png)

## Reference Validation

Checked with `linkml-reference-validator` 0.10.0.

| Outcome | Count |
| --- | --- |
| References checked | 51 |
| Resolved | 51 |
| Unresolved (possible confabulation) | 0 |
| Unverifiable | 0 |
| Quoted claims checked | 22 |
| Quoted claims found in source | 17 |
| Quoted claims **not** found in source | 5 |
| References weighed for topical relevance | 51 |
| On topic | 32 |
| Off topic | 0 |

### Quotes not found in the cited source

Searched the abstract, any retrieved full text, and the title. A quote drawn from a part of the paper that was not retrieved will appear here too, so check before treating one as invented:

Every one of these was searched against an abstract alone, with no full text retrieved - marked *abstract only* below. Where full text can be fetched, re-running with it will settle them; where the source publishes only a summary to PubMed, as GeneReviews chapters do, it will not, and the quote has to be checked by hand against the chapter itself.

- `PMID:40478534` *(abstract only)*: "Seventeen-week-old genetically modified mice [C57BL/6-Tg(Foxp3-HBEGF/EGFP)23.2 Spar/Mmjax] in which Foxp3 + Tregs are fluorescently labeled were used in the study."
  - closest text in source: "Seventeen-week-old genetically modified mice [C57BL/6-Tg(Foxp3-HBEGF/EGFP)23.2 Spar/Mmjax] in which Foxp3 + Tregs are fluorescently labeled were used in the study."
- `PMID:41034192` *(abstract only)*: "Female C57BL/6-Tg(Foxp3-DTR/EGFP)23.2Spar/Mmjax (032050-JAX, Foxp3-DTR mice) and male C57BL/6 WT mice were acquired from Jackson Laboratory"
  - closest text in source: "Gaps in knowledge about the epididymal mucosa contribute to the prevalent classification of male idiopathic infertility"
- `PMID:35148827` *(abstract only)*: "C57BL/6-Tg(Foxp3-DTR/EGFP)23.2Spar/Mmjax (DTR-Foxp3-GFP) The Jackson Laboratory Stock No: 032050"
  - closest text in source: "Using an in silico computational model and analysis of human immune cells, we found that IFNβ directly promoted Treg cell induction via STAT1- and P300-dependent Foxp3 acetylation"
- `PMID:17200412` *(abstract only)*: "up to 90% of Foxp3+ T reg cells after 7 d"
  - closest text in source: "Ablation of Foxp3+ T reg cells in newborn DEREG mice led to the development of scurfy-like symptoms with splenomegaly, lymphadenopathy, insulitis, and severe skin inflammation"
- `PMID:17200412` *(abstract only)*: "Data are representative of 1 out of 10 independently analyzed mice in which a total of 12 organs each ... was evaluated"
  - closest text in source: "Furthermore, DEREG mice will allow a more precise definition of the function of Foxp3+ T reg cells in immune reactions in vivo."

## Term Validation

Checked with `linkml-term-validator` 0.4.5, through the `ols:` adapter.

| Outcome | Count |
| --- | --- |
| Terms checked | 41 |
| Resolved | 33 |
| Unresolved (possible confabulation) | 0 |
| Obsolete | 0 |
| Unverifiable | 8 |
| Terms whose name was checked | 23 |
| Terms named correctly | 20 |
| Terms named as a **different** term | 0 |
| Terms whose name is worth a second look | 3 |

### Terms whose name is worth a second look

The report's name for these is recognisably related to the term's own name without being one of them. A loose paraphrase reads the same way as a citation of the wrong sibling term - and so does a *related* synonym, which the ontology records precisely because it names something adjacent rather than the same thing - so these are listed rather than judged:

- `MONDO:0010580` (2 mentions) - the report calls it "IPEX syndrome"; MONDO calls it **immune dysregulation-polyendocrinopathy-enteropathy-X-linked syndrome**, and lists "IPEX syndrome" among its other names
- `HP:0002028` (1 mention) - the report calls it "Diarrhea"; HP calls it **Chronic diarrhea**
- `HP:0003212` (1 mention) - the report calls it "Increased IgE"; HP calls it **Increased circulating IgE concentration**, and lists "Increased circulating IgE level" among its other names

33 of 41 terms resolved to a current term; the rest could not be looked up either way.