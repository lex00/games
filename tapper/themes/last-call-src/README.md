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
| `runway/po-moments.toml` | The play the theme's shots are taken from: power-on, then the presses of a run through the levels (`gp theme look play --moments`) |
| `scripts/credits/`, `refs/`, `prompts/` | The ending credits scene: its scripts and `rebuild.sh`, the paid pictures it was cut from and the references sent, and the words of each call (The ending credits, below) |
| `pose-run/` | The pose editor's run for the characters, and the one store of its text since 2026-12-17 (gameprinter issue 141): gp's home run folder (`$GP_HOME/work/theme-runs/tapper/last-call`) is linked here by its `source-run.txt`, so every gp command and the pose editor read and write the records, candidates' lines, references, prompt layers and ledger here, and the home keeps only pictures and scratch. It holds `poses/CELL.toml` (each cell's picture record, `gp-pose 2` since 2026-12-17, gameprinter issue 206: the sprites it draws and its cell of the sheets in `[draws]`, the next call's words, model and refs in `[next]`, what made the approved picture in `[source]`, the approved picture's sha256 in `[approved]`, and any keep decision; a cell with nothing made has only its `[draws]`), `poses/CELL.candidates.jsonl` (the pictures made for the cell, with their words and credits), `kept/SHA.png` (the picked pictures, the look references and other candidates kept), `refs/` (four pictures of the theme's own that poses send), `free/` (the breaking glass as it came back), `prompts/` (the shared layers of the poses' words and their history), `ledger.jsonl` (every paid call), `plan.json`, `sheets/sheets.json` (the sheets' plan, with no cells since the cells are the pictures' `[draws]`) and `style/last-call.toml` (the style card). A record changes here only through gp; an approval in the pose editor is a commit of its own, and nothing is copied by hand. Every finished paid call has a line in its pose's candidates, refused and failed ones too (`gp theme pose calls tapper last-call`). A candidate's picture stays in the home unless a person ruled on it (picked, or refused with words), which puts it in `kept/`. Never here, as they show the original's pictures or its shape: each pose's `orig` and outline, each cell's `original.png`, `pieces/`, `requests/` and the sheets' images (see the table of the original's pictures below) |

Where each picture of the theme came from (once `../last-call/theme/made-from.txt`) and what the fit's frame checks saw (once `frame-checks.txt`) are on the records since gameprinter#208: each actor's `[[made_from]]` and `[[frame_checks]]` lines, a room's, and the theme's own in `theme.toml`'s `[build]`. art.txt is built from the records: each actor's figures and `[[art]]` lines, the rooms in `rooms/` (a screen's tiles, pieces and behaviours, the stage, and `text`, the letters and digits), and the theme's own lines in `theme.toml` (`gp theme build tapper last-call`, `--check` in the commit hook). An edit of art.txt is taken onto the records with `gp theme build tapper last-call --take --write`. The scripts below that read or write made-from.txt ran before; a run of one now writes the file, and the take puts its lines back on the records.

## The scripts are not a build

They were written one at a time during the work and each was run once or a few times, by hand, in the order the work went. No script runs them all. They are kept so that a picture can be made again or changed the way it was first made.

They fall into four kinds:

- Calls to the image models: none now. `gen.py` and `gen16.sh` called Runway's API outside gp and were taken out on 2026-12-17 (gameprinter issue 177); `runway/spend.jsonl` keeps what they spent. A new picture is made through gp (`gp theme element generate`, `gp theme generate`, the pose editor), which keeps every call in its ledger.
- Cutting a returned image into the theme's pictures: `build.py`, `objects.py`, `object16.py`, `font16.py`, `paintings16.py`, `paintings_front.py`, `craft.py`, `disc.py`, `ohno.py`, `refit_bay.py`, `spacebar.py`, `title.py`, `pour.py`, `pull.py`.
- Drawing a piece by rule, with no image model: `bar.py`, `pbar.py`, `bleachers.py`, `hood.py`, `hull.py`, `door.py`, `keg.py`, `lamp.py`, `neon.py`, `pulse.py`, `tap16.py`, `clear_mugs.py`, `drinkmug.py`, `heldmug.py`, `port.py`, `portfront.py`, `posters.py`, `tunnel_lamps.py`, `leftovers.py`, and the ones that write rules into `art.txt` (`wire_*.py`, `under.py`, `ride.py`, `behind.py`, `centre_sign.py`, `barends.py`, `bays.py`, `housekeep.py`).
- Looking at the game to measure it: where a clip draws a picture and what is near it (`find_codes.py`, `codes_over.py`, `near.py`, `near_code.py`, `who.py`, `legs.py`, `runs.py`, `pours.py`, `drink_timing.py`), a room's tiles (`pads.py`, `tunnel_ids.py`, `cycles.py`), and shots laid side by side (`strip.py`, `mkmoments.py`, `find_loud.py`, `probe_fill.py`, `preview_space.py`, `drinkers.py`, `cell_text.py`, `shared_part.py`).

## The scale

Last Call is drawn at 8 pixels a game pixel since 2026-12-07 (the owner, after playing a copy at 8: "i approve 8x!"; gameprinter issue 228). The rooms were at `stage 2` for a few hours more and are at `stage 8` since the same day (The rooms at 8, below). The scale is said in these places and nowhere else:

- `../last-call/theme/art.txt`, the line `scale 8`. The page draws by it, and `gp theme fit`, the pose editor's APPROVE and `gp theme pose approve` fit a pose at it. No file of this folder is an art list: art.txt is kept by gp's commands and by hand.
- The 68 element records named in `scripts/scale/records-at-scale.txt`, which make the pictures of the sprite layer that are not poses (mugs, taps, the pour, the tip, letters, glass and beer overlays, the close-ups, the breaking glass) and the room items a script draws from the same samples. The record format (gp-element 1) has no scale of its own, so a record with a script step passes it to the script (`[step.env] THEME_SCALE = "8"`), and every size, place and box in these records is in the picture's pixels at 8.
- The scripts read `THEME_SCALE` from the environment and take 2 when it is not set, which gives the pictures the theme had at 2 byte for byte. Run by hand, a script needs `THEME_SCALE=8`. `runway/new_guest_beer.py` reads the scale from COPY's art.txt and writes it into the record it makes.
- The room records take the scale the same way since the rooms went to 8, each at the scale its source holds (The rooms at 8, below).

To make the script-made pictures again in the theme, from this folder's records:

```sh
gp theme element build tapper last-call --run-scripts --write $(cat scripts/scale/records-at-scale.txt)
```

Without `--write` it lists what differs and writes nothing. With every record (no ids) it read 527 outputs equal and none different on 2026-12-07, after the rooms went to 8; three prompt records with no approved candidate (title-empty, sports-turf-fine, punk-concrete-fine) are named as not built, and their results are kept as samples. Four more such records came later that day (punk-window-fine, title-fine, title-empty-fine, sports-clouds-fine; The rooms at 8, below); the whole build was not run again after them, only punk-posters, title-sign and sports-sky. The ten outputs of bonus-counter, saloon-bar-tiles and saloon-tiles that differed until then were the saloon bar's red recolour (`runway/saloon_bar_mahogany.py`, 2026-12-05), which no record held; it is now `runway/mahogany.py`, the last step of those three scripts.

To make the whole theme again from the run into another folder (after the scale changes again, or to prove this one):

1. `gp theme refit tapper last-call --scale 8 -o OUT` fits each approved pose's picked picture at the scale under its own colour bank and copies the rest (gameprinter docs/theme-kit.md, A theme at another scale). `OUT/refit.txt` says of each picture whether it was fitted, built or stayed, and why.
2. `python3 scripts/scale/unrecorded.py OUT/theme 8`, then the build above with `--theme-dir OUT/theme`.
3. `python3 runway/other_banks.py OUT` recolours the punk and space guests into their other banks, and `python3 scripts/nested_beer.py OUT --write` makes a nested sprite of any drink still on lines of the older forms (A new character, step 2).
4. `python3 scripts/mug_check.py OUT` (below).

`scripts/scale/build_at_scale.py` is how the records came to 8: it rewrote the records as they were at scale 2 (the commit before this section was written) and built them outside the theme. It multiplies by the scale over 2, so it is not to be run on the records as they are now.

What the sprite layer still draws at 2, 14 pictures, each drawn smoothed up by the page:

- Eight catching hands (`art/sprite-customer-23-with-*.png`) and three drinking fists (`art/sprite-customer-24-with-e3-bank*.png`) of the second-room guests and the red-finned guest. An earlier gp wrote them as a pose's own copy of a hand another pose owns; the fit no longer writes that copy for a pose that shares the part, so nothing makes them at 8 yet.
- `art/sprite-legend-be-bank0.png` (`runway/legend_player_bank0.py`, which has no scale) and `art/sprite-bar_end-4e.png` (cell T01, never approved).
- `art/obj/counter-4e.png`, the counter top over the rising trickster: it is cut from a room piece and matches the counter at the stage's scale.

The round-eyed guest's throw-back (Q03, EF03, EG03) was drawn until 2026-12-09 with a left half placed by hand at 2 (`art/sprite-customer-e2-bank*-q03.png`, from an older figure, no longer drawn); it is now the fit's own copy held to its right half, `art/sprite-customer-e2-bank*-with-customer-e6-bank*.png`, both halves cut from the one approved pick (`gp theme refit --only Q03,EF03,EG03`). EG03's first approved pick drew the guest about half the original's height (the paste keeps a same-shape result where the model put it) with a green shadow under him; round 2 (approved 2026-12-09) fills the original's height and is fitted as it is, with no figure box. gameprinter 398d6e33 also clears such a shadow on the ground at the paste.

A pose approved from now on is fitted at 8. One opened again and not yet approved keeps its last picture.

## The rooms at 8

For about an hour on 2026-12-07 the theme was back at `stage 2` (games commit d918d6af): in the owner's browser, in play, the ballpark and the bonus round drew no background. The cause was not in the theme. The page fetches a room's pieces only when the room first shows, paints the room without a piece it cannot fetch, keeps that canvas and never asks again, and that evening the page's copy of the theme was replaced and gp serve restarted under an open tab; a reload cured it. The rooms came back to 8 the same evening as they were at 7f755352. When the page's copy of the theme is changed, write each new file beside the old one and rename it, art.txt last, so an open tab never meets a missing or half written piece.

The rooms are at `stage 8` since 2026-12-07 (gameprinter issue 228, step 5): `../last-call/theme/art.txt` says `stage 8`, every `stage_piece` size is 4 times what it was and each `#+ room_scroll` keeps its speed, so every piece has the place and the box it had. `python3 scripts/scale/stage_scale.py THEME/art.txt N` makes that change and nothing else. The page draws a piece's picture into its box whatever the picture's own size, so a picture need not be as large as its box, and each is as large as its source honestly holds:

- At 8 (`THEME_SCALE = "8"` in the record's script step): bonus-counter, paintings, punk-bar, punk-doors, punk-lamps, punk-leak, punk-posters, punk-sign, punk-speakers, punk-splats, saloon-bar-tiles, saloon-floor-edges, saloon-lamps, saloon-pieces, saloon-sign-left, saloon-tiles, space-bar, space-craft, space-disc, space-glow, space-portfront, space-ship, space-tunnel, sports-bar, sports-blimp, sports-props, sports-props-made, sports-sky, sports-tunnel, sports-umbrella, tap, title-sign, trophies, trophies-fright, trophies-hearts. In sports-sky only the clouds are at 8: the turf and the backdrop are at 4 and the plain sky stays at 2 (one colour a row).
- At 4, drawn into a box twice their size: punk-walls, space-sky, space-traffic, sports-bleachers. In punk-walls every picture is at 4; in space-sky only `stars_far.png` is at 4 and the square stars stay at 2; the long strips of space-traffic and `ship_strip.png` of space-ship are at 4 because some phones draw no picture over 4096 pixels on a side.
- At 2, as they were: card, cart, cask, hover-keg-long, punk-concrete-fine, punk-keg, punk-swatches, saloon-dk, saloon-fills, space-bar-ends, space-bay-tiles, space-clear-tiles, space-rail, space-swatches, sports-swatches, sports-turf-fine, title-empty. These are flat colours, clear pictures, or tiles no room rule lays.

The scripts read `THEME_SCALE` as the sprite layer's scripts do, and with it not set each gives the picture the theme had at 2 byte for byte (proved on 2026-12-07 for every output of every room record against the theme kept at 2). `runway/sdraw.py` is what a script that draws by rule uses: an ImageDraw that takes the numbers of scale 2 and draws at the picture's own pixels; `runway/rim.py` takes the backdrop's violet rim off a cut at a scale over 2; `runway/mahogany.py` is the saloon bar's red. Byte copies of the three are beside the scripts that use them.

`scripts/scale/room-records-at-scale.txt` names the 32 room records that carry a scale and are not in `records-at-scale.txt`; `gp theme element build tapper last-call --run-scripts --write $(cat scripts/scale/room-records-at-scale.txt)` builds them.

Made outside the records, after them:

1. `python3 scripts/saloon-moose-right.py THEME` mirrors the three moose pictures for the right wall.
2. `gp theme look coverage THEME --game tapper --rooms -o DIR` (DIR outside every repo: the pictures show the ROM's screens), then `python3 scripts/scale/bar_caps_at_scale.py THEME_AT_2 THEME 8 DIR` draws the saloon bars' round caps again (`pieces/saloon/bar_ends_*.png`) by `runway/bar_caps.py`'s rule with every length 4 times as long, and `python3 scripts/scale/bar_ends_at_scale.py THEME_AT_2 THEME 8` fills the punk club's and the ballpark's smoothed bar ends from the larger paintings. THEME_AT_2 is the theme as it was at scale 2 (games commit 8c6c737c has the pieces at 2): both scripts read where the overlays at 2 have pixels.

Two samples were asked for again on 2026-12-07 with fine detail, since `turf16.png` and `concrete16.png` were asked for with large pixels and hold about one and a half of their own pixels a game pixel: `runway/samples/turf-fine.png` (the record sports-turf-fine, its second result; the first had six broad stripes) and `runway/samples/concrete-fine.png` (punk-concrete-fine). Each was made with `gp theme element generate`, 5 credits a call on gpt_image_2, 15 in all; their candidates are in `elements/*.candidates.jsonl` and `elements/kept/`. Over scale 2, `scripts/lost-code/sports-sky.py` cuts the turf and the backdrop from the first, and `scripts/lost-code/punk-walls.py` (the floor) and `runway/bleachers.py` (the stand's concrete) from the second, its colour brought to the old sample's. The owner has not judged them yet; to go back, build those three records with the two lines that read the fine samples taken out.

Three more pictures were asked for again later the same day, because at 4 from their old samples (16-bit pixel art in large pixels) they looked blocky under sprites at 8. Each call sent a picture of ours as the shape to keep, and each script reads the new sample only over scale 2:

- The punk window: `runway/samples/window-fine.png` (the record punk-window-fine, 5 credits at 1440 by 2560, sent `window16.png`). `scripts/adopted-items/punk-posters.py` cuts the window from it; it holds about 8.7 pixels a game pixel.
- The logo: `runway/samples/title-fine.png` (title-fine, 11 credits at 3840 by 1648, sent `title.png`) and `runway/samples/title-empty-fine.png` (title-empty-fine, 11 credits, sent `title-fine-half.png`, the first at half size, since the API takes no reference over 5 MB). `runway/title2.py` reads the two; their panels hold about 8.5 pixels a game pixel. Over scale 2 it also brings the empty sign's panel red to the full one's and puts the line between two letters where the least foam is.
- The ballpark's clouds: `runway/samples/sky-fine.png` (sports-clouds-fine, 11 credits at 3840 by 1648, sent `runway/samples/sky-strip-ref.png`, which `runway/sky_strip_ref.py` makes from our own samples: the strip with its clouds as a band of a wider sky). `scripts/lost-code/sports-sky.py` cuts the clouds from rows 525 to 1125 of it, 7.5 pixels a game pixel, and brings its blue to the plain sky's row by row.

That is 38 credits in four calls on gpt_image_2, each picture's first result. The owner has not judged them yet; to go back, set `THEME_SCALE = "4"` in the three records and take the lines that read the fine samples out of the scripts, or build from the commit before.

Still short of 8 and why: the ballpark's turf and concrete, the punk walls and floor, the far stars, the space strips. `pieces/sports/blimp_strip.png` is 5376 by 512 (issue 245): the rooms lay it only on the top four rows of cells, where the airship flies, so the strip holds those rows and no more.

## The bonus round by bar

The bonus round's room is the saloon's, built from its pieces by the `#+ room screen_bonus` rules. Since 2026-12-07 the round after the punk club is in the club (the owner, of a trial that kept the saloon's counter: "the punk bar counter should look like the punk bar which is red, theres no wood in the punk bar"; of the next: "punk bar bonus looks better now"). One picture of the whole screen, `pieces/punk/bonus_room.png`, is laid over the saloon's room while the model's counter `shown` is 2 (`#+ room_react_when bonus_punk shown == 2`; `shown` is 0 after the saloon, 1 after the ballpark, 2 after the punk club, 3 after the space port), and the counter top the board draws over the rising bandit (picture 4e) is the punk bar's there (`#+ when shown == 2 pic sprite-bonus_object-4e art/obj/counter-4e-punk.png 32 32 0 0`, a line gameprinter reads since 37fdc351).

The record is punk-bonus-room and its script `scripts/bonus-scenes/punk-bonus-room.py`, which draws both pictures from the club's pieces and `runway/samples/tag16.png` with no model call. The counter keeps the outline of the saloon's, as numbers in the script measured on the saloon's bonus room (`gp theme look coverage --rooms`); if that room changes its shape, measure again. The top repeats every 48 game pixels where the mask is drawn, since one picture has to match it at the six places the board draws 4e.

The round after the ballpark is outside at one of its bars since the same day (the owner: "for the sports bar it is outside, we would be in front of one of the bars, maybe it doesnt even need the stairs or the keg on the left. just the bar close up and grass", then the blue sky with the blimp high up and a low dark outfield fence chosen, and of the trial: "sports bonus bar approved"). Three layers are laid while `shown` is 1: `pieces/sports/bonus_sky.png`, the ballpark's airship `pieces/sports/blimp.png` drifting left (`#+ room_react_drift -1 0 6`; where it is when the round starts depends on the game's frame count), and `pieces/sports/bonus_front.png`, the fence, the grass and the plank bar, clear above the fence. Its mask is `art/obj/counter-4e-sports.png`. The record is sports-bonus and its script `scripts/bonus-scenes/sports-bonus.py`, made the same way as the punk room's. Known of it: the spray's top crosses a cloud or the airship when one is over the bartender, cream on white.

The round after the space port is at one of its bars since 2026-12-08 (the owner: "space bar, like sports bar just in front of one of them with space behind and maybe the last call starship flying by"; of a first trial with a band of hull behind the figures: "space bonus bar does not need the metal strip behind him it just looks weird"; of the one without it: "space bar bonus approved"). Three layers are laid while `shown` is 3: `pieces/space/bonus_back.png` (the port's stars, a planet drawn by rule, and a pale band of nebula low behind the counter, which is there so the bandit, who is black, reads where he stands), `pieces/space/bonus_ship.png`, the starship at twice its size drifting left (`#+ room_react_drift -1 0 2`; where it is when the round starts depends on the game's frame count), and `pieces/space/bonus_front.png`, the deck and the port's metal bar with the blue top, clear everywhere else. Its mask is `art/obj/counter-4e-space.png`. The record is space-bonus and its script `scripts/bonus-scenes/space-bonus.py`, made the same way as the other two. Known of it: the deck and the bar's front are the same plates and differ only by shade, the ship is soft at twice its size, and the spray crosses the ship when it is over the bartender.

All four rounds now have their bar's own scene.

## The saloon's walls

In the saloon's playing rooms (`screen_saloon`, `screen_a5a1`, `screen_9e21`) the back wall carries one of the bonus room's thirteen paintings with a brass lamp each side, and the LAST CALL sign hangs on the left wall where the wall painting was (the owner, 2026-12-08: "i want to try making the saloon back wall like the saloon bonus level with the painting and the lamps / and the last call sign on the left wall", and of the centred trial: "saloon approved"). The record is saloon-wall and its script `scripts/saloon-wall/saloon-wall.py`, which draws the sixteen pictures from the theme's own pieces with no model call: the paintings at 0.44 (110 by 72 game pixels), the lamps at 0.6 (12 by 38), and the sign's plank sheared to the left wall's lines (58 by 144.75).

The painting and lamps sit on the back wall's centre, which is x 239.75 in `screen_saloon` and `screen_a5a1` (the wall runs from 128 to 351.5) and x 256.25 in `screen_9e21` (144.5 to 368): the lines at the `sign_at` cell differ by 16 between them. The painting is no higher than 72 because the guests' and the bartender's heads reach y 80 along the top bar; the dancers of the show stand in front of its lower half, as they stood in front of the sign. The attract loop's how-to-play room (`screen_attract_demo`) gets the sign on its left wall in place of the wall painting, by the same `#+ room_at picture_top sign_wall -44 14` line, and no painting or lamps, because its back wall is the instruction board edge to edge (x 112 to 384); the attract loop's demo play is drawn in `screen_saloon` and has the whole wall (the owner, 2026-12-08: "attract loop saloon needs painting updates"). The pieces `picture`, `painting01` to `painting12` and `sign` are still in the theme: no room draws the first thirteen now, and the script reads `sign`.

## The ending credits

`../last-call/theme/scenes/credits.txt` is a scene (gp-scene 1, gameprinter docs/formats/theme.md, Scenes; gameprinter issue 234): at dusk the bartender drives a red convertible down a desert road, seen from the front, with the space dancer's upper half in the seat beside him, while the credits roll up the screen in the theme's own letters, each block on a box of the sky's dark blue at half. It lasts 2470 frames (41 s). The bartender waves (110 frames), drives with both hands on the wheel (70) and glances at her (60), over and over; the dancer sits with her arm on the door (100) and blows a kiss (60). The roll names programming Steve Meyer, graphics Scott Morrison, sounds Rick Hicaro, support Elaine Ditton, Marvin Glass and Associates, Bally Midway 1983, then this theme (the owner named them; no one the sources do not). Two lines at the end of art.txt start it: `#+ scene credits scenes/credits.txt settings Credits` (a Credits line on the settings screen, under the Scale line) and `#+ scene_when credits once after bonus == 1 then bonus == 0 shown == 3` (once a page is opened, as the bonus round after the space port ends). Five `pic letter-` lines above them give the roll the digits 4, 6, 8, 9 and Q, whose pictures were in `art/font` already (Q at 32 by 32, the rest at the theme's scale).

The owner approved trial 3e on 2026-12-08 ("trail 3e ... approved"). It landed as that trial made it, byte for byte.

The layers, bottom to top: `road.png`, `car-back.png` (seats, folded top, the doors' insides), the dancer (`space-1.png`, `space-2.png`), the bartender (`tender-wave.png`, `tender-drive-1.png`, `tender-drive-2.png`), `car-wheel.png`, his hands alone (`tender-hands-*.png`, a cycle in his box with his timing, so his fists are over the rim), `car-front.png` (bonnet, grille, bumper, the lowered windscreen frame), then the roll.

To make it again, from this folder alone and with no paid call (Python 3 with PIL and numpy):

```sh
sh scripts/credits/rebuild.sh OUT          # OUT/scenes: credits.txt and its twelve pictures
```

With OUT a scratch folder, compare `OUT/scenes` with `../last-call/theme/scenes` byte for byte; on 2026-12-08 all thirteen files were equal. The steps it runs, each script in `scripts/credits/` saying what it does at its top:

| File | Script | From |
|---|---|---|
| `credits.txt` | `credits_scene.py` | the places, timings and roll in the script |
| `road.png` | `credits_backdrop.py` | paid picture credits-road (`elements/kept/7512f8d2...png`) |
| `car-back.png`, `car-wheel.png`, `car-front.png` | `credits_car.py` | paid picture credits-car (`elements/kept/71f04511...png`): keyed, the cabin cut from the rest, the wheel on its own layer, the windscreen frame lowered, the left half of the grille and bumper mirrored onto the right |
| `tender-wave.png`, `tender-drive-1.png`, `tender-drive-2.png` | `credits_figures.py` | paid pictures `refs/credits-wave.png`, `refs/credits-drive-1.png`, `refs/credits-drive-2.png`, placed by his eyes, bow tie and hair |
| `tender-hands-wave.png`, `-drive-1.png`, `-drive-2.png` | `credits_hands.py` | the three pictures above: his hands at the wheel alone |
| `space-2.png` | `credits_dancer.py` | GD11's approved candidate (`pose-run/kept/c312d39e...png`), placed by the theme's fitted `art/sprite-dancer-fe/ff-bank3.png` |
| `space-1.png` | `credits_dancer.py` | paid picture `refs/credits-dancer-1.png`, her head made 1.093 larger about the neck and placed by her face against `space-2.png` |
| `space-1.png`, its antennae | `credits_antennae.py` | paid picture `refs/credits-dancer-1b.png` (2026-12-09, 2 credits, the words of `prompts/dancer-seat-1.txt` as they are now, ratio 3:4, with its empty top 220 rows cut off and 250 rows of its green added below so the step above finds her head). The first picture's top edge cut both antennae off (the owner, 2026-12-09: "dancers antennae cut off at the top on her resting frame with her arm on the car"); each antenna of this one is moved onto her stalks. Her face, arm and body stay the first picture's, which the owner approved |

The dancer's place is read from the theme's fitted pictures of her (`CREDITS_PLACE`, or `rebuild.sh OUT THEME`). Only their figure's box is used; the pictures at games commit 28b4cec8 and those of the trial, which differ in pixels, gave the same files. If a refit moves her box, read them from that commit.

The paid pictures, all on the run's ledger (`$GP_HOME/work/theme-runs/tapper/last-call/ledger.jsonl`), 30 credits in all:

| Call | Model | Credits | Kept here | Used |
|---|---|---|---|---|
| element:credits-car#r1 | gpt_image_2, medium | 5 | `elements/kept/71f04511...png` (record `elements/credits-car.toml`) | yes |
| element:credits-road#r1 | gpt_image_2, medium | 5 | `elements/kept/7512f8d2...png` (record `elements/credits-road.toml`) | yes |
| free:credits-drink-1 | seedream5.5 | 5 | `refs/credits-drink-1.png` | no, drinking was dropped |
| free:credits-drink-2 | seedream5.5 | 3 | `refs/credits-drink-2.png` | no |
| free:credits-wave | seedream5.5 | 3 | `refs/credits-wave.png` | yes |
| free:credits-dancer-1 | seedream5.5 | 3 | `refs/credits-dancer-1.png` | yes |
| free:credits-drive-1 | seedream5.5 | 3 | `refs/credits-drive-1.png` | yes |
| free:credits-drive-2 | seedream5.5 | 3 | `refs/credits-drive-2.png` | yes |

The two element records were made with `gp theme element generate` and their first result taken by the script; none was approved through gp, so their `call` and `result` are `unknown` and a build names them not built. Their words are in the records. The words of the six free pictures are in `prompts/` (`tender-wave.txt`, `tender-drive-1.txt`, `tender-drive-2.txt`, `dancer-seat-1.txt`, and `tender-drink-1.txt`, `-2.txt` for the dropped ones). They were made one at a time, like this:

```sh
gp theme generate tapper --style last-call --picture credits-drive-1 --prompt prompts/tender-drive-1.txt \
  --ratio 3:2 --model seedream5.5 --character tender=refs/credits-wave.png --no-fit --budget 6 --yes
```

The references sent, all the theme's own pictures: `refs/bartender-a06.png` (the close-up A06 on magenta, for the style of the car and the road), `refs/a06-candidate.png` (for the wave), `refs/credits-wave.png` (for the two driving pictures), `refs/dancer-gd10-upper.png` (the top of GD10's candidate, for the seated dancer), `refs/mug.png` (`art/obj/mug-0e.png` on magenta, for the dropped drinking pictures). Nothing from the ROM was sent or is in any of these files.

What the owner said, trial by trial, that shaped it:

- The start: the car seen from the front, the bartender driving, and the names above.
- Trial 1: "unfortunately their sprites as is cannot fit in the seats. instead i think we can have tapper driving alone. btw it makes no sense for him to open a can and then drink out of a glass after that, also drinking and driving might not be the message i want here. I think the alien dancer in the seat next to him would be funny if its just her upper half and scale her up a tiny bit more. The credits rolling need some background color behind them at like 50% transparency for readability", and "his hand got the fingers cut off on right side". So: no drinking, the dancer's upper half larger, a box behind each block of the roll (gp's roll gained `back` and `pad` for it), a new waving picture.
- Trial 2: the last credit must not stop over their faces (so no `hold`: the last block rolls off the top and the car is alone for about 3 seconds); the dancer larger, her head near the size of his; the seam down the middle of the bumper and grille (mirrored away); narrower boxes (names on two lines).
- Trial 3: "purple alien dancer has bad face and chest coloring" (her pixels from her candidates, not the fitted pictures, whose paste had cleared patches of her skin).
- Trial 3b: "first pose her right arm is bent weirdly, does not look like she is resting on the car door" (the seated picture credits-dancer-1).
- Trial 3c: "i see 4 frames where he still appears to be opening a can those have to change" (the close-ups A04 and A05 taken out, the two driving pictures made), and "dancer 3c approved".
- Trial 3d: "the steering wheel is rendered on top of his hands" (the wheel on its own layer under his hands, and the gap in the lowered windscreen bar filled).
- Trial 3e: approved.

Known and approved as they are: no held last card (a hold stops the last block at the screen's middle, over the faces; a card in the sky needs a place for the hold in gp's format); a three-line block covers a face while it passes, and the last credit's box crosses the moon; the dancer's head is 3 screen pixels higher in her first frame than in her second, and the curled antenna's top is flat where the paid picture's edge cut it; the road does not move.

## The glass check

`python3 scripts/mug_check.py ../last-call` (or the page's copy, or several folders to read one against another; `--table FILE` writes the table) checks every guest pose that holds a glass, the catch and the drink, in every colour bank, by the rules as the page reads them: that an `also` rule lays the glass over the hand or the body, that the file is there and at the theme's scale, and for a drink that his nested sprite (A new character, step 2) holds the glass on his glass sprite and the six beer pictures by his bands. Run it after any rebuild and after a guest's approval.

On 2026-12-07 it read 90 poses. At scale 2 and in the first copy at 8, 23 were wrong the same way in both: 11 guests of colour bank 3 caught a glass with no glass drawn (the fitted hand `sprite-customer-23@3` had a `pic` line of its own since an approval of 2026-12-04, and the glass's `also` line for bank 3 held only beside the long-nosed guest), and 12 drinks of the second-room guests (bodies b1, b9, c1 and c9 in three banks) have no beer pictures. The first is mended in art.txt (`also sprite-customer-23@3 art/obj/mug-held.png`, and the attract mode's). Nine of the second are mended the same day: `sh runway/second_room_beer.sh COPY` runs `runway/new_guest_beer.py` (A new character, below) for each drinking picture the theme has of those guests, which makes 54 pictures (`art/drink/beer-batter-*`, `beer-helmet-*`, `beer-thinplayer-*`, `beer-racket-*`), their lines in art.txt, nine wrappers and nine records with no paid call. Three are still wrong: b1, c1 and c9 in bank 0 (cells GC01, GB01 and GA01), whose drinking poses were never made, so the theme has no picture of them to cut the beer round. `new_guest_beer.py` now puts a guest's lines above the block `runway/other_banks.py` writes; it had come to put them inside that block, where the next run of other_banks.py would have dropped them.

## Paths the scripts expect

They were run from `~/.gameprinter/work/themes/tapper-pixel/`, as `python3 runway/NAME.py`, on a copy of the theme at `~/.gameprinter/work/themes/tapper-pixel/repo/theme`. Some name those places in full, and some read:

- the theme kit's local part, `~/.gameprinter/work/theme-kits/tapper/` (`gp theme kit`, `gp theme look sheet --game tapper`)
- the lifted pictures, `~/.gameprinter/work/assets/tapper@tapper/`
- a clip's sprite list (`SPRITES_JSONL` in a script's usage)
- the ROM itself (`cycles.py` only, for timing)

To run one, put this folder's `runway/` at that place or change the path at the script's top.

## A new character

The skill `character-poses` (gameprinter) makes a character's poses and lands them. A guest of the saloons needs one more thing before his commit: the beer in his glass while he drinks. The board counts a drink down in bands (`sprite-bonus_object-15`), and our glass picture is empty, so each drinking guest has six pictures of his own, the beer across the whole glass for each count of bands, cut round his approved drinking picture, and a nested sprite (gameprinter issue 169) that draws them in the glass in his hand. Do this after the owner approves his poses and before the commit (skill step 9).

COPY is the page's copy, `$GP_HOME/work/themes/last-call`; NAME his character's name; BODY his drinking picture, the sprite of his drink pose's cell (`sprite-customer-1f@0` for the old man in bank 0), and CELL that cell (DD01). Run these from this folder.

1. The pictures, the record and his first lines, in one command: `python3 runway/new_guest_beer.py COPY NAME BODY CELL 'WHO' [--her]`, WHO a few words saying who he is ('the old man with the rust hat, bank 0'). It writes the six pictures `COPY/theme/art/drink/beer-NAME-1.png` to `-6.png` (runway/guest_beer.py, cut round his approved drinking picture, across the whole glass), puts twelve lines that name them on his body (six facing right, six facing left, which step 2 turns into his nested sprite) under a line saying who he is after the last guest's lines in `COPY/theme/art.txt`, and writes `scripts/leftovers/guest-beer-NAME.py` and `elements/drink-guest-beer-NAME.toml` with every hash set. The pictures for the counts where his figure covers none of the glass often have the same bytes as another guest's: that is right.
2. His nested sprite: `python3 scripts/nested_beer.py COPY --write`. It turns his twelve lines (and any `runway/other_banks.py` writes) into one block of `#+ sprite` lines, `guest-drink-CODE-bankB`, anchored on his drinking picture. The block claims the glass sprite beside him (`sprite-customer-24`, 32 right of him, 32 left facing left) and his bands (12 right, 22 left, up to 16 above him), so neither the board nor the theme's other lines draw them; while his glass shows, the mug in his hand is drawn after him: his beer in the frame his count of bands names, the arm piece the glass's sprite drew beside him, and the whole glass (`glass-24.png`) over them, turned with him when he faces left, and over the glass any piece of him the glass's sprite drew in front of it (the round-eyed alien's raised arm and legs, `drink-front-bankB.png`). The glass, each arm piece and each NAME's beer are sprites the blocks share, written once. A guest beside him whom the board draws before him is drawn under his mug, whoever is nearer (one it draws after him still stands in front, as in the original): the owner chose that on 2026-12-16 ("568 approved", the red-hat guest at tapper.beer-drinks.008 frame 568). Until then the beer hung on his lowest band (scripts/crowd_beer.py), which the board draws before every other guest, so a guest beside him emptied his mug where the guest's picture reached, further than the original's sprite reaches. The script also takes his name out of the glass's `glass-24.png` lines and prints the pictures under `art/drink` that no line names any more, for `git rm`. A run with no such lines left changes nothing.
3. The check: `GP=path/to/gp GP_GAMES_DIR=GAMES python3 runway/beer_check.py COPY SCRATCH tapper.beer-drinks.001 tapper.beer-drinks.002 ... tapper.beer-drinks.012 -- BODY` (gp on PATH does for `GP=`). It takes about ten minutes, and checks every frame of each of his drinks those clips have; a guest some clips never show drinking facing one way is not checked that way, and the report says which way each drink faced. Every frame wrong is a fault, with another guest beside him or not, since his mug is drawn over the guests the board draws before him (a guest the board draws after him still stands in front of his glass, as in the original: those frames are counted as covered and not judged): look at the frames it names in SCRATCH (`CLIP-FRAME.png`, the theme the right half, his body at the place the report's `frames A-B` line gives, his glass 32 to the right of him facing right and 32 to the left facing left). `python3 -m unittest test_nested_beer` checks his block and his six pictures without a render.
4. Bring the new files into `../last-call/theme/` with the rest of his pictures (skill step 9) and commit them all together: poses, pictures, art.txt, record, wrapper.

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
