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
