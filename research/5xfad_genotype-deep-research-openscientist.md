---
provider: openscientist
model: openscientist-autonomous
cached: false
start_time: '2026-12-10T15:21:39.939517'
end_time: '2026-12-10T16:49:48.380852'
duration_seconds: 5288.44
template_file: /Users/virginiakhench/Developer/mmrrc-pubs-hackathon/research/5xfad_genotype.prompt.md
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
provider_job_id: 88a5668a-97c9-4d64-9675-53813f222335
provider_job_url: https://www.openscientist.io/job/88a5668a-97c9-4d64-9675-53813f222335
run_metadata:
  job_id: 88a5668a-97c9-4d64-9675-53813f222335
citation_count: 33
reference_validation:
  total_references: 37
  verified: 37
  not_found: 0
  unverifiable: 0
  confabulation_rate: 0.0
  quotes_checked: 2
  quotes_valid: 0
  quotes_unsupported: 2
  unsupported_quote_references:
  - PMID:30353643
  - PMID:34654824
  relevance_assessed: 37
  on_topic: 4
  needs_review: true
  validator_version: 0.10.0
term_validation:
  total_terms: 29
  verified: 1
  not_found: 0
  obsolete: 0
  unverifiable: 26
  confabulation_rate: 0.0
  not_configured: 2
  not_configured_terms:
  - IMSR_JAX:006554
  - IMSR_JAX:008730
  needs_review: true
  adapter: 'ols:'
  validator_version: 0.4.5
artifact_count: 12
artifact_sources:
  openscientist_artifacts_zip: 12
artifacts:
- filename: final_report.html
  path: 5xfad_genotype-deep-research-openscientist_artifacts/final_report.html
  media_type: text/html
  source: openscientist_artifacts_zip
  data_storage_id: null
  description: OpenScientist final report
- filename: final_report.pdf
  path: 5xfad_genotype-deep-research-openscientist_artifacts/final_report.pdf
  media_type: application/pdf
  source: openscientist_artifacts_zip
  data_storage_id: null
  description: OpenScientist final report
- filename: provenance.json
  path: 5xfad_genotype-deep-research-openscientist_artifacts/provenance.json
  media_type: application/json
  source: openscientist_artifacts_zip
  data_storage_id: null
  description: OpenScientist provenance
- filename: provenance_ft.json
  path: 5xfad_genotype-deep-research-openscientist_artifacts/provenance_ft.json
  media_type: application/json
  source: openscientist_artifacts_zip
  data_storage_id: null
  description: OpenScientist ft
- filename: provenance_plot_1.json
  path: 5xfad_genotype-deep-research-openscientist_artifacts/provenance_plot_1.json
  media_type: application/json
  source: openscientist_artifacts_zip
  data_storage_id: null
  description: OpenScientist plot 1
- filename: provenance_plot_1.png
  path: 5xfad_genotype-deep-research-openscientist_artifacts/provenance_plot_1.png
  media_type: image/png
  source: openscientist_artifacts_zip
  data_storage_id: null
  description: OpenScientist plot 1
- filename: provenance_plot_2.json
  path: 5xfad_genotype-deep-research-openscientist_artifacts/provenance_plot_2.json
  media_type: application/json
  source: openscientist_artifacts_zip
  data_storage_id: null
  description: OpenScientist plot 2
- filename: provenance_plot_2.png
  path: 5xfad_genotype-deep-research-openscientist_artifacts/provenance_plot_2.png
  media_type: image/png
  source: openscientist_artifacts_zip
  data_storage_id: null
  description: OpenScientist plot 2
- filename: provenance_plot_3.json
  path: 5xfad_genotype-deep-research-openscientist_artifacts/provenance_plot_3.json
  media_type: application/json
  source: openscientist_artifacts_zip
  data_storage_id: null
  description: OpenScientist plot 3
- filename: provenance_plot_3.png
  path: 5xfad_genotype-deep-research-openscientist_artifacts/provenance_plot_3.png
  media_type: image/png
  source: openscientist_artifacts_zip
  data_storage_id: null
  description: OpenScientist plot 3
- filename: provenance_recs.json
  path: 5xfad_genotype-deep-research-openscientist_artifacts/provenance_recs.json
  media_type: application/json
  source: openscientist_artifacts_zip
  data_storage_id: null
  description: OpenScientist recs
- filename: provenance_survey2.json
  path: 5xfad_genotype-deep-research-openscientist_artifacts/provenance_survey2.json
  media_type: application/json
  source: openscientist_artifacts_zip
  data_storage_id: null
  description: OpenScientist survey2
---

## Question

# MMRRC Genotype Phenotype Research Template

## The genotype

<!--
Rendered by `strainmech prompt <slug>` from a spec in
templates/strain_research/ that names a `model` and no `stock`. The sibling of
templates/strain_research.md: that prompt asks about one strain — the allele
set on one background — and treats the other strains as comparators; this one
asks about every strain that carries the allele set, and treats the background
as the variable. Sections 2, 5, 6 and 8, the intervention block and
the "everything else" block are the strain template's text; keep them in step
when either changes.
-->

- **Common name:** 5XFAD (Tg6799), on any background
- **Genotype:** `Tg(APPSwFlLon,PSEN1*M146L*L286V)6799Vas` (MGI:3693208, transgene insertion 6799, Robert Vassar)
- **Alleles and how they were made:** One co-integrated transgene array, Tg(APPSwFlLon,PSEN1*M146L*L286V)6799Vas, carrying human APP with the Swedish, Florida and London mutations together with human PSEN1 carrying M146L and L286V, both reported under neuron-specific promoters. Establish from the originating publication, not from memory: the identity and position of all five substitutions, which promoter drives each transgene, the integration site and copy number if known, and whether the line is maintained hemizygous. Report the background of the embryos the array was injected into and the background the founder line was first characterised on, because every later background is a departure from that one.
Search for the genotype under every form it is printed in, not only its common name. The transgene symbol appears as `Tg(APPSwFlLon,PSEN1*M146L*L286V)6799Vas`, with the asterisks dropped as `APPSwFlLon,PSEN1M146LL286V`, and shortened to `Tg6799` or "line Tg6799". The common name appears as 5XFAD, 5xFAD, 5×FAD, 5X-FAD and "five familial Alzheimer's disease mutations". A paper that gives only the symbol or only a stock number carries this genotype as surely as one that says 5XFAD.

**Terms.** In the MMRRC's usage, and throughout this prompt, a **strain** is an
allele (or allele set) on a genetic background. **Genotype** here means the
allele set alone, with no background implied: this genotype on two backgrounds
is two strains. A **stock number** is the catalogue number under which a
repository distributes one strain. The **common name** names the genotype and
does not say which strain a paper used.

The MMRRC distributes this genotype as the following strains:

- **Stock number MMRRC:034848-JAX** — `B6.Cg-Tg(APPSwFlLon,PSEN1*M146L*L286V)6799Vas/Mmjax`
  - RRID: RRID:MMRRC_034848-JAX
  - Background: C57BL/6J (congenic)
  - Holding centre: The Jackson Laboratory (JAX)
  - Equivalent stock number: JAX:008730 (RRID:IMSR_JAX:008730)
  - Catalogue record: https://www.mmrrc.org/catalog/sds.php?mmrrc_id=34848
- **Stock number MMRRC:034840-JAX** — `B6;SJL-Tg(APPSwFlLon,PSEN1*M146L*L286V)6799Vas/Mmjax`
  - RRID: RRID:MMRRC_034840-JAX
  - Background: B6;SJL (mixed)
  - Holding centre: The Jackson Laboratory (JAX)
  - Equivalent stock number: JAX:006554 (RRID:IMSR_JAX:006554)
  - Catalogue record: https://www.mmrrc.org/catalog/sds.php?mmrrc_id=34840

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

What is and is not this genotype:

- **In scope: Tg6799 on any background.** The two distributed strains, older
  work from the originating laboratory before either was deposited, and any
  laboratory's own backcross of the transgene onto another inbred strain. The
  background is what you are asked to report, not a reason to exclude.
- **Out of scope: other lines from the same construct.** If other founder
  lines carrying the same five mutations were made and published, they are a
  different insertion at a different copy number. Report that they exist and
  keep their findings out.
- **Out of scope: other amyloid or amyloid-plus-tau lines** — 3xTg-AD (MMRRC
  034830), APP/PS1 85Dbo (034829, 034832), Tg-SwDI (034843). Findings from
  those are not findings in this genotype, however similar the phenotype.
- **A different genotype: 5XFAD crosses.** 5XFAD carrying a knockout, a
  humanised locus, a risk-variant knock-in or a tau transgene. Report these
  in section 6 only. Note one trap: a cross made to *remove* a background
  variant (a corrected retinal degeneration or hearing-loss allele, for
  example) is evidence about the background, and belongs in section 3 as
  well.

Do not treat "5XFAD" in a paper's title as evidence of a background. Quote the
sentence that names the stock number, the nomenclature or the background, or record
the paper as unplaced.

### What this repository's harvest already found

A programmatic harvest of this model ran on 2026-12-08, searching PubMed by the model's names, PubMed Central full text for each strain's stock number and RRID, and MGI's curated reference list for the allele. It did not search for the allele symbol as text, and its full-text search reaches PubMed Central only, so its counts are a floor rather than an answer. Take them as the starting point for section 1 and report what you find beyond them.

- **10,746 papers are tied to 5XFAD** — by name, by MGI curation or by a stock citation — published 1996–2027.
- **467 papers cite MMRRC:034848-JAX**, the strain on C57BL/6J (congenic). A stock citation is the only thing the harvest treats as identifying a paper's strain.
- **483 papers cite MMRRC:034840-JAX**, the strain on B6;SJL (mixed). A stock citation is the only thing the harvest treats as identifying a paper's strain.
- **25 papers cite the stock numbers of more than one of these strains.** Read these first: a study that used two strains of this genotype is among them, and so are reviews and methods lists that merely name both. Say which is which.
  - PMID:26708939 (2016) Toward more predictive genetic mouse models of Alzheimer's disease.
  - PMID:28302071 (2017) Sex differences in the molecular signature of the developing mouse hippocampus.
  - PMID:29391027 (2018) BACE1 elevation engendered by GGA3 deletion increases β-amyloid pathology in association with APP elevation and decreased CHL1 processing in 5XFAD mice.
  - PMID:29894726 (2018) An optimized method for enrichment of whole brain-derived extracellular vesicles reveals insight into neurodegenerative processes in a mouse model of Alzheimer's disease.
  - PMID:29987201 (2018) Oxidative Stress Levels in the Brain Are Determined by Post-Mortem Interval and Ante-Mortem Vitamin C State but Not Alzheimer's Disease Status.
  - PMID:31259073 (2019) Supervised learning to quantify amyloidosis in whole brains of an Alzheimer's disease mouse model acquired with optical projection tomography.
  - PMID:31530809 (2019) Non-invasive in vivo hyperspectral imaging of the retina for potential biomarker use in Alzheimer's disease.
  - PMID:31926610 (2020) Deep Multilayer Brain Proteomics Identifies Molecular Networks in Alzheimer's Disease Progression.
  - PMID:32898852 (2021) Systems-based proteomics to resolve the biology of Alzheimer's disease beyond amyloid and tau.
  - PMID:33631273 (2021) INPP5D expression is associated with risk for Alzheimer's disease and induced by plaque-associated microglia.
  - PMID:34801055 (2021) Prostaglandin EP2 receptor antagonist ameliorates neuroinflammation in a two-hit mouse model of Alzheimer's disease.
  - PMID:35180881 (2022) PLCG2 is associated with the inflammatory response and is induced by amyloid plaques in Alzheimer's disease.
  - PMID:36257314 (2022) SYK coordinates neuroprotective microglial responses in neurodegenerative disease.
  - PMID:36304124 (2022) Increased KIF11/kinesin-5 expression offsets Alzheimer Aβ-mediated toxicity and cognitive dysfunction.
  - PMID:37421950 (2023) Development of an α-synuclein positron emission tomography tracer for imaging synucleinopathies.
  - PMID:39002124 (2024) Therapeutic targeting of immunometabolism reveals a critical reliance on hexokinase 2 dosage for microglial activation and Alzheimer's progression.
  - PMID:39658775 (2025) Mitochondrial Alterations in Alzheimer's Disease: Insight from the 5xFAD Mouse Model.
  - PMID:40361247 (2025) Mouse models of Anti-Aβ immunotherapies.
  - PMID:40537856 (2025) A longitudinal study of the 5xFAD mouse retina delineates Amyloid beta (Aβ)-mediated retinal pathology from age-related changes.
  - PMID:40742807 (2025) Disruption of hippocampal-prefrontal neural dynamics and risky decision-making in a mouse model of Alzheimer's disease.
  - PMID:41005309 (2025) Multiscale proteomic modeling reveals protein networks driving Alzheimer's disease pathogenesis.
  - PMID:41093842 (2025) Microglia-specific regulation of lipid metabolism in Alzheimer's disease revealed by microglial depletion in 5xFAD Mice.
  - PMID:40939858 (2026) 5xFAD mutations induce hearing impairment in the Ahl-corrected 5xFAD mice.
  - PMID:41109213 (2026) The gain-of-function TREM2-T96K mutation increases risk for Alzheimer's disease by impairing microglial function.
  - PMID:42073986 (2026) Effects of UMP, Choline, and Fish Oil on Synaptic Integrity and Motor Coordination in an Alzheimer's Disease Mouse Model.
