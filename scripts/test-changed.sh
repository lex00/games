#!/bin/bash
# Self-test for scripts/changed-packages.sh, which picks the packages `just
# check-all` and the workflow run, in a throwaway repo of made-up packages.
# A shim stands in for gp and answers what the case tells it to, so these
# cases test what the script does with gp's answer and when it doesn't ask.
# gp's own rule (which file is which package's, changed.toml) is tested in
# gameprinter (crates/gp-cli, package::changed); the last cases run the same
# repo through a real gp when this machine has one, and say so when not.
set -euo pipefail

script="$(cd "$(dirname "$0")" && pwd)/changed-packages.sh"
# A real gp, found the way the commit hook finds one, before GP_HOME moves.
real="${GP:-}"
[ -n "$real" ] || real="${GP_HOME:-$HOME/.gameprinter}/bin/gp"
[ -x "$real" ] || real="$(command -v gp || true)"

repo="$(mktemp -d)"
data="$(mktemp -d)"
trap 'rm -rf "$repo" "$data"' EXIT
export GP_HOME="$data/home"
unset CHECK_ALL

# The shim: `since` and `since-pass` hold its answers, `fail` makes it a gp
# with no `package changed`, and `asked` keeps what it was asked.
export SHIM="$data/shim"
mkdir -p "$SHIM"
cat > "$data/gp-shim" <<'SH'
#!/bin/sh
echo "$*" >> "$SHIM/asked"
[ -f "$SHIM/fail" ] && { echo "unknown subcommand" >&2; exit 2; }
case " $* " in
  *" --since-pass "*) cat "$SHIM/since-pass" 2>/dev/null ;;
  *" --since "*) cat "$SHIM/since" 2>/dev/null ;;
esac
exit 0
SH
chmod +x "$data/gp-shim"
answers() { # SINCE [SINCE-PASS]: the shim's next answers, a package a word
  rm -f "$SHIM"/*
  printf '%s' "$1" | tr ' ' '\n' > "$SHIM/since"
  printf '%s' "${2-}" | tr ' ' '\n' > "$SHIM/since-pass"
}

cd "$repo"
git init -q -b main
git config user.email test@example.invalid
git config user.name "changed test"
mkdir -p one/themes/t one/ext two
printf '[package]\nname = "x/one"\n' > one/package.toml
printf '[package]\nname = "x/t"\n' > one/themes/t/package.toml
printf '[package]\nname = "x/two"\n' > two/package.toml
echo "fn hook() {}" > one/ext/hook.rs
echo "check:" > justfile
echo "words" > README.md
printf 'every = ["justfile", "changed.toml"]\nnone = ["README.md"]\n' > changed.toml
git add -A
git commit -q -m "three packages"
all="one one/themes/t two"

failures=0
expect() { # LABEL WANT ARGS...: the packages the script prints, on one line
  local label="$1" want="$2" got
  shift 2
  if got="$("$script" "$@" 2> "$data/said" | tr '\n' ' ')"; then got="${got% }"; else got="(exit $?)"; fi
  if [ "$got" = "$want" ]; then
    echo "ok    $label (${got:-none})"
  else
    echo "FAIL  $label: wanted '${want:-none}', got '${got:-none}'; it said: $(cat "$data/said")"
    failures=$((failures + 1))
  fi
}
commit() { # FILE: a commit off main that changes it
  git checkout -q --detach main
  mkdir -p "$(dirname "$1")"
  echo "a change" >> "$1"
  git add -A
  git commit -q -m "change $1"
}

export GP="$data/gp-shim"
commit one/notes.txt
answers "one"
expect "one game changed runs one" "one"
grep -q -- "--since $(git rev-parse main)" "$SHIM/asked" \
  || { echo "FAIL  with no base, gp is asked since where HEAD left main: $(cat "$SHIM/asked")"; failures=$((failures + 1)); }
answers "$all"
expect "a global path, for which gp answers every package, runs all" "$all"
answers ""
expect "nothing changed runs none and passes" ""
answers "one gone-game"
expect "a package gp names that is gone isn't run" "one"
answers ""
expect "an unreadable base runs all (a first push's zeros)" "$all" 0000000000000000000000000000000000000000
expect "an unreadable base runs all (no such commit)" "$all" no-such-commit
[ ! -s "$SHIM/asked" ] || { echo "FAIL  an unreadable base isn't handed to gp: $(cat "$SHIM/asked")"; failures=$((failures + 1)); }
git branch -q -m main trunk
expect "no main to compare with runs all" "$all"
git branch -q -m trunk main
expect "all runs all, whatever changed" "$all" all
CHECK_ALL=all expect "CHECK_ALL=all runs all" "$all"
expect "all with --module runs every package with hook code" "one" --module all
touch "$SHIM/fail"
expect "a gp that can't say which changed runs all" "$all"
answers "one two" "two"
expect "a changed package that passed as it is now isn't run again" "two" --since-pass check-all
answers "one two" ""
expect "with every changed package passed, none runs" "" --since-pass check-all
echo "not committed" > two/draft.txt
answers "" "two"
expect "uncommitted changes run all" "$all"
expect "uncommitted changes with passes run what hasn't passed as it is" "two" --since-pass check-all
rm two/draft.txt

# The same repo through a real gp, which reads changed.toml itself.
if [ -n "$real" ] && [ -x "$real" ] && "$real" package changed --help > /dev/null 2>&1; then
  export GP="$real"
  commit one/themes/t/notes.txt
  expect "real gp: a theme's file runs the theme alone" "one/themes/t"
  commit justfile
  expect "real gp: a file changed.toml lists under every runs all" "$all"
  commit README.md
  expect "real gp: a file changed.toml lists under none runs none" ""
  commit unsorted.txt
  expect "real gp: a file changed.toml doesn't sort runs all" "$all"
  commit one/ext/hook.rs
  expect "real gp: --module keeps the package whose hook code changed" "one" --module
  commit two/notes.txt
  expect "real gp: --module with no hook code changed runs none" "" --module
  expect "real gp: an unreadable base runs all" "$all" no-such-commit
else
  echo "skip  the real gp cases: no gp with 'package changed' on this machine (GP, \$GP_HOME/bin/gp or PATH)"
fi

[ "$failures" -eq 0 ] || { echo "$failures changed-packages checks failed"; exit 1; }
echo "changed-packages self-test: passed"
