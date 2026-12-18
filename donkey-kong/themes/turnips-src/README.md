# Turnips: its source

The source of the Turnips theme (`../turnips/`). It is beside the theme and not inside it, because `gp registry publish` puts every file of the theme's folder in the package.

## Adopted as shipped

Turnips is adopted as shipped with one keep verdict (decision 16 of gameprinter issue 170, the owner 2026-12-05). Every picture its art.txt draws has an adopted record in `elements/`, one a picture, each with the same `[kept]` table: by the owner, on 2026-12-05, and why. `gp theme element adopt-shipped donkey-kong turnips --at 2026-12-05 --why WORDS --write` wrote them (gameprinter issue 214), and `gp theme element check donkey-kong turnips --records` says every picture has a record. A character is made again only when it is next touched.

## The run

`run/` is a copy of the clay run, the pose run that made Turnips from 2026-11-09 to 11-11, which lived only in the home (`$GP_HOME/notes/clay/run`). It holds the text and the pictures the theme was made from:

| Path | What |
|---|---|
| `run/ledger.jsonl` | Every paid call |
| `run/plan.json`, `run/estimate.txt` | The last plan of calls and its estimate |
| `run/sheets/sheets.json` | The sheets' plan |
| `run/sheets/*.txt`, `run/sheets/refs/*.txt`, `run/sheets/pictures/*.txt` | The words of each call |
| `run/sheets/*.out.png`, `run/sheets/pictures/*.out.png`, `run/sheets/cells/*.png` | What the calls gave back, cut into the theme's pictures |
| `run/sheets/refs/*.png` | The style board and the turnarounds, our own pictures sent as references |
| `run/theme/` | The fitted pixel files and the palette theme of the run |

Never here, as they show the original's pictures: `requests/` (each call's body, which holds the sheet it sent), each sheet's own picture (`sheets/sheet-NN.png`), the guides cut from the original's screens (`*.guide.png`) and `contact.png` (the theme's pictures beside the original's). They stay in the home.
