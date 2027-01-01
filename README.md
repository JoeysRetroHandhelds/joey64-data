<p align="center">
  <img alt="Joey64" src="https://raw.githubusercontent.com/JoeysRetroHandhelds/Joey64/main/branding/joey64/out/joey64-icon-512.png" width="128">
</p>

<h1 align="center">joey64-data</h1>

<p align="center">
  <a href="https://joeysrh.link/discord"><img src="https://img.shields.io/badge/Discord-Join%20us-5865F2?style=for-the-badge&logo=discord&logoColor=white" alt="Join the Discord"></a>
</p>

Data that [Joey64](https://github.com/JoeysRetroHandhelds/joey64) downloads: cheat lists, its own box art for games
ScreenScraper has none for, and the game compatibility page. The app ships with none of it. When you open Cheats
for a game, it reads `dist/index.json` from this repo's `release` branch, fetches that game's files and keeps them.

## Sources

Each source stays in its own folder under its own licence. The repo holds separate works, so a
GPLv2-only list and a GPLv3 list are never merged into one file. The app merges them on the
device.

| Folder | From | Licence |
|---|---|---|
| `sources/project64/` | Project64 `Config/Cheats`, and `Config/Enhancements` in `enhancements/` (github.com/project64/project64) | GPL-2.0-only (Project64's licence) |
| `sources/rmg-custom/` | Rosalie's Mupen GUI `Data/Cheats/Custom` (github.com/Rosalie241/RMG) | GPL-3.0 |
| `sources/fz-retroben/` | retroben's codes in M64Plus FZ's `mupencheat.default`, only the ones it adds to mupen64plus-core's list (`tools/extract-retroben.py`) | GPL-3.0 |
| `sources/libretro/` | libretro-database `cht/Nintendo - Nintendo 64` (github.com/libretro/libretro-database) | CC BY-SA 4.0 |
| `joey64/` | codes we write or fix ourselves, in mupencheat.txt format | GPL-3.0-or-later |

The copied files are never edited. Fixes go in `joey64/`.

Each source folder has a `SOURCE.md` with the commit it was copied from.

## Format

`python tools/convert.py` writes `dist/`.

- **`dist/index.json`** contains `{"format": 1, "games": {key: {"game": name, "sources": {source: cheat count}, "extras"?: ["widescreen", "60fps"]}}, "listsSha256": digest}`.
- **`dist/<source>/<key>.json`:** `{"source", "license", "key", "game", "cheats": [...], "left_out"?}`.

`listsSha256` lets the app refresh cached lists when a code or note changes and the counts stay the same.
It is the lowercase SHA-256 hex digest of the UTF-8 lists in `SOURCES` order, sorted by game key within
each source, with one LF added after each list for hashing.

`joey64/cheat-notes.tsv` adds a warning to another list's cheat: source, key, cheat name and note, tab separated.

**Keys.** A key is the ROM header's two checksums and its country byte, `CRC1-CRC2-CC`
(`3E5055B6-2E92DA52-45` is Mario Kart 64 (USA)). When no source gives the country, the key is
`CRC1-CRC2`.

**Placing libretro's files.** libretro's files are named after the game (GoodN64 or No-Intro
names, sometimes the ROM's internal name), so they're placed with three tables:
- `tools/mupen64plus.ini` (mupen64plus-core, GPL-2.0+) gives a GoodN64 name or MD5 its header checksums.
- `tools/n64-names.tsv` (Joey64's box-art table, from libretro-database, CC BY-SA 4.0) gives a No-Intro name its MD5.
- `tools/project64.rdb` (Project64's `Config/Project64.rdb`, GPL-2.0-only) gives its game names and
  internal names their header checksums. Only read by `convert.py`; nothing of it goes in `dist/`.

A file is placed by its exact name first. Otherwise by its name with the naming styles evened
out (`(USA)` and `(U)`, `(Rev A)` and `(V1.1)`, `&` and `and`, no "The", spaces or punctuation),
then by an internal name, then by a name a few letters off with the same country and version.
Each of those guesses is checked against the other sources' codes for that game: the share of
the file's code addresses they also poke. A guessed name is dropped when it shares none (the
others have cheats there, at other places: another version); an internal or near name needs half
its addresses shared; two games that fit as well leave the file unplaced. Files found by their
exact name go first, so the game keeps that name and its cheats come first.

Files that match no game are listed in `tools/unplaced-libretro.txt`. These are mostly betas,
GameCube releases and hacks the tables don't have.

**Cheats.** Each cheat has:
- `name`: folders separated by `\`, for example `Infinite Items\2 player Mode\Player 1`.
- `codes`: GameShark codes, `"8016609D 00??"`.

It can also have:
- `options`: `[[value, label], ...]`. The value replaces the `?` digits.
- `note`
- `flags`: see below.

## Flags

- **`gs_button`:** needs the GameShark's own button (codes starting 88, 89, A8, A9, D8 to DB). Joey64 has none, so it hides these.
- **`boot`:** a boot-time code (F0, F1, FF, EE). It works only from the game's start, so turning it on needs a reset.
- **`widescreen`, `60fps`:** codes that make the picture wide or run the game at 60 fps (50 for PAL games), matched by name. Most come from Project64's Enhancements, where only these are taken: its other enhancements are fixes for its own plugins, mostly on by default there. "Always off" codes are left out: they turn a game's own widescreen off. The 60 fps setting uses the `60fps` flag. Codes from `joey64/60fps-community.txt` omit this flag so players can enable them manually in Cheats and read the warnings. The checked codes in `joey64/60fps.txt` retain it. `index.json` lists them per game in `"extras"`. 60 fps codes from other lists are left out of `dist/` unless `joey64/60fps-approved.tsv` lists them (source, key, cheat name): since 2026-12-16 only codes that passed our in-play speed check are offered in the automatic setting; Joey64's own (`joey64/60fps.txt`) are checked before they are added.
- **`needs_value`:** a `?` or `X` value with no options to pick from. Joey64 hides these for now.

**Parts.** A widescreen or 60 fps code that a list splits into numbered parts ("Sixty Frames - fps1" to "- fps5",
"Sixty Frames pt1" to "pt4") is joined into one cheat named without the number, codes in part order: every part
must be on, and Joey64 offers each of these cheats as a version on its own (Banjo-Tooie (U), 2026-11-29).

**Bulk lists.** libretro's bulk lists are left out and counted in `left_out`. A bulk list is more
than 40 cheats whose names differ only in their numbers, for example Turok's 30,911 "Soldier #42"
spawn codes.

## Updating

1. `tools/update-sources.sh` pulls the four sources and copies them in.
2. `tools/convert.py` writes `dist/`.

Review the change on `main`, then move the `release` branch to it. Nothing goes live
unreviewed. The app reads `release` and looks again whenever its copy is 15 minutes old, so a change reaches
players the next time they open Joey64.

## Widescreen finder

`tools/widescreen-finder.py <state.raw>` reads RDRAM from a mupen64plus save state and lists places a 4:3 aspect
lives, each with GameShark codes for 16:9: guPerspective call sites (the aspect argument, a3), floats near 4:3 that
code loads, and instructions building them. `tools/widescreen-sheet.py` puts screenshots of each try side by side.
A code it finds goes into `joey64/` only after it has been play-tested.

## Box art

`boxart/` holds Joey64's own covers for games ScreenScraper has none for, named `<rom md5>.png`, listed in `boxart/index.tsv` (`tools/boxart-index.py` writes it). The app reads them from the `release` branch like the cheat lists. See `boxart/README.md`.

## Compatibility page

`compat/` is how each game ran in Joey64's test runs on 16 handhelds (Adreno 8xx, 7xx, 6xx and Mali):
`tools/compat-page.py` builds `games.json` and `index.html` from the runs' results; `notes.tsv` holds hand-written
status and notes by No-Intro name; `release-check.tsv` holds the games run on the latest release, by device, with their
speeds. The Widescreen column comes from the app's own lists (automatic widescreen, a game's own 16:9 mode) and the cheats. Statuses: Runs, Starts, Broken, Not a game, Not checked yet. Games on the wanted
list get a Help wanted line and filter.

## Wanted states

`wanted/wanted.json` lists the games Joey64 asks players for a save state of (the in-app popup, after 5 minutes of
play): `{"version": 1, "games": [{"md5", "title", "kind", "need", "why", "enough"}]}`. `md5` is the ROM's in .z64
byte order, lower case; `kind` is `gameplay` (a state out in the game, checked by the app for a 3D scene) or
`problem` (a state where a game goes wrong, no 3D check); `need` is the line players see; `why` is ours
(`widescreen`, ...); `enough` is how many states we keep before the server answers 410. The server
(joey64 `server/reports`, `POST /v1/state`) and the app read it from the `release` branch, so a game added here
is asked for once `release` moves. Take a game off once its states are in.

## Speech models

`vru/` holds the speech model Joey64 downloads the first time Hey You, Pikachu! is played (vosk's small English
model, Apache 2.0, unchanged), read from the `release` branch like the rest. See `vru/README.md`.

## Weekly update

`.github/workflows/weekly-update.yml` runs Mondays (and by hand): `tools/update-sources.sh` pulls the sources and writes their commits into each `SOURCE.md`, `tools/convert.py` rebuilds `dist/`, and when anything changed the result goes on the `weekly-update` branch with a pull request into `main`. `release`, the branch Joey64 downloads, moves only after review: `git branch -f release main && git push origin release`.
