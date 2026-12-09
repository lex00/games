# Themes for Tapper

A theme changes how the game looks and sounds. The game itself, its rules in `model.toml`, stays the same.

`kit/` is the theme kit: the words a theme's prompts start from and must not use (`words.toml`), with the kit file. The pictures a theme draws are named by the board's names (a screen's slot, `sprite-ENTITY-CODE`, `counter-NAME-D`); `gp theme look sheet --game tapper` lists them from your own romset.

Each theme is a folder here, published to the registry as its own package. Its pictures are in Git LFS.

| Theme | What it is | Where it lives |
|---|---|---|
| Original | The game's own art and sound, lifted from your ROM when you play. Never stored in a repo. | Your ROM |
| Last Call | A large-art theme: a warm saloon drawn in sharper pixel art, the cast dressed, a glass mug with foam (lex00/last-call 0.3.10, CC-BY-4.0; many of its pictures began as images made with Runway's image models seedream5.5, gen4_image, gen4_image_turbo and gpt_image_2; its rooms are drawn on tapper, tapperg and tappera, and the other sets show their own screens) | `last-call/` here; how it was made, `last-call-src/` |

On the page, pick one under Settings, Theme.

When a new theme for this game is published, add a row here.
