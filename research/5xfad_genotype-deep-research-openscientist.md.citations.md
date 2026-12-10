# Citations for Research Query

**Query:** # MMRRC Genotype Phenotype Research Template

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
**Provider:** openscientist
**Generated:** 2026-12-10T16:49:48.380852

1. PMID:30595332
2. PMID:25697701
3. PMID:36458522
4. PMID:40537856
5. PMID:39837326
6. PMID:30353643
7. PMID:40939858
8. PMID:24828504
9. PMID:24801216
10. PMID:40494894
11. PMID:24709310
12. PMID:41932564
13. PMID:30315100
14. PMID:34654824
15. PMID:39266475
16. PMID:17021169
17. PMID:21356380
18. PMID:24076100
19. PMID:24725413
20. PMID:28806762
21. PMID:41093842
22. PMID:40742807
23. PMID:41408378
24. PMID:23316765
25. PMID:24655396
26. PMID:23747045
27. PMID:21148560
28. PMID:40843775
29. PMID:29391027
30. PMID:41109213
31. PMID:34801055
32. PMID:42073986
33. PMID:40361247