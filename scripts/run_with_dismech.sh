#!/usr/bin/env bash
# Run a rendered strain prompt through a deep-research provider, using the
# dismech checkout's client.
#
# Usage: scripts/run_with_dismech.sh <slug> <provider> <path-to-dismech> [extra client args...]
#   e.g. scripts/run_with_dismech.sh 032050_foxp3_dtr openscientist ../dismech
#
# This repository has no provider dependency of its own and is not going to grow
# one: deep-research-client, the provider credentials, the reference cache and
# the ontology config all live in dismech, and a second copy of that machinery
# would be a second thing to keep working. So the division is that `strainmech
# prompt` renders and this script hands the rendered file to dismech's wrapper as
# a template with no variables left in it.
#
# What dismech's own `just mmrrc-strain-research` adds over a bare provider call,
# and what this keeps: the report is staged outside research/ until it succeeds,
# every citation is resolved against references_cache, ontology terms are checked
# against conf/dr_ontologies.yaml, and the provider that actually answered is
# reconciled with the one that was asked for.
#
# The run costs real time and real credit. Print the prompt first and read it:
#   strainmech prompt <slug> | less
set -euo pipefail

if [ "$#" -lt 3 ]; then
    sed -n '2,20p' "$0" >&2
    exit 2
fi

slug="$1"; provider="$2"; dismech="$3"; shift 3
repo="$(cd "$(dirname "$0")/.." && pwd)"

if [ ! -x "$dismech/scripts/run_deep_research_client.sh" ]; then
    echo "no dismech client at $dismech/scripts/run_deep_research_client.sh" >&2
    exit 1
fi

out_dir="$repo/research"
mkdir -p "$out_dir"
rendered="$out_dir/$slug.prompt.md"
report="$out_dir/$slug-deep-research-$provider.md"

# Render through the one renderer, so what is sent is what `strainmech prompt`
# shows. It refuses to leave a placeholder behind, so a bad spec stops here.
"$repo/.venv/bin/strainmech" prompt "$slug" > "$rendered"
echo "prompt  -> $rendered"
echo "report  -> $report"

cd "$dismech"
./scripts/run_deep_research_client.sh research \
    --template "$rendered" \
    --provider "$provider" \
    --output "$report" \
    --separate-citations "$report.citations.md" \
    --validate-references \
    --validation-cache-dir references_cache \
    --validation-trust-cache \
    --ontology-config conf/dr_ontologies.yaml \
    --term-cache-dir terms_cache \
    "$@"
