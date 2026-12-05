# Last Call: how its pictures were made

This folder is the source of the Last Call theme (`../last-call/`): the scripts that cut, fitted and drew its pictures, the words sent to the image models, and the images that came back. It is beside the theme and not inside it, because `gp registry publish` puts every file of the theme's folder in the package.

Nothing here is from the ROM. A picture of the original game is never kept here; the last section says how to make each one again from your own ROM.

## What is here

| Path | What it is |
|---|---|
| `runway/*.py` | 68 scripts, as they were run from 2026-11-16 to 2026-11-25. Each starts with what it does and how it is called |
| `runway/prompts/` | The words of each call to an image model, one file per picture |
| `runway/samples/` | The 82 images the calls gave back. The scripts cut the theme's pictures from these, and a new call would not give the same image, so they are kept |
| `runway/refs/` | Nine pictures of our own sent along with a prompt as a reference (an earlier result, or one of the theme's pictures) |
| `runway/spend.jsonl` | Each call: its name, model, credits and task id |
| `runway/gen16.sh` | The twelve paintings' calls in a row |
| `runway/po-moments.toml` | The play the theme's shots are taken from: power-on, then the presses of a run through the levels (`gp theme look play --moments`) |
| `pose-run/` | The pose editor's run for the characters, and the truth for every approved pose and every keep decision: gp's ladder, catalogue, recipe check and pose editor read the records here, and gp's home (`$GP_HOME/work/theme-runs/tapper/last-call`) is working space that gp makes from this folder when it is missing. It holds `poses/CELL.toml` (each pose's words, model, refs, the picked picture's sha256, whether it is approved, its approved recipe and any keep decision), `poses/CELL.candidates.jsonl` (the pictures made for the cell, with their words and credits), `kept/SHA.png` (the picked pictures, the look references and other candidates kept), `refs/` (four pictures of the theme's own that poses send), `free/` (the breaking glass as it came back), `prompts/` (the shared layers of the poses' words and their history), `ledger.jsonl` (every paid call), `plan.json`, `sheets/sheets.json` (the sheets' plan) and `style/last-call.toml` (the style card). A record changes here only through gp: an approval's landing, or `gp theme pose keep`, `gp theme pose recipe-fill` and `gp theme pose land` with `--write`, each of which leaves a patch for the model gate; nothing is copied by hand. `gp theme pose drift tapper last-call` says what differs between this folder and the home, and read no difference on 2026-12-03. A candidate made for a pose that is not approved again stays in the home until it is. Never here, as they show the original's pictures or its shape: each pose's `orig` and outline, each cell's `original.png`, `pieces/`, `requests/` and the sheets' images (see the table of the original's pictures below) |
| `ISSUES.md` | The owner's reports on the theme, each with its status and how it was checked |

`../last-call/theme/made-from.txt` says, for each picture of the theme, where it came from.

## The scripts are not a build

They were written one at a time during the work and each was run once or a few times, by hand, in the order the work went. No script runs them all. They are kept so that a picture can be made again or changed the way it was first made.

They fall into four kinds:

- Calls to the image models: `gen.py`, `gen16.sh`. The key is read from `RUNWAY_API_KEY`.
- Cutting a returned image into the theme's pictures: `build.py`, `objects.py`, `object16.py`, `font16.py`, `paintings16.py`, `paintings_front.py`, `craft.py`, `disc.py`, `ohno.py`, `refit_bay.py`, `spacebar.py`, `title.py`, `pour.py`, `pull.py`.
- Drawing a piece by rule, with no image model: `bar.py`, `pbar.py`, `bleachers.py`, `hood.py`, `hull.py`, `door.py`, `keg.py`, `lamp.py`, `neon.py`, `pulse.py`, `tap16.py`, `clear_mugs.py`, `drinkmug.py`, `heldmug.py`, `port.py`, `portfront.py`, `posters.py`, `tunnel_lamps.py`, `leftovers.py`, and the ones that write rules into `art.txt` (`wire_*.py`, `under.py`, `ride.py`, `behind.py`, `centre_sign.py`, `barends.py`, `bays.py`, `housekeep.py`).
- Looking at the game to measure it: where a clip draws a picture and what is near it (`find_codes.py`, `codes_over.py`, `near.py`, `near_code.py`, `who.py`, `legs.py`, `runs.py`, `pours.py`, `drink_timing.py`), a room's tiles (`pads.py`, `tunnel_ids.py`, `cycles.py`), and shots laid side by side (`strip.py`, `mkmoments.py`, `find_loud.py`, `probe_fill.py`, `preview_space.py`, `drinkers.py`, `cell_text.py`, `shared_part.py`).

## Paths the scripts expect

They were run from `~/.gameprinter/work/themes/tapper-pixel/`, as `python3 runway/NAME.py`, on a copy of the theme at `~/.gameprinter/work/themes/tapper-pixel/repo/theme`. Some name those places in full, and some read:

- the theme kit's local part, `~/.gameprinter/work/theme-kits/tapper/` (`gp theme kit`, `gp theme look sheet --game tapper`)
- the lifted pictures, `~/.gameprinter/work/assets/tapper@tapper/`
- a clip's sprite list (`SPRITES_JSONL` in a script's usage)
- the ROM itself (`cycles.py` only, for timing)

To run one, put this folder's `runway/` at that place or change the path at the script's top.

## A new character