- 1,067 papers reached the corpus through MGI's curated list for the allele and through no stock citation. MGI ties a paper to the allele, not to a background.
- **MGI has curated 9 genotype records that carry this genotype and no other mutant allele.** Each is the background of the mice in one paper, with the Mammalian Phenotype terms a curator annotated from it. They are a seed for sections 1 and 4, not their extent: read each paper for the age, sex, zygosity and values the annotation does not carry, and expect most of the literature to be uncurated. "involves:" is MGI's wording for a mixed background whose proportions are not stated.
  - MGI:3693295 — background as MGI records it: `involves: C57BL/6 * SJL`; PMID:17021169. Annotated: abnormal hippocampus morphology; abnormal neuron morphology; abnormal spatial learning; abnormal subiculum morphology; amyloid beta deposits; astrocytosis; brain inflammation; decreased cerebral cortex pyramidal cell number; gliosis; neurodegeneration.
  - MGI:5051941 — background as MGI records it: `involves: 129S4/SvJae * C57BL/6 * SJL`; PMID:21356380. Annotated: amyloid beta deposits; neuron degeneration; premature death.
  - MGI:5559228 — background as MGI records it: `involves: C57BL/6 * C57BL/6J * CBA * SJL`; PMID:24076100. Annotated: amyloid beta deposits; premature death.
  - MGI:5560912 — background as MGI records it: `involves: C57BL/6 * SJL`; PMID:24725413. Annotated: abnormal astrocyte physiology; abnormal long-term depression; abnormal response to novel object; amyloid beta deposits; impaired contextual conditioning behavior; impaired cued conditioning behavior; increased microglial cell activation.
  - MGI:5604616 — background as MGI records it: `B6SJL-Tg(APPSwFlLon,PSEN1*M146L*L286V)6799Vas/Mmjax` (the distributed strain MMRRC:034840-JAX); PMID:24709310. Annotated: abnormal Bruch membrane morphology; abnormal eye morphology; abnormal retina morphology; abnormal retina pigment epithelium morphology; abnormal retina pigmentation; amyloid beta deposits.
  - MGI:5755043 — background as MGI records it: `B6.Cg-Tg(APPSwFlLon,PSEN1*M146L*L286V)6799Vas`; PMID:25697701. Annotated: decreased anxiety-related response; decreased body weight; limb grasping.
  - MGI:5755045 — background as MGI records it: `B6.Cg-Tg(APPSwFlLon,PSEN1*M146L*L286V)6799Vas/Mmjax` (the distributed strain MMRRC:034848-JAX); PMID:25697701. Annotated: abnormal posture; abnormal spatial reference memory; amyloid beta deposits; axonal spheroids; cachexia; decreased anxiety-related response; decreased body weight; decreased litter size; impaired balance; impaired coordination; impaired spatial learning; impaired swimming; limb grasping; paresis; pup cannibalization.
  - MGI:6257021 — background as MGI records it: `involves: C57BL/6 * C57BL/6J * SJL`; PMID:28806762. Annotated: abnormal spatial reference memory; amyloid beta deposits.
  - MGI:8161062 — background as MGI records it: `B6.Cg-Tg(APPSwFlLon,PSEN1*M146L*L286V)6799Vas/Mmjax` (the distributed strain MMRRC:034848-JAX); PMID:39266475. Annotated: abnormal response to novel object; impaired spatial working memory.
- 8 further MGI genotype records carry this genotype together with another mutant allele. Those are crosses: a different genotype, for section 6.
  - MGI:4941718 — background as MGI records it: `B6.Cg-Qpct<tm1.2Tbay> Tg(APPSwFlLon,PSEN1*M146L*L286V)6799Vas`; also carries `Qpct<tm1.2Tbay>`; PMID:21148560.
  - MGI:4941719 — background as MGI records it: `B6.Cg-Tg(APPSwFlLon,PSEN1*M146L*L286V)6799Vas Tg(Thy1-QPCT)#Tbay`; also carries `Tg(Thy1-QPCT)#Tbay`; PMID:21148560.
  - MGI:5051942 — background as MGI records it: `involves: 129S4/SvJae * C57BL/6 * SJL`; also carries `Apoa4<tm1Bres>`; PMID:21356380.
  - MGI:5559229 — background as MGI records it: `involves: C57BL/6 * C57BL/6J * CBA * SJL`; also carries `Tg(Thy1-MAPT*)30Schd`; PMID:24076100.
  - MGI:5560900 — background as MGI records it: `involves: 129S4/SvJaeSor * C57BL/6 * SJL`; also carries `Cdk5r1<tm2.1Lht>`; PMID:24725413.
  - MGI:5629689 — background as MGI records it: `B6.Cg-Tg(APPSwFlLon,PSEN1*M146L*L286V)6799Vas Tg(Prnp-MAPT*P301S)PS19Vle`; also carries `Tg(Prnp-MAPT*P301S)PS19Vle`; PMID:23747045.
  - MGI:6257020 — background as MGI records it: `involves: 129 * C57BL/6 * C57BL/6J * SJL`; also carries `Becn1<tm2.1Blev>`; PMID:28806762.
  - MGI:8257821 — background as MGI records it: `involves: C57BL/6 * C57BL/6J * SJL`; also carries `Ms4a4a<em1Cmk>`; PMID:40843775.
- The MMRRC catalog records for these strains list 0 Mammalian Phenotype terms between them. What the records are missing is part of what this report is for: section 4 is read by a catalog curator deciding what to add, and to which strain.
- Of the 9,923 full-text papers that name this model, 913 (9%) give any stock number or RRID. The rest can be placed on a background only by what their methods say in words, which the harvest did not read. That is the placement work section 1 asks for.

Every paper, with the channel it was found through and the stock numbers it cites, is in this repository at `data/corpus/5xfad/papers.tsv`; the sentence around each stock citation is in `data/corpus/5xfad/stock_contexts.tsv`; and a ranked selection of abstracts is at `data/evidence_packs/5xfad.md`. You are not limited to them: backgrounds, backcross generations, ages, cohort sizes and negative results mostly live in full-text methods.

### 2. What the allele does

- For each allele: the construction (targeted deletion, knock-in, transgene,
  conditional, reporter, driver), what it removes, replaces or adds, and whether
  any selection cassette or tag remains.
- Is the allele reported to be null, hypomorphic, gain-of-function, dominant
  negative, or a reporter with no functional consequence? Quote the evidence.
- For a transgene: insertion site if known, copy number, and the promoter driving
  it. For a conditional allele: which driver lines it has been used with, and the
  reported recombination efficiency and off-target recombination in each.
- Does the allele itself carry a phenotype in the absence of any cross — Cre
  toxicity, transgene insertional disruption, reporter overexpression?

### 3. Background, zygosity and the other factors that move the result

#### What has to be done to the animal before anything is seen

None. The phenotype of this genotype is constitutive and age-driven: a
hemizygous carrier develops it on its own, and the independent variable is age
rather than a protocol. Treat that as the baseline against which the following
are reported separately:

- Any finding that required a cross, a diet, an immunisation or a drug, which
  belongs in section 6 and not in the phenotype catalogue.
- Anaesthesia and the imaging or electrophysiology protocol where a readout
  depends on it.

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

The two catalogue records make specific statements about background. Each is
a database record, not literature; find out whether a publication stands
behind it, and report the record as a record where none does.

- **Robustness.** Both records state that it has been "the observation of the
  MMRRC" that the amyloid phenotype is "not as robust" on the C57BL/6J
  congenic as on the B6SJL hybrid. Find any published head-to-head comparison
  of plaque burden, onset, gliosis, neuron loss or behaviour between the two,
  and report the size of the difference at each age it was measured.
- **Pde6b rd1.** The mixed strain's record says it segregates for the retinal
  degeneration allele; the congenic's record says it does not carry it. Report
  which studies on the mixed background genotyped for rd1 or excluded
  homozygotes, and which visual, spatial-learning or retinal findings were
  made without doing so.
- **Trem2 S148E.** The mixed strain's record says the SJL background carries
  this variant, that it segregates because the strain is bred to B6SJLF1 every
  generation, and that the congenic does not carry it. Report any study of
  whether it changes microglial or plaque phenotypes in 5XFAD carriers.
- **Other SJL-derived alleles.** Report any other segregating variant the
  literature holds responsible for a readout in 5XFAD on the mixed background
  — motor, auditory, pigmentation or immune — with the study that tested it.
- **Residual donor genome in the congenic.** The congenic's quality-control
  summary reports donor background remaining on chromosome 3. Report whether
  the transgene's insertion site and the genes around it have been described,
  and whether any phenotype has been attributed to the insertion rather than
  to the transgene's products.
- **Parent of origin.** The congenic's record cites a report that paternal
  inheritance of the transgene gives a higher plaque burden than maternal
  inheritance (PMID:39837326). Report it from the paper, say on which
  background it was shown, and whether it has been tested on the other.
- **Sex and transgene dosage.** Report sex differences in amyloid burden,
  onset and behaviour on each background separately, and the phenotype of
  homozygotes where described. A sex difference shown on one background has
  not been shown on the other.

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

### 7. Mechanism links

The dismech entry this genotype would be curated into:

Early-Onset Autosomal Dominant Alzheimer Disease (MONDO:0015140), dismech
kb/disorders/Early-Onset_Autosomal_Dominant_Alzheimer_Disease.yaml. Its nodes
are indexed in this repository at
data/dismech_index/Early-Onset_Autosomal_Dominant_Alzheimer_Disease.json.

The entry covers the Mendelian, early-onset, APP/PSEN1/PSEN2-driven disease and
carries subtypes for PSEN1, APP, APP duplication and PSEN2. It carries no
animal, experimental or computational model today, so every link proposed here
is a first link and will be read as the entry's account of what a mouse can
show about this disease.

Keep the scope in view. This genotype carries human APP *and* human PSEN1
mutations in one array, where a patient carries one causal variant in one gene.
Say what that over-determination buys (a fast, severe amyloid phenotype) and
what it costs as a model of the human genetics. Separately, note that the
entry also carries the Cerebral Amyloid Angiopathy and the Vessel Wall
Fragility nodes, which are the targets of a different strain in the same
tranche (Tg-SwDI, MMRRC 034843) — if this genotype bears on them too, say how
strongly and on which background, because the two will end up linked to the
same nodes.

The mechanism nodes a link may target:

Pathophysiology nodes in the entry, in cascade order:

- Pathogenic APP, PSEN1, or PSEN2 Germline Variant
- Altered Gamma-Secretase Processing of APP and Increased Abeta42 Fraction
- Increased APP Substrate Dosage
- Amyloid-beta Misfolding and Soluble Oligomer Formation
- Fibrillar Amyloid-beta Plaque Formation and Deposition
- Progressive Cortical Amyloid Accumulation
- Cerebral Amyloid Angiopathy
- Vessel Wall Fragility and Intracerebral Haemorrhage
- Site-Specific Soluble Tau Hyperphosphorylation
- Neurofibrillary Tangle Formation
- Microglial Activation and Neuroinflammation
- Synaptic Loss
- Neuronal Loss and Cortical Atrophy
- Cerebral Glucose Hypometabolism
- Progressive Dementia

The tau nodes are the ones to be most careful with. A strain carrying no tau
transgene may still show tau phosphorylation changes; whether it forms
neurofibrillary tangles is a separate question with a different answer, and the
two must not be answered together.

Four of these nodes are where a background difference is already claimed or
most likely, so build the cascade table in section 7 with them in view. None
is settled; each is a question.

The amyloid-beta misfolding and soluble oligomer node is the earliest for
which a background difference is asserted at all: both catalogue records date
intraneuronal Abeta-42 accumulation to 1.5 months on the B6;SJL background
and call the phenotype less robust on the congenic. Find whether any
publication measures soluble Abeta-42, the Abeta42/40 ratio or intraneuronal
Abeta on both backgrounds at the same ages. The two plaque nodes — fibrillar
plaque formation, and progressive cortical accumulation — carry the most
measured readout in this genotype, so a head-to-head comparison is likeliest
to exist there; report burden by age on each background together with the
quantification method, because the methods are not comparable across studies.
At the microglial activation node a difference would have a named cause: the
Trem2 S148E variant the SJL background carries is a microglial gene. Report
whether anyone has tested that rather than cited it.

The two upstream nodes, gamma-secretase processing and APP substrate dosage,
are properties of the transgene array and its promoter, so a difference
between backgrounds at either one is transgene expression differing by
background. Report transgene mRNA and protein levels on each background if
anyone has measured them. If expression differs, every node below inherits
that difference, and the cascade can no longer be read as the background
acting on the mechanism.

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

### 8. What this genotype does not model

State the position on each of these explicitly, with a citation or with an
explicit statement that the literature does not address it:

- Neurofibrillary tangle formation, and tau pathology generally.
- The human genetics: a single heritable causal variant at a single locus,
  rather than five engineered substitutions across two transgenes.
- Adult onset over decades, against a mouse phenotype measured in months.
- Cerebral glucose hypometabolism as measured in patients by FDG-PET.
- Progressive dementia as a clinical syndrome, as distinct from the specific
  behavioural tasks used as its proxy. Name the tasks and say what each one
  measures.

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



## Ontology terms

Where a concept you discuss belongs to one of these ontologies, give its term as a CURIE followed by the term's label in brackets, in the form `PREFIX:ID (term label)`: MP, MONDO, HP, GO, CL, UBERON, CHEBI, NCIT, NCBITaxon, HGNC, MMRRC, MGI, RRID, JAX. Put only the term's own label in the brackets, and any comment outside them. Use no other ontologies for this. Give only identifiers you have looked up, not ones recalled from memory, and leave a concept without a term rather than guess one.

## Output

# Tg(APPSwFlLon,PSEN1*M146L*L286V)6799Vas (5XFAD, Tg6799), on any background

Report on every strain that carries MGI:3693208, prepared for curation into the dismech entry Early-Onset Autosomal Dominant Alzheimer Disease (MONDO:0015140).

---

## Summary

