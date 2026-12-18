# games

The user's own games, `lex00/*`, one folder per game. Text only. ROMs and anything lifted from them never enter this repo. Every commit passes the ROM-blocking hook and the scan, hosted CI repeats the scan, and anything touching a ROM runs on the runner on the user's machine.

## Themes

A game's folder holds how the game plays, not how it looks. The original art and sound are lifted from your own ROM when you play. A new look is a theme, and each theme is its own package in its own repo. Each game lists its themes in `GAME/themes/README.md`; Donkey Kong's is `donkey-kong/themes/README.md`, which points to Turnips (https://github.com/lex00/turnips).

## Working here

Agents work in a worktree of this repo and land a change as a commit. Full steps are in the tool repo: `gameprinter/docs/workers.md` and `gameprinter/docs/landing.md`.

```text
git worktree add ../wt-game -b task/my-fix
cd ../wt-game
eval "$($GP_HOME/bin/gp worker env NAME --shell)"
# change the game, then
just check
git commit -am "Donkey Kong: ..."
cd donkey-kong && just screens main
```

`just screens` is the play check after a commit (`gp clip check`): it measures the clips the change can move against the game's scoreboard, plays the looks the owner approved again, and fails when a clip's screen fell or a locked look moved. Never push, never use `--no-verify`, and keep ROMs and anything made from them out of this repo.
