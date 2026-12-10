# Glossary

The words the site and the data use, and what they mean here. The strain types
below are `StrainTypeEnum` in `src/strainmech/schema/strainmech.yaml`; the site's
glossary (How it was built → Glossary) reads its definitions from there.

**Strain.** A gene's allele on one genetic background. Gene, allele and
background together are the natural key: the same allele on another background is
another strain. Each MMRRC strain has one MMRRC number (for example
`MMRRC:034848-JAX`), which is unique for that key and is the strain's identifier
in the schema, and one RRID. The site uses "strain" for this and nothing else; it
avoids "stock" and "cross" except as strain types.

**Strain type.** How the strain's background was made, read from its designation
in MGI/JAX nomenclature (`strain_type` in `config/strains.yaml` and the schema):

| Type | Designation | Meaning |
|---|---|---|
| Inbred | `C57BL/6J-…` | The allele is on an inbred strain, and the designation does not say whether it was made there or moved there. |
| Coisogenic | `FVBN-Tg(…)`, `B6J-Tg(…)` | Made in, and kept on, one inbred strain, so it differs from that strain only at the allele. |
| Congenic | `B6.129S6-…`, `B6.Cg-…` | Moved from a donor onto an inbred background by at least ten generations of backcrossing; a short donor segment around the allele remains. |
| Incipient congenic | as congenic | Backcrossed for fewer than ten generations, so more donor genome remains. |
| Cross | `B6;SJL-…` | Kept on a defined mix of named strains whose genomes still segregate. |
| Stock | `STOCK …` | Kept on a mixed background whose make-up is undefined or too complex to name. |
| Consomic | `B6-Chr1A/J` | One whole chromosome from a donor strain on an inbred background. |
| Recombinant inbred | `BXD32/TyJ` | Inbred from an intercross of two inbred strains. |

**Model.** An allele or allele set under its common name, such as 5XFAD. A model
can be distributed as several strains, and most papers name the model without
saying which strain they used.

**MGI genotype.** The allele pairs on a stated background that MGI attaches
phenotype annotations to. It is matched to a model's strains by its alleles, then
by its background.

**StrainPheno.** This project's literature curation: phenotypes and mechanisms
drafted by an AI agent from abstracts, each quote checked against its source. Not
expert-reviewed.
