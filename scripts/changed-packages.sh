#!/bin/bash
# The package folders a check has to run in, one a line: what `just
# check-all` and the workflow (.github/workflows/check.yml) test. gp decides
# which changed (gp package changed; gameprinter's docs/packages.md, "Which
# packages changed"), by the same rule the commit hook asks with --staged,
# and changed.toml sorts the files outside every package.
#
#   changed-packages.sh [--since-pass NAME] [--module] [BASE|all]
#
# BASE is a commit: the packages that differ between it and HEAD. With none
# it is where HEAD left origin/main (main, with no origin/main), so commits
# not pushed yet count on main too. `all`, or CHECK_ALL=all, is every
# package.
# --since-pass NAME leaves out a package that passed NAME as it is now
# (`gp package passed NAME DIR` records one).
# --module keeps only the packages whose hook code (ext/) changed.
#
# When in doubt, every package, with the reason on stderr: a BASE that is no
# commit here (a first push's zeros, a history not fetched), no main to
# compare with, a gp that can't say. Uncommitted changes are in no commit,
# so with them BASE is not asked: every package, less the ones --since-pass
# says passed as they are now. Nothing changed prints nothing and exits 0.
set -euo pipefail

pass="" module=0 base=""
while [ $# -gt 0 ]; do
  case "$1" in
    --since-pass) pass="${2:?--since-pass needs a name}"; shift 2 ;;
    --module) module=1; shift ;;
    -*) echo "changed-packages: unknown option $1 (see the top of $0)" >&2; exit 2 ;;
    *) base="$1"; shift ;;
  esac
done

root="$(git rev-parse --show-toplevel)"
cd "$root"
gp="${GP:-gp}"
say() { echo "changed-packages: $*" >&2; }

# Every package folder; with --module, those with hook code.
every_package() {
  git ls-files -- 'package.toml' '*/package.toml' | while IFS= read -r p; do
    d="$(dirname "$p")"
    if [ "$module" = 1 ] && [ -z "$(git ls-files -- "$d/ext/" | head -1)" ]; then continue; fi
    printf '%s\n' "$d"
  done
}
# gp's answer, less its lines for a package that is gone.
ask() {
  local out line
  out="$("$gp" package changed --root "$root" "$@")" || return 1
  while IFS= read -r line; do
    if [ -n "$line" ] && [ -f "$line/package.toml" ]; then printf '%s\n' "$line"; fi
  done <<< "$out"
}
flags=()
[ "$module" = 1 ] && flags+=(--module)

if [ "$base" = all ] || [ "${CHECK_ALL:-}" = all ]; then
  say "every package: asked for (all)"
  every_package
  exit 0
fi

# The packages BASE..HEAD changes, or the reason they can't be told.
doubt=""
if [ -n "$(git status --porcelain)" ]; then
  doubt="there are uncommitted changes, which no commit holds"
elif [ -z "$base" ]; then
  for ref in origin/main main; do
    if git rev-parse -q --verify "$ref^{commit}" > /dev/null; then
      base="$(git merge-base HEAD "$ref" 2> /dev/null || true)"
      break
    fi
  done
  [ -n "$base" ] || doubt="there is no main here to compare HEAD with"
elif ! git rev-parse -q --verify "$base^{commit}" > /dev/null; then
  doubt="$base is no commit here"
fi
if [ -z "$doubt" ]; then
  if candidates="$(ask --since "$base" ${flags[@]+"${flags[@]}"})"; then
    say "changed since $(git rev-parse --short "$base"): $(printf '%s' "${candidates:-no package}" | tr '\n' ' ')"
  else
    doubt="$gp can't say which changed (gp package changed --since)"
  fi
fi
if [ -n "$doubt" ]; then
  say "every package: $doubt"
  candidates="$(every_package)"
fi

# Less the ones that passed as they are now.
if [ -n "$pass" ] && [ -n "$candidates" ]; then
  if unpassed="$(ask --since-pass "$pass" ${flags[@]+"${flags[@]}"})"; then
    kept="" left=""
    while IFS= read -r d; do
      if printf '%s\n' "$unpassed" | grep -Fqx -- "$d"; then
        kept="${kept:+$kept$'\n'}$d"
      else
        left="${left:+$left, }$d"
      fi
    done <<< "$candidates"
    [ -z "$left" ] || say "not run again, they passed $pass as they are now: $left"
    candidates="$kept"
  else
    say "$gp can't say which passed $pass (gp package changed --since-pass): none is left out"
  fi
fi
[ -z "$candidates" ] || printf '%s\n' "$candidates"