Genetic background changes how much amyloid this genotype accumulates and how severely cognition is affected, and it does so without changing how much transgene the animal makes. The evidence is one experiment. Neuner et al. 2019 ([PMID: 30595332](https://pubmed.ncbi.nlm.nih.gov/30595332/)) took the congenic strain MMRRC:034848-JAX, crossed it onto 28 BXD backgrounds to make isogenic F1 strains that carry an identical transgene array and differ across the rest of the genome, and measured both ends of the cascade. Brain human Abeta1-42 showed a main effect of strain, F(22,153) = 2.0, p = 0.01, against an age effect of F(1,153) = 128.0, p < 0.001. Age at onset of working memory deficit varied heritably. Transgene transcription did not vary: RNA-seq reads aligned to the mutated human *APP* and *PSEN1* sequences showed no effect of age, sex or background strain. The two upstream nodes of the dismech cascade, Altered Gamma-Secretase Processing of APP and Increased APP Substrate Dosage, are therefore background-invariant, and the divergence sits below them, in the mechanism.

The divergence happens twice, not once. The parental B6 background sits at the resilient end for cognition "despite moderate-to-high levels of Aβ42". A single amyloid difference propagating downward would rank the backgrounds the same way for amyloid and for cognition, and it does not. The strains diverge once between soluble Abeta and accumulated cortical amyloid, and again between amyloid and behaviour.

For the two strains the MMRRC actually distributes, the picture is thinner than the catalogue implies. No published study has run MMRRC:034848-JAX and MMRRC:034840-JAX side by side under one protocol. The catalogue's statement that the amyloid phenotype is "not as robust" on the C57BL/6J congenic is a repository observation with no publication behind it, and the only published congenic onset for intraneuronal Abeta, six weeks ([PMID: 25697701](https://pubmed.ncbi.nlm.nih.gov/25697701/)), matches the 1.5 months the records give for the mixed strain. The two documented differences between the distributed strains, *Pde6b* rd1 segregating on B6;SJL and *Cdh23* Ahl on C57BL/6J, act on what the assay can see. The one candidate that would place a difference in the mechanism, *Trem2* S148E, has never been genotyped in a 5XFAD carrier. Over all of this sits a placement problem: in a sample of 298 PubMed Central full texts, 89 (30%) name no background at all, and two papers contradict their own stock number.

---

## How this report was built, and what it could not use

<i class="fa-triangle-exclamation"></i> The brief points to four files in this repository: `data/corpus/5xfad/papers.tsv`, `data/corpus/5xfad/stock_contexts.tsv`, `data/evidence_packs/5xfad.md` and `data/dismech_index/Early-Onset_Autosomal_Dominant_Alzheimer_Disease.json`. None exists in this job; `data/` is empty. Every paper, quote, count and placement below was retrieved live from NCBI E-utilities (PubMed and PubMed Central) during the two iterations. The harvest statistics quoted from the brief are taken as given and labelled as such. The dismech node list is the one written out in the brief, used verbatim.

Where a quote comes from PubMed Central full text rather than from the abstract, the sentence says so. Where a claim rests on a repository or vendor record, the record is named and the claim is not presented as literature. Ontology identifiers appear only where I read the identifier in the source. Mammalian Phenotype labels taken from MGI genotype records are given as labels without MP identifiers, because I read the labels and not the identifiers.

---

## Key findings

### <i class="fa-dna"></i> Finding 1. Background modifies amyloid and cognition while transgene expression stays constant

This is the result the report exists for. Neuner et al. 2019 crossed female congenic C57BL/6J 5XFAD hemizygotes to males of 28 BXD recombinant inbred strains. The methods place the mice by stock number, from PMC full text: "Female congenic C57BL/6J mice hemizygous for the dominant 5XFAD transgene ... were obtained from The Jackson Laboratory (JAX MMRRC Stock No: 34848-JAX)". Every resulting F1 is isogenic within strain, carries the same transgene array, and differs from every other F1 across the rest of the genome. That design is what separates a background effect from a colony effect, and it is the only instance of it in this genotype.

Human Abeta1-42 brain ELISA across 23 AD-BXD strains gave a main effect of strain, F(22,153) = 2.0, p = 0.01, and an effect of age, F(1,153) = 128.0, p < 0.001. The effect of background is real and small beside age. That is the honest way to state it: age drives the level, background shifts it. Age at onset of working memory deficit and contextual fear memory also varied across strains.

The negative result in the same paper carries as much weight. From full text: "Differences in cognitive function and Aβ1-42 pathology were not explained by an effect of age, sex, or background strain on the transcription of the 5XFAD transgene itself, as measured by alignment of RNA-sequencing reads from the hippocampus to the mutated human APP ... or PSEN1 ... sequences". The authors conclude: "Overall, these results suggest that naturally occurring variants segregating across the AD-BXD panel, rather than artificial differences due to transgene expression, play a significant role in determining susceptibility and/or resilience to changes in cognitive function and amyloid deposition". The abstract states the same thing more compactly: "We first show that genetic variation profoundly modifies the impact of human AD mutations on both cognitive and pathological phenotypes."

Two consequences. The divergence is located below the APP substrate dosage node, so the background acts on the mechanism and not on the dose. And the cognitive difference is partly independent of the amyloid difference, because from full text "the B6 background appears to attenuate the impact of 5XFAD mutations on cognitive traits, despite moderate-to-high levels of Aβ42" and "the B6 background strain may contribute modifiers that increase resilience to high-risk 5XFAD mutations".

{{figure:plot_1.png|caption=Mechanism cascade by strain. Fifteen dismech nodes in cascade order against the four backgrounds this genotype has been studied on. X marks a step reported present with a direct readout, – a step looked for and reported absent or unchanged, ? a step never measured in that strain.}}

### <i class="fa-magnifying-glass"></i> Finding 2. A third of the full texts name no background, and some contradict their own stock number

I sampled 298 PubMed Central full texts containing "5xFAD", drawn by relevance from 8,786 PMC hits, and scanned each for strain identifiers.

| what the full text contains | papers | share of 298 |
|---|---|---|
| a stock number, an RRID or formal nomenclature | 144 | 48% |
| B6;SJL or C57BL/6 x SJL described in words | 103 | 35% |
| the words "congenic" or "backcross" | 50 | 17% |
| cites MMRRC:034848-JAX or JAX:008730 | 68 | 23% |
| cites MMRRC:034840-JAX or JAX:006554 | 78 | 26% |
| nomenclature `B6.Cg-Tg(...)` | 13 | 4% |
| nomenclature `B6SJL-Tg(...)` | 11 | 4% |
| any mention of C57BL/6 | 178 | 60% |
| **no stock number, no nomenclature, no background word anywhere** | **89** | **30%** |

The sample is biased toward open-access, methods-rich papers, so 48% is an optimistic estimate against the repository harvest's 913 of 9,923 (9%). Both numbers carry the same conclusion: the common name 5XFAD identifies a genotype, not a strain.

Two papers contradict themselves, both quoted from full text. [PMID: 36458522](https://pubmed.ncbi.nlm.nih.gov/36458522/) writes "5xFAD mice (12 of each sex) (B6SJL‐Tg [APPSwFlLon, PSEN1*M146L*L286V] 6799Vas/Mmjax, Jackson Laboratories; stock no: 34848‐JAX)", pairing mixed-strain nomenclature with the congenic stock number. [PMID: 40537856](https://pubmed.ncbi.nlm.nih.gov/40537856/) writes "the (C57BL/6 × SJL) F1 strain of origin for 5xFAD mice (MMRRC Strain #034848-JAX)" in a paper that elsewhere correctly identifies 034848-JAX as the C57BL/6J backcross. Neither is resolved here. A stock number printed beside a strain name is not self-validating.

{{figure:plot_2.png|caption=Strain placement across 298 PubMed Central full texts naming 5xFAD. Counts of papers carrying a stock number or RRID, formal nomenclature, a background stated in words, or no background information of any kind.}}

### <i class="fa-clock"></i> Finding 3. Parent of origin changes plaque burden two-fold, and it is confounded with background

Sasmita et al. 2025 ([PMID: 39837326](https://pubmed.ncbi.nlm.nih.gov/39837326/)) quantified plaque burden by light-sheet microscopy: "Using quantitative light-sheet microscopy, we found that paternal inheritance of the transgene led to a 2-fold higher plaque burden compared with maternal inheritance, a finding consistent across multiple 5xFAD colonies." The mechanism offered sits at the expression step: "Immunoblotting suggested that transgenic inheritance modulates transgenic protein expression, potentially due to genomic imprinting of the Thy1.2 promoter." And the reporting problem: "Surprisingly, fewer than 20% of 5xFAD studies report breeding schemes, suggesting that this factor might confound previous findings."

The confound with background is structural. MMRRC:034840-JAX is maintained by backcrossing carriers to B6SJLF1 every generation; MMRRC:034848-JAX is maintained on C57BL/6J. Two concrete examples of opposite transmission in the literature: Forner 2021 on the congenic crossed carriers "with C57BL/6 J (Jackson Laboratory, ME) females" (full text), so the transgene came from the father in that cohort relative to the dam's contribution of background; Sadleir and Vassar maintained their mixed colony "by crossing transgene-positive males with B6/SJL F1 hybrid females" (full text), also paternal. A 2-fold plaque difference from breeding direction alone is larger than most cross-study background contrasts anyone would draw. Any cross-study comparison of plaque burden between the two strains that does not control transmission direction is unsafe.

### <i class="fa-microscope"></i> Finding 4. Two documented strain differences sit in the measurement, not in the mechanism

**Retinal degeneration alleles.** [PMID: 40537856](https://pubmed.ncbi.nlm.nih.gov/40537856/) sets this out for both strains, from full text. Of the mixed strain: it "is maintained by backcrossing transgenic animals to a B6SJLF1 hybrid, resulting in progeny that may be heterozygous, homozygous or Wt for these alleles". Of the congenic: it "is known to lack Pde6b RD1 and is supplied with a guarantee that mice are Wt for Pde6b RD8, Agouti and Tyr_c2j". Their own practice: "Mice were genotyped to exclude the retinal degeneration alleles Pde6b rd1, Pde6brd8, Agouti, Tyr and Oca2." [PMID: 30353643](https://pubmed.ncbi.nlm.nih.gov/30353643/), on MMRRC:034840-JAX, reports whisker exploration affected by sex and by retinal degeneration, which is the confound realised in a behavioural readout.

**Age-related hearing loss.** Su et al. 2026 ([PMID: 40939858](https://pubmed.ncbi.nlm.nih.gov/40939858/)) took the congenic by stock number, full text: "obtained from Jackson Laboratory (Cat #008730, MMRRC Strain #034848-JAX, B6.Cg-Tg(APPSwFlLon,PSEN1*M146L*L286V)6799Vas/Mmjax)", and crossed in the wild-type *Cdh23* allele from CBA/CaJ. Abstract: "In this study, we developed Ahl-corrected C57BL/6-background 5xFAD mice (referred to as FAD2), an AD mouse model suitable for precise assessment of auditory function, along with their wildtype littermates (WT2)." Only after correction did a genotype-specific auditory phenotype resolve: corrected wild-type littermates held stable ABR thresholds from 3-4 to 9-10 months at 8, 16 and 32 kHz, while carriers showed threshold elevation at 9-10 months, worse at high frequency and in females, with wave I amplitude already elevated at 32 kHz at 3-4 months and startle reduced from 6-7 months. Abstract: "Notably, hearing impairments at 9-10 months were not associated with sensory hair cell loss or brain amyloid deposition but correlated with early wave I amplitude elevations."

The auditory case shows the converse of the retinal one. The Ahl allele was producing a false negative, masking a real genotype effect, rather than a false positive.

### <i class="fa-circle-xmark"></i> Finding 5. 5XFAD suppresses cerebral amyloid angiopathy, and reaches glucose hypometabolism late

Xu et al. 2014 ([PMID: 24828504](https://pubmed.ncbi.nlm.nih.gov/24828504/)) crossed Tg-5xFAD to Tg-SwDI, the CAA model distributed as MMRRC:034843: "Tg-SwDI/Tg-5xFAD mice were devoid of microvascular amyloid, the prominent pathology of Tg-SwDI mice, but exhibited larger parenchymal amyloid plaques compared with Tg-5xFAD mice." The larger deposits carried "a higher loss of cortical neurons and elevated activated microglia". The mechanism offered is seeding competition: "Non-mutated Aβ fibril seeds promoted CAA mutant Aβ fibril formation in vitro", and labelled CAA-mutant peptide injected into hippocampus accumulated on pre-existing parenchymal deposits.

Macdonald et al. 2014 ([PMID: 24801216](https://pubmed.ncbi.nlm.nih.gov/24801216/)) ran 18F-FDG PET on the mixed strain, placed by stock number in full text: "male transgenic hemizygous 5XFAD mice (B6SJL-Tg (APPSwFlLon, PSEN1*M146L* L286V) 6799Vas/Mmjax, Stock Number: 006554-JAX)". Abstract: "The 5XFAD mice demonstrated significantly reduced brain (18)FDG uptake at 13 months relative to wild-type controls but not in younger mice, despite substantial β- amyloid plaque deposition." Males only, at 2, 5 and 13 months, with purchased C57BL/6J x SJL/J F1 wild-types (JAX:100012) as controls rather than littermates.

The Cerebral Amyloid Angiopathy and Vessel Wall Fragility nodes should not be linked to this genotype. The Cerebral Glucose Hypometabolism node is reached, but it lags deposition by many months, which inverts the human temporal order.

### <i class="fa-chart-line"></i> Finding 6. Transgene dosage moves onset by months, and it was shown on the congenic

Richard et al. 2015 ([PMID: 25697701](https://pubmed.ncbi.nlm.nih.gov/25697701/)) bred the array to homozygosity. MGI records two genotypes from this paper, MGI:5755043 (`B6.Cg-Tg(APPSwFlLon,PSEN1*M146L*L286V)6799Vas`) and MGI:5755045 (the distributed strain, MMRRC:034848-JAX), so the work sits on the C57BL/6J congenic. From the abstract: "We demonstrate that these mice develop a robust age-dependent motor phenotype and spatial reference memory deficits when bred to homozygosity, leading to a strongly reduced age of onset of behavioral symptoms." On intraneuronal Abeta: "From six weeks on, intraneuronal Aβ could be detected which was much more abundant in homozygous mice." On behaviour: "The same gene-dosage effect was seen on memory and motor deficits", and "While at 2 months of age neither heterozygous nor homozygous 5XFAD mice show any neurological phenotype except for alterations in anxiety behavior, at 5 months they were clearly evident." Linking the two: "the aggravated spatial memory and spatial reference memory deficits of the homozygous mice correlated with the elevated soluble and insoluble Aβ levels."

Two consequences. The Amyloid-beta Misfolding and Soluble Oligomer Formation node is reached on the congenic at six weeks, which matches the 1.5 months the catalogue records give for the mixed strain, so the published congenic data do not support the "not as robust" claim at that node. And copy number moves onset further than any demonstrated background effect, while being a property of the colony rather than of the background.

### <i class="fa-circle-question"></i> Finding 7. The Trem2 S148E claim has no publication behind it

A PubMed Central full-text search for "S148E" together with Trem2 or TREM2 returned exactly one paper, PMC12152157 ([PMID: 40494894](https://pubmed.ncbi.nlm.nih.gov/40494894/)). That paper studies APOE3 and APOE4 knock-in mice and carries no 5XFAD transgene. Its only mention is a methods sentence citing the vendor page: "We genotyped a subset of the utilized mice for known alleles reported in the 5xFAD mouse strain, Cdh23-ahl, Pde6b-rd1, and Trem2-S148E, that could affect auditory, visual, and inflammatory measurement [See: https://www.jax.org/strain/006554 ], respectively", with the result "All animals tested (n = 16; 4 per experimental group) were homozygous for wild-type alleles." Searches for SJL together with Trem2 and 5xFAD in PMC returned no hits.

No publication measures microglial activation, plaque burden or any other readout in 5XFAD carriers stratified by *Trem2* S148E genotype. This matters more than an ordinary gap, because *Trem2* is a microglial gene and the Microglial Activation and Neuroinflammation node is where a named mechanistic difference between the two MMRRC strains would be expected. The variant has been asserted and never tested.

---

## 1. Which strain is each paper about?

### 1.1 The strains, and the papers placed on each

**MMRRC:034840-JAX, `B6;SJL-Tg(APPSwFlLon,PSEN1*M146L*L286V)6799Vas/Mmjax`, RRID:MMRRC_034840-JAX, equivalent JAX:006554 (RRID:IMSR_JAX:006554).**

| paper | placed by | the sentence |
|---|---|---|
| [PMID: 24801216](https://pubmed.ncbi.nlm.nih.gov/24801216/) | stock number | "male transgenic hemizygous 5XFAD mice (B6SJL-Tg (APPSwFlLon, PSEN1*M146L* L286V) 6799Vas/Mmjax, Stock Number: 006554-JAX)" (full text) |
| PMID:24709310 | nomenclature, via MGI | MGI:5604616 records the background as `B6SJL-Tg(APPSwFlLon,PSEN1*M146L*L286V)6799Vas/Mmjax` |
| [PMID: 30353643](https://pubmed.ncbi.nlm.nih.gov/30353643/) | stock number | cites RRID:MMRRC_034840-JAX |
| PMID:41932564 | stated | title and text give B6SJLF1/J |
| [PMID: 30315100](https://pubmed.ncbi.nlm.nih.gov/30315100/) | stated | "5XFAD mice were generated as described previously and maintained by crossing transgene-positive males with B6/SJL F1 hybrid females (The Jackson Laboratory)" (full text; abstract not retrievable through the search tool) |

**MMRRC:034848-JAX, `B6.Cg-Tg(APPSwFlLon,PSEN1*M146L*L286V)6799Vas/Mmjax`, RRID:MMRRC_034848-JAX, equivalent JAX:008730 (RRID:IMSR_JAX:008730). C57BL/6J congenic.**

| paper | placed by | the sentence |
|---|---|---|
| [PMID: 30595332](https://pubmed.ncbi.nlm.nih.gov/30595332/) | stock number | "Female congenic C57BL/6J mice hemizygous for the dominant 5XFAD transgene ... were obtained from The Jackson Laboratory (JAX MMRRC Stock No: 34848-JAX)" (full text) |
| [PMID: 34654824](https://pubmed.ncbi.nlm.nih.gov/34654824/) | stock number, nomenclature | "5xFAD hemizygous (B6.Cg-Tg(APPSwFlLon,PSEN1*M146L*L286V)6799Vas/Mmjax, Stock number 34848-JAX, MMRRC) and its wildtype littermates were produced by crossing or IVF procedures with C57BL/6 J (Jackson Laboratory, ME) females" (full text) |
| [PMID: 40939858](https://pubmed.ncbi.nlm.nih.gov/40939858/) | stock number | "obtained from Jackson Laboratory (Cat #008730, MMRRC Strain #034848-JAX, B6.Cg-Tg(APPSwFlLon,PSEN1*M146L*L286V)6799Vas/Mmjax)" (full text) |
| [PMID: 40537856](https://pubmed.ncbi.nlm.nih.gov/40537856/) | stock number | chose this strain for its allele guarantee, quoted in section 3 |
| [PMID: 25697701](https://pubmed.ncbi.nlm.nih.gov/25697701/) | nomenclature, via MGI | MGI:5755043 and MGI:5755045; this placement rests on the MGI record, not on a sentence I read in the paper |
| PMID:39266475 | nomenclature, via MGI | MGI:8161062 records the distributed strain |

**The originating colony, mixed C57BL/6 x SJL.** [PMID: 17021169](https://pubmed.ncbi.nlm.nih.gov/17021169/) (Oakley 2006) is the originating publication. MGI genotype record MGI:3693295 records the background as `involves: C57BL/6 * SJL`. The PMC record for this paper (PMC6674618) returned a 3,456-character stub rather than full text, so quantitative detail is taken from the stored abstract.

**Laboratory backcrosses and mixed colonies recorded by MGI**, strains no repository distributes:

| MGI genotype | background as MGI records it | paper |
|---|---|---|
| MGI:5051941 | `involves: 129S4/SvJae * C57BL/6 * SJL` | PMID:21356380 |
| MGI:5559228 | `involves: C57BL/6 * C57BL/6J * CBA * SJL` | PMID:24076100 |
| MGI:5560912 | `involves: C57BL/6 * SJL` | PMID:24725413 |
| MGI:6257021 | `involves: C57BL/6 * C57BL/6J * SJL` | PMID:28806762 |

**The BXD F1 panel, 28 isogenic backgrounds.** [PMID: 30595332](https://pubmed.ncbi.nlm.nih.gov/30595332/) crossed MMRRC:034848-JAX females to males of 28 BXD strains. Each AD-BXD F1 is a distinct strain carrying this genotype, isogenic within strain, none distributed by a repository. This is the largest set of backgrounds the genotype has been placed on.

**An Ahl-corrected congenic.** [PMID: 40939858](https://pubmed.ncbi.nlm.nih.gov/40939858/) crossed MMRRC:034848-JAX to B6.CBACa-Cdh23<sup>CBA/CaJ</sup>/Kjn (JAX:010615) to replace the C57BL/6J hearing-loss allele. The cross removes a background variant rather than adding a mutant allele, so by the brief's rule it belongs in section 3 and here, not only in section 6.

### 1.2 Papers that used more than one background in the same study

Ten PMC full texts cite both stock numbers. Three matter.

<i class="fa-circle-check"></i> **[PMID: 30595332](https://pubmed.ncbi.nlm.nih.gov/30595332/) (Neuner 2019).** One genotype, 29 backgrounds, one protocol, one laboratory. The only true multi-background experiment in this genotype.

<i class="fa-scale-balanced"></i> **[PMID: 41093842](https://pubmed.ncbi.nlm.nih.gov/41093842/) (2025, microglial depletion).** Two cohorts on two backgrounds in one paper, confounded by intervention: a pharmacological PLX5622 cohort on B6SJL and a genetic Csf1r-FIRE cohort on B6. Its background claim is an assertion, from full text: "It is well-established that 5xFAD mice develop Aβ pathology faster and more dramatically in the B6SJL background (pharmacological cohort) compared to B6 (genetic cohort), and that females develop a more aggressive pathology than males." No citation is given for "well-established" and no head-to-head numbers are shown.

<i class="fa-triangle-exclamation"></i> **[PMID: 40742807](https://pubmed.ncbi.nlm.nih.gov/40742807/) (2025).** Obtained both strains, from full text: "Mouse strains B6SJL-Tg(APPSwFlLon,PSEN1*M146L*L286V)6799Vas/Mmjax (RRID: MMRRC_034840-JAX) and B6.Cg-Tg(APPSwFlLon,PSEN1*M146L*L286V)6799Vas/Mmjax (RRID: MMRRC_034848-JAX) were obtained from the NIH-funded MMRRC". The cohorts (17 carriers, 17 wild-type, plus a separate 11 and 6) are not broken down by strain, so the backgrounds appear to be pooled. This paper had the material for the missing head-to-head and did not report one.

The remaining seven, and most of the 25 the harvest flagged, cite both numbers in a reagents list, a review table or a resource table.

### 1.3 Allele identifiers

The transgene is MGI:3693208, `Tg(APPSwFlLon,PSEN1*M146L*L286V)6799Vas`, as given in the brief and in the MGI genotype records quoted above. I did not query MGI directly, so no further MGI allele identifier is asserted. The MGI genotype identifiers used throughout are quoted from the brief's harvest summary.

---

## 2. What the allele does

**Construction.** One co-integrated transgene array carrying two human transgenes: *APP* with the Swedish, Florida and London mutations, and *PSEN1* with M146L and L286V. [PMID: 17021169](https://pubmed.ncbi.nlm.nih.gov/17021169/) is the originating publication: "we generated APP/PS1 double transgenic mice that coexpress five FAD mutations (5XFAD mice) and additively increase Abeta42 production." The exact codon positions are given in that paper; the PMC record returned a stub rather than full text in this run, so I do not reproduce residue numbering I did not read.

**Promoter.** A Thy1 mini-gene drives both transgenes. Forner 2021 states it from full text and ties it to the sex difference: "we show a sex difference with female mice developing pathology prior to male mice; this is explained by increased expression of the Thy1 promoter used to drive the transgenes in this model which has an estrogen response element ... resulting in generation of higher levels of Aβ" ([PMID: 34654824](https://pubmed.ncbi.nlm.nih.gov/34654824/)).

<i class="fa-circle-question"></i> **Insertion site and copy number. The literature is empty.** A PubMed search for 5xFAD transgene insertion site returned one unrelated paper. A PMC search for `("5xFAD" OR "Tg6799") AND ("integration site" OR "insertion site" OR "transgene insertion")` returned ten hits, none on point. The congenic's MMRRC quality-control summary reports residual donor genome on chromosome 3; that is a repository record. No publication describes the insertion site or attributes a phenotype to insertional disruption rather than to the transgene products.

**Zygosity in maintenance.** Both distributed strains are maintained hemizygous, and the papers that state zygosity say hemizygous ([PMID: 24801216](https://pubmed.ncbi.nlm.nih.gov/24801216/), [PMID: 30595332](https://pubmed.ncbi.nlm.nih.gov/30595332/), [PMID: 34654824](https://pubmed.ncbi.nlm.nih.gov/34654824/), all full text). Homozygotes have been made and characterised ([PMID: 25697701](https://pubmed.ncbi.nlm.nih.gov/25697701/)).

**Gain of function.** The array is a gain-of-function overexpression allele, dominant in that hemizygous carriers develop the full phenotype. From [PMID: 17021169](https://pubmed.ncbi.nlm.nih.gov/17021169/): "5XFAD mice generate Abeta42 almost exclusively and rapidly accumulate massive cerebral Abeta42 levels."

**Does the allele itself carry a phenotype?** The transgene products are the phenotype, so the question does not separate cleanly. No paper found attributes any readout to the insertion event. What is documented is a dose effect of the array ([PMID: 25697701](https://pubmed.ncbi.nlm.nih.gov/25697701/)) and a parent-of-origin effect on its expression ([PMID: 39837326](https://pubmed.ncbi.nlm.nih.gov/39837326/)).

---

## 3. Background, zygosity and the other factors that move the result

### 3.1 What has to be done to the animal

Nothing. The phenotype is constitutive and age-driven, and the independent variable is age. Anything requiring a cross, a drug, a diet or an immunisation is in section 6.

### 3.2 The MMRRC "not as robust" claim

<i class="fa-circle-question"></i> Both catalogue records state that it has been the observation of the MMRRC that the amyloid phenotype is "not as robust" on the C57BL/6J congenic as on the B6SJL hybrid. **This is a repository record with no publication behind it.** PMC searches combining 5xFAD with B6SJL, congenic and amyloid burden returned no head-to-head comparison. The nearest thing in the literature is the uncited assertion in [PMID: 41093842](https://pubmed.ncbi.nlm.nih.gov/41093842/) quoted in section 1.2, whose two cohorts also differ by intervention.

Two published results sit awkwardly with the claim without refuting it. Richard 2015 on the congenic reports intraneuronal Abeta "From six weeks on", the same onset the records give for the mixed strain. Neuner 2019 on the congenic parent reports "moderate-to-high levels of Aβ42". Neither is a head-to-head test. The statement a curator can defend is that the claim is untested.

### 3.3 Pde6b rd1 and the other retinal alleles

Quoted in finding 4. I found no paper that genotypes for rd1 on the mixed background and then reports a maze or visual result stratified by it. Every spatial-learning result on MMRRC:034840-JAX that does not state rd1 genotyping carries this confound unaddressed.

### 3.4 Cdh23 Ahl, and a cross made to remove it

Quoted in finding 4. The same full text notes that homozygous 5xFAD-Cdh/Cdh mice showed increased fragility and early death. Before correction the C57BL/6J background masked a real genotype effect.

### 3.5 Trem2 S148E

Quoted in finding 7. No study tests it in carriers.

### 3.6 Other SJL-derived alleles

[PMID: 40537856](https://pubmed.ncbi.nlm.nih.gov/40537856/) names *Pde6b* rd1, *Pde6b* rd8, *Agouti*, *Tyr* and *Oca2* as alleles genotyped out, which covers the retinal and pigmentation group. I found no study that tests a motor or immune SJL-derived variant in 5XFAD carriers.

### 3.7 Parent of origin

Quoted in finding 3. Shown across multiple 5xFAD colonies; the paper does not separate the effect by MMRRC strain, so it has not been tested as a background-by-transmission interaction.

### 3.8 Sex and transgene dosage

**Sex.** On the congenic, Forner 2021 reports females developing pathology before males, attributed to the estrogen response element in the Thy1 promoter. Su 2026 reports the auditory threshold shift worse in females on the Ahl-corrected congenic. On the BXD panel, Neuner 2019 found the previously reported sex difference in transgene expression was not reproduced, from full text: "suggesting that sex-specific effects may vary across genetic backgrounds". A sex difference shown on one background has not been shown on the other.

The field's sex practice is poor. PMID:41408378 (2026) surveyed the 5xFAD literature: male-only studies 29%, both sexes combined without analysis 24%, fewer than 12% analysing sex as a variable, with a male-only to female-only ratio of roughly 2:1 unchanged over two decades. It notes that "studies have shown that brain sex steroid hormone levels as well as breeding strategy are highly likely to influence transgene expression in the 5xFAD line".

**Dosage.** Quoted in finding 6. MGI annotated from [PMID: 25697701](https://pubmed.ncbi.nlm.nih.gov/25697701/), as labels: abnormal posture, abnormal spatial reference memory, amyloid beta deposits, axonal spheroids, cachexia, decreased anxiety-related response, decreased body weight, decreased litter size, impaired balance, impaired coordination, impaired spatial learning, impaired swimming, limb grasping, paresis, pup cannibalization. MP identifiers were not looked up.

### 3.9 Controls

The control differs between studies and it matters on a mixed background. Forner 2021 used wild-type littermates on the congenic. Macdonald 2014 used purchased C57BL/6J x SJL/J F1 wild-types (JAX:100012) on the mixed strain, so part of the carrier-control difference is a background difference. [PMID: 36458522](https://pubmed.ncbi.nlm.nih.gov/36458522/) purchased carriers at 8 weeks and used purchased C57BL/6 (JAX:000664) controls, a background mismatch as well as a littermate mismatch.

### 3.10 Penetrance, variability and cohort size

Penetrance of amyloid deposition is reported as complete in carriers at the ages studied; no paper found reports a non-depositing carrier. Between-animal variability is partitioned quantitatively only in the BXD panel. Cohort sizes behind the main findings: Neuner 2019, 23 AD-BXD strains with 153 residual degrees of freedom in the Abeta1-42 model; Forner 2021, LTP from 5 females and 5 males per genotype at 4, 8 and 12 months; Macdonald 2014, males only at 2, 5 and 13 months; [PMID: 36458522](https://pubmed.ncbi.nlm.nih.gov/36458522/), 12 of each sex.

---

## 4. The phenotype catalogue, by strain

`Mixed` means `B6;SJL-Tg(...)Vas/Mmjax`, MMRRC:034840-JAX. `Congenic` means `B6.Cg-Tg(...)Vas/Mmjax`, MMRRC:034848-JAX.

### 4.1 Intraneuronal Abeta-42 and soluble Abeta

| field | mixed / originating colony | congenic |
|---|---|---|
| phenotype | "Intraneuronal Abeta42 accumulates in 5XFAD brain starting at 1.5 months of age (before plaques form), is aggregated (as determined by thioflavin S staining)" | "From six weeks on, intraneuronal Aβ could be detected which was much more abundant in homozygous mice" |
| mechanism step | Amyloid-beta Misfolding and Soluble Oligomer Formation | Amyloid-beta Misfolding and Soluble Oligomer Formation |
| level | cellular | cellular |
| readout / assay | Abeta-42 immunohistochemistry, thioflavin-S | Abeta immunohistochemistry; soluble and insoluble Abeta ELISA |
| background | `involves: C57BL/6 * SJL` (MGI:3693295) | `B6.Cg-Tg(...)6799Vas/Mmjax` (MGI:5755045) |
| background placed by | nomenclature, via MGI | nomenclature, via MGI |
| direction | increased | increased, and further with transgene dose |
| value | onset 1.5 months | onset 6 weeks; homozygotes "much more abundant" |
| age | from 1.5 months | 6 weeks to 5 months |
| sex | not stated in abstract | not stated in abstract |
| zygosity | hemizygous | hemizygous and homozygous compared |
| control | non-carrier littermates | non-carrier littermates |
| intervention | none | none |
| reference | [PMID: 17021169](https://pubmed.ncbi.nlm.nih.gov/17021169/) | [PMID: 25697701](https://pubmed.ncbi.nlm.nih.gov/25697701/) |

<i class="fa-circle-check"></i> **Verdict: `consistent across backgrounds`.** Measured on the originating mixed colony and on the congenic, same direction, essentially the same onset. The comparison is `cross-study`, so it is a lead and not proof of equivalence: no single study measured intraneuronal or soluble Abeta-42 on both backgrounds at matched ages with one assay.

### 4.2 Fibrillar plaque deposition and cortical accumulation

| field | mixed / originating colony | congenic | BXD F1 panel |
|---|---|---|---|
| phenotype | "Amyloid deposition (and gliosis) begins at 2 months and reaches a very large burden, especially in subiculum and deep cortical layers" | plaque pathology across the lifespan, female-first | human Abeta1-42 varies by background strain |
| mechanism step | Fibrillar Amyloid-beta Plaque Formation and Deposition | Fibrillar Amyloid-beta Plaque Formation and Deposition | Progressive Cortical Amyloid Accumulation |
| level | tissue | tissue | tissue |
| readout / assay | thioflavin-S and Abeta immunohistochemistry | immunohistochemistry, biochemistry, RNA-seq | human Abeta1-42 brain ELISA |
| background | `involves: C57BL/6 * SJL` | "congenic C57BL/6 J strain background" | congenic dam x 28 BXD sires |
| background placed by | nomenclature, via MGI | stock number | stock number (the dam) |
| direction | increased | increased | increased, modified by background |
| value | onset 2 months | onset earlier in females | strain F(22,153) = 2.0, p = 0.01; age F(1,153) = 128.0, p < 0.001 |
| age | from 2 months | 4, 8, 12, 18 months | 2 ages, 23 strains |
| sex | not stated in abstract | both | both |
| zygosity | hemizygous | hemizygous | hemizygous |
| control | non-carrier littermates | wild-type littermates | non-carrier F1 littermates |
| intervention | none | none | none |
| reference | [PMID: 17021169](https://pubmed.ncbi.nlm.nih.gov/17021169/) | [PMID: 34654824](https://pubmed.ncbi.nlm.nih.gov/34654824/) | [PMID: 30595332](https://pubmed.ncbi.nlm.nih.gov/30595332/) |

<i class="fa-chart-column"></i> **Verdict: `differs by background`, in magnitude, `head-to-head`, cause `background, unspecified` and localised by the authors to segregating natural variants.** The difference sits **in the mechanism**, because the step upstream (transgene transcription) was measured on the same animals and was unchanged. The two MMRRC strains have never been compared at this node.

### 4.3 Transgene expression

| field | BXD F1 panel |
|---|---|
| phenotype | transgene transcription does not vary with background, age or sex |
| mechanism step | Increased APP Substrate Dosage |
| level | molecular |
| readout / assay | hippocampal RNA-seq reads aligned to the mutated human *APP* and *PSEN1* sequences |
| background | congenic dam x 28 BXD sires |
| background placed by | stock number |
| direction | unchanged |
| age | two ages |
| sex | both |
| zygosity | hemizygous |
| control | within-panel comparison across strains |
| intervention | none |
| reference | [PMID: 30595332](https://pubmed.ncbi.nlm.nih.gov/30595332/) |

<i class="fa-circle-check"></i> **Verdict: `one background panel only`, and within it `compared and the same`.** This is the single most important negative in the report. It licenses every downstream background difference in the panel to be read as the background acting on the mechanism. It has not been measured on the B6;SJL strain, so the licence does not extend to cross-study contrasts between the two MMRRC strains.

### 4.4 Microglial activation and neuroinflammation

| field | mixed / originating colony | congenic |
|---|---|---|
| phenotype | gliosis from 2 months; MGI annotated astrocytosis, brain inflammation, increased microglial cell activation | microglial and inflammatory transcriptional response |
| mechanism step | Microglial Activation and Neuroinflammation | Microglial Activation and Neuroinflammation |
| level | cellular / tissue | cellular / molecular |
| readout / assay | GFAP and microglial immunohistochemistry | immunohistochemistry and RNA-seq (GEO GSE168137) |
| background | `involves: C57BL/6 * SJL` | congenic C57BL/6J |
| background placed by | nomenclature, via MGI | stock number |
| direction | increased | increased |
| age | from 2 months | 4, 8, 12, 18 months |
| sex | not stated | both |
| zygosity | hemizygous | hemizygous |
| control | non-carrier littermates | wild-type littermates |
| intervention | none | none |
| reference | [PMID: 17021169](https://pubmed.ncbi.nlm.nih.gov/17021169/), MGI:3693295, MGI:5560912 | [PMID: 34654824](https://pubmed.ncbi.nlm.nih.gov/34654824/) |

**Verdict: `consistent across backgrounds` in presence, `not compared` in magnitude.** The obvious candidate cause for a difference, *Trem2* S148E, has never been genotyped in a carrier.

### 4.5 Synaptic loss

| field | mixed / originating colony | congenic |
|---|---|---|
| phenotype | "Synaptic markers synaptophysin, syntaxin, and postsynaptic density-95 decrease with age in 5XFAD brain" | impaired LTP and synaptic transmission |
| mechanism step | Synaptic Loss | Synaptic Loss |
| level | molecular | circuit |
| readout / assay | synaptophysin, syntaxin, PSD-95 immunoblot | field recordings, LTP |
| background | `involves: C57BL/6 * SJL` | congenic C57BL/6J |
| background placed by | nomenclature, via MGI | stock number |
| direction | decreased | impaired |
| value | not given in abstract | 5 females and 5 males per genotype per age |
| age | age-dependent | 4, 8, 12 months |
| zygosity | hemizygous | hemizygous |
| control | non-carrier littermates | wild-type littermates |
| intervention | slice protocol only | slice protocol only |
| reference | [PMID: 17021169](https://pubmed.ncbi.nlm.nih.gov/17021169/) | [PMID: 34654824](https://pubmed.ncbi.nlm.nih.gov/34654824/) |

**Verdict: `consistent across backgrounds` in presence, `not compared` in magnitude.** The two readouts are different assays at different levels, so even the direction agreement is weak evidence.

### 4.6 Neuronal loss and cortical atrophy

| field | mixed / originating colony |
|---|---|
| phenotype | "large pyramidal neurons in cortical layer 5 and subiculum are lost" |
| mechanism step | Neuronal Loss and Cortical Atrophy |
| level | cellular |
| readout / assay | neuron counts |
| background | `involves: C57BL/6 * SJL` |
| background placed by | nomenclature, via MGI |
| direction | decreased |
| age | age-dependent; p25 elevated at 9 months |
| zygosity | hemizygous |
| control | non-carrier littermates |
| intervention | none |
| reference | [PMID: 17021169](https://pubmed.ncbi.nlm.nih.gov/17021169/); PMID:23316765; PMID:24655396 |

<i class="fa-triangle-exclamation"></i> **Verdict: `one background only`**, the mixed C57BL/6 x SJL colony. MGI annotated "decreased cerebral cortex pyramidal cell number" and "neurodegeneration" from MGI:3693295. I found no stereological neuron count on MMRRC:034848-JAX. A curator may not currently attach neuron loss to the congenic strain.

### 4.7 Cerebral glucose hypometabolism

| field | mixed |
|---|---|
| phenotype | reduced brain FDG uptake, late, after plaques are established |
| mechanism step | Cerebral Glucose Hypometabolism |
| level | tissue |
| readout / assay | 18F-FDG PET |
| background | "B6SJL-Tg (APPSwFlLon, PSEN1*M146L* L286V) 6799Vas/Mmjax, Stock Number: 006554-JAX" |
| background placed by | stock number |
| direction | decreased |
| value | significant at 13 months, not at 2 or 5 months |
| age | 2, 5, 13 months |
| sex | males only |
| zygosity | hemizygous |
| control | purchased C57BL/6J x SJL/J F1 (JAX:100012), not littermates |
| intervention | anaesthesia and PET protocol |
| reference | [PMID: 24801216](https://pubmed.ncbi.nlm.nih.gov/24801216/) |
| quote | "The 5XFAD mice demonstrated significantly reduced brain (18)FDG uptake at 13 months relative to wild-type controls but not in younger mice, despite substantial β- amyloid plaque deposition." |

**Verdict: `one background only`**, MMRRC:034840-JAX, males only, non-littermate controls.

### 4.8 Cerebral amyloid angiopathy

| field | the Tg-5xFAD arm of a bigenic study |
|---|---|
| phenotype | no microvascular amyloid; parenchymal plaques instead |
| mechanism step | Cerebral Amyloid Angiopathy |
| level | tissue |
| readout / assay | microvascular amyloid histology |
| background | not stated in the abstract |
| background placed by | unplaced |
| direction | absent |
| zygosity | hemizygous |
| control | single-transgenic Tg-5xFAD and Tg-SwDI arms |
| intervention | the Tg-SwDI cross, for the bigenic arm only |
| reference | [PMID: 24828504](https://pubmed.ncbi.nlm.nih.gov/24828504/) |
| quote | "Tg-SwDI/Tg-5xFAD mice were devoid of microvascular amyloid, the prominent pathology of Tg-SwDI mice, but exhibited larger parenchymal amyloid plaques compared with Tg-5xFAD mice." |

<i class="fa-circle-xmark"></i> **Verdict: `background unknown`, and the finding is an absence.**

### 4.9 Tau

| field | mixed and congenic |
|---|---|
| phenotype | no neurofibrillary tangles reported |
| mechanism step | Neurofibrillary Tangle Formation |
| level | cellular |
| readout / assay | tangle histology |
| direction | absent |
| zygosity | hemizygous and homozygous |
| control | non-carrier littermates |
| intervention | none |
| reference | no primary paper found reporting tangles; tangle-bearing work needs the MAPT crosses in section 6 (PMID:23747045, PMID:24076100) |

**Verdict: `consistent across backgrounds`, absent on both.** [PMID: 17021169](https://pubmed.ncbi.nlm.nih.gov/17021169/) reports "levels of the activation subunit of cyclin-dependent kinase 5, p25, are elevated significantly at 9 months in 5XFAD brain", which is a tau-kinase-pathway readout and not a tangle. No MGI annotation from any of the nine single-genotype records names a tau or tangle term.

### 4.10 Retina

| field | mixed | congenic |
|---|---|---|
| phenotype | abnormal retina, RPE, Bruch membrane and retinal pigmentation morphology | retinal change separated from age-related change after excluding degeneration alleles |
| mechanism step | none in the dismech list | none in the dismech list |
| level | tissue | tissue |
| background | `B6SJL-Tg(...)Vas/Mmjax` (MGI:5604616) | MMRRC:034848-JAX |
| background placed by | nomenclature, via MGI | stock number |
| direction | altered | altered |
| zygosity | hemizygous | hemizygous |
| control | non-carrier littermates | non-carrier littermates |
| intervention | none | none |
| reference | PMID:24709310 | [PMID: 40537856](https://pubmed.ncbi.nlm.nih.gov/40537856/) |
| quote | MGI annotated abnormal Bruch membrane morphology, abnormal retina morphology, abnormal retina pigment epithelium morphology, abnormal retina pigmentation, amyloid beta deposits | "Mice were genotyped to exclude the retinal degeneration alleles Pde6b rd1, Pde6brd8, Agouti, Tyr and Oca2." |

<i class="fa-microscope"></i> **Verdict: `differs by background`, `cross-study`, cause named: *Pde6b* rd1 and the other segregating retinal alleles. The difference sits `in the measurement`.**

### 4.11 Hearing and acoustic startle

| field | Ahl-corrected congenic (FAD2) |
|---|---|
| phenotype | age-dependent hearing impairment and reduced startle, independent of hair cell loss and brain amyloid |
| mechanism step | none in the dismech list |
| level | organism / circuit |
| readout / assay | ABR thresholds and wave I amplitude at 8, 16, 32 kHz; acoustic startle |
| background | MMRRC:034848-JAX crossed to B6.CBACa-Cdh23<sup>CBA/CaJ</sup>/Kjn (JAX:010615) |
| background placed by | stock number |
| direction | increased thresholds, increased early wave I amplitude, decreased startle |
| value | threshold elevation at 9-10 months, worse at high frequency and in females; wave I elevated at 32 kHz at 3-4 months; startle reduced from 6-7 months |
| age | 3-4, 6-7, 9-10 months |
| sex | both, female bias |
| zygosity | hemizygous; homozygotes showed fragility and early death |
| control | Ahl-corrected non-carrier littermates (WT2), stable thresholds across the same ages |
| intervention | the *Cdh23* correction cross |
| reference | [PMID: 40939858](https://pubmed.ncbi.nlm.nih.gov/40939858/) |
| quote | "Notably, hearing impairments at 9-10 months were not associated with sensory hair cell loss or brain amyloid deposition but correlated with early wave I amplitude elevations." |

**Verdict: `one background only`**, and a background that exists in neither MMRRC catalogue entry. On the uncorrected congenic the Ahl allele masks this phenotype, so the difference between corrected and uncorrected sits `in the measurement`.

### 4.12 Behaviour read as the dementia proxy

| field | mixed / originating colony | congenic | BXD F1 panel |
|---|---|---|---|
| phenotype | "5XFAD mice have impaired memory in the Y-maze"; MGI annotated impaired spatial learning, abnormal response to novel object, impaired contextual and cued conditioning | spatial working memory and novel object deficits; 18-month open-field motor deficit | onset age of working memory deficit varies by background |
| mechanism step | Progressive Dementia | Progressive Dementia | Progressive Dementia |
| level | organism | organism | organism |
| readout / assay | Y-maze, Morris water maze, novel object recognition, fear conditioning | Y-maze, novel object recognition, open field | contextual fear memory, working memory |
| background | `involves: C57BL/6 * SJL` | MMRRC:034848-JAX | 28 isogenic BXD F1s |
| background placed by | nomenclature, via MGI | nomenclature, via MGI (MGI:8161062) | stock number |
| direction | impaired | impaired | impaired, background-dependent onset |
| zygosity | hemizygous | hemizygous | hemizygous |
| control | non-carrier littermates | non-carrier littermates | non-carrier F1 littermates |
| intervention | none | none | none |
| reference | [PMID: 17021169](https://pubmed.ncbi.nlm.nih.gov/17021169/), PMID:24725413 | PMID:39266475 | [PMID: 30595332](https://pubmed.ncbi.nlm.nih.gov/30595332/) |
| quote | "Finally, 5XFAD mice have impaired memory in the Y-maze." | MGI annotated abnormal response to novel object, impaired spatial working memory | "the B6 background appears to attenuate the impact of 5XFAD mutations on cognitive traits, despite moderate-to-high levels of Aβ42" (full text) |

<i class="fa-brain"></i> **Verdict: `differs by background`, in onset and magnitude, `head-to-head`, cause `background, unspecified` localised to segregating variants.** Within the BXD panel the difference sits in the mechanism. For the two MMRRC strains specifically it `cannot be told apart`, because rd1 segregating on the mixed strain degrades maze performance and Ahl on the congenic degrades auditory cueing.

### 4.13 Organism-level readouts reported once each

- Failure to gain weight from 8 months, most prominent in females, congenic ([PMID: 34654824](https://pubmed.ncbi.nlm.nih.gov/34654824/), full text).
- Open-field motor deficits at 18 months, congenic ([PMID: 34654824](https://pubmed.ncbi.nlm.nih.gov/34654824/), full text).
- Premature death, mixed backgrounds (MGI:5051941 from PMID:21356380; MGI:5559228 from PMID:24076100).
- Decreased litter size and pup cannibalization, homozygous congenic (MGI:5755045 from [PMID: 25697701](https://pubmed.ncbi.nlm.nih.gov/25697701/)).
- Limb grasping, paresis, impaired balance and coordination, cachexia, abnormal posture, axonal spheroids, homozygous congenic (MGI:5755043, MGI:5755045).
- Decreased anxiety-related response, congenic (MGI:5755043).

### 4.14 Phenotype claims that exist only as records

<i class="fa-database"></i> These are database, repository or vendor statements, not literature.

| claim | source | publication behind it |
|---|---|---|
| amyloid phenotype "not as robust" on the congenic | MMRRC catalogue records for 034848-JAX and 034840-JAX, attributed to the MMRRC's own observation | none found |
| intraneuronal Abeta-42 from 1.5 months on B6;SJL | both catalogue records | supported by [PMID: 17021169](https://pubmed.ncbi.nlm.nih.gov/17021169/), and consistent with [PMID: 25697701](https://pubmed.ncbi.nlm.nih.gov/25697701/) on the congenic |
| *Trem2* S148E segregating from SJL | MMRRC record for 034840-JAX; JAX datasheet for 006554 | none found |
| residual donor genome on chromosome 3 in the congenic | the congenic's MMRRC quality-control summary | none found |
| "Neuropathology of 034848 and 034840" | a MODEL-AD and Alzforum web document cited by PMC13464378 | it is a database-style record, not a paper |

---

## 5. What was looked for and not found

| what | where it was looked for | result | reference |
|---|---|---|---|
| neurofibrillary tangles | every background | not reported in any paper found | no primary source |
| cerebral amyloid angiopathy | the Tg-5xFAD arm of a bigenic study, background unstated | "devoid of microvascular amyloid" | [PMID: 24828504](https://pubmed.ncbi.nlm.nih.gov/24828504/) |
| ER stress | the originating laboratory's mixed colony | not elevated | [PMID: 30315100](https://pubmed.ncbi.nlm.nih.gov/30315100/), full text; abstract not retrievable |
| gut amyloidosis and GI dysfunction | a cohort whose strain statement is self-contradictory | "At 6 months, 5xFAD mice did not show significant changes in GI motility or synaptic neurotransmission in the small intestine or colon"; "Aβ accumulation was undetectable in the colonic myenteric plexus of 5xFAD mice"; "5xFAD AD mice are not a robust model to study amyloidosis in the gut" | [PMID: 36458522](https://pubmed.ncbi.nlm.nih.gov/36458522/), full text |
| FDG hypometabolism at young ages | MMRRC:034840-JAX, 2 and 5 months | absent despite substantial plaque deposition | [PMID: 24801216](https://pubmed.ncbi.nlm.nih.gov/24801216/) |
| sex difference in transgene expression | the BXD panel | not reproduced | [PMID: 30595332](https://pubmed.ncbi.nlm.nih.gov/30595332/), full text |
| hearing phenotype on the uncorrected congenic | MMRRC:034848-JAX | masked by Ahl; appears only after correction | [PMID: 40939858](https://pubmed.ncbi.nlm.nih.gov/40939858/) |
| transgene insertion site and copy number | the literature | empty | searched, nothing found |
| any test of *Trem2* S148E in carriers | the literature | empty | searched, nothing found |
| head-to-head comparison of the two MMRRC strains | the literature | empty | [PMID: 40742807](https://pubmed.ncbi.nlm.nih.gov/40742807/) obtained both and pooled them |

---

## 6. Interventions and rescue

Kept out of the catalogue and out of the matrix.

| cross or intervention | what it added | reference |
|---|---|---|
| Tg-SwDI bigenic | CAA-mutant Abeta; suppressed microvascular amyloid, larger parenchymal plaques, more neuron loss, more activated microglia | [PMID: 24828504](https://pubmed.ncbi.nlm.nih.gov/24828504/) |
| *Qpct* knockout and Thy1-QPCT transgene | glutaminyl cyclase removed or added | PMID:21148560 (MGI:4941718, MGI:4941719) |
| *Apoa4* knockout | | PMID:21356380 (MGI:5051942) |
| Tg(Thy1-MAPT*)30Schd | human tau transgene | PMID:24076100 (MGI:5559229) |
| *Cdk5r1* conditional (p35) | | PMID:24725413 (MGI:5560900) |
| Tg(Prnp-MAPT*P301S)PS19Vle | P301S tau transgene | PMID:23747045 (MGI:5629689) |
| *Becn1* allele | | PMID:28806762 (MGI:6257020) |
| *Ms4a4a<em1Cmk>* | | PMID:40843775 (MGI:8257821) |
| *Gga3* deletion | BACE1 elevation, increased amyloid | PMID:29391027 |
| PLX5622 and Csf1r-FIRE microglial depletion | microglial lipid metabolism | [PMID: 41093842](https://pubmed.ncbi.nlm.nih.gov/41093842/) |
| TREM2-T96K knock-in | | PMID:41109213 |
| EP2 receptor antagonist | | PMID:34801055 |
| UMP, choline and fish oil diet | | PMID:42073986 |
| anti-Abeta immunotherapies | review | PMID:40361247 |
| *Cdh23* correction from CBA/CaJ | removes Ahl; also evidence about the background, see section 3.4 | [PMID: 40939858](https://pubmed.ncbi.nlm.nih.gov/40939858/) |
| BXD crosses | 28 isogenic backgrounds; also evidence about the background, see section 3 | [PMID: 30595332](https://pubmed.ncbi.nlm.nih.gov/30595332/) |

---

## 7. Mechanism links

### 7.1 The matrix

Rows are the 15 nodes of Early-Onset Autosomal Dominant Alzheimer Disease (MONDO:0015140) in cascade order. `X` present with a direct readout, `–` looked for and reported absent or unchanged, `?` never measured. No cell is empty.

| mechanistic phenotype | B6;SJL MMRRC:034840-JAX | C57BL/6J congenic MMRRC:034848-JAX | B6 x BXD F1 (AD-BXD panel) | unplaced | differs |
|---|---|---|---|---|---|
| Pathogenic APP, PSEN1, or PSEN2 Germline Variant | X | X | X | X | not compared |
| Altered Gamma-Secretase Processing of APP and Increased Abeta42 Fraction | X | X | ? | X | not compared |
| Increased APP Substrate Dosage | X | X | X | X | no (compared) |
| Amyloid-beta Misfolding and Soluble Oligomer Formation | X | X | ? | X | not compared |
| Fibrillar Amyloid-beta Plaque Formation and Deposition | X | X | X | X | not compared |
| Progressive Cortical Amyloid Accumulation | X | X | X | X | magnitude |
| Cerebral Amyloid Angiopathy | ? | ? | ? | – | not compared |
| Vessel Wall Fragility and Intracerebral Haemorrhage | ? | ? | ? | ? | not compared |
| Site-Specific Soluble Tau Hyperphosphorylation | ? | ? | ? | X | not compared |
| Neurofibrillary Tangle Formation | – | – | ? | – | not compared |
| Microglial Activation and Neuroinflammation | X | X | ? | X | not compared |
| Synaptic Loss | X | X | ? | X | not compared |
| Neuronal Loss and Cortical Atrophy | X | ? | ? | X | not compared |
| Cerebral Glucose Hypometabolism | X | ? | ? | ? | not compared |
| Progressive Dementia | X | X | X | X | magnitude / onset |

{{figure:plot_3.png|caption=Section 7 cascade matrix. Fifteen dismech nodes for Early-Onset Autosomal Dominant Alzheimer Disease against the four backgrounds, with the differs column on the right. The two nodes that differ, Progressive Cortical Amyloid Accumulation and Progressive Dementia, sit below the node where transgene expression was measured and found unchanged.}}

Notes on individual cells. The germline variant row is `X` everywhere by construction. Gamma-secretase processing is `X` on both MMRRC strains through Abeta-42 measurement, and `?` on the BXD panel because only Abeta1-42 totals were measured, not the Abeta42/40 ratio. Tau hyperphosphorylation is `X` only in unplaced papers; the p25 elevation in [PMID: 17021169](https://pubmed.ncbi.nlm.nih.gov/17021169/) is a kinase readout counted under the mixed colony's neuronal loss row. The CAA `–` sits in the unplaced column because [PMID: 24828504](https://pubmed.ncbi.nlm.nih.gov/24828504/) does not state its background.

### 7.2 Detail for the nodes that differ

| field | Progressive Cortical Amyloid Accumulation | Progressive Dementia |
|---|---|---|
| node | Progressive Cortical Amyloid Accumulation | Progressive Dementia |
| readout | human Abeta1-42 brain ELISA, same assay on both sides | contextual fear memory and working memory, same protocol on all sides |
| how it differs | magnitude: strain effect across 23 AD-BXD strains F(22,153) = 2.0, p = 0.01, against an age effect F(1,153) = 128.0, p < 0.001 | onset and magnitude: onset age of working memory deficit varies across the panel, with the B6 parental background at the resilient end despite high Abeta42 |
| where the difference sits | in the mechanism | in the mechanism within the BXD panel; cannot be told apart for the two MMRRC strains |
| attributed cause | `background, unspecified`, localised by the authors to "naturally occurring variants segregating across the AD-BXD panel". Tested to the extent that transgene transcription was measured and excluded; individual variants not identified | same, plus the measurement confounds rd1 (mixed strain) and Ahl (congenic), absent from the BXD comparison because that panel used one transgene source |
| evidence | `head-to-head`, [PMID: 30595332](https://pubmed.ncbi.nlm.nih.gov/30595332/) | `head-to-head` within the panel, [PMID: 30595332](https://pubmed.ncbi.nlm.nih.gov/30595332/); `cross-study` for the MMRRC pair, and no such study exists |

### 7.3 Reading the matrix as a cascade

**The earliest node at which the strains differ is Progressive Cortical Amyloid Accumulation.** Everything upstream was measured on more than one background and no difference was found. Increased APP Substrate Dosage was measured directly across 28 backgrounds by RNA-seq against the transgene sequences and was unchanged. Altered Gamma-Secretase Processing is `X` on both MMRRC strains and was never compared, so strictly it is untested, though it is a property of the same unchanged array. That is what makes the amyloid difference interpretable: the divergence is downstream of transgene expression.

**One difference does not account for the ones below it.** Neuner 2019 states the opposite directly: the B6 background sits at the resilient end for cognition "despite moderate-to-high levels of Aβ42". A single upstream amyloid difference propagating downward would rank the backgrounds the same way for both traits. The strains diverge independently at two points, once between soluble Abeta and accumulated cortical amyloid, and again between amyloid and cognition.

**Several variants, not one.** The BXD effect is attributed to segregating natural variants with no locus named. The two measurement-level differences have named causes, *Pde6b* rd1 and *Cdh23* Ahl, and neither affects amyloid. The one candidate that would give a single named mechanistic cause, *Trem2* S148E on the SJL background, has never been tested in a carrier.

**Rows that are `?` for every strain:** Vessel Wall Fragility and Intracerebral Haemorrhage. Rows `?` for every placed strain: Site-Specific Soluble Tau Hyperphosphorylation, and Cerebral Amyloid Angiopathy. These three sit together in the middle of the cascade. The vascular pair is a boundary rather than a gap, because the one experiment that addressed it found this genotype suppresses microvascular amyloid. The tau row is a real gap: no paper found measures site-specific soluble tau phosphorylation on a stated background in this genotype without a tau transgene.

**The comparison most needed** is set out in the follow-up section below.

---

## 8. What this genotype does not model

**Neurofibrillary tangles and tau pathology.** Not modelled. The array carries no *MAPT* transgene and no paper found reports tangles on any background. Tangle-bearing work in this genetic context requires a cross: Tg(Prnp-MAPT*P301S)PS19Vle (PMID:23747045) or Tg(Thy1-MAPT*)30Schd (PMID:24076100), both a different genotype. Tau phosphorylation and tangle formation are separate questions here, and the second answer is no.

**The human genetics.** A patient with early-onset autosomal dominant Alzheimer disease carries one causal variant at one locus, inherited, at endogenous expression. This genotype carries five engineered substitutions across two overexpressed human transgenes in one array under a Thy1 mini-gene promoter. The over-determination buys speed and reliability: deposition from 2 months, gliosis from 2 months, complete penetrance, a tractable experimental window. It costs any claim about variant-specific biology, about gene dosage at physiological levels, and about the *PSEN1*, *APP*, APP-duplication and *PSEN2* subtypes the dismech entry carries separately. A result in this genotype is evidence about amyloid, not about which mutation caused it.

**Adult onset over decades.** Not modelled. Human onset is in the fourth to sixth decade after decades of preclinical accumulation. Here intraneuronal Abeta appears at 6 weeks and plaques at 2 months, and homozygosity compresses it further ([PMID: 25697701](https://pubmed.ncbi.nlm.nih.gov/25697701/)). The time axis is driven by transgene dose.

**FDG-PET hypometabolism.** Partly modelled, in the wrong order. Reduced FDG uptake is detectable at 13 months and only after plaques are substantial ([PMID: 24801216](https://pubmed.ncbi.nlm.nih.gov/24801216/)), on one background, in males, against non-littermate controls. In patients hypometabolism is an early biomarker that tracks symptom onset. Using this genotype as a model of FDG hypometabolism as a biomarker inverts the temporal relationship.

**Progressive dementia as a syndrome.** Not modelled. What is measured are specific tasks. The Morris water maze measures spatial navigation and reference memory and depends on vision, which rd1 removes on the mixed strain. Y-maze spontaneous alternation measures spatial working memory over seconds. Novel object recognition measures recognition memory and depends on exploratory drive. Contextual and cued fear conditioning measure associative memory and depend on hearing and nociception, and hearing is compromised by Ahl on the congenic. None measures language, executive function, personality change, functional decline or progressive loss of independence.

---

## Mechanistic model

The cascade below is what the literature supports. Solid arrows are steps measured in this genotype with a direct readout. Dashed arrows are links where the step exists but the strains have not been compared, or where the connection is inferred. The two divergence points are the nodes where background changes the result.

```dot
digraph cascade {
  rankdir=TB;
  "Tg6799 array\n5 FAD substitutions" -> "Gamma-secretase shift\nAbeta42 fraction up";
  "Tg6799 array\n5 FAD substitutions" -> "Transgene expression\nBACKGROUND-INVARIANT";
  "Transgene expression\nBACKGROUND-INVARIANT" -> "Intraneuronal Abeta42\n6 wk congenic, 1.5 mo mixed";
  "Gamma-secretase shift\nAbeta42 fraction up" -> "Intraneuronal Abeta42\n6 wk congenic, 1.5 mo mixed";
  "Intraneuronal Abeta42\n6 wk congenic, 1.5 mo mixed" -> "Fibrillar plaques\nfrom 2 months";
  "Fibrillar plaques\nfrom 2 months" -> "DIVERGENCE 1\nCortical Abeta1-42 level\nstrain F(22,153)=2.0 p=0.01";
  "DIVERGENCE 1\nCortical Abeta1-42 level\nstrain F(22,153)=2.0 p=0.01" -> "Microglial activation\nfrom 2 months";
  "DIVERGENCE 1\nCortical Abeta1-42 level\nstrain F(22,153)=2.0 p=0.01" -> "Synaptic loss\nimpaired LTP";
  "Synaptic loss\nimpaired LTP" -> "Neuron loss\nlayer 5, subiculum\nmixed only";
  "Neuron loss\nlayer 5, subiculum\nmixed only" -> "FDG hypometabolism\n13 months, mixed only" [style=dashed];
  "DIVERGENCE 1\nCortical Abeta1-42 level\nstrain F(22,153)=2.0 p=0.01" -> "DIVERGENCE 2\nCognitive onset\nB6 resilient despite Abeta42";
  "Synaptic loss\nimpaired LTP" -> "DIVERGENCE 2\nCognitive onset\nB6 resilient despite Abeta42";
  "Fibrillar plaques\nfrom 2 months" -> "CAA\nSUPPRESSED" [style=dashed];
  "Tg6799 array\n5 FAD substitutions" -> "Neurofibrillary tangles\nABSENT" [style=dashed];
  "Pde6b rd1\nB6;SJL only" -> "Maze and visual tasks\nMEASUREMENT" [style=dashed];
  "Cdh23 Ahl\nC57BL/6J" -> "Startle and cued tasks\nMEASUREMENT" [style=dashed];
  "Maze and visual tasks\nMEASUREMENT" -> "DIVERGENCE 2\nCognitive onset\nB6 resilient despite Abeta42" [style=dashed];
  "Startle and cued tasks\nMEASUREMENT" -> "DIVERGENCE 2\nCognitive onset\nB6 resilient despite Abeta42" [style=dashed];
}
```

Three modifiers act at the expression node and are not background effects, though they are routinely confused with them: transgene copy number ([PMID: 25697701](https://pubmed.ncbi.nlm.nih.gov/25697701/)), parent of origin through Thy1.2 imprinting ([PMID: 39837326](https://pubmed.ncbi.nlm.nih.gov/39837326/)), and sex through the estrogen response element in the Thy1 promoter ([PMID: 34654824](https://pubmed.ncbi.nlm.nih.gov/34654824/)). All three are properties of the colony and the breeding scheme. Because the two MMRRC strains are maintained by different breeding schemes, each of the three is partly confounded with background in any cross-study comparison.

---

## Evidence base

| paper | what it contributes | supports or challenges |
|---|---|---|
| [PMID: 30595332](https://pubmed.ncbi.nlm.nih.gov/30595332/) *Harnessing Genetic Complexity to Enhance Translatability of Alzheimer's Disease Mouse Models* | the only multi-background experiment: 28 BXD F1s, Abeta1-42 strain effect F(22,153) = 2.0 p = 0.01, transgene transcription unchanged | supports findings 1 and the whole section 7 reading |
| [PMID: 17021169](https://pubmed.ncbi.nlm.nih.gov/17021169/) *Intraneuronal beta-amyloid aggregates, neurodegeneration, and neuron loss...* | originating publication; deposition and gliosis from 2 months, intraneuronal Abeta42 from 1.5 months, synaptophysin/syntaxin/PSD-95 decrease, layer 5 and subiculum neuron loss, p25 at 9 months, Y-maze deficit | supplies the mixed-background column of the matrix |
| [PMID: 25697701](https://pubmed.ncbi.nlm.nih.gov/25697701/) *Gene Dosage Dependent Aggravation of the Neurological Phenotype...* | congenic, intraneuronal Abeta from 6 weeks, homozygote onset shift, soluble and insoluble Abeta correlate with deficits | challenges the MMRRC "not as robust" claim at the soluble oligomer node |
| [PMID: 39837326](https://pubmed.ncbi.nlm.nih.gov/39837326/) *Parental origin of transgene modulates amyloid-β plaque burden...* | 2-fold plaque difference by transmission direction; Thy1.2 imprinting; fewer than 20% of studies report breeding | challenges every cross-study plaque comparison between the strains |
| [PMID: 40537856](https://pubmed.ncbi.nlm.nih.gov/40537856/) *A longitudinal study of the 5xFAD mouse retina...* | the allele guarantees that separate the two strains; rd1 genotyping practice; also one of the two self-contradictory placements | supports finding 4 and finding 2 |
| [PMID: 40939858](https://pubmed.ncbi.nlm.nih.gov/40939858/) *5xFAD mutations induce hearing impairment in the Ahl-corrected 5xFAD mice* | Ahl correction unmasks an auditory phenotype independent of hair cell loss and brain amyloid | supports finding 4, measurement-level background effect |
| [PMID: 34654824](https://pubmed.ncbi.nlm.nih.gov/34654824/) MODEL-AD congenic characterisation | lifespan series on 034848-JAX; Thy1 estrogen response element as the sex mechanism; LTP impairment; GEO GSE168137 | supplies the congenic column of the matrix |
| [PMID: 24828504](https://pubmed.ncbi.nlm.nih.gov/24828504/) *Early-onset formation of parenchymal plaque amyloid abrogates cerebral microvascular amyloid accumulation* | bigenic devoid of microvascular amyloid; seeding competition | rules the CAA and vessel nodes out of this genotype |
| [PMID: 24801216](https://pubmed.ncbi.nlm.nih.gov/24801216/) *Early detection of cerebral glucose uptake changes in the 5XFAD mouse* | FDG reduction at 13 months only, on 006554-JAX, males | places the glucose node late and on one background |
| [PMID: 41093842](https://pubmed.ncbi.nlm.nih.gov/41093842/) | two cohorts on two backgrounds, confounded by intervention; uncited "well-established" background claim | the nearest thing to a head-to-head, and not one |
| [PMID: 40742807](https://pubmed.ncbi.nlm.nih.gov/40742807/) | obtained both MMRRC strains, pooled them | documents the missed opportunity |
| [PMID: 36458522](https://pubmed.ncbi.nlm.nih.gov/36458522/) | gut negative; self-contradictory strain statement | supports findings 2 and section 5 |
| [PMID: 30315100](https://pubmed.ncbi.nlm.nih.gov/30315100/) | ER stress negative; paternal transmission in the originating colony | supports section 5 and finding 3 |
| [PMID: 40494894](https://pubmed.ncbi.nlm.nih.gov/40494894/) | the only PMC full text naming *Trem2* S148E, in APOE knock-in mice, citing the JAX datasheet | supports finding 7 |
| [PMID: 30353643](https://pubmed.ncbi.nlm.nih.gov/30353643/) | whisker exploration affected by retinal degeneration on 034840-JAX | the rd1 confound realised in behaviour |
| PMID:41408378 | sex-as-a-variable survey of the 5xFAD literature | quantifies the sex-reporting gap |
| PMID:23316765, PMID:24655396 | neuron loss correlates with intraneuronal Abeta42; barrel-field inhibitory neuron loss | both on the mixed lineage, so the neuron loss row stays one-background |

<i class="fa-triangle-exclamation"></i> Two papers used for negatives, [PMID: 36458522](https://pubmed.ncbi.nlm.nih.gov/36458522/) and [PMID: 30315100](https://pubmed.ncbi.nlm.nih.gov/30315100/), could not have their abstracts retrieved through the search tool, so their quotes come from PMC full text, as stated at each use.

---

## 9. Assessment

### 9.1 The matrix

| mechanistic phenotype | B6;SJL MMRRC:034840-JAX | C57BL/6J congenic MMRRC:034848-JAX | B6 x BXD F1 (AD-BXD panel) | unplaced | differs |
|---|---|---|---|---|---|
| Pathogenic APP, PSEN1, or PSEN2 Germline Variant | X | X | X | X | not compared |
| Altered Gamma-Secretase Processing of APP and Increased Abeta42 Fraction | X | X | ? | X | not compared |
| Increased APP Substrate Dosage | X | X | X | X | no (compared) |
| Amyloid-beta Misfolding and Soluble Oligomer Formation | X | X | ? | X | not compared |
| Fibrillar Amyloid-beta Plaque Formation and Deposition | X | X | X | X | not compared |
| Progressive Cortical Amyloid Accumulation | X | X | X | X | magnitude |
| Cerebral Amyloid Angiopathy | ? | ? | ? | – | not compared |
| Vessel Wall Fragility and Intracerebral Haemorrhage | ? | ? | ? | ? | not compared |
| Site-Specific Soluble Tau Hyperphosphorylation | ? | ? | ? | X | not compared |
| Neurofibrillary Tangle Formation | – | – | ? | – | not compared |
| Microglial Activation and Neuroinflammation | X | X | ? | X | not compared |
| Synaptic Loss | X | X | ? | X | not compared |
| Neuronal Loss and Cortical Atrophy | X | ? | ? | X | not compared |
| Cerebral Glucose Hypometabolism | X | ? | ? | ? | not compared |
| Progressive Dementia | X | X | X | X | magnitude / onset |

### 9.2 The mechanism steps that differ by background

Three steps have been compared across backgrounds in a single study. Two of them differ.

<i class="fa-circle-check"></i> **Increased APP Substrate Dosage. No difference.** Neuner 2019 aligned hippocampal RNA-seq reads to the mutated human *APP* and *PSEN1* sequences across 28 backgrounds, two ages and both sexes, and found no effect of background on transgene transcription. This is the strongest negative in the report and it is what makes every result below it readable. The two MMRRC strains have not been compared at this node, so the licence covers the BXD panel and does not formally extend to the 034848 versus 034840 contrast.

<i class="fa-arrow-trend-up"></i> **Progressive Cortical Amyloid Accumulation. Differs in magnitude.** Human Abeta1-42 brain ELISA across 23 AD-BXD strains gave a strain effect of F(22,153) = 2.0, p = 0.01, against an age effect of F(1,153) = 128.0, p < 0.001. Background shifts the level, age drives it. The difference sits in the mechanism, because the step upstream was measured on the same animals and was unchanged. The cause is attributed to segregating natural variants and no locus has been identified. Evidence is head-to-head and strong.

<i class="fa-brain"></i> **Progressive Dementia. Differs in onset and magnitude, partly independently of amyloid.** The parental B6 background is at the resilient end for cognition "despite moderate-to-high levels of Aβ42", and "the B6 background strain may contribute modifiers that increase resilience to high-risk 5XFAD mutations" (full text). Within the panel the difference sits in the mechanism. For the two MMRRC strains specifically it cannot be told apart, because rd1 segregating on the mixed strain degrades maze performance and Ahl on the congenic degrades auditory cueing, and no study has genotyped for both and then compared.

Two further background differences are documented and both sit in the measurement. Retinal degeneration alleles segregate on MMRRC:034840-JAX and are guaranteed absent from MMRRC:034848-JAX. The *Cdh23* Ahl allele on C57BL/6J masked a genotype-specific auditory phenotype until it was crossed out. Neither variant has been shown to change amyloid.

### 9.3 What the genotype is and is not evidence for

On any background, this genotype is good evidence that five familial Alzheimer disease substitutions overexpressed in neurons produce early, penetrant, progressive Abeta-42 accumulation, fibrillar plaque deposition, gliosis and synaptic loss, followed by deficits in spatial and recognition memory tasks. On one background only, it is evidence for neuron loss in layer 5 and subiculum and for late FDG hypometabolism (B6;SJL), for lifespan-scale transcriptional and electrophysiological characterisation and for the female-first onset attributed to the Thy1 estrogen response element (C57BL/6J congenic), and for hearing loss independent of brain amyloid (the Ahl-corrected congenic only). It is no evidence for neurofibrillary tangles, for cerebral amyloid angiopathy, which it suppresses, for vessel wall fragility, for the genetics of single-locus autosomal dominant disease, or for dementia as a clinical syndrome.

### 9.4 Three lists

**Travels with the genotype**, reported on at least two placed backgrounds in the same direction:

- intraneuronal Abeta from 6 weeks to 1.5 months
- fibrillar plaque deposition from 2 months
- gliosis and microglial activation from 2 months
- synaptic loss
- deficits in spatial and recognition memory tasks
- absence of neurofibrillary tangles

**Belongs to a background:**

- retinal degeneration phenotypes on MMRRC:034840-JAX, from segregating *Pde6b* rd1 and the other retinal alleles
- masked hearing phenotype on MMRRC:034848-JAX, from *Cdh23* Ahl
- cognitive resilience of the B6 background relative to the BXD panel, despite comparable Abeta42
- magnitude of cortical Abeta1-42 accumulation, across the BXD panel

**Cannot yet be told apart:**

- whether the amyloid phenotype is genuinely weaker on the congenic than on the mixed strain. No published head-to-head test, and the only measured onsets agree
- whether microglial activation differs between the two MMRRC strains, and whether *Trem2* S148E has anything to do with it
- whether the cognitive difference between the MMRRC strains is mechanistic or is rd1 and Ahl acting on the tasks
- whether cross-study plaque differences reflect background or transmission direction, given the 2-fold parent-of-origin effect

### 9.5 Per-strain curator guidance

**MMRRC:034848-JAX (C57BL/6J congenic).** A curator may attach to this strain specifically: amyloid deposition and plaque pathology with female-first onset; intraneuronal Abeta from 6 weeks; soluble and insoluble Abeta rising with transgene dose; microglial and inflammatory transcriptional response; impaired LTP and synaptic transmission; failure to gain weight from 8 months; open-field motor deficit at 18 months; impaired spatial working memory and abnormal novel object response; and the homozygote syndrome (abnormal posture, axonal spheroids, cachexia, impaired balance and coordination, limb grasping, paresis, decreased litter size, pup cannibalization). Hearing loss belongs to the Ahl-corrected derivative, not to this strain. Neuron loss has not been measured on this strain and must not be attached to it.

**MMRRC:034840-JAX (B6;SJL mixed).** A curator may attach to this strain specifically: amyloid deposition from 2 months; gliosis from 2 months; intraneuronal Abeta-42 from 1.5 months; loss of layer 5 pyramidal and subiculum neurons; decreased synaptophysin, syntaxin and PSD-95; abnormal retina, RPE, Bruch membrane and retinal pigmentation morphology; impaired spatial learning and contextual and cued conditioning; reduced 18F-FDG uptake at 13 months in males. Every visual, spatial and startle readout on this strain carries an unresolved rd1 confound unless the paper states it genotyped for it, and the retinal phenotypes should be flagged as such.

**Claims that belong to the genotype rather than to either strain.** Everything from the 30% of full texts that name no background; everything from the laboratory mixed colonies recorded as `involves: C57BL/6 * SJL` and its variants; and the CAA absence from [PMID: 24828504](https://pubmed.ncbi.nlm.nih.gov/24828504/).

### 9.6 The single most important thing a curator would get wrong

That the background changes how much and how fast while leaving what the transgene makes unchanged. A curator who reads "5XFAD" and assumes background does not matter will attach a magnitude, an onset age and a cognitive severity to the genotype, when those three are the properties that demonstrably move with the background, and will do it on the strength of papers that, three times in ten, do not say which background they used. The specific trap is that the transgene is identical and its expression is identical across backgrounds, so there is no transgene-level warning sign. The divergence appears only below the expression node, in the amyloid level and in cognition, and it appears twice rather than once.

---

## Limitations and knowledge gaps

<i class="fa-triangle-exclamation"></i> **The corpus files named in the brief do not exist in this job.** The paper set was rebuilt from live PubMed and PMC queries within a two-iteration budget. It is smaller than the 10,746-paper harvest and selected toward open-access full texts with methods sections, which biases the placement statistics upward.

<i class="fa-triangle-exclamation"></i> **Two papers used for negatives could not have their abstracts retrieved** through the search tool ([PMID: 36458522](https://pubmed.ncbi.nlm.nih.gov/36458522/) and [PMID: 30315100](https://pubmed.ncbi.nlm.nih.gov/30315100/)), so their quotes come from PMC full text.

<i class="fa-triangle-exclamation"></i> **The PMC record for the originating publication returned a stub** rather than full text, so quantitative detail from [PMID: 17021169](https://pubmed.ncbi.nlm.nih.gov/17021169/) is taken from the abstract and from MGI annotations. The five substitutions' codon positions, the embryo background the array was injected into, and the copy number are not reported here because I did not read them.

<i class="fa-triangle-exclamation"></i> **MGI was not queried directly.** The MGI genotype identifiers and Mammalian Phenotype labels are quoted from the brief's harvest summary, and MP identifiers were not looked up. The MMRRC catalogue pages were not fetched; catalogue claims are quoted as the brief states them and are labelled as records throughout.

<i class="fa-circle-question"></i> **Gaps in the literature itself**, each searched for and found empty: the transgene integration site and copy number; any test of *Trem2* S148E in a 5XFAD carrier; any head-to-head comparison of the two distributed strains; site-specific soluble tau phosphorylation measured on a stated background without a tau transgene; and any readout at the Vessel Wall Fragility node in any strain.

<i class="fa-triangle-exclamation"></i> **The AD-BXD result rests on one study.** It is the strongest design available, but a single laboratory, a single ELISA and a strain effect of p = 0.01 against an age effect of p < 0.001 is a result that would benefit from replication before a curator treats the size of the background effect as settled.

---

## Proposed follow-up

<i class="fa-flask"></i> **The experiment that would settle this.** One study, one laboratory, one antibody panel, one quantification method. Hemizygous carriers of MMRRC:034848-JAX and MMRRC:034840-JAX with matched transmission direction, at 2, 4, 6 and 12 months, both sexes, non-carrier littermates as controls. Measure soluble and insoluble Abeta-42 and Abeta-40 by ELISA, the Abeta42/40 ratio, plaque burden by stereology, and microglial coverage. Genotype every animal for *Pde6b* rd1, *Cdh23* Ahl and *Trem2* S148E. That design settles the MMRRC "not as robust" claim, locates the difference in the cascade, and tests the one named candidate variant, and no part of it has been done.

<i class="fa-dna"></i> **Measure transgene expression on the B6;SJL strain.** The AD-BXD result licenses downstream differences to be read as mechanism only within that panel. Aligning RNA-seq reads to the mutated human *APP* and *PSEN1* sequences in MMRRC:034840-JAX would extend or withdraw that licence for the distributed pair.

<i class="fa-vial"></i> **Fill the tau row.** Site-specific soluble tau phosphorylation on both distributed strains at matched ages, reported separately from any tangle claim. The row is currently `?` for every placed strain, which leaves a gap in the middle of the cascade.

<i class="fa-microscope"></i> **Count neurons on the congenic.** Stereology of layer 5 pyramidal and subiculum neurons on MMRRC:034848-JAX at the ages used in [PMID: 17021169](https://pubmed.ncbi.nlm.nih.gov/17021169/). Until this is done, the Neuronal Loss and Cortical Atrophy node belongs to one background.

<i class="fa-arrow-right"></i> **A curation rule for the MMRRC records.** Attach a phenotype to a stock number only where the methods sentence naming that stock number is internally consistent, and record the transmission direction and zygosity alongside the phenotype. The 2-fold parent-of-origin effect and the months-scale dosage effect are both larger than the demonstrated background effect, so a phenotype recorded without them is not reproducible from the record.


## Artifacts

- [OpenScientist final report](5xfad_genotype-deep-research-openscientist_artifacts/final_report.html)
- [OpenScientist final report](5xfad_genotype-deep-research-openscientist_artifacts/final_report.pdf)
- [OpenScientist provenance](5xfad_genotype-deep-research-openscientist_artifacts/provenance.json)
- [OpenScientist ft](5xfad_genotype-deep-research-openscientist_artifacts/provenance_ft.json)
- [OpenScientist plot 1](5xfad_genotype-deep-research-openscientist_artifacts/provenance_plot_1.json)
![OpenScientist plot 1](5xfad_genotype-deep-research-openscientist_artifacts/provenance_plot_1.png)
- [OpenScientist plot 2](5xfad_genotype-deep-research-openscientist_artifacts/provenance_plot_2.json)
![OpenScientist plot 2](5xfad_genotype-deep-research-openscientist_artifacts/provenance_plot_2.png)
- [OpenScientist plot 3](5xfad_genotype-deep-research-openscientist_artifacts/provenance_plot_3.json)
![OpenScientist plot 3](5xfad_genotype-deep-research-openscientist_artifacts/provenance_plot_3.png)
- [OpenScientist recs](5xfad_genotype-deep-research-openscientist_artifacts/provenance_recs.json)
- [OpenScientist survey2](5xfad_genotype-deep-research-openscientist_artifacts/provenance_survey2.json)

## Reference Validation

Checked with `linkml-reference-validator` 0.10.0.

| Outcome | Count |
| --- | --- |
| References checked | 37 |
| Resolved | 37 |
| Unresolved (possible confabulation) | 0 |
| Unverifiable | 0 |
| Quoted claims checked | 2 |
| Quoted claims found in source | 0 |
| Quoted claims **not** found in source | 2 |
| References weighed for topical relevance | 37 |
| On topic | 4 |
| Off topic | 0 |

### Quotes not found in the cited source

Searched the abstract, any retrieved full text, and the title. A quote drawn from a part of the paper that was not retrieved will appear here too, so check before treating one as invented:

Every one of these was searched against an abstract alone, with no full text retrieved - marked *abstract only* below. Where full text can be fetched, re-running with it will settle them; where the source publishes only a summary to PubMed, as GeneReviews chapters do, it will not, and the quote has to be checked by hand against the chapter itself.

- `PMID:30353643` *(abstract only)*: "Mice were genotyped to exclude the retinal degeneration alleles Pde6b rd1, Pde6brd8, Agouti, Tyr and Oca2."
  - closest text in source: "As well as genotype, we examined sex differences and the effects of retinal degeneration (rd)"
- `PMID:34654824` *(abstract only)*: "we show a sex difference with female mice developing pathology prior to male mice; this is explained by increased expression of the Thy1 promoter used to drive the transgenes in this model which has an estrogen response element ... resulting in generation of higher levels of Aβ"
  - closest text in source: "Here we conducted a detailed phenotypic characterization of the 5xFAD model on a congenic C57BL/6 J strain background, across its lifespan - including a seldomly analyzed 18-month old time point to provide temporally correlated phenotyping of this model and a template for characterization of new models of LOAD as they are generated"

## Term Validation

Checked with `linkml-term-validator` 0.4.5, through the `ols:` adapter.

| Outcome | Count |
| --- | --- |
| Terms checked | 29 |
| Resolved | 1 |
| Unresolved (possible confabulation) | 0 |
| Obsolete | 0 |
| Unverifiable | 26 |
| Not in the configured ontologies | 2 |

### Terms from ontologies the report was not asked to use

The report was asked for terms from a fixed set of ontologies, and these come from others, so they were not looked up. Nothing here is evidence of fabrication; it does mean the report reached outside the ontologies it was given:

- `IMSR_JAX:006554` (1 mention)
- `IMSR_JAX:008730` (1 mention)

1 of 29 terms resolved to a current term; the rest could not be looked up either way.