#!/usr/bin/env bash
# Send one research prompt to a deep-research provider: for one strain (an
# allele on a genetic background, named by its stock number), or for one
# genotype across every strain that carries it.
#
# Usage: scripts/run_research.sh <slug> <provider> [extra client args...]
#   e.g. scripts/run_research.sh 032050_foxp3_dtr openscientist
#        scripts/run_research.sh 032050_foxp3_dtr openscientist --param max_iterations=3
#
# Extra arguments go straight to the client, with no `--` separator: the client
# takes an optional positional query, so a bare `--` turns the next argument
# into that query and the run fails with "unexpected extra argument".
#
# Needs deep-research-client, which is on PyPI and is in the "research"
# dependency group here, out of the default install:
#
#   uv sync --group research
#
# and a credential for the provider, as an environment variable:
# OPENSCIENTIST_API_KEY for openscientist, FALCON_API_KEY for falcon, and so on.
# `deep-research-client providers` lists what is available and what each
# unavailable one is missing. Nothing in this repository stores a credential.
#
# A dry run costs nothing and exercises the whole path:
#   ENABLE_MOCK_PROVIDER=true scripts/run_research.sh 032050_foxp3_dtr mock
#
# Set DISMECH_DIR to a dismech checkout to reuse its reference and term caches,
# which are large and already resolve most of the literature these reports cite.
# Without it, the caches here start empty and fill as runs resolve citations.
#
# Output goes to research/ and is committed, which is the point: a report is the
# evidence behind whatever a card later claims, and the prompt beside it is
# exactly what was sent. In a Claude Code on the web session, committing is also
# the only way the report survives the session.
#
# The client's output is teed to <report>.log, because the provider's job ID is
# in it and nowhere else. A job ID is how a run that died locally is looked up
# afterwards:
#   GET https://www.openscientist.io/api/v1/jobs/<id>/status
# It will not always help -- a job the client cancelled on timeout is gone, and
# that is the usual way one dies -- but a job that outlived a dead client can be
# found, and a run nobody can name afterwards cannot be asked about at all.
set -euo pipefail

repo="$(cd "$(dirname "$0")/.." && pwd)"

# NCBI_EMAIL and NCBI_API_KEY, if you keep them in a local .env. The file is
# gitignored on purpose: a contact address belongs in the environment of whoever
# runs this, not in a repository that may be pushed to a public org.
if [ -f "$repo/.env" ]; then
    set -a
    # shellcheck disable=SC1091
    . "$repo/.env"
    set +a
fi

if [ "$#" -lt 2 ]; then
    sed -n '2,30p' "$0" >&2
    exit 2
fi
slug="$1"; provider="$2"; shift 2

# strainmech renders the prompt. Prefer the local venv, fall back to whatever is
# on PATH, so a fresh clone with `uv sync` works unchanged.
if [ -x "$repo/.venv/bin/strainmech" ]; then
    strainmech="$repo/.venv/bin/strainmech"
elif command -v strainmech >/dev/null 2>&1; then
    strainmech="strainmech"
else
    echo "strainmech not found: run 'uv sync --group research' first" >&2
    exit 1
fi

if command -v deep-research-client >/dev/null 2>&1; then
    client=(deep-research-client)
elif [ -x "$repo/.venv/bin/deep-research-client" ]; then
    client=("$repo/.venv/bin/deep-research-client")
else
    echo "deep-research-client not found: run 'uv sync --group research' first" >&2
    exit 1
fi

out_dir="$repo/research"
mkdir -p "$out_dir"
rendered="$out_dir/$slug.prompt.md"
report="$out_dir/$slug-deep-research-$provider.md"

# Its own cache directories, not this repository's references_cache/. That
# directory is what `strainmech validate` checks every quote in every card
# against, and the client's validator writes its own record format; letting it
# rewrite entries there would corrupt the thing the cards are verified with.
ref_cache="${DISMECH_DIR:+$DISMECH_DIR/references_cache}"
term_cache="${DISMECH_DIR:+$DISMECH_DIR/terms_cache}"
ref_cache="${ref_cache:-$repo/.cache/dr_references}"
term_cache="${term_cache:-$repo/.cache/dr_terms}"
mkdir -p "$ref_cache" "$term_cache"

# NCBI asks automated clients for a contact address and throttles traffic that
# gives none. Reference validation resolves every PMID the report cites.
email_args=()
if [ -n "${NCBI_EMAIL:-}" ]; then
    email_args=(--validation-email "$NCBI_EMAIL")
else
    echo "note: NCBI_EMAIL is unset, so reference validation will go out anonymously" >&2
fi

# The longest wait the provider allows, unless one is passed. The client cancels
# the provider's job when its own timeout expires and a cancelled job cannot be
# recovered: the first Foxp3-DTR run died at the 3600s default having finished 1
# of 3 iterations, with no partial report. Two completed runs of this template
# took 54 and 99 minutes, so that default was inside the range of normal and
# surviving it was luck.
#
# 7200 is not a round number chosen for comfort, it is OpenScientist's own
# ceiling: its `timeout` parameter is bounded Ge(60), Le(7200), so asking for
# three hours is refused outright. That leaves about twenty minutes of headroom
# over the longest run seen, and it means the wait is not the lever when a run
# is too slow -- `--param max_iterations=2` is.
timeout_args=()
case " $* " in
    *" --timeout "*) ;;
    *) timeout_args=(--timeout "${DR_TIMEOUT:-7200}") ;;
esac

"$strainmech" prompt "$slug" > "$rendered"
echo "prompt  -> $rendered"
echo "report  -> $report"
echo "caches  -> $ref_cache, $term_cache"
echo "log     -> $report.log"
[ "${#timeout_args[@]}" -gt 0 ] && echo "timeout -> ${timeout_args[1]}s"

# The ontology config is this repository's: a report about a mouse needs MP,
# which dismech's own config does not list, and the stock registries have to be
# named or every report comes back flagged over its own stock number. See
# conf/dr_ontologies.yaml.
"${client[@]}" research \
    --template "$rendered" \
    --provider "$provider" \
    --output "$report" \
    --separate-citations "$report.citations.md" \
    --validate-references \
    --validation-cache-dir "$ref_cache" \
    --validation-trust-cache \
    "${email_args[@]}" \
    --ontology-config "$repo/conf/dr_ontologies.yaml" \
    --term-cache-dir "$term_cache" \
    "${timeout_args[@]}" \
    "$@" 2>&1 | tee "$report.log"
