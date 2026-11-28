#!/usr/bin/env bash
# The page check on the live address: check-page.mjs --live, as the deploy
# runs it on a version's preview address, against what the address serves
# now. A game's publish changes what the live page plays with no deploy, so
# this is the check to run after one (gameprinter issue 61).
#
#   page/live.sh [ONLY]
#
# ONLY is a regex of the check's sections (`arcade` runs the arcade game's,
# in under a minute); with none every section runs, about nine minutes.
# The page's files the check compares with are the newest release check's
# that passed (`just page-release` makes one), and the registry is that
# check's snapshot of it. Nothing is uploaded and nothing is written but the
# shots. GP and GP_TOOLS are as for page/release-check.sh (page/tools.sh);
# GP_PAGE_WORKER, GP_PAGE_SUBDOMAIN and GP_PAGE_ADDRESS as for page/deploy.sh.
set -uo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
[ $# -le 1 ] || { echo "usage: page/live.sh [ONLY]" >&2; exit 2; }
toml_name="$(sed -n 's/^name = "\(.*\)"$/\1/p' "$here/worker/wrangler.toml")"
project="${GP_PAGE_WORKER:-$toml_name}"
subdomain="${GP_PAGE_SUBDOMAIN:-intentius}"
address="${GP_PAGE_ADDRESS:-https://$project.$subdomain.workers.dev}"
address="${address%/}"
[[ "$address" =~ ^https://[^/?#[:space:]]+(/[^?#[:space:]]*)?$ ]] || { echo "live: the address must be https://HOST, not $address" >&2; exit 2; }

home="${GP_HOME:-$HOME/.gameprinter}"
passed="$home/work/page-release/passed"
record="$(ls -t "$passed" 2>/dev/null | head -n 1)"
[ -n "$record" ] || { echo "live: no release check has passed here (records are in $passed); run just page-release first" >&2; exit 2; }
page="$(sed -n 's/^bundle //p' "$passed/$record")"
[ -d "$page" ] || { echo "live: the newest passed release check's folder is gone ($page); run just page-release again" >&2; exit 2; }
record_games="$(sed -n 's/^games //p' "$passed/$record")"

. "$here/tools.sh" || exit 2
repo="$tools"
browser="$("$repo/scripts/inspector/fetch-browser.sh" "$home")" || { echo "live: no headless browser" >&2; exit 2; }
if [ -z "${PLAYWRIGHT_FROM:-}" ] && [ ! -d "$repo/scripts/web/node_modules/playwright-core" ]; then
  npm ci --prefix "$repo/scripts/web" --silent --no-audit --no-fund || exit 2
fi
games=()
if [ -n "${GP_GAMES_DIR:-}" ]; then games=(--games "$GP_GAMES_DIR")
elif [ -n "$record_games" ]; then games=(--games "$record_games"); fi
registry_folder=()
if [ -d "$page.registry.any" ]; then registry_folder=(--registry-folder "$page.registry.any")
elif [ -d "$page.registry" ]; then registry_folder=(--registry-folder "$page.registry"); fi
only=()
[ $# -eq 1 ] && only=(--only "$1")

echo "The page check on $address, against $page:"
node "$repo/scripts/web/public/check-page.mjs" --live "$address" --dist "$page" --browser "$browser" --shots "$page.live-shots" ${games[@]+"${games[@]}"} ${registry_folder[@]+"${registry_folder[@]}"} ${only[@]+"${only[@]}"}
