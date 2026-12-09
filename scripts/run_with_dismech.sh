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
# and what this keeps: every citation is resolved against dismech's
# references_cache, and ontology terms are checked. Two things it does that this
# does not, because neither applies to a prompt rendered outside dismech: it
# stamps the template version into the report, and it reconciles the provider
# that answered with the one that was asked for, which matters only when a
# fallback provider is configured. No fallback is passed here, so a different
# provider cannot quietly answer.
#
# The ontology config is this repository's, not dismech's: dismech curates human
# disease and lists HP, while a report about a mouse needs MP, and the stock and
# allele registries have to be named or every report is flagged for review over
# its own stock number. See conf/dr_ontologies.yaml.
#
# A dry run costs nothing and exercises all of it:
#   ENABLE_MOCK_PROVIDER=true scripts/run_with_dismech.sh <slug> mock ../dismech
#
# The run costs real time and real credit. Print the prompt first and read it:
#   strainmech prompt <slug> | less
set -euo pipefail

# NCBI_EMAIL and NCBI_API_KEY, if you keep them in a local .env. The file is
# gitignored on purpose: a contact address belongs in the environment of whoever
# is running this, not in a repository that may be pushed to a public org.
if [ -f "$(dirname "$0")/../.env" ]; then
    set -a
    # shellcheck disable=SC1091
    . "$(dirname "$0")/../.env"
    set +a
fi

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

# NCBI asks automated clients for a contact address and throttles traffic that
# gives none. Reference validation resolves every PMID in the report, so this is
# not a trivial number of requests.
email_args=()
if [ -n "${NCBI_EMAIL:-}" ]; then
    email_args=(--validation-email "$NCBI_EMAIL")
else
    echo "note: NCBI_EMAIL is unset, so reference validation will go out anonymously" >&2
fi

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
    "${email_args[@]}" \
    --ontology-config "$repo/conf/dr_ontologies.yaml" \
    --term-cache-dir terms_cache \
    "$@"