The skill `character-poses` (gameprinter) makes a character's poses and lands them. A guest of the saloons needs one more thing before his commit: the beer in his glass while he drinks. The board draws a guest's beer as bands (`sprite-bonus_object-15`) right of the fist, and our glass picture leaves the half at his face empty, so each drinking guest has six pictures of his own, one for each count of bands, cut round his approved drinking picture. Do this after the owner approves his poses and before the commit (skill step 9).

COPY is the page's copy, `$GP_HOME/work/themes/last-call`; NAME his character's name; BODY his drinking picture, the sprite of his drink pose's cell (`sprite-customer-1f@0` for the old man in bank 0), and CELL that cell (DD01). Run these from this folder.

1. Everything but the check, in one command: `python3 runway/new_guest_beer.py COPY NAME BODY CELL 'WHO' [--her]`, WHO a few words saying who he is ('the old man with the rust hat, bank 0'). It writes the six pictures `COPY/theme/art/drink/beer-NAME-1.png` to `-6.png` (runway/guest_beer.py, cut round his approved drinking picture), puts their twelve lines (six facing right, six facing left) under a line saying who he is after the last guest's lines in `COPY/theme/art.txt`, and writes `scripts/leftovers/guest-beer-NAME.py` and `elements/drink-guest-beer-NAME.toml` with every hash set. The pictures for the counts where his figure covers none of the glass often have the same bytes as another guest's: that is right. The band lines further up already name every guest's drinking code in every bank.
2. The check: `GP=path/to/gp GP_GAMES_DIR=GAMES python3 runway/beer_check.py COPY SCRATCH tapper.beer-drinks.001 tapper.beer-drinks.002 ... tapper.beer-drinks.012 -- BODY` (gp on PATH does for `GP=`). It takes about ten minutes, and checks every frame of each of his drinks those clips have; a guest some clips never show drinking facing one way is not checked that way, and the report says which way each drink faced. A drink with frames wrong where no one stands over his glass is a fault: look at the frames it names in SCRATCH (`CLIP-FRAME.png`, the theme the right half, his body at the place the report's `frames A-B` line gives, his glass 32 to the right of him facing right and 32 to the left facing left). Frames wrong while another guest's body is drawn over his glass are the open layering question (ISSUES.md), not his.
3. Bring the new files into `../last-call/theme/` with the rest of his pictures (skill step 9) and commit them all together: poses, pictures, art.txt, record, wrapper.

## Pictures of the original, and how to make them again

These were used during the work and are not kept, because each shows the original game's own pictures. All come from your own ROM.

| Picture | What it showed | How to make it |
|---|---|---|
| `refs/spacebar-crop.png` | The space room's first bar, game x 160 to 288, y 110 to 146, enlarged 15 times on flat magenta | `python3 runway/mkcrop_bar.py`, which reads the kit's `board/screen_8021.png` |
| `refs/pad-crop.png` | The space room's pad and stem, game x 296 to 360, y 140 to 196, enlarged on flat magenta | `python3 runway/mkcrop_pad.py` |
| `refs/bay-crop.png`, `refs/spacekeg-crop.png`, `refs/window-crop.png` | A bay, a keg and the left wall's window, cut the same way | The same as `mkcrop_bar.py` with another box. The boxes were not written down; `gp theme look cells` gives a room's cells to find them |
| `refs/stand-layout.png`, `refs/stand-layout2.png`, `refs/stands-layout.png` | The ballpark stand's tiers and bars as flat shapes | Not recorded. `bleachers.py` and `hood.py` hold the measures they were drawn to |
| `refs/pour-original.png`, `refs/drink-original.png` | The bartender at the tap, and a guest drinking, in the original's pictures | `gp theme look play ../last-call --game tapper --shots DIR --against original --moments FILE`, with FILE from `python3 runway/mkmoments.py FILE pour 1148-1184/2` (the pour of `po-moments.toml`'s play). The drink's frames were not written down; `pours.py` and `drink_timing.py` find them in a clip's sprite list |
| `refs/pour-theme.png` | The same pour with the theme's mug and tap | The left half of the pair the command above writes |
| The pose editor's references made from the original: each pose's `orig` (the original's sprite enlarged on flat magenta), its outline (the sprite's shape, black on white), the same two for a sprite with a piece of the theme pasted in, `refs/trickster-A03-shape.png` and `refs/grip-low.png`, `grip-open.png`, `grip-up.png` | The original's own pixels, or its shape | `gp theme pose refs tapper last-call --write` makes each `orig` and outline again from your own ROM in the run folder in gp's home and proves it against the sha256 its pose record names; none is ever written here. 130 such pictures were in `pose-run/kept` and `pose-run/refs` from 2026-11-30 to 2026-12-03 and were taken out, and out of the repo's history, on the owner's word. The 19 sprites with a pasted piece, their 15 outlines and the four `refs/` files have no recipe: they are kept only on the machine that made them. |
| The board's screens (`screen_8021.png` and the rest) | A whole room in the original's pictures | `gp theme look sheet --game tapper` writes them under `~/.gameprinter/work/theme-kits/tapper/board/` |
| A clip's sprite list | Every sprite a clip draws on every frame | `gp picture tapper --run RUN --clip CLIP --sprites FILE`: a line a frame, the original's sprites by code and box beside the model's |

Two of these, the bar's crop and the pad's, were sent to the image model beside a prompt, to give it the shape to fill. That is not to be done again: `gp theme generate` refuses to send a file from the theme kit's local part, the lifted pictures or the ROMs, and a theme's calls go by the same rule. Send the kit's measures in words, or a flat shape drawn from them, as `bleachers.py` and `hood.py` do.

Shots of the theme over the game are never committed either (`gp theme look play --shots` says so).
