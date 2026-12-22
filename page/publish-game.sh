#!/bin/bash
# Publishes a game of this checkout and its themes to the registry, in the
# order that works, saying every blocker before anything is written.
#   page/publish-game.sh GAME                 what is in the way, and what would go
#   page/publish-game.sh GAME --score         build the play files and score every clip
#                                             through them, writing the score record
#   page/publish-game.sh GAME --go            publish what the first form showed
#   page/publish-game.sh GAME --ship          the first form plus what a deploy needs
#   page/publish-game.sh GAME --ship --go     publish, deploy the page, check it live
#
# GAME is a folder of this checkout. Its themes are the folders
# GAME/themes/NAME that hold a package.toml. A version the registry already
# lists is left alone and said.
#
# GP and GP_TOOLS are as for page/release-check.sh (page/tools.sh): the gp
# to run and the gameprinter checkout whose scripts build a game's play
# files. GP_REGISTRY is the registry, git:PATH of a clone of it; default
# the one the game's last publish went to ($GP_HOME/work/published/GAME.json).
#
# The first form writes nothing outside $GP_HOME/work/publish/GAME. It
# checks, and lists every problem it finds before it stops:
#   - the game's folder has no uncommitted change and its commit is on
#     origin's main (the score record is the one for that commit);
#   - each theme passes gp theme look check;
#   - the play files build (the tools' scripts/web/build-page.sh);
#   - gp registry publish --dry-run takes the game and each theme: for an
#     arcade game that is the score record for the model and corpus as they
#     are, every clip exact, scored through the module the package ships
#     (--score makes it; commit it and run this again), and no ROM bytes.
# With --ship it also checks what the page's deploy needs: wrangler logged
# in, and GP_PAGE_POSTHOG_KEY set when the live page records visits
# (page/deploy.sh refuses a page that would stop recording them).
#
# --go publishes the themes, then the game, lists each version (gp
# registry reindex --keep) and waits until the registry's raw address
# lists them. With --ship it then runs page/deploy.sh (the full release
# check, the upload, the preview's check, and the worker's name typed by
# you to go live) and the live page check.
#
# The order is publish, then deploy: the page's release check reads the
# registry as it is published, so a page can only pass with the game it
# will play. When the new game needs the new page (a new gp changed what
# the player reads), the game doesn't play on the live page from the
# publish until the deploy is live; --ship says so before it starts.
#
# Exit codes: 0 done (or, without --go, nothing in the way); 1 something
# is in the way, or a step failed after the publish (said which); 2 usage.
set -uo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$here" || exit 2

game=""; go=0; ship=0; score=0
for a in "$@"; do
  case "$a" in
    --go) go=1 ;;
    --ship) ship=1 ;;
    --score) score=1 ;;
    -*) echo "publish-game: no option $a (--score, --go, --ship)" >&2; exit 2 ;;
    *) [ -z "$game" ] || { echo "publish-game: one game at a time" >&2; exit 2; }; game="${a%/}" ;;
  esac
done
[ -n "$game" ] && [ -f "$game/package.toml" ] || { echo "publish-game: give a game folder of this checkout (one with a package.toml)" >&2; exit 2; }
[ $score = 1 ] && [ $((go + ship)) != 0 ] && { echo "publish-game: --score runs alone" >&2; exit 2; }

. page/tools.sh || exit 2
home="${GP_HOME:-$HOME/.gameprinter}"
work="$home/work/publish/$game"
mkdir -p "$work" || exit 2

fact() { python3 -I -c 'import sys, tomllib; print(tomllib.load(open(sys.argv[1], "rb"))["package"].get(sys.argv[2], ""))' "$1" "$2"; }
name="$(fact "$game/package.toml" name)"
version="$(fact "$game/package.toml" version)"
title="$(fact "$game/package.toml" title)"
[ -n "$name" ] && [ -n "$version" ] && [ -n "$title" ] || { echo "publish-game: $game/package.toml needs [package] name, version and title" >&2; exit 2; }

