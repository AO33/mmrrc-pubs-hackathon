# Tasks for strainmech. Run `just` to list them.
# Stages run in order; each reads what the previous one wrote under data/.

# List the available tasks
default:
    @just --list --unsorted

# Create or update .venv from uv.lock
install:
    uv sync

# Run the tests
test *args:
    uv run pytest {{args}}

# Snapshot the MMRRC catalog records (network: mmrrc.org)
catalog:
    uv run strainmech catalog

# Build the literature corpus (network: NCBI, MGI; slow)
harvest *models:
    uv run strainmech harvest {{models}}

# Corpus statistics
stats *models:
    uv run strainmech stats {{models}}

# MMRRC and MGI phenotype annotations as parquet (network: Alliance downloads, NCBI, MP ontology via oaklib)
annotations:
    uv run strainmech annotations

# Evidence pack for curation
pack *models:
    uv run strainmech pack {{models}}

# Check the mechanism cards against cached references and terms
validate *models:
    uv run strainmech validate --offline {{models}}

# Check the mechanism cards, fetching any reference or term not cached
validate-online *models:
    uv run strainmech validate {{models}}

# Export cards as dismech animal_models blocks
export *models:
    uv run strainmech export {{models}}

# Render reports/index.html
render:
    uv run strainmech render

# Open the rendered report in a browser
open: render
    python3 -m webbrowser reports/index.html

# Everything that runs offline: tests, card validation, report
check: test validate render
