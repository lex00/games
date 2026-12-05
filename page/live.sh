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
# that passed (`just page-release` makes one). The registry is a fresh
# snapshot of the page's source, cloned as this check starts, so it checks
# what is published now. Nothing is uploaded and nothing is written but the
# snapshot and the shots. GP and GP_TOOLS are as for page/release-check.sh (page/tools.sh);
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
# The registry as it is now: a fresh snapshot of the page's source, with the
# release check's made-up second game added (scripts/web/test-registry.sh).
# The release check's own snapshot is from before any publish since, so a
# check after a publish read the version before it (2026-12-05: Tapper
# 0.1.15 published, and this check installed 0.1.14).
registry_folder=()
source_url="$(python3 -I -c 'import json, sys; print(json.load(open(sys.argv[1]))["source"]["url"])' "$page/page.json" 2>/dev/null)"
case "$source_url" in
  https://raw.githubusercontent.com/*/*/*)
    rest="${source_url#https://raw.githubusercontent.com/}"
    source_repo="$(echo "$rest" | cut -d/ -f1-2)"
    source_branch="${rest#*/*/}"
    snapshot="$page.live-registry"
    rm -rf "$snapshot" "$snapshot.any"
    GIT_TERMINAL_PROMPT=0 git clone --quiet --depth 1 --single-branch --branch "$source_branch" "https://github.com/$source_repo.git" "$snapshot" \
      || { echo "live: couldn't clone $source_repo to read the registry as it is now (is the network down?)" >&2; exit 2; }
    echo "live: $source_repo is at commit $(git -C "$snapshot" rev-parse HEAD) on $source_branch; the check reads this copy ($snapshot)"
    games_dir="${GP_GAMES_DIR:-${record_games:-$(cd "$here/.." && pwd)}}"
    game_folder="$(python3 -I -c 'import sys, tomllib; print(tomllib.load(open(sys.argv[1], "rb"))["game"])' "$games_dir/page.toml")" || exit 2
    if any="$("$repo/scripts/web/test-registry.sh" "$snapshot" "$snapshot.any" "$games_dir/$game_folder" "$games_dir" | tail -1)" && [ -d "$any/index/test/made-up" ]; then
      registry_folder=(--registry-folder "$any")
    else
      echo "live: scripts/web/test-registry.sh couldn't add the made-up second game; the sections about it are skipped" >&2
      registry_folder=(--registry-folder "$snapshot")
    fi ;;
  *)
    if [ -d "$page.registry.any" ]; then registry_folder=(--registry-folder "$page.registry.any")
    elif [ -d "$page.registry" ]; then registry_folder=(--registry-folder "$page.registry"); fi ;;
esac
only=()
[ $# -eq 1 ] && only=(--only "$1")

echo "The page check on $address, against $page:"
node "$repo/scripts/web/public/check-page.mjs" --live "$address" --dist "$page" --browser "$browser" --shots "$page.live-shots" ${games[@]+"${games[@]}"} ${registry_folder[@]+"${registry_folder[@]}"} ${only[@]+"${only[@]}"}