registry="${GP_REGISTRY:-}"
if [ -z "$registry" ] && [ -f "$home/work/published/$game.json" ]; then
  registry="$(python3 -I -c 'import json, sys; print(json.load(open(sys.argv[1])).get("registry", ""))' "$home/work/published/$game.json")"
fi
case "$registry" in
  git:*) reg_dir="${registry#git:}" ;;
  *) echo "publish-game: give GP_REGISTRY=git:PATH, a clone of the registry (no publish of $game is on record in $home/work/published)" >&2; exit 2 ;;
esac
[ -d "$reg_dir/.git" ] || { echo "publish-game: $reg_dir isn't a git clone" >&2; exit 2; }
listed() { [ -f "$reg_dir/index/$1/$2.toml" ]; }

problems=()
problem() { problems+=("$1"); echo "PROBLEM  $1"; }
step() { echo; echo "== $1"; }

# The play files, built from the game's folder as it is.
build_play() {
  rm -rf "$work/page" "$work/page.play" "$work/page.served.txt"
  GP="$gp" GP_GAMES_DIR="$here" "$tools/scripts/web/build-page.sh" "$here/$game" "$work/page" > "$work/build.log" 2>&1
}

if [ $score = 1 ]; then
  step "the play files"
  build_play || { echo "FAIL: the play files didn't build; see $work/build.log"; exit 1; }
  echo "ok    built ($work/page.play)"
  step "every clip, scored through the module the package ships"
  module=()
  [ -f "$work/page.play/module.wasm" ] && module=(--module "$work/page.play/module.wasm")
  "$gp" corpus score "$game" --run "$game" ${module[@]+"${module[@]}"} --write "$game" 2>&1 | grep -v '^hint' | tee "$work/score.log" | tail -8
  [ "${PIPESTATUS[0]}" = 0 ] || { echo "FAIL: the score didn't finish; see $work/score.log"; exit 1; }
  echo
  echo "Commit $game (its evidence/ record and template.toml) and push it, then: page/publish-game.sh $game"
  exit 0
fi

