# Six Bites

Swipe touching letters on a 4×4 board to find six themed words. A found word bursts and
letters drop in from above; some words only appear later, and a tile can belong to two words.

| File | What it is |
|---|---|
| `generate.py` | Builds one puzzle: plans where each word goes, then proves it can be finished in **any order** and that no unfound word can ever be spelled two ways. |
| `clean.py` | Walks every board state a player can reach and rejects slurs and crude words. |
| `gen_dated.py` | The calendar: theme per date. Keeps every existing puzzle that still passes, redraws the rest, writes one `YYYY.json` per year. |
| `YYYY.json` | `{ days: { "YYYY-MM-DD": puzzle } }`, the same file the site ships in `public/puzzles/six-bites/YYYY.json`. |

Difficulty is not stored per date. Each puzzle has `cut[7]` (Monday to Sunday): filler tiles
ranked below the day's cut are skipped, so Monday leaves the most gaps at the top of columns
and Sunday fills every column.

To add days: put themes in `THEMES` in `gen_dated.py`, run `python3 gen_dated.py`, then copy
the `YYYY.json` files to the site's `public/puzzles/six-bites/`. A new year also needs adding to
`YEARS` in the site's `src/lib/sixBitesPuzzles.js`.