step "$name $version and its themes"
themes=()
for t in "$game"/themes/*/package.toml; do
  [ -f "$t" ] && themes+=("$(dirname "$t")")
done
to_publish=()
if listed "$name" "$version"; then echo "ok    $name@$version is already in the registry: left alone"
else to_publish+=("game"); echo "new   $name@$version"; fi
for t in ${themes[@]+"${themes[@]}"}; do
  tn="$(fact "$t/package.toml" name)"; tv="$(fact "$t/package.toml" version)"
  if listed "$tn" "$tv"; then echo "ok    $tn@$tv is already in the registry: left alone"
  else to_publish+=("$t"); echo "new   $tn@$tv"; fi
done
if [ ${#to_publish[@]} = 0 ] && [ $ship = 0 ]; then
  echo; echo "Nothing to publish: bump a version in a package.toml first."
  exit 0
fi

step "the checkout"
if [ -n "$(git status --porcelain -- "$game")" ]; then problem "$game has uncommitted changes: commit them (the score record is the one for the commit)"
else echo "ok    $game has no uncommitted change"; fi
git fetch -q origin main 2>/dev/null
if git merge-base --is-ancestor HEAD origin/main 2>/dev/null; then echo "ok    this commit is on origin's main"
else problem "this commit isn't on origin's main: push it"; fi
(cd "$reg_dir" && git fetch -q origin 2>/dev/null; [ -z "$(git status --porcelain)" ] && [ "$(git rev-parse HEAD)" = "$(git rev-parse '@{u}' 2>/dev/null)" ]) \
  && echo "ok    the registry clone is clean and level with its origin ($reg_dir)" \
  || problem "the registry clone $reg_dir has changes or isn't level with its origin: pull it"

stage=""
if [ ${#to_publish[@]} != 0 ]; then
  for t in ${to_publish[@]+"${to_publish[@]}"}; do
    [ "$t" = game ] && continue
    step "$(fact "$t/package.toml" name): gp theme look check"
    if "$gp" theme look check "$t" --game "$game" > "$work/look-$(basename "$t").log" 2>&1; then echo "ok    passed"
    else problem "$(basename "$t") doesn't pass gp theme look check: $(grep -v '^hint' "$work/look-$(basename "$t").log" | tail -1)"; fi
    rm -rf "$work/stage-$(basename "$t")"
    mkdir -p "$work/stage-$(basename "$t")" && rsync -a --exclude '.*' "$t/" "$work/stage-$(basename "$t")/"
    step "$(fact "$t/package.toml" name): the publish's dry run"
    if "$gp" registry publish "$registry" "$work/stage-$(basename "$t")" --title "$(fact "$t/package.toml" title)" --for "$name" --dry-run > "$work/dry-$(basename "$t").log" 2>&1; then
      grep -v '^hint' "$work/dry-$(basename "$t").log" | grep '^It would have\|^add ' | head -4
    else problem "$(fact "$t/package.toml" name) is refused: $(grep -v '^hint' "$work/dry-$(basename "$t").log" | tail -1)"; fi
  done
  for t in ${to_publish[@]+"${to_publish[@]}"}; do
    [ "$t" = game ] || continue
    step "$name: the play files"
    if build_play; then
      echo "ok    built ($work/page.play)"
      rm -rf "$work/stages"
      stage="$(. "$tools/scripts/web/publish-game.sh"; stage_package "$here/$game" "$work/page.play" "$work/stages" | tail -1)"
      step "$name: the publish's dry run"
      if [ -d "$stage" ] && "$gp" registry publish "$registry" "$stage" --kind "$(fact "$game/package.toml" kind)" --title "$title" --dry-run > "$work/dry-game.log" 2>&1; then
        grep -v '^hint' "$work/dry-game.log" | grep '^It would have\|^add \|ROM comparison\|clips of its corpus' | cut -c1-240
      else problem "$name is refused: $(grep -v '^hint' "$work/dry-game.log" 2>/dev/null | tail -1) (to score: page/publish-game.sh $game --score)"; fi
    else problem "$game's play files didn't build: see $work/build.log"; fi
  done
fi

if [ $ship = 1 ]; then
  step "what the page's deploy needs"
  worker="$(python3 -I -c 'import sys, tomllib; print(tomllib.load(open(sys.argv[1], "rb"))["name"])' page/worker/wrangler.toml 2>/dev/null)"
  address="${GP_PAGE_ADDRESS:-https://${GP_PAGE_WORKER:-$worker}.${GP_PAGE_SUBDOMAIN:-intentius}.workers.dev}"
  if npx --yes wrangler whoami 2>&1 | grep -q "You are logged in"; then echo "ok    wrangler is logged in"
  else problem "wrangler isn't logged in: npx wrangler login"; fi
  if [ "$(curl -s -o /dev/null -w '%{http_code}' "$address/posthog-init.js")" = 200 ]; then
    if [ -n "${GP_PAGE_POSTHOG_KEY:-}" ]; then echo "ok    the live page records visits and GP_PAGE_POSTHOG_KEY is set"
    else problem "the live page records visits and GP_PAGE_POSTHOG_KEY isn't set: export it (deploy.sh refuses a page that would stop recording)"; fi
  else echo "ok    the live page records no visits, so no key is needed"; fi
  made="$(curl -s "$address/page.json" | python3 -I -c 'import json, sys; m = json.load(sys.stdin).get("made_with", {}); print(m.get("version", "?"), m.get("commit", "?"))' 2>/dev/null)"
  echo "note  the live page is gp $made; this deploy builds it with $("$gp" --version) from $tools"
  [ ${#to_publish[@]} != 0 ] && echo "note  from the publish until the deploy is live the page plays the new $name with the old page; when the new game needs the new page it doesn't play there in between"
fi

echo
if [ ${#problems[@]} != 0 ]; then
  echo "${#problems[@]} thing(s) in the way; nothing was published:"
  for p in "${problems[@]}"; do echo "  - $p"; done
  exit 1
fi
if [ $go = 0 ]; then
  echo "Nothing in the way. To do it: page/publish-game.sh $game$([ $ship = 1 ] && echo ' --ship') --go"
  exit 0
fi

# The publish: themes first, so the game's list offers them as it lands.
keep=()
for t in ${to_publish[@]+"${to_publish[@]}"}; do
  [ "$t" = game ] && continue
  tn="$(fact "$t/package.toml" name)"; tv="$(fact "$t/package.toml" version)"
  step "publish $tn@$tv"
  "$gp" registry publish "$registry" "$work/stage-$(basename "$t")" --title "$(fact "$t/package.toml" title)" --for "$name" 2>&1 | grep -v '^hint' | grep '^published\|^Committed\|^error' | cut -c1-240
  [ "${PIPESTATUS[0]}" = 0 ] || { echo "FAIL: $tn@$tv wasn't published; nothing after it was tried"; exit 1; }
  keep+=("$tn@$tv")
done
for t in ${to_publish[@]+"${to_publish[@]}"}; do
  [ "$t" = game ] || continue
  step "publish $name@$version"
  "$gp" registry publish "$registry" "$stage" --kind "$(fact "$game/package.toml" kind)" --title "$title" 2>&1 | grep -v '^hint' | grep '^published\|^Committed\|^error' | cut -c1-240
  [ "${PIPESTATUS[0]}" = 0 ] || { echo "FAIL: $name@$version wasn't published; what went before it is published and not listed"; exit 1; }
  keep+=("$name@$version")
done
page_arg=()
[ -n "${address:-}" ] && page_arg=(--page "$address")
for k in ${keep[@]+"${keep[@]}"}; do
  step "list $k"
  "$gp" registry reindex "$registry" --keep "$k" ${page_arg[@]+"${page_arg[@]}"} 2>&1 | grep -v '^hint' | grep '^listed\|^Committed\|^error' | cut -c1-240
  [ "${PIPESTATUS[0]}" = 0 ] || { echo "FAIL: $k is published and wasn't listed: $gp registry reindex $registry --keep $k"; exit 1; }
done

if [ ${#keep[@]} != 0 ]; then
  step "the registry's raw address lists them"
  origin="$(git -C "$reg_dir" config --get remote.origin.url)"; origin="${origin%.git}"; origin="${origin#https://github.com/}"; origin="${origin#git@github.com:}"
  raw="https://raw.githubusercontent.com/$origin/$(git -C "$reg_dir" rev-parse --abbrev-ref HEAD)/catalog.toml"
  for _ in $(seq 1 40); do
    cat_now="$(curl -s "$raw")"; missing=""
    for k in "${keep[@]}"; do
      echo "$cat_now" | grep -A4 "name = \"${k%@*}\"" | grep -q "latest = \"${k#*@}\"" || missing="$k"
    done
    [ -z "$missing" ] && break
    sleep 15
  done
  if [ -z "$missing" ]; then echo "ok    ${keep[*]}"
  else echo "FAIL: $raw doesn't list $missing yet (ten minutes): published, and the page will take it when it does"; exit 1; fi
  echo
  echo "Public now: ${keep[*]} at https://github.com/$origin"
fi

if [ $ship = 1 ]; then
  step "the page: release check, upload, preview check, then the worker's name typed by you"
  page/deploy.sh || { echo "FAIL: the page wasn't deployed (the publish stands). Fix what it says, then: just page-deploy"; exit 1; }
  step "the live page"
  page/live.sh || { echo "FAIL: the live page check failed (the publish and the deploy stand)"; exit 1; }
fi
echo
echo "Done."
