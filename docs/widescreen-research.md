# Widescreen code research (2026-11-29)

The aim: more games with a working 16:9 (and 21:9 where there is one) code under Settings › Video › Picture › Widescreen.
This page lists what we have, what the public code lists hold, and what is worth adding next.

## Summary

- **Already covered:** 102 header keys (about 60 titles counting each game once) have a widescreen code in `dist/`:
  54 from Project64's Enhancements, 49 from our own `joey64/widescreen.txt`, 16 from libretro (some keys are in more than one).
- **Public sources:** every public N64 widescreen list we could read carries the same codes Project64 already ships
  (they share an origin: retroben, Shenmue_Trilogy, superluigikart and others, 2016-17). They add **no new games**.
  The only game they name that we don't cover is Mario Party 3 (USA), and that exists only as an IPS ROM patch, not a
  code. Some lists carry other versions of codes for games we already cover (see "Other versions of covered games").
- **Our own finder:** the main session's widescreen finder runs play-tested 73 codes on 2026-11-22. **49 games** with
  no widescreen code in any list passed (43) or probably passed (6) those tests. None of them are in our data yet.
  They are written up below and staged, ready to add, in `docs/widescreen-finder-staging.txt`. That file is not
  read by `convert.py`.
- **Ports of those codes:** moved to 27 more copies of the same games (other regions and revisions) by matching their
  bytes in each copy's attract state (2026-11-29). Also staged; these copies are not play-tested yet.
- **Joey's own gameplay states (2026-11-29):** 17 codes ported into hacks and other copies. 13 of those are ports of
  Project64 codes (GPL-2.0-only) and were left out on Joey's word ("Leave them out"); 4 ports of our own codes stay staged.
  Finder leads screened from those states gave Paper Mario - TTYD64.
- **Mashing run:** in-play states for 22 games; screening their leads gave Super Mario 64 - Peach's Fury and WWF War Zone.
- **New candidate kind, the x0.75 projection hook (2026-11-30):** the way of Project64's Kirby 64 / F-Zero X codes, now in
  `tools/widescreen-finder.py`. Over the full run's attract states it gave 11 more: four F-1 World Grand Prix copies,
  five Kirby 64 copies (Japan x4, USA LodgeNet), Star Wars Episode I: Racer (aftermarket) and Rush 2 (LodgeNet).
- **Staged now: 94 codes**, all in `docs/widescreen-finder-staging.txt`, all waiting for one play-test batch at the end on
  16:9 devices (Joey: "find as many widescreen codes as possible then one big batch of testing at the end").
- **Name matching:** `convert.py` flags a cheat as widescreen when its name has `wide ?screen`, `anamorphic` or
  `16[-:x]9`. A sweep of every cheat in `dist/` for "wide", "aspect", "stretch", "letterbox", "field of view", "fov",
  "4:3" and "21:9" found no real widescreen code that it misses (details below).

## Sources

| Source | URL | Licence | What it gave |
|---|---|---|---|
| Project64 Enhancements (in `sources/project64/enhancements/`) | github.com/project64/project64 `Config/Enhancements`, our copy c2c0dcb (2026-11-19) | GPL-2.0-only | 54 keys. No commits to `Config/Enhancements` since our copy (checked 2026-11-29). |
| libretro-database (in `sources/libretro/`) | github.com/libretro/libretro-database `cht/Nintendo - Nintendo 64`, our copy f89f09c (2026-11-22) | CC BY-SA 4.0 | 16 keys. No commits since our copy. |
| RMG custom cheats (in `sources/rmg-custom/`) | github.com/Rosalie241/RMG `Data/Cheats/Custom`, our copy d16e254 (2026-11-04) | GPL-3.0 | No widescreen codes. No commits since our copy. |
| FZ / retroben (in `sources/fz-retroben/`) | github.com/mupen64plus-ae/mupen64plus-ae `mupencheat.default` | GPL-3.0 | No widescreen codes beyond the others. |
| mupen64plus-core `data/mupencheat.txt` (not a source of ours) | github.com/mupen64plus/mupen64plus-core (local copy in joey64-core) | GPL-2.0+ | No widescreen codes; only Jet Force Gemini's "Wide Screen Always Off". |
| gopher64 `data/cheats.json` (not a source of ours) | github.com/gopher64/gopher64 `data/cheats.json`, last changed 6c6d0f3 (2025-07-04) | GPL-3.0 | Its widescreen entries are the same games and codes as Project64's Enhancements. Nothing new. |
| AssemblerGames "N64 widescreen codes" | assemblergames.org/viewtopic.php?t=28808 (Shenmue_Trilogy, 2017-09-26) | none stated (forum post) | 25 codes for 21 games, all games already covered; IPS patches for Mario Party 2, Mario Party 3, Super Mario 64 (Dropbox links). |
| AssemblerGames "N64 Widescreen hacks" | assemblergames.org/viewtopic.php?t=28809 (2016) | none stated | Super Mario 64 (USA) 16:9 and 21:9 by gamemasterplc (same as the Dolphin thread); one unnamed NTSC-U code. |
| Dolphin forums "Super Mario 64 16:9, and 21:9 Gameshark Codes" | forums.dolphin-emu.org/Thread-super-mario-64-16-9-and-21-9-gameshark-codes (gamemasterplc, 2016-03-24) | none stated | Super Mario 64 (USA) 16:9 and 21:9, "laggy in some areas". |
| LaunchBox "N64 Widescreen Project" | forums.launchbox-app.com/files/file/3649 (Warped Polygon, 2022) | none stated | No codes: RetroArch option files for GLideN64's "Wide Adjusted" hack (we dropped GLideN64), plus the 15 games with their own 16:9 option (already in the app's `OwnWidescreen`). Its "Wide Adjusted" list of 71 games is where finder run 1 got its 49 games. |
| libretro forums "How to do proper N64 widescreen?" | forums.libretro.com/t/how-to-do-proper-n64-widescreen/34896 | n/a | No codes; GLideN64 settings only. |
| Joey64 widescreen finder, play tests 2026-11-22 | main session: `compat/results/pt-judged-*.tsv`, codes in `compat/pt-*.tsv` | ours (GPL-3.0-or-later) | 73 judged codes; 49 games with no other code pass or probably pass. |

**Could not read** (each failed once; not retried):
- Project64 forum "N64 Widescreen Codes/Patches" (forum.pj64-emu.com t=7903) and retroben's requests thread (t=4188): the
  forum's certificate doesn't match its host name, and reading it through the Wayback Machine wasn't allowed here.
  It is the thread the Emulation General wiki points to, so it may hold codes the other lists don't. Opening it in a
  browser by hand would settle it.
- GameHacking.org (403 to automated reads), the MiSTer forum's "N64 Widescreen Codes" thread (403), and the
  Emulation General wiki's "Widescreen hacks" / "Aspect ratio hacks" pages (403).

**Not usable:** Dolphin / Wii VC widescreen codes are PowerPC (Gecko) codes for the Wii's emulator, not N64 RAM; Wii U
VC's "hidden widescreen" is a VC emulator setting. ROM patches (IPS, Patcher64+) are not codes; turning one into
codes would mean downloading it first (Joey's OK) and it has no licence stated.

## Name matching (convert.py and the app)

- `convert.py` `WIDESCREEN = wide ?screen|anamorphic|16[-:x]9`; "always off" names are left as cheats.
- The app (`video/GameExtras.kt`) takes a game's widescreen codes from the first list in `CheatLogic.SOURCES` order
  (`joey64`, `project64`, `rmg-custom`, `fz-retroben`, `libretro`) that has any, so a `joey64` entry hides the other
  lists' codes for that key. The shape is 21:9 when the name has "21:9", otherwise 16:9; the label comes from
  "16:9" / "21:9" in the name.
- Swept every cheat name in `dist/` for "wide", "aspect", "stretch", "letterbox", "field of view", "fov", "4:3",
  "21:9", "hor+" that is not flagged. None is a widescreen code: "Wide wrestler" (No Mercy), "Wide Tanks" (BattleTanx),
  "Wide Vision" (Rogue Squadron, `8011A841 0009`) and "Wide View" (Perfect Dark, `800705CC 003E`): one-byte
  writes, not an aspect value (Rogue Squadron has Project64's widescreen code; Perfect Dark has its own 16:9 option), "Field of View" (Beetle Adventure Racing, a camera zoom), "Always In Letterbox Mode"
  (Ocarina of Time) and stretched-graphics joke codes.
- Gap for later lists: a code named only "21:9", "Ultrawide" or "Aspect ratio" (without "widescreen" or "16:9") would
  not be flagged. No such name exists today. Adding `21[-:x]9|ultra ?wide` to the pattern would cover it.

## Already in our data

One row per header key that has a widescreen code in `dist/` today, with the lists it comes from.

| Game | Key | Lists |
|---|---|---|
| 1080 Snowboarding (JU) (M2) | `1FBAF161-2C1C54F1-41` | project64 |
| 64 Trump Collection - Alice no Wakuwaku Trump World (Japan) | `7A6081FC-FF8F7A78-4A` | joey64 |
| Star Wars - Rogue Squadron (U) | `66A24BEC-2EADD94F-45` | project64 |
| AI Shougi 3 (Japan) | `8CC182A6-C2D0CAB0-4A` | joey64 |
| Bakushou Jinsei 64 - Mezase! Resort Ou (Japan) | `88CF980A-8ED52EB5-4A` | joey64 |
| Banjo-Kazooie (Europe) (En,Fr,De) | `733FCCB1-444892F9-50` | joey64 |
| Banjo-Kazooie (U) (V1.0) | `A4BF9306-BF0CDFD1-45` | project64 |
| Banjo-Kazooie (U) (V1.1) | `CD7559AC-B26CF5AE-45` | project64 |
| Banjo-Tooie (U) | `C2E9AA9A-475D70AA-45` | libretro |
| Beetle Adventure Racing! (Europe) (En,Fr,De) | `A1B64A61-D014940B-50` | joey64 |
| Beetle Adventure Racing! (U) (M3) | `EDF419A8-BF1904CC-45` | libretro, project64 |
| Bomberman 64 (U) | `F568D51E-7E49BA1E-45` | project64 |
| Bomberman Hero (Europe) | `D85C4E29-88E276AF-50` | joey64 |
| Bomberman Hero (U) | `4446FDD6-E3788208-45` | libretro, project64 |
| Bomberman Hero - Mirian Oujo wo Sukue! (J) | `67FF12CC-76BF0212-4A` | project64 |
| Chopper Attack (Europe) | `2E359339-3FA5EDA6-50` | joey64 |
| Chopper Attack (USA) | `214CAD94-BE1A3B24-45` | joey64 |
| Diddy Kong Racing (E) (M3) (V1.0) | `FD73F775-9724755A-50` | project64 |
| Diddy Kong Racing (E) (M3) (V1.1) | `596E145B-F7D9879F-50` | project64 |
| Diddy Kong Racing (J) | `7435C9BB-39763CF4-4A` | project64 |
| Diddy Kong Racing (U) (M2) (V1.0) | `53D440E7-7519B011-45` | project64 |
| Diddy Kong Racing (U) (M2) (V1.1) | `E402430D-D2FCFC9D-45` | project64 |
| Dinosaur Planet (U) (Beta) (Unreleased) | `906C3F77-CE495EA1-45` | project64 |
| Disney's Donald Duck - Goin' Quackers (U) (M4) | `C16C421B-A21580F7-45` | project64 |
| Donkey Kong 64 (U) | `EC58EABF-AD7C7169-45` | libretro |
| Doubutsu no Mori (J) | `BD8E206D-98C35E1C-4A` | project64 |
| Extreme-G (Japan) | `EE802DC4-690BD57D-4A` | joey64 |
| Extreme-G (USA) | `FDA245D2-A74A3D47-45` | joey64 |
| F-ZERO X (U) | `B30ED978-3003C9F9-45` | libretro, project64 |
| GoldenEye 007 (Europe) | `0414CA61-2E57B8AA-50` | joey64 |
| GoldenEye 007 (Japan) | `A24F4CF1-A82327BA-4A` | joey64 |
| GoldenEye 007 (U) | `DCBC50D1-09FD1AA3-45` | joey64 |
| International Superstar Soccer 64 (Europe) | `E2D37CF0-F57E4EAE-50` | joey64 |
| International Superstar Soccer 64 (USA) | `5F2763C4-62412AE5-45` | joey64 |
| Jet Force Gemini (U) | `8A6009B6-94ACE150-45` | libretro |
| Jikkyou World Soccer 3 (Japan) | `E0A79F8C-32CC97FA-4A` | joey64 |
| Kirby 64 - The Crystal Shards (Europe) | `0D93BA11-683868A6-50` | joey64 |
| Kirby 64 - The Crystal Shards (U) | `46039FB4-0337822C-45` | joey64, project64 |
| Knife Edge - Nose Gunner (Japan) | `931AEF3F-EF196B90-4A` | joey64 |
| Knife Edge - Nose Gunner (USA) | `FCE0D799-65316C54-45` | joey64 |
| Legend of Zelda, The - Ocarina of Time (USA) (Beta) | `48CA05F4-F7E96D83-45` | joey64 |
| Legend of Zelda, The - Ocarina of Time (USA) (LodgeNet) | `67C8B137-1CDE6113-47` | joey64 |
| Legend of Zelda, The - Ocarina of Time (USA) (Rev 2) | `693BA2AE-B7F14E9F` | libretro |
| Mario Golf (Europe) | `62E957D0-7FC15A5D-50` | joey64 |
| Mario Golf (U) | `664BA3D4-678A80B7-45` | joey64, project64 |
| Mario Golf (USA) (LodgeNet) | `D563C370-F3589C74-47` | joey64 |
| Mario Kart 64 (Europe) | `C3B6DE9D-65D2DE76-50` | joey64 |
| Mario Kart 64 (U) | `3E5055B6-2E92DA52-45` | joey64, libretro, project64 |
| Mario Party (E) (M3) | `9C663069-80F24A80-50` | project64 |
| Mario Party (J) | `ADA815BE-6028622F-4A` | joey64, project64 |
| Mario Party (U) | `2829657E-A0621877-45` | joey64, project64 |
| Mario Party 2 (E) (M5) | `82380387-DFC744D9-50` | project64 |
| Mario Party 2 (J) | `ED567D0F-38B08915-4A` | project64 |
| Mario Party 2 (U) | `9EA95858-AF72B618-45` | project64 |
| Mario Story (J) | `3BA7CDDC-464E52A0-4A` | joey64, project64 |
| Mario Tennis (U) | `5001CF4F-F30CB3BD-45` | libretro, project64 |
| Mortal Kombat Mythologies - Sub-Zero (Europe) | `FF44EDC4-1AAE9213-50` | joey64 |
| Mortal Kombat Mythologies - Sub-Zero (U) | `C34304AC-2D79C021-45` | project64 |
| Mystical Ninja Starring Goemon (Europe) | `F5360FBE-2BF1691D-50` | joey64 |
| Mystical Ninja Starring Goemon (U) | `FCBCCB21-72903C6B-45` | project64 |
| Nintendo All-Star! Dairantou Smash Brothers (J) | `67D20729-F696774C-4A` | project64 |
| Olympic Hockey Nagano 98 (Europe) | `AE2D3A35-24F0D41A-50` | joey64 |
| Olympic Hockey Nagano 98 (Japan) | `90F43037-5C5370F5-4A` | joey64 |
| Olympic Hockey Nagano 98 (USA) | `7EC22587-EF1AE323-45` | joey64 |
| Paper Mario (E) | `19AB29AF-C71BCD28-50` | joey64 |
| Paper Mario (U) | `65EEE53A-ED7D733C-45` | joey64, libretro, project64 |
| Paper Mario (U) (LodgeNet) | `2FF13B12-FBF45935-47` | joey64 |
| Pokemon Snap (U) | `CA12B547-71FA4EE4-45` | libretro, project64 |
| Pokemon Stadium (U) (V1.0) | `90F5D9B3-9D0EDCF0-45` | project64 |
| Rayman 2 - The Great Escape (Europe) (En,Fr,De,Es,It) | `60D5E10B-8BEDED46-50` | joey64 |
| Rayman 2 - The Great Escape (U) (M5) | `F3C5BF9B-160F33E2-45` | project64 |
| Resident Evil 2 (USA) | `2F493DD0-2E64DFD9-45` | libretro |
| Rugrats - Scavenger Hunt (U) | `0C02B3C5-9E2511B8-45` | project64 |
| S.C.A.R.S. (USA) | `769147F3-2033C10E-45` | joey64 |
| Simpson Kart 64 (World) (Aftermarket) (Pirate) | `1DF3C374-B2AE5447-45` | joey64 |
| Sin and Punishment: Sora no Kōkeisha (J) [T] | `B73AB6F6-296267DD-45` | project64 |
| Star Fox 64 (Japan) | `FFCAA7C1-68858537-4A` | joey64 |
| Star Fox 64 (U) (V1.0) | `A7D015F8-2289AA43-45` | project64 |
| Star Fox 64 (U) (V1.1) | `BA780BA0-0F21DB34-45` | libretro, project64 |
| Star Fox 64 (USA) (LodgeNet) | `955CE1F8-166B4F4C-47` | joey64 |
| Star Soldier - Vanishing Earth (Japan) (En) | `B703EB23-28AAE53A-4A` | joey64 |
| Star Soldier - Vanishing Earth (Japan) (En) (Beta) (1998-03-10) | `95DD459F-4A9DC24D-00` | joey64 |
| Star Soldier - Vanishing Earth (U) | `DDD93C85-DAE381E8-45` | project64 |
| Star Wars Episode I - Racer (U) | `72F70398-6556A98B-45` | project64 |
| Super Mario 64 (U) | `635A2BFF-8B022326-45` | libretro, project64 |
| Super Smash Bros. (U) | `916B8B5B-780B85A4-45` | libretro, project64 |
| Superman (U) (M3) | `A2E8F35B-C9DC87D9-45` | project64 |
| Tecto (World) (v1.0) (N64brew Game Jam 2020) (Aftermarket) (Unl) | `9BF7486D-F686C269-45` | joey64 |
| Tecto (World) (v1.1) (Aftermarket) (Unl) | `61B31599-C5C01857-45` | joey64 |
| The Legend of Zelda - Majora's Mask (U) | `5354631C-03A2DEF0-45` | project64 |
| The Legend of Zelda - Ocarina of Time (E) (M3) (V1.0) | `B044B569-373C1985-50` | project64 |
| The Legend of Zelda - Ocarina of Time (E) (M3) (V1.1) | `B2055FBD-0BAB4E0C-50` | project64 |
| The Legend of Zelda - Ocarina of Time (U) (GC) | `F3DD35BA-4152E075-45` | project64 |
| The Legend of Zelda - Ocarina of Time (U) (V1.0) | `EC7011B7-7616D72B-45` | project64 |
| The Legend of Zelda - Ocarina of Time (U) (V1.1) | `D43DA81F-021E1E19-45` | project64 |
| The Legend of Zelda - Ocarina of Time (U) (V1.2) | `693BA2AE-B7F14E9F-45` | project64 |
| Tommy Thunder (USA) (Proto) (1997-10-01) | `21260D94-06AE1DFE-45` | joey64 |
| Turok - Dinosaur Hunter (U) (V1.0) | `2F70F10D-5C4187FF-45` | project64 |
| Wave Race 64 (U) (V1.0) | `7DE11F53-74872F9D-45` | project64 |
| Wave Race 64 - Kawasaki Jet Ski (USA) (Rev 1) | `492F4B61-04E5146A-45` | libretro |
| Wild Choppers (Japan) | `0CEBC4C7-0C9CE932-4A` | joey64 |
| Zelda no Densetsu - Mujura no Kamen - Zelda Collection Version (J) (GC) | `8473D0C1-23120666-4A` | project64 |

## Other versions of covered games (public lists)

Codes on the forum lists that differ from what we ship, for games that already have one. None adds a game. They are
forum posts with no licence stated, so they are recorded here, not added.

| Game | Region | Code on the list | Source | In our data | Notes |
|---|---|---|---|---|---|
| Super Mario 64 | USA `635A2BFF-8B022326-45` | 16:9: `8127D91C 2400` `81325014 0808` `81325016 0000` `81325018 4486` `8132501A 6000` `81200000 3C11` `81200002 3FAA` `81200004 4491` `81200006 A000` `81200008 4487` `8120000A 7000` `8120000C 460E` `8120000E A382` `81200010 080C` `81200012 9407` `81200014 0000` `81200016 0000`; 21:9: the same with `81200002 3FE0` | Dolphin forums (gamemasterplc, 2016-03-24); AssemblerGames t=28809 | No (we have Project64's shorter 16:9 and 21:9) | Puts a routine at 0x80200000; "laggy in some areas". Project64's needs nothing of that, so no reason to switch. |
| Banjo-Kazooie | USA V1.1 `CD7559AC-B26CF5AE-45` | `8127683C 4334` `81276840 4334` `81276848 4308` `81276850 4308` `81274B74 3FE6` | AssemblerGames t=28808 | Partly: Project64's lacks the two `4308` lines | The extra lines widen the clipping too ("retroben helped with fixing clipping issues"). Worth an A/B: objects popping at the screen edges with Project64's? |
| Banjo-Kazooie | USA V1.0 `A4BF9306-BF0CDFD1-45` | `81277A0C 4334` `81277A10 4334` `81277A18 4308` `81277A20 4308` `81275D24 3FE6` | AssemblerGames t=28808 | Partly (same two lines) | As above. |
| Mario Kart 64 | USA `3E5055B6-2E92DA52-45` | `81150148 3FE3` `D10DC532 0001` `81150148 4063` `D10DC532 0002` `81150148 3F63` `810946BA 3FE3` `810947EE 3FE3` | AssemblerGames t=28808 (Shenmue_Trilogy with superluigikart) | Partly: Project64's has the 81150148 part; ours (8572db2) sets the screen aspect | `810946BA`/`810947EE` are two more aspect words. Ours already passed a race test; leave it. |
| Mario Party | USA / Japan / Europe | USA `8101D5F2 3FE3` `8104B0B6 4455`; Japan `8101D522 3FE3` `8104AF36 4455`; Europe `8101E3D2 3FE3` `8104D15A 4455` | AssemblerGames t=28808 | No (Project64's longer code, and ours for USA/Japan) | "Boards in 4:3". Ours and Project64's cover these keys. |
| Pokemon Snap | USA `CA12B547-71FA4EE4-45` | `81040E90 3FE3` | AssemblerGames t=28808 | No (Project64's longer code) | A reply says it "doesn't do anything" on a GameShark 3.3. Project64's is the one to keep. |
| F-Zero X | USA `B30ED978-3003C9F9-45` | `81082A94 3C1B` `81082A96 43D5` `81082AA0 AFBB` | AssemblerGames t=28808 | No | Marked "Vert-": changes the vertical view, not a widescreen code. |
| Majora's Mask | USA `5354631C-03A2DEF0-45` | `8113F834 3C07` `8113F836 3FE3` | AssemblerGames t=28808 | Yes (Project64's is the same) | One reply on an EverDrive saw only "99 hearts"; no confirmed console test. |
| Mario Party 2, Mario Party 3, Super Mario 64 | USA | IPS ROM patches (Dropbox links in t=28808) | AssemblerGames t=28808 | MP2 and SM64 have codes; **Mario Party 3: none** | A patch, not a code; not downloaded. Mario Party 3 is the one public lead for a new game. |

The rest of the t=28808 list (Mario Tennis, Diddy Kong Racing 1.1, Bomberman Hero, Doubutsu no Mori, Turok 1.0,
Rugrats Scavenger Hunt, Star Fox 64, Ocarina of Time GC and 1.2, Superman, Mario Party 2 Japan/Europe, Paper Mario,
Pokemon Stadium, Super Smash Bros., Wave Race 64, Beetle Adventure Racing) matches Project64's Enhancements line for line
(Diddy Kong Racing 1.1's is the first three of Project64's five lines).

## Finder codes that passed play tests, not in our data yet

The main session's widescreen finder (`tools/widescreen-finder.py`, runs 1 to 3 over the attract-pass save states)
found these, and its play tests on 2026-11-22 judged them: N64 Start then A every 3 s from a state and from power-on,
shots looked at by hand (`compat/results/pt-judged-o2p/o3p/rp5.tsv`). "Pass" means the 3D scene was wider with the
right shapes and the HUD in place; 2D menus and text stretch, as with every code we have. Keys are read from our ROMs'
headers. They are codes we made, so GPL-3.0-or-later, and can go in `joey64/widescreen.txt`. The queue says Joey sees
a sheet before they go in (queue "Widescreen run 2 sorted"), so they are staged in `docs/widescreen-finder-staging.txt`,
not added.

The site column says how the finder found it: `callN` = a guPerspective call's aspect argument (`lui a3, 0x3FE3` =
1.777), `immN` = an instruction building 4:3, `dataN` = a float 4:3 in RAM.

| Game | Key | Code | Source | Already in our data | Play test |
|---|---|---|---|---|---|
| 007 - The World Is Not Enough (USA) | `033F4C13-319EE7A7-45` | `810386B0 3C07 810386B2 3FE3` | finder (call2-800386C0), play test Retroid Pocket 5, 2026-11-22 | no | pass: title, level, HUD |
| 64 Oozumou (Japan) | `9C961069-F5EA488D-4A` | `81004D00 3C07 81004D02 3FE3` | finder (call0-80004D10), play test Odin 3 Portal, 2026-11-22 | no | pass: bout from boot and state |
| Army Men - Sarge's Heroes (USA) | `862C0657-8DFD896D-45` | `81009DB4 3C07 81009DB6 3FE3` | finder (call0-80009E00), play test Retroid Pocket 5, 2026-11-22 | no | pass: play, HUD |
| Automobili Lamborghini (USA) | `41B25DC4-1B726786-45` | `81004194 3C07 81004196 3FE3` | finder (call1-800041AC), play test Odin 3 Portal, 2026-11-22 | no | pass: race, HUD in place |
| Banjo to Kazooie no Daibouken (Japan) | `5168D520-CA5FCD0D-4A` | `81274B74 3FE6 81274B76 B74F` | finder (data0-80274B74), play test Odin 2 Portal, 2026-11-22 | no | pass: title + intro, text boxes in place |
| BattleTanx (USA) | `6AA4DDE7-E3E2F4E7-45` | `810A3BD4 3C07 810A3BD6 3FE3` | finder (call0-800A3BE4), play test Odin 3 Portal, 2026-11-22 | no | pass: play, HUD; 2D menus stretch |
| Bird Kart (World) (Demo 2) (Aftermarket) (Unl) | `94E57A84-CB14C438-45` | `810DA1FC 3FE3 810DA1FE 8E39` | finder (data0-800DA1FC), play test Odin 2 Portal, 2026-11-22 | no | pass: race, HUD |
| California Speed (USA) | `AC16400E-CF5D071A-45` | `810CF550 3C07 810CF552 3FE3` | finder (call0-800CF58C), play test Retroid Pocket 5, 2026-11-22 | no | pass: race, HUD |
| Centre Court Tennis (Europe) | `DCCF2134-9DD63578-50` | `810F2D70 3FE3 810F2D72 8E39` | finder (data0-800F2D70), play test Odin 3 Portal, 2026-11-22 | no | pass: match from boot |
| Custom Robo (Japan) | `83CB0B87-7E325457-4A` | `8116EEDC 3C07 8116EEDE 3FE3` | finder (call2-8016EEF0), play test Odin 2 Portal, 2026-11-22 | no | pass: play, HUD |
| Densha de Go! 64 (Japan) | `17C54A61-4A83F2E7-4A` | `81184556 3FE3 8118455A 8E39` | finder (imm4-80184554), play test Retroid Pocket 5, 2026-11-22 | no | pass: driving, HUD, pause |
| Donald Duck - Quack Attack (Europe) (En,Fr,De,Es,It) | `3DF17480-193DED5A-50` | `81093FA4 3C07 81093FA6 3FE3` | finder (call1-80093FAC), play test Odin 2 Portal, 2026-11-22 | no | pass: play, HUD |
| F1 Racing Championship (Europe) (En,Fr,De,Es,It) | `3CECBCB8-6126BF07-50` | `810E59CA 3FE3 810E59CE 8E39` | finder (imm2-800E59C8), play test Odin 2 Portal, 2026-11-22 | no | pass: race, HUD |
| Ganbare Goemon - Dero Dero Douchuu Obake Tenkomori (Japan) | `457B9CD9-09C55352-4A` | `810D56A8 3C07 810D56AA 3FE3` | finder (call0-800D56C4), play test Retroid Pocket 5, 2026-11-22 | no | pass: play, HUD |
| Ganbare Goemon - Neo Momoyama Bakufu no Odori (Japan) | `832C168B-56A2CDAE-4A` | `81017ACC 3C07 81017ACE 3FE3` | finder (call1-80017AE0), play test Odin 3 Portal, 2026-11-22 | no | pass: play, HUD |
| Glover 2 (USA) (Proto 1) | `8E9F21D2-DC19C5AB-45` | `81113C80 3C07 81113C82 3FE3` | finder (call0-80113C84), play test Odin 2 Portal, 2026-11-22 | no | pass: play, HUD |
| Goemon's Great Adventure (USA) | `4252A5AD-AE6FBF4E-45` | `810D79C8 3C07 810D79CA 3FE3` | finder (call0-800D79E4), play test Retroid Pocket 5, 2026-11-22 | no | pass: play, HUD |
| Hybrid Heaven (USA) | `102888BF-434888CA-45` | `81007EBC 3C07 81007EBE 3FE3` | finder (call0-80007ED4), play test Odin 3 Portal, 2026-11-22 | no | pass: play + item menu |
| J.League Eleven Beat 1997 (Japan) | `4FBFA429-6920BB15-4A` | `810094AC 3C07 810094AE 3FE3` | finder (call0-800094B0), play test Odin 2 Portal, 2026-11-22 | no | pass: match, HUD |
| Kakutou Denshou - F-Cup Maniax (Japan) | `4F29474F-30CB707A-4A` | `81002DB4 3C07 81002DB6 3FE3` | finder (call0-80002DC4), play test Retroid Pocket 5, 2026-11-22 | no | pass: fights, HUD |
| Last Legion UX (Japan) | `7F304099-52CF5276-4A` | `81050352 3FE3 8105035A 8E39` | finder (imm2-80050350), play test Odin 2 Portal, 2026-11-22 | no | pass: play, HUD |
| Legend of Zelda, The - The Sealed Palace (USA) (v1.3) (Aftermarket) (Pirate) | `A7C17E96-56D0B621-45` | `810AACD0 3C07 810AACD2 3FE3` | finder (call2-800AACD4), play test Retroid Pocket 5, 2026-11-22 | no | pass: play, HUD (OoT hack) |
| Lylat Wars (Australia) (En,Fr,De) | `2483F22B-136E025E-55` | `81003224 3C07 81003226 3FE3` | finder (call0-8000323C), play test Odin 3 Portal, 2026-11-22 | no | pass: Corneria flight, HUD and comms box |
| Mario Golf 64 (Japan) | `D48944D1-B0D93A0E-4A` | `8102D51C 3C07 8102D51E 3FE3` | finder (call1-8002D550), play test Odin 2 Portal, 2026-11-22 | no | pass: course, HUD |
| Megatextures (World) (Demo) (N64brew Game Jam 2023) (Aftermarket) (Unl) | `61F1AEF8-5E8D0A5C-20` | `81007C08 3C07 81007C0A 3FE3` | finder (call0-80007C18), play test Retroid Pocket 5, 2026-11-22 | no | pass: demo scene only (tech demo) |
| Mystical Ninja 2 Starring Goemon (Europe) (En,Fr,De) | `7F9345D3-841ECADE-50` | `810D8E68 3C07 810D8E6A 3FE3` | finder (call0-800D8E84), play test Retroid Pocket 5, 2026-11-22 | no | pass: play, HUD |
| NASCAR 99 (USA) | `23749578-80DC58FD-45` | `810097F4 3C07 810097F6 3FE3` | finder (call0-80009804), play test Odin 2 Portal, 2026-11-22 | no | pass: race, HUD, pause menu |
| NFL Quarterback Club 98 (USA) | `D89BE2F8-99C97ADF-45` | `81025728 3C07 8102572A 3FE3` | finder (call0-80025738), play test Retroid Pocket 5, 2026-11-22 | no | pass: plays, HUD |
| New Tetris, The (Europe) | `E61CFF0A-CE1C0D71-50` | `810A6008 3C07 810A600A 3FE3` | finder (call0-800A6020), play test Odin 3 Portal, 2026-11-22 | no | pass: play |
| Nightmare Creatures (USA) | `2857674D-CC4337DA-45` | `81074D16 3FE3 81074D1A 8E39` | finder (imm1-80074D14), play test Odin 2 Portal, 2026-11-22 | no | pass: play, intro text |
| Nuclear Strike 64 (USA) | `4998DDBB-F7B7AEBC-45` | `8101024C 3C07 8101024E 3FE3` | finder (call0-8001028C), play test Retroid Pocket 5, 2026-11-22 | no | pass: mission, HUD (data4 code same picture) |
| Penny Racers (USA) | `73ABB1FB-9CCA6093-45` | `81220320 3C07 81220322 3FE3` | finder (call1-80220328), play test Odin 3 Portal, 2026-11-22 | no | pass: race, HUD, map |
| Rat Attack! (USA) | `0304C48E-AC4001B8-45` | `810145AC 3C07 810145AE 3FE3` | finder (call0-800145D4), play test Odin 3 Portal, 2026-11-22 | no | pass: play |
| San Francisco Rush - Extreme Racing (USA) (En,Fr,De) | `2A6B1820-6ABCF466-45` | `81064E00 3C07 81064E02 3FE3` | finder (call0-80064E08), play test Odin 3 Portal, 2026-11-22 | no | pass: race, HUD, menus |
| Shin Nihon Pro Wrestling Toukon Road - Brave Spirits (Japan) | `EF703CA4-4D4A9AC9-4A` | `8100CBD0 3C07 8100CBD2 3FE3` | finder (call1-8000CBDC), play test Odin 2 Portal, 2026-11-22 | no | pass: match, HUD, name entry |
| Slasher Kart 64 (World) (Aftermarket) (Pirate) | `D1B97B8F-7E77421D-45` | `812A5A3C 3C07 812A5A3E 3FE3` | finder (call2-802A5A54), play test Retroid Pocket 5, 2026-11-22 | no | pass: race, HUD |
| Tamiya Racing 64 (USA) (Proto) | `37955E65-C6F2B7B3-00` | `8100242E 3FE3 81002432 8E39` | finder (imm2-8000242C), play test Odin 3 Portal, 2026-11-22 | no | pass: whole race to Game Over |
| Tonic Trouble (USA) (Rev 1) | `EF9E9714-C03B2C7D-45` | `81080680 3C07 81080682 3FE3` | finder (call0-80080688), play test Odin 3 Portal, 2026-11-22 | no | pass: play + menus |
| Twisted Edge - Extreme Snowboarding (USA) | `BBC99D32-117DAA80-45` | `81002FE8 3C07 81002FEA 3FE3` | finder (call0-80003000), play test Retroid Pocket 5, 2026-11-22 | no | pass: race, HUD, pause |
| WCW Nitro (USA) | `D4C45A1A-F425B25E-45` | `810315E2 3FE3 810315E6 8E39` | finder (imm1-800315E0), play test Odin 3 Portal, 2026-11-22 | no | pass: matches |
| Wetrix (USA) (En,Fr,De,Es,It,Nl) | `CEA8B54F-7F21D503-45` | `81025494 3C07 81025496 3FE3` | finder (call0-800254A4), play test Odin 3 Portal, 2026-11-22 | no | pass: play |
| Whack 'n' Roll (USA) (v0.8.2) (Beta) (1998-02-05) | `99DEEFD1-3F86CD83-00` | `8115C370 3C07 8115C372 3FE3` | finder (call0-8015C374), play test Odin 2 Portal, 2026-11-22 | no | pass: play, HUD, title |
| Wheel of Fortune (USA) | `E896092B-DC244D4E-45` | `81016CC6 3FE3 81016CCA 8E39` | finder (imm1-80016CC4), play test Retroid Pocket 5, 2026-11-22 | no | pass: game, wheel, board |
| Dual Heroes (USA) | `A62230C3-F0834488-45` | `811447AC 3C07 811447AE 3FE3` | finder (call1-801447C0), play test Odin 3 Portal, 2026-11-22 | no | probably fine: boot stops at name entry; state fight fine |
| Monaco Grand Prix (USA) | `28768D6D-B379976C-45` | `810E3F1A 3FE3 810E3F1E 8E39` | finder (imm6-800E3F18), play test Odin 2 Portal, 2026-11-22 | no | probably fine: boot held at the Controller Pak prompt; state race wide and right |
| Pokemon Stadium 2 (Europe) | `2952369C-B6E4C3A8-50` | `8103A7C8 3C07 8103A7CA 3FE3` | finder (call0-8003A7E0), play test Odin 2 Portal, 2026-11-22 | no | probably fine: boot held at the Transfer Pak message; state menus fine |
| Pokemon Stadium Kin Gin (Japan) | `EE4FD7C2-9CF1D938-4A` | `8103A5E8 3C07 8103A5EA 3FE3` | finder (call0-8003A600), play test Retroid Pocket 5, 2026-11-22 | no | probably fine: boot stops at its Transfer Pak message; state fine |
| Triple Play 2000 (USA) | `FE4B6B43-081D29A7-45` | `810D56EA 3FE3 810D56EE 8E39` | finder (imm1-800D56E8), play test Odin 2 Portal, 2026-11-22 | no | probably fine: menu sits over the field; field itself wide |
| WCW vs. nWo - World Tour (USA) (Rev 1) | `71BE60B9-1DDBFB3C-45` | `81006892 3FE3 8100689E 8E39` | finder (imm3-80006890), play test Odin 2 Portal, 2026-11-22 | no | probably fine: boot held at the Controller Pak note; state ring fine |
| Lode Runner 3-D (USA) | `255018DF-57D6AE3A-45` | `810B0F62 3FE3 810B0F66 8E39` | finder (imm11-800B0F60), play test Odin 2 Portal, 2026-11-22 | no | needs another look: stage select only, no gameplay reached |
| Midway's Greatest Arcade Hits - Volume 1 (USA) | `E4B35E4C-1AC45CC9-45` | `8103BC6A 3FE3 8103BC6E 8E39` | finder (imm1-8003BC68), play test Odin 3 Portal, 2026-11-22 | no | needs another look: only the 3D arcade lobby widens; the 2D games stretch |
| Rush 2 - Extreme Racing USA (USA) | `EDD6E031-68136013-45` | `8107CB58 3C07 8107CB5A 3FE3` | finder (call0-8007CB60), play test Retroid Pocket 5, 2026-11-22 | no | needs another look: race fine, but two shots look at the sky / a wall: replay camera or the code |
| 64 Trump Collection - Alice no Wakuwaku Trump World (Japan) | `7A6081FC-FF8F7A78-4A` | `810D70D6 3FE3 810D70DA 8E39` | finder (imm5-800D70D4), play test Odin 2 Portal, 2026-11-22 | yes (other code) | pass: story scenes fill 16:9, text boxes in place; one room scene (state 15 s) stays 4:3 with bars (Odin 3 Portal) |
| Bakushou Jinsei 64 - Mezase! Resort Ou (Japan) | `88CF980A-8ED52EB5-4A` | `8102E732 3FE3 8102E736 8E39` | finder (imm5-8002E730), play test Odin 2 Portal, 2026-11-22 | yes (other code) | pass: menus + board play wide, text in place (Odin 3 Portal) |
| Banjo-Kazooie (USA) (Rev 1) | `CD7559AC-B26CF5AE-45` | `81274B74 3FE6 81274B76 B74F` | finder (data0-80274B74), play test Retroid Pocket 5, 2026-11-22 | yes (other code) | pass: title + intro cutscene, text boxes in place |
| Donald Duck - Goin' Quackers (USA) (En,Fr,De,Es,It) | `C16C421B-A21580F7-45` | `810941C4 3C07 810941C6 3FE3` | finder (call1-800941CC), play test Odin 3 Portal, 2026-11-22 | yes (other code) | pass: play |
| Doubutsu no Mori (Japan) | `BD8E206D-98C35E1C-4A` | `810CB180 3C07 810CB182 3FE3` | finder (call2-800CB184), play test Retroid Pocket 5, 2026-11-22 | yes (other code) | pass: train intro, name entry |
| Extreme-G (Japan) | `EE802DC4-690BD57D-4A` | `810FBFB4 3C07 810FBFB6 3FE3` | finder (call6-800FBFE8), play test Odin 2 Portal, 2026-11-22 | yes (other code) | pass: race + HUD at edges; the white screen at boot 30 s and state 15 s is the game's own (same with no code, Odin 3 Portal) |
| International Superstar Soccer 64 (USA) | `5F2763C4-62412AE5-45` | `8105F6B4 3C07 8105F6B6 3FE3` | finder (call4-8005F6CC), play test Odin 2 Portal, 2026-11-22 | yes (other code) | pass: match, HUD + radar in place |
| Jikkyou World Soccer 3 (Japan) | `E0A79F8C-32CC97FA-4A` | `81104780 3FE3 81104782 8E39` | finder (data8-80104780), play test Odin 2 Portal, 2026-11-22 | yes (other code) | pass: match, HUD + radar in place |
| Kirby 64 - The Crystal Shards (Europe) | `0D93BA11-683868A6-50` | `8121DD00 3FDD 8121DD02 DDDD` | finder (data11-8021DD00), play test Odin 2 Portal, 2026-11-22 | yes (other code) | pass: tutorial play, text boxes in place |
| Mario Golf (Europe) | `62E957D0-7FC15A5D-50` | `8102F21A 3FE3 8102F21E 8E39` | finder (imm8-8002F218), play test Odin 2 Portal, 2026-11-22 | yes (other code) | pass: play, HUD at edges |
| Mario Kart 64 (Europe) | `C3B6DE9D-65D2DE76-50` | `812A50A0 3C07 812A50A2 3FE3` | finder (call11-802A509C), play test Odin 2 Portal, 2026-11-22 | yes (other code) | pass: race, HUD at edges |
| Mario Party (Japan) | `ADA815BE-6028622F-4A` | `8101D522 3FE3 8101D526 8E39` | finder (imm8-8001D520), play test Odin 2 Portal, 2026-11-22 | yes (other code) | pass: board play wide, HUD at the corners (Odin 3 Portal) |
| Mystical Ninja Starring Goemon (USA) | `FCBCCB21-72903C6B-45` | `81017F3C 3C07 81017F3E 3FE3` | finder (call1-80017F50), play test Odin 3 Portal, 2026-11-22 | yes (other code) | pass: play, HUD |
| S.C.A.R.S. (USA) | `769147F3-2033C10E-45` | `8101C66E 3FE1` | finder (imm10-8001C66C), play test Odin 2 Portal, 2026-11-22 | yes (other code) | pass: race, HUD at edges |
| Wave Race 64 - Kawasaki Jet Ski (USA) | `7DE11F53-74872F9D-45` | `811E0F52 3FE3 811E0F5E 8E39` | finder (imm2-801E0F50), play test Retroid Pocket 5, 2026-11-22 | yes (other code) | pass: race, HUD |
| Wild Choppers (Japan) | `0CEBC4C7-0C9CE932-4A` | `8100B04A 3FE3 8100B056 8E39` | finder (imm5-8000B048), play test Odin 2 Portal, 2026-11-22 | yes (other code) | pass: flight play wide, HUD at the edges (Odin 3 Portal) |
| Rayman 2 - The Great Escape (USA) (En,Fr,De,Es,It) | `F3C5BF9B-160F33E2-45` | `81099ED4 3C07 81099ED6 3FE3` | finder (call1-80099EDC), play test Odin 2 Portal, 2026-11-22 | yes (other code) | probably fine: intro cutscenes and title only |
| AI Shougi 3 (Japan) | `8CC182A6-C2D0CAB0-4A` | `81134EA6 3FE3 81134EAA 8E39` | finder (imm3-80134EA4), play test Odin 2 Portal, 2026-11-22 | yes (other code) | needs another look: board/menu only, no 3D scene seen |
| Knife Edge - Nose Gunner (USA) | `FCE0D799-65316C54-45` | `8111BE54 3FE3 8111BE56 8E39` | finder (data3-8011BE54), play test Odin 3 Portal, 2026-11-22 | yes (other code) | needs another look: boot sat on its status screen; state dark |
| Tecto (World) (v1.1) (Aftermarket) (Unl) | `61B31599-C5C01857-45` | `81009C74 3FE3 81009C76 8E39` | finder (data1-80009C74), play test Odin 2 Portal, 2026-11-22 | yes (other code) | needs another look: same scene all run |
| Tommy Thunder (USA) (Proto) (1997-10-01) | `21260D94-06AE1DFE-45` | `8100CD08 3C07 8100CD0A 3FE3` | finder (call1-8000CD20), play test Retroid Pocket 5, 2026-11-22 | yes (other code) | needs another look: the same still scene all run |

Rows marked "yes (other code)" are games that already have a code (ours or a list's); the finder's code there is only
a second opinion and is not staged. The Mario Kart 64 (Europe) row is the old `812A50A0` code that did nothing in a
race (fixed in 8572db2).

## Ports to other copies (2026-11-29)

Joey's go ("Yes, start"): each staged code was looked for in the other copies of the same game that have an attract
state (the 1,200-game run's states) and no widescreen code yet. Method: `ws_port4.py`'s matcher (the source state's RAM
around the code words, +-48 bytes, found in the target state's RAM), kept only when the target's original words equal
the source's (scratchpad `port49.py`, `port49.tsv`, `port49.log`). 33 copies tried: 24 exact matches; 3 with two
matches where one fits all 24 neighbouring words and the other far fewer, so the full fit is taken (Lamborghini Europe,
Hybrid Heaven Europe and Japan); Penny Racers Europe left out (three matches, 24/23/16, too close); 5 with no match
(Bird Kart Demo 1, Glover 2 Proto 2, Star Fox 64 Japan Wii VC, the two TWINE betas). Staged at the end of
`docs/widescreen-finder-staging.txt`.

| Game | Key | Code | Source | Already in our data | Notes |
|---|---|---|---|---|---|
| Bird Kart (World) (Demo 1) (N64brew Game Jam 2021) (Aftermarket) (Unl) | `CF6DFFB2-8E79733E-45` | - | port of Bird Kart (World) (Demo 2) (Aftermarket) (Unl) | no | not ported: no match |
| F1 Racing Championship (Brazil) (En,Fr) | `53CCAD28-AEA6EDA2-45` | `810E5BFA 3FE3 810E5BFE 8E39` | port of F1 Racing Championship (Europe) (En,Fr,De,Es,It) (passed) | no | ported, exact match; not play-tested |
| F1 Racing Championship (USA) (Beta) | `20EC5CAB-0A027F26-45` | `810E654E 3FE3 810E6552 8E39` | port of F1 Racing Championship (Europe) (En,Fr,De,Es,It) (passed) | no | ported, exact match; not play-tested |
| Glover 2 (USA) (Proto 2) | `B7F40BCF-553556A5-45` | - | port of Glover 2 (USA) (Proto 1) | no | not ported: no match |
| Mario Golf 64 (Japan) (Rev 1) | `734F816B-C6A6EB67-4A` | `8102D52C 3C07 8102D52E 3FE3` | port of Mario Golf 64 (Japan) (passed) | no | ported, exact match; not play-tested |
| Pokemon Stadium 2 (France) | `AC5AA5C7-A9B0CDC3-46` | `8103A7C8 3C07 8103A7CA 3FE3` | port of Pokemon Stadium 2 (Europe) (probably passed) | no | ported, exact match; not play-tested |
| Pokemon Stadium 2 (Germany) | `439B7E7E-C1A1495D-44` | `8103A708 3C07 8103A70A 3FE3` | port of Pokemon Stadium 2 (Europe) (probably passed) | no | ported, exact match; not play-tested |
| Pokemon Stadium 2 (Italy) | `EFCEAF00-22094848-49` | `8103A7E8 3C07 8103A7EA 3FE3` | port of Pokemon Stadium 2 (Europe) (probably passed) | no | ported, exact match; not play-tested |
| Pokemon Stadium 2 (Japan) | `63775886-5FB80E7B-4A` | `810132C0 3C07 810132C2 3FE3` | port of Pokemon Stadium 2 (Europe) (probably passed) | no | ported, exact match; not play-tested |
| Pokemon Stadium 2 (Spain) | `D0A1FC5B-2FB8074B-53` | `8103A7C8 3C07 8103A7CA 3FE3` | port of Pokemon Stadium 2 (Europe) (probably passed) | no | ported, exact match; not play-tested |
| WCW vs. nWo - World Tour (Europe) | `8BDBAF68-345B4B36-50` | `81006872 3FE3 8100687E 8E39` | port of WCW vs. nWo - World Tour (USA) (Rev 1) (probably passed) | no | ported, exact match; not play-tested |
| Automobili Lamborghini (Europe) | `FC7797BF-4A95E83C-50` | `810041FC 3C07 810041FE 3FE3` | port of Automobili Lamborghini (USA) (passed) | no | ported, best of 2 matches (all 24 neighbour words vs fewer); not play-tested |
| Dual Heroes (Europe) | `B6524461-ED6D04B1-50` | `811447AC 3C07 811447AE 3FE3` | port of Dual Heroes (USA) (probably passed) | no | ported, exact match; not play-tested |
| Dual Heroes (Japan) | `056EAB63-C215FCD5-4A` | `811441B4 3C07 811441B6 3FE3` | port of Dual Heroes (USA) (probably passed) | no | ported, exact match; not play-tested |
| Hybrid Heaven (Europe) (En,Fr,De) | `641D3A7F-86820466-50` | `81007E4C 3C07 81007E4E 3FE3` | port of Hybrid Heaven (USA) (passed) | no | ported, best of 2 matches (all 24 neighbour words vs fewer); not play-tested |
| Hybrid Heaven (Japan) | `0DE2CE36-D41D29E6-4A` | `81007E0C 3C07 81007E0E 3FE3` | port of Hybrid Heaven (USA) (passed) | no | ported, best of 2 matches (all 24 neighbour words vs fewer); not play-tested |
| Star Fox 64 (Japan) (Rev 1) (Wii Virtual Console) | `65AEDEEF-3857C728-4A` | - | port of Lylat Wars (Australia) (En,Fr,De) | no | not ported: no match |
| New Tetris, The (USA) (LodgeNet) | `960DDFA4-A38A1C08-47` | `810A6158 3C07 810A615A 3FE3` | port of New Tetris, The (Europe) (passed) | no | ported, exact match; not play-tested |
| Penny Racers (Europe) | `C83CEB83-FDC56219-50` | - | port of Penny Racers (USA) | no | not ported: ambiguous 3 |
| San Francisco Rush - Extreme Racing (Europe) (En,Fr,De) | `61D116B0-FA24D60C-50` | `81064E00 3C07 81064E02 3FE3` | port of San Francisco Rush - Extreme Racing (USA) (En,Fr,De) (passed) | no | ported, exact match; not play-tested |
| San Francisco Rush - Extreme Racing (USA) (En,Fr,De) (Rev 1) | `AC9F7DA7-A8C029D8-45` | `81064CEC 3C07 81064CEE 3FE3` | port of San Francisco Rush - Extreme Racing (USA) (En,Fr,De) (passed) | no | ported, exact match; not play-tested |
| Tonic Trouble (Europe) (Beta) | `4589A698-03407B78-00` | `8107F704 3C07 8107F706 3FE3` | port of Tonic Trouble (USA) (Rev 1) (passed) | no | ported, exact match; not play-tested |
| Tonic Trouble (Europe) (En,Fr,De,Es,It) | `093F916E-4408B698-50` | `81080690 3C07 81080692 3FE3` | port of Tonic Trouble (USA) (Rev 1) (passed) | no | ported, exact match; not play-tested |
| Wetrix (Europe) (En,Fr,De,Es,It,Nl) | `CEA8B54F-7F21D503-50` | `81025494 3C07 81025496 3FE3` | port of Wetrix (USA) (En,Fr,De,Es,It,Nl) (passed) | no | ported, exact match; not play-tested |
| Wetrix (Japan) | `DCB6EAFA-C6BBCFA3-4A` | `81018094 3C07 81018096 3FE3` | port of Wetrix (USA) (En,Fr,De,Es,It,Nl) (passed) | no | ported, exact match; not play-tested |
| 007 - The World Is Not Enough (Europe) (En,Fr,De) | `3B941695-F90A5EEB-50` | `81038A90 3C07 81038A92 3FE3` | port of 007 - The World Is Not Enough (USA) (passed) | no | ported, exact match; not play-tested |
| 007 - The World Is Not Enough (USA) (v2) (Beta) | `7BD65F9E-76B6A083-45` | - | port of 007 - The World Is Not Enough (USA) | no | not ported: no match |
| 007 - The World Is Not Enough (USA) (v21) (Beta) | `A92E0966-341C3912-45` | - | port of 007 - The World Is Not Enough (USA) | no | not ported: no match |
| Army Men - Sarge's Heroes (Europe) (En,Fr,De) | `B210DF19-98B58D1A-50` | `8100A084 3C07 8100A086 3FE3` | port of Army Men - Sarge's Heroes (USA) (passed) | no | ported, exact match; not play-tested |
| California Speed (Europe) (Proto) | `CA2A7444-71DAB71C-50` | `810D0010 3C07 810D0012 3FE3` | port of California Speed (USA) (passed) | no | ported, exact match; not play-tested |
| Legend of Zelda, The - The Sealed Palace (USA) (v1.21) (Aftermarket) (Pirate) | `AD3C3036-7380AF44-45` | `810AACD0 3C07 810AACD2 3FE3` | port of Legend of Zelda, The - The Sealed Palace (USA) (v1.3) (Aftermarket) (Pirate) (passed) | no | ported, exact match; not play-tested |
| Legend of Zelda, The - The Sealed Palace (World) (Aftermarket) (Pirate) | `BDCA05F6-5539FE20-45` | `810AACD0 3C07 810AACD2 3FE3` | port of Legend of Zelda, The - The Sealed Palace (USA) (v1.3) (Aftermarket) (Pirate) (passed) | no | ported, exact match; not play-tested |
| NFL Quarterback Club 98 (Europe) | `4B629EF4-99B21D9B-50` | `81026CF4 3C07 81026CF6 3FE3` | port of NFL Quarterback Club 98 (USA) (passed) | no | ported, exact match; not play-tested |

## Ports from Joey's own gameplay states (2026-11-29)

Joey: "We have 1200+ save states to use for widescreen finding." Joey's own states (X: Joey64, RetroArch
Mupen64Plus-Next and M64Plus FZ folders) were unpacked to plain mupen64plus states (scratch `jstates.py`): 176 different
states of 100 games, 70 of them with no widescreen code. The ROM md5 in each state's header gives the copy; the copies
whose ROM is in `devtools/testdata/roms/compat` (hacks and retail) have a known header key. Each covered parent's code was
then looked for in the hack's or other copy's state the same way as above (scratch `portx.py`, `portx.tsv`): the
parent's RAM around the code words found in the target's RAM, and the target's original words the same as the parent's.

17 codes for 12 games ported, none play-tested. **13 of them are ports of Project64 codes** (Super Mario 64, Banjo-Kazooie,
Super Smash Bros., Ocarina of Time 1.0) and keep Project64's GPL-2.0-only licence, which `joey64/widescreen.txt`
(GPL-3.0-or-later) can't take. Joey's decision 2026-11-30: "Leave them out". They are listed below for the record only
and are not in the staging file: SM64 Last Impact, The Missing Stars, Super Mario Land 64 v1.1 and Star Road Final
Deluxe (16:9 and 21:9 each), Jiggies of Time (16:9 and 21:9), Smash Remix, Master of Time and Dawn & Dusk. The other 4
(The Missing Link, WCW vs. nWo World Tour, Pokemon Stadium 2 USA, The New Tetris USA) are ports of our own finder codes
and stay staged.

| Game | Key | Code | From | In data | Notes |
|---|---|---|---|---|---|
| SM64 Last Impact | `DC493C8D-E033E6F2-45` | `8127D6A0 1000 8127D6D4 1000 81325034 3C07 81325036 3FE3` | port of Super Mario 64 (USA), Project64 16:9 (GPL-2.0-only (Project64)) | no | 16:9; same address; same address; not play-tested |
| Super Mario 64 - The Missing Stars | `21E236F4-B36AC735-45` | `8127D6A0 1000 8127D6D4 1000 81325034 3C07 81325036 3FE3` | port of Super Mario 64 (USA), Project64 16:9 (GPL-2.0-only (Project64)) | no | 16:9; same address; same address; not play-tested |
| Super Mario Land 64 v1.1 (Super Mario 64 Hack) | `4246E6B0-F112A468-45` | `8127D6A0 1000 8127D6D4 1000 81325034 3C07 81325036 3FE3` | port of Super Mario 64 (USA), Project64 16:9 (GPL-2.0-only (Project64)) | no | 16:9; same address; same address; not play-tested |
| Super Mario Star Road Final - Deluxe Edition (Hack by Skelux) | `9CC44345-D6DF4426-45` | `8127D6A0 1000 8127D6D4 1000 81325034 3C07 81325036 3FE3` | port of Super Mario 64 (USA), Project64 16:9 (GPL-2.0-only (Project64)) | no | 16:9; same address; same address; not play-tested |
| SM64 Last Impact | `DC493C8D-E033E6F2-45` | `8127D6A0 1000 8127D6D4 1000 81325034 3C07 81325036 4018` | port of Super Mario 64 (USA), Project64 21:9 (GPL-2.0-only (Project64)) | no | 21:9; same address; same address; not play-tested |
| Super Mario 64 - The Missing Stars | `21E236F4-B36AC735-45` | `8127D6A0 1000 8127D6D4 1000 81325034 3C07 81325036 4018` | port of Super Mario 64 (USA), Project64 21:9 (GPL-2.0-only (Project64)) | no | 21:9; same address; same address; not play-tested |
| Super Mario Land 64 v1.1 (Super Mario 64 Hack) | `4246E6B0-F112A468-45` | `8127D6A0 1000 8127D6D4 1000 81325034 3C07 81325036 4018` | port of Super Mario 64 (USA), Project64 21:9 (GPL-2.0-only (Project64)) | no | 21:9; same address; same address; not play-tested |
| Super Mario Star Road Final - Deluxe Edition (Hack by Skelux) | `9CC44345-D6DF4426-45` | `8127D6A0 1000 8127D6D4 1000 81325034 3C07 81325036 4018` | port of Super Mario 64 (USA), Project64 21:9 (GPL-2.0-only (Project64)) | no | 21:9; same address; same address; not play-tested |
| Legend of Banjo-Kazooie, The - The Jiggies of Time (v1.3) (Markus Kurko) (Hack) | `959AB84A-25C7039F-45` | `81275D24 3FE6 81277A0C 4334 81277A10 4334` | port of Banjo-Kazooie (USA) 1.0, Project64 16:9 (GPL-2.0-only (Project64)) | no | 16:9; moved, fuzzy 22/24; same address; not play-tested |
| Legend of Banjo-Kazooie, The - The Jiggies of Time (v1.3) (Markus Kurko) (Hack) | `959AB84A-25C7039F-45` | `81275D24 4019 81277A0C 4334 81277A10 4334` | port of Banjo-Kazooie (USA) 1.0, Project64 21:9 (GPL-2.0-only (Project64)) | no | 21:9; moved, fuzzy 22/24; same address; not play-tested |
| SmashRemix1.1.0 | `FB816989-6F442541-45` | `8103B884 3FE3 810D0F64 3C07 810D0F66 3FE8 8110D288 3C07 8110D28A 3FE8` | port of Super Smash Bros. (USA), Project64 (GPL-2.0-only (Project64)) | no | 16:9; moved, fuzzy 24/24; same address; same address; not play-tested |
| The Legend of Zelda - The Missing Link | `8CDD7051-8FE39E38-45` | `810AACD0 3C07 810AACD2 3FE3` | port of The Sealed Palace v1.3, finder (play-tested 11-22) (ours) | no | 16:9; same address; not play-tested |
| WCW vs. nWo - World Tour (USA) | `2C3E19BD-5113EE5E-45` | `81006892 3FE3 8100689E 8E39` | port of WCW vs. nWo (USA) Rev 1, finder (probably fine 11-22) (ours) | no | 16:9; moved, fuzzy 24/24; not play-tested |
| Pokemon Stadium 2 (USA) | `03571182-892FD06D-45` | `8103A6E8 3C07 8103A6EA 3FE3` | port of Pokemon Stadium 2 (Europe), finder (probably fine 11-22) (ours) | no | 16:9; moved, fuzzy 24/24; not play-tested |
| New Tetris, The (USA) | `2153143F-992D6351-45` | `810A5CA8 3C07 810A5CAA 3FE3` | port of New Tetris (Europe), finder (pass 11-22) (ours) | no | 16:9; moved, fuzzy 24/24; not play-tested |
| The Legend of Zelda - Master of Time | `F099270C-B3639549-45` | `81024A18 1000 81024A1A 0023 810920D8 3C07 810920DA 3FE3` | port of Ocarina of Time (USA) 1.0, Project64 16:9 (GPL-2.0-only (Project64)) | no | 16:9; same address; same address; not play-tested |
| Zelda 64 Dawn & Dusk | `05F2807D-615555AA-45` | `81024A18 1000 81024A1A 0023 810920D8 3C07 810920DA 3FE3` | port of Ocarina of Time (USA) 1.0, Project64 16:9 (GPL-2.0-only (Project64)) | no | 16:9; same address; same address; not play-tested |

Not ported (no match in the state, so the hack changed that code): Shotgun Mario 64, Super Mario 64 - Elise,
Peach's Fury, Paper Mario - Black Pit and TTYD64 (the data matched, the instruction did not), Sealed Palace's code into
Master of Time and Dawn & Dusk (the OoT 1.0 code fits them instead), and WCW vs. nWo's code into Revenge, No Mercy,
War Zone and WrestleMania 2000. Hacks with no ROM here (no key to file a code under): Mario Kart 64 Amped Up,
F-Zero X Climax, Peach's Fury (Joey64's copy), The Missing Stars v1.1, SM64 Land, Star Road.ext.

## Worth adding first

From the staging file, once Joey has looked at the sheets. Picked for how many people play them and how clean the
test was (plain "pass" with gameplay seen, not only a menu):

1. **Goemon's Great Adventure (USA)**, **Mystical Ninja 2 (Europe)**, **Ganbare Goemon Neo Momoyama / Dero Dero Douchuu (Japan)**: popular, "play, HUD" seen.
2. **Banjo to Kazooie no Daibouken (Japan)**: the same word as the USA code (`81274B74 3FE6`), text boxes in place. Joins Banjo-Kazooie USA/Europe.
3. **Lylat Wars (Australia)**: a PAL Star Fox 64 (Lylat Wars Europe still has none).
4. **Mario Golf 64 (Japan)**: joins Mario Golf USA/Europe.
5. **Hybrid Heaven (USA)**, **BattleTanx (USA)**, **Nightmare Creatures (USA)**, **Tonic Trouble (USA)**, **Rat Attack (USA)**: 3D action games, play and HUD seen.
6. Racers: **California Speed**, **San Francisco Rush**, **NASCAR 99**, **Automobili Lamborghini**, **Penny Racers**, **Twisted Edge**, **F1 Racing Championship (Europe)**, **Densha de Go! 64**: race and HUD seen.
7. **Wetrix**, **WCW Nitro**, **Nuclear Strike 64**, **The New Tetris (Europe)**, **Wheel of Fortune**, **Centre Court Tennis**, **NFL QBC 98**, **Army Men: Sarge's Heroes**, **Custom Robo**.

Lower: **007: The World Is Not Enough** has its own 16:9 option (the app already gives it a 16:9 picture), so a code
adds little. Betas, protos and homebrew (Glover 2 proto, Whack 'n' Roll beta, Tamiya Racing proto, Bird Kart,
Megatextures, Slasher Kart, The Sealed Palace) only after the rest. The six "probably fine" ones (Monaco Grand Prix,
Pokemon Stadium 2 Europe, Pokemon Stadium Kin Gin, Triple Play 2000, WCW vs. nWo, Dual Heroes) need a look in real play
first: their tests stopped at a start-up message or a menu.

## What needs play-testing

- Every staged code: one look in real play past the menus (a race, a level, a match), compared with the plain 16:9
  picture, before it moves to `joey64/widescreen.txt`. The six "probably fine" ones especially.
- The "needs another look" rows: Rush 2 (compare with the code off), Lode Runner 3-D, Midway's Greatest Arcade Hits
  (only reached its menu), and AI Shougi 3 / Knife Edge / Tecto / Tommy Thunder (already in our data from later runs).
- Banjo-Kazooie USA: Project64's code vs the AssemblerGames one with the two extra clipping lines.
- The 27 ported copies (section "Ports to other copies"): each needs its own look in play; a port that matched by
  bytes can still sit in code that this copy uses differently.

## Expansion Pak and revisions

None of the codes here says it needs the Expansion Pak; Joey64 always has one, and the finder's codes came from states
made with it, so a game that moves its code without the Pak could differ on a real console only. Each code is tied to
the revision in its key: Banjo-Kazooie USA 1.0 and 1.1, Diddy Kong Racing 1.0 and 1.1, and Ocarina of Time 1.0/1.1/1.2
each have their own entry. The staged codes are for the exact copy each row names; other revisions have no code yet.

## Finder leads where nothing public exists

The finder runs already went over every game with an attract state (runs 1 to 6: 287 of 393 games have no candidate
left). New leads need gameplay states (the games on `wanted/wanted.json`) or a new kind of candidate, not another run
over the same states, so no new finder run was made for this page.

### Untested leads from Joey's own states (2026-11-29)

The finder's two candidate kinds (`lui` call sites and 4:3 float data/immediates, `tools/widescreen-finder.py`) run
over Joey's gameplay states for the 29 copies with no code and no port (scratch `jfind.py`, `jfind.tsv`, 566 candidates).
"New" means the attract runs never tried that site address for the same title; other regions' tries use other
addresses, so "new" overstates it. **All of these are untested leads**: each needs a device screening run (shots with
and without the candidate) before any goes into the final play-test batch.

| Game | Key | Candidates | New | New call sites |
|---|---|---|---|---|
| Wipeout 64 (USA) | `132D2732-C70E9118-45` | 32 | 32 | 13 |
| Body Harvest (USA) | `5326696F-FE9A99C3-45` | 18 | 18 | 8 |
| WCW-nWo Revenge (USA) | `DEE596AB-AF3B7AE7-45` | 19 | 19 | 6 |
| Mario Party 3 (USA) | `7C3829D9-6E8247CE-45` | 22 | 18 | 5 |
| Bomberman 64 - The Second Attack! (USA) | `237E73B4-D63B6B37-45` | 14 | 14 | 4 |
| Cruis'n World (USA) | `DFE61153-D76118E6-45` | 20 | 18 | 3 |
| Cruis'n Exotica (USA) | `46A3F7AF-0F7591D0-45` | 29 | 29 | 2 |
| WWF No Mercy (USA) (Rev 1) | `6C80F13B-427EDEAA-45` | 12 | 9 | 2 |
| Paper Mario - Black Pit | `681A0585-9BDE7FD8-45` | 7 | 7 | 2 |
| Paper Mario - TTYD64 | `C1711384-22415038-45` | 7 | 7 | 2 |
| Harvest Moon 64 (USA) | `98DF9DFC-6606C189-45` | 3 | 3 | 2 |
| Pokemon Puzzle League (USA) | `19C553A7-A70F4B52-45` | 3 | 3 | 2 |
| Glover (USA) | `8E6E01FF-CCB4F948-45` | 98 | 94 | 1 |
| Super Mario 64 - Peach's Fury | `F05DC1BB-FAF9C6F6-45` | 17 | 17 | 1 |
| Earthworm Jim 3D (USA) | `DF574191-9EB5123D-45` | 10 | 9 | 1 |
| Super Mario 64 - Elise | `A97AA1A9-1B749C63-45` | 8 | 8 | 1 |
| Ogre Battle 64 - Person of Lordly Caliber (USA) | `E6419BC5-69011DE3-45` | 8 | 6 | 1 |
| WWF War Zone (USA) | `CD5BEC0F-86FD1008-45` | 2 | 2 | 1 |
| Tony Hawk's Pro Skater (USA) (Rev 1) | `E0144180-650B78C9-45` | 118 | 118 | 0 |
| Tony Hawk's Pro Skater 3 (USA) | `1A7F70B5-00B7B9FD-45` | 19 | 19 | 0 |
| Turok - Rage Wars (USA) (Rev 1) | `2388984C-DA7B3CC5-45` | 19 | 19 | 0 |
| Spider-Man (USA) | `A60ED171-3D85D06E-45` | 14 | 14 | 0 |
| Toy Story 2 - Buzz Lightyear to the Rescue! (USA) | `A150743E-CF2522CD-45` | 14 | 11 | 0 |
| South Park Rally (USA) | `07F3B276-EC8F3D39-45` | 10 | 10 | 0 |
| Cruis'n USA (USA) | `FF2F2FB4-D161149A-45` | 9 | 9 | 0 |
| Shotgun Mario 64 (v1.0.4)[Dan_GPTV] | `D3C08E78-57C7BB7E-45` | 7 | 7 | 0 |
| South Park - Chef's Luv Shack (USA) | `C00CA948-8E60D34B-45` | 7 | 7 | 0 |
| Tony Hawk's Pro Skater 2 (USA) | `99150E18-1266E6A5-45` | 11 | 5 | 0 |
| WWF WrestleMania 2000 (USA) | `90A59003-31089864-45` | 9 | 3 | 0 |

**Screening (2026-11-29, Joey: "Yes, screen them"):** the 535 leads never tried before ran on three 16:9 devices (Odin 2
Portal, Retroid Pocket 5, RG 55G1; `compat/js-run.sh`, shots in `compat/results/js`, sort in scratch `jssort.py`). Each
try loaded the state, applied its cheat and kept running. One hit: **Paper Mario - TTYD64**, `8102D5C8 3C07` +
`8102D5CA 3FE3` (call site 8002D5CC): the town shows more at both sides and Mario keeps his 4:3 size. It is staged at
the end of `docs/widescreen-finder-staging.txt`, still to be play-tested.

Why so few: 24 of the 29 states are not in play. Most are Joey64 `.state.auto` files saved during a quick launch, so
they sit on a logo, licence, Expansion Pak, rumble or file-select screen (Glover, Bomberman 2nd Attack, Harvest Moon,
Mario Party 3, Ogre Battle, Toy Story 2, Turok Rage Wars, the wrestling games, Spider-Man, THPS 2 and 3, and others),
where a 3D widescreen code can't show. Only Cruis'n USA, TTYD64, THPS 1, Wipeout 64 and the Earthworm Jim 3D title were
in 3D, and none of those leads (apart from TTYD64) looked like Hor+. A second pass (Joey: "Yes, screen those", Odin 2 Portal + RG 55G1, 134 tries) used the
other states: Body Harvest's FZ autosaves and the RetroArch states for Cruis'n Exotica, Cruis'n World, THPS 1 and
Wipeout 64. The finder gives the same leads from them (it reads the game's code, which is the same in every state), but
these states are startup screens too (the DMA logo, the Cruis'n Exotica tunnel intro, Eurocom's logo, the Expansion Pak
screen, Wipeout's Pak warning). No hit. The leads for these games need a state saved in a race or a level.

**Mashing run (2026-11-29, Joey: "Yes, try mashing"):** each of the 29 games booted at 16:9 with Start/A through the menus
and A held from 60 s, raw states at 60-180 s (`compat/jm-run.sh`, Odin 2 Portal + RG 55G1, `compat/results/jm`). 22 reached
play (races, matches, 3D levels); 7 stayed on a menu or text screen (Harvest Moon 64, Mario Party 3, Pokemon Puzzle League,
Chef's Luv Shack, Spider-Man, SM64 Elise, Turok Rage Wars; they stay on the wanted list). The 507 leads of the 22 were
screened again from those states (`js-6.tsv`, `js-7.tsv`). Hits, staged at the end of `docs/widescreen-finder-staging.txt`:

| Game | Key | Code | Shot |
|---|---|---|---|
| Super Mario 64 - Peach's Fury | `F05DC1BB-FAF9C6F6-45` | `812B1E4C 3C07` `812B1E4E 3FE3` | Mario keeps his 4:3 size, more at both sides |
| WWF War Zone (USA) | `CD5BEC0F-86FD1008-45` | `810E4A94 3C07` `810E4A96 3FE3` | wrestlers keep their shape, more ring at the left |
| Paper Mario - TTYD64 | `C1711384-22415038-45` | (already staged) | the same hit again from a second state |

Nothing Hor+-like for the other 19 games' leads (the nearest, Cruis'n Exotica `imm-8001FB64`, is only a stretch). Their
widescreen needed a new kind of candidate: see the next section.

## New candidate kind: the x0.75 projection hook (2026-11-30)

Joey: "Yes, add it". `tools/widescreen-finder.py` now has a fourth candidate kind, `hook` (`proj_hooks`), for games
that build their projection matrix themselves instead of calling libultra's `guPerspective`. It is the way of
Project64's Kirby 64 and F-Zero X codes, written so the finder can place it in any game:

- **Where:** a float store (`swc1 fD, X(base)`) of a value a `mul.s`/`div.s` just computed, with a store to X+0x14
  (the matrix's [1][1]) within 16 instructions either way, and stores to X+0x28 ([2][2]) and X+0x38 ([3][2]) within 48.
- **What:** the store becomes a jump to a 6-word cave at 0x800003A0 (zero in every state looked at, just past libultra's
  NMI buffer at 0x8000031C-0x8000035B): `lui k1,0x3F40; mtc1 k1,fT; nop; mul.s fD,fD,fT; j back; swc1 fD,X(base)`. So
  [0][0] is scaled by 0.75 and the picture widens to 16:9 with nothing stretched.
- **Scratch register:** fT is a caller-saved float register (f2-f18) that the code nearby never names, or one written
  before it is read from the hook on. f20-f30 are never used: they belong to the caller.
- **Control:** it finds Project64's own sites in Kirby 64 (8001B0E8, right after their 8001B0E0 hook) and F-Zero X
  (8006D16C). On a 16:9 device, our Kirby 64 hook gives the same picture as Project64's code (shot difference 0.7,
  against 5.6 between Project64's and plain 16:9). F-Zero X's state sat on a black screen, so it showed nothing.

**Runs:**

1. The 19 mashed in-play games: 114 hooks, none Hor+.
2. The full run's 771 attract states, for the 629 copies with no code in `dist/` and none staged: 546 hooks in 198
   games, 942 tries (`compat/hk-run.sh` on the RG 55G1 and Odin 2 Portal, `compat/results/hk`, sort in scratch `hksort.py`).
   None died; 248 changed the picture. Looked at by eye: every try with a score under 1.0 (71 tries), plus every hook of the Kirby, F-1 World Grand Prix, F-Zero X, Pilotwings, Pokemon Stadium and Smash copies among them.

**Hits**, staged at the end of `docs/widescreen-finder-staging.txt`, not play-tested:

| Game | Key | Hook at | Shot |
|---|---|---|---|
| Star Wars Episode I - Racer (USA) (Aftermarket) (Unl) | `21CD632F-8BCA2AD4-45` | 80086108 | the pod keeps its 4:3 size, more of the course at the sides |
| F-1 World Grand Prix (Japan) | `64BF47C4-F4BD22BA-4A` | 80074438 | the car keeps its size, the car on the left and the kerb on the right come into view |
| Hoshi no Kirby 64 (Japan) (Rev 1) | `CA1BB86F-41CCA5C5-4A` | 8001AC98 | Kirby keeps his size, an extra block in view at the left (same site as Project64's USA code) |
| Hoshi no Kirby 64 (Japan) (Rev 2) | `0C581C7A-3D6E20E4-4A` | 8001AF58 | the same |
| Hoshi no Kirby 64 (Japan) (Rev 3) | `BCB1F89F-060752A2-4A` | 8001AF58 | the same |
| Hoshi no Kirby 64 (Japan) | `C1D702BD-6D416547-4A` | 8001AC98 | the same |
| Kirby 64 - The Crystal Shards (USA) (LodgeNet) | `E628AABE-AB1B7AAB-47` | 8001B1E8 | the same |
| Rush 2 - Extreme Racing USA (USA) (LodgeNet) | `B1C889CC-E8AED4C1-47` | 800B03BC | the cars keep their size, more street at the sides |
| F-1 World Grand Prix (Europe) (Beta) | `CC3CC8B3-0EC405A4-50` | 80074068 | the cockpit keeps its size, more track at the sides |
| F-1 World Grand Prix (Europe) | `C006E3C0-A67B4BBB-50` | 80074168 | the cockpit keeps its size, more track at the sides |
| F-1 World Grand Prix (USA) | `CC3CC8B3-0EC405A4-45` | 80074068 | the cockpit keeps its size, more track at the sides |

F-Zero X (Europe, Japan, LodgeNet), Pilotwings 64, Pokemon Stadium (Europe, France, Spain), Super Smash Bros. (LodgeNet), Perfect Dark, Fighters Destiny and others had hooks that only stretched. Turok 2
(Europe) went black. Doubutsu Banchou's state is a white screen. The hook needs a 3D scene in the state, so the 449
games with no 3D attract state are still out of reach.


## Play test of the 94 staged codes (2026-11-30)

Every staged code ran on 16:9 devices only (Odin 2 Portal, Retroid Pocket 5, RG 55G1) from a gameplay or attract state:
one run with the code, one without, shots compared side by side with the plain picture squeezed to 3/4 (what a
working Hor+ code looks like). All 94 codes loaded and the game kept running. A second, clean run without button
presses was used for the 42 that drifted apart or only showed a menu in the first run.

- Pass: 61. Likely pass (looks right, but the two runs drifted apart): 9.
- Not shown yet (the state only reaches a title, menu, 2D or black screen, or the runs drifted): 18. These stay staged
  until a state deeper in play shows them.
- No visible change: 5. Broken: 1.

Codes that failed or showed no change (they stay staged and are not proposed):

- F-1 World Grand Prix (Europe) (Beta) (`hook-80074068`): broken - black screen with the code at 45 s in the first run; state black here
- Shin Nihon Pro Wrestling Toukon Road - Brave Spirits (Japan) (`call1-8000CBDC`): no change - looks unchanged
- Wheel of Fortune (USA) (`imm1-80016CC4`): no change - board same width
- New Tetris, The (USA) (LodgeNet) (`port`): no change - no change
- Tonic Trouble (Europe) (Beta) (`port`): no change - 3D scene identical
- Rush 2 - Extreme Racing USA (USA) (LodgeNet) (`hook-800B03BC`): no change - identical to plain in gameplay

Not shown yet:

- Densha de Go! 64 (Japan) (`imm4-80184554`): 2D picture in the state, nothing 3D to compare
- Ganbare Goemon - Dero Dero Douchuu Obake Tenkomori (Japan) (`call0-800D56C4`): runs drifted apart
- Hybrid Heaven (USA) (`call0-80007ED4`): state shows a black screen in both runs (Europe and Japan ports pass)
- Kakutou Denshou - F-Cup Maniax (Japan) (`call0-80002DC4`): runs drifted apart
- NFL Quarterback Club 98 (USA) (`call0-80025738`): runs drifted apart (Europe port passes)
- New Tetris, The (Europe) (`call0-800A6020`): well looks the same
- Tonic Trouble (USA) (Rev 1) (`call0-80080688`): title screen only
- WCW Nitro (USA) (`imm1-800315E0`): unclear
- Dual Heroes (Europe) (`port`): looks similar
- Dual Heroes (Japan) (`port`): runs drifted apart
- San Francisco Rush - Extreme Racing (USA) (En,Fr,De) (Rev 1) (`port`): runs drifted apart (Europe port passes)
- Tonic Trouble (Europe) (En,Fr,De,Es,It) (`port`): title screen only
- 007 - The World Is Not Enough (Europe) (En,Fr,De) (`port`): language menu only
- Army Men - Sarge's Heroes (Europe) (En,Fr,De) (`port`): language menu only
- CompAt_62 (`port`): title screen only
- CompAt_72 (`port`): runs drifted apart
- CompAt_33 (`port`): logo screen only
- F-1 World Grand Prix (Europe) (`hook-80074168`): runs drifted apart

Likely passes:

- Banjo to Kazooie no Daibouken (Japan) (`data0-80274B74`): wider view, runs drifted a little
- Custom Robo (Japan) (`call2-8016EEF0`): wider view, runs drifted a little
- Star Wars Episode I - Racer (USA) (Aftermarket) (Unl) (`hook-80086108`): title only here; pod narrower at 45 s in the first run
- F-1 World Grand Prix (Japan) (`hook-80074438`): fits 0.75 at both shots, wider track
- Hoshi no Kirby 64 (Japan) (Rev 1) (`hook-8001AC98`): Kirby narrower, runs drifted
- Hoshi no Kirby 64 (Japan) (Rev 2) (`hook-8001AF58`): Kirby narrower, runs drifted
- Hoshi no Kirby 64 (Japan) (Rev 3) (`hook-8001AF58`): Kirby narrower, runs drifted
- Hoshi no Kirby 64 (Japan) (`hook-8001AC98`): Kirby narrower, runs drifted
- Kirby 64 - The Crystal Shards (USA) (LodgeNet) (`hook-8001B1E8`): Kirby narrower, runs drifted

## Widescreen without stretched 2D: HUD codes (2026-12-05)

Joey 2026-12-06 picked option (a): per game, codes that also squeeze the HUD and text back to their right shape (the
frontend stretches the whole 4:3 frame to 16:9, so 2D the game draws comes out 1.33x wide). No renderer change.

**Public sources looked at:**

| Source | Licence | What it has |
|---|---|---|
| Project64 Enhancements (our copy) | GPL-2.0-only | No HUD parts. Super Mario 64's note only says "Menu Misalignments". Record only (Joey: no Project64 ports). |
| libretro-database, RMG, FZ/retroben (our copies) | CC BY-SA 4.0 / GPL-3.0 | No HUD parts with any widescreen code. |
| Patcher64+ Tool (github.com/Admentus64/Patcher64Plus-Tool, scripts read through the GitHub API 2026-12-05) | GPL-3.0 | Ocarina of Time and Majora's Mask "16:9 Widescreen (Advanced)": "true 16:9 widescreen with the HUD pushed to the edges" (credits Granny Story and others). It is binary .ppf ROM patches (widescreen_minimum.ppf and others) that need native framebuffer output (Admentus: not on Wii VC), so not something a cheat code can carry. Its Mario Kart 64, Super Mario 64, Smash, Banjo-Kazooie, Paper Mario and Bomberman Hero widescreen options are 3D-only (gamemasterplc's codes as ROM bytes). |
| Dolphin forums, OoT/MM AR codes thread (page 51) | none stated | A "16:9 Widescreen + Unstretched HUD" code exists for the GameCube discs (PowerPC Gecko code, not N64 RAM): not usable. Points to Patcher64+ for N64. |
| Project64 forum "N64 Widescreen Codes/Patches" (t=7903) | n/a | Still unreadable (certificate for another host; its archive page gives HTTP 500). Search snippets say most codes there leave a stretched HUD. |
| Ports (Ship of Harkinian, Zelda64Recomp and others) | n/a | Fix the HUD in their renderer, not with codes. |

**Our own: `tools/hud-finder.py`.** Many games draw their HUD through an orthographic matrix made by libultra's
guOrtho / guOrthoF with left/right 0/320 or -160/160. The finder looks for calls that load those values into a1/a2
(with a typical bottom/top in a3) and replaces the two loads with the range widened 4/3 about the centre (0..320 ->
-53.25..372, -160..160 -> -213..213), so everything drawn through that matrix comes out 3/4 as wide and looks right once
stretched. Texture-rectangle HUDs (gSPTextureRectangle, most text) are not covered by this; they need a per-game look.

First pass: 100 of the 735 attract states and 24 of Joey's own states have a candidate, among them Super Mario 64 (USA),
Ocarina of Time (USA 1.0 and the other copies), Star Fox 64 (USA 1.0, 1.1, Lylat Wars), Wave Race 64, Mario Party 1-3,
Pilotwings 64, Pokemon Stadium (Europe), Mischief Makers, Tetrisphere, Wipeout 64 and the Zelda hacks. Play test
(widescreen code alone vs widescreen + HUD code, from Joey's states, 16:9 device) is next: compat/hud1-run.sh.

**Play test 1 (2026-12-05, Odin 2 Portal, compat/hud1-run.sh):** Super Mario 64 (USA), Ocarina of Time (USA), Star Fox
64 (USA 1.0 and 1.1), Wave Race 64 (USA Rev 1), Mario Party (USA) and Mario Party 2 (USA), each from Joey's own state:
widescreen code alone vs widescreen + the ortho candidates. All 14 runs applied their codes and kept running, and nothing
broke, but **no HUD changed**: Mario's lives/star counter and camera icons, Link's hearts/buttons/rupees/map, Wave Race's
speed and text box, Star Fox's title text, and Mario Party's text boxes are the same width with and without. These games
draw their HUD and text as texture rectangles; the guOrtho matrices the finder widened are used for other 2D (or not
in these scenes). The Mario Party states went back to the Nintendo logo, so those two only showed the intro.
Next step for (a): a texture-rectangle finder: the code sites that build G_TEXRECT commands (opcode 0xE4/0xE5 with
the x/y in 10.2 fixed point), hooked to map x to 640 + (x - 640) * 3/4 and scale dsdx by 4/3, per game.

**Texture-rectangle squeeze: `tools/hud-texrect.py` (2026-12-05).** Patching every place that writes a G_TEXRECT is a
per-game job, so this works on the finished display list instead: it hooks libultra's osSpTaskLoad (found by the task
DMA to SP_IMEM_START - 0x40) with a jump to a cave of 111 words at 0x807F0000 (RAM that is zero in the state; the stack
is at +0x200). For a graphics task the cave walks the display list the RSP is about to run, follows G_DL into RDRAM
(segment 0 / KSEG0, 16 deep, 30000 commands at most), and for every texture rectangle that is not copy mode (dsdx 4.0)
and narrower than 300 px maps x to C + (x - C) * 3/4 about the frame's centre (from G_SETCIMG), scales dsdx by 4/3 and
sets bit 31 of the second word as a done mark. Microcode family (F3D E4/B4/B3 or E4/B3/B2, F3DEX2 E4/E1/F1) comes from
the state. Ours, GPL-3.0-or-later. Display lists in Joey's states: Ocarina of Time, Majora's Mask, GoldenEye,
Banjo-Kazooie, Star Fox 64 and Wave Race 64 use mostly scalable rectangles; Paper Mario 304 scalable / 140 copy; Super
Mario 64's counters (18 copy / 48 scalable) and most of Mario Kart 64 (50 copy / 14 scalable) are copy mode and can't be
squeezed this way. Majora's Mask has no zero cave at 0x807F0000. In a MIPS interpreter on the states' RAM
(scratchpad tr-sim.py) the cave squeezed about 30 rectangles in Ocarina of Time and about 10 in GoldenEye and Wave
Race, and a second run over the same list squeezed none.

**Play test 2 (2026-12-05, Odin 2 Portal, compat/hud2-run.sh):** Ocarina of Time, GoldenEye, Wave Race 64 (Rev 1),
Banjo-Kazooie, Star Fox 64, Paper Mario, Mario Kart 64 and Super Mario 64 (all USA), widescreen code alone vs
widescreen + the texrect code, 15 s from Joey's states. All 16 runs kept going with no errors, but **no HUD changed**
(same hearts/buttons/rupees, GoldenEye's ammo, Wave Race's speed and text box, Star Fox's title text, Paper Mario's HP
bar, Mario Kart's ranks/lap/time, Mario's counters). The test only checked that the first code line was given, so it
can't tell whether the cave ever ran. Test 3 (compat/hud3-run.sh + hud3check.py) saves a state at frame 600 with the
code on, to see whether the hook and cave are in RAM and whether any rectangle carries the done mark.

**Test 3 (2026-12-06 00:13-00:16, Odin 2 Portal):** found the cause. In all 8 states only the first 128 code lines were
in RAM: half the cave, and no hook, so the cave never ran. The test APK (main1129, 2026-11-29) has the old core cheat
parser, whose fixed arrays held 256 parts (128 lines), fixed in joey64-core 0a28b3e (2026-12-01, in main and 0.2.12).
So these HUD codes need Joey64 0.2.12 or later. Test 4 (compat/hud4-run.sh) repeats test 2 on the 0.2.12-rc2 debug APK,
with a state saved at frame 600 for hud3check.py.

**Play test 4 (2026-12-06 00:24-00:30, Retroid Pocket 5, Joey64 0.2.12-rc2 debug, compat/hud4-run.sh):** every code
line was in RAM in all 8 states and the cave ran. Per game, widescreen alone vs widescreen + texrect code:

| Game (USA) | Result |
|---|---|
| Paper Mario | Works: the HP/FP/star/coin bar comes out in its right shape. |
| Star Fox 64 | Works on the title screen: logo, "Press START" and copyright in their right shape (no flight HUD tested yet). |
| Wave Race 64 (Rev 1) | Works: speed readout and the tutorial text box in their right shape. |
| Ocarina of Time | Partly: hearts, magic, rupees, B/C buttons and the minimap squeezed right, but the minimap's arrow and entrance marks (drawn another way) stay put and no longer line up. |
| Mario Kart 64 | Partly: only the course map squeezes; the karts on it and the copy-mode ranks/lap/time stay stretched. |
| GoldenEye 007 | Breaks: the game stops drawing (0 fps, frozen picture) with the code on. |
| Super Mario 64 | No change (copy-mode counters, as expected). |
| Banjo-Kazooie | No HUD in the tested scene; nothing broke. |

So the approach works where a HUD is all scalable rectangles. Before any of these go into joey64/widescreen.txt: play
them past the scenes tested (menus, pause screens, Star Fox in flight), and the list entry has to say it needs
0.2.12 or later (an older core cuts the code at 128 lines: half a cave, harmless but no effect). OoT needs the minimap
marks moved too; GoldenEye's freeze needs a look (likely a display list the walker misreads).

**GoldenEye freeze (tests 5-11, 2026-12-06, Odin 3 Portal, compat/hud5-run.sh to hud11-run.sh):**

| Test | Run | Result |
|---|---|---|
| 5 | widescreen code alone / hook + cave that returns at once (noop) / walk only (dry) / full | ws runs; noop, dry and full all freeze (0 fps, 60 VI/s) |
| 6 | guard option (D3: write each word once, not every frame) | GoldenEye still freezes; Paper Mario with guarded codes works |
| 7 | caller hook (patch the one `jal` at 0x800014EC instead of osSpTaskLoad) | still freezes; Paper Mario works |
| 8 | cave at 0x80025100 | the emulator hangs (that RAM is in use) |
| 9 | cave written with no hook; single words at 0x807F0000 / 0x80600000 | all run fine |
| 10 | cave at 0x80600000 | void (not zero in the state; the tool refused) |
| 11 | cave at 0x80700000, noop/full x caller/entry | all freeze |

Test 11 looked like "GoldenEye freezes when it runs code in the upper 4 MB". **That was wrong; see test 12.**

**Tests 12-13 (2026-12-06, Odin 3 Portal, compat/hud12-run.sh, hud13-run.sh): the cause, and the fix.** The noop cave
froze GoldenEye on the cached and pure interpreters just as on the recompiler, so it is not a core bug. With
`N64_EXC_LOG` the core logged a TLB refill at EPC 0x70700000: GoldenEye runs its code from TLB-mapped 0x70000000 (mapped
to physical 0), and MIPS `j`/`jal` keep the top 4 bits of the PC, so the hook's `j 0x807F0000` went to 0x70700000, which
has no mapping. A 3-word hook to the low gap (0x8000031C, reachable as 0x7000031C) ran fine; the same at 0x80700000
froze. The hook is now `lui at, cave >> 16; jr at; nop` (a register jump reaches any address; the cave must sit on a
64 KB boundary and runs osSpTaskLoad's three moved words before `j entry+12`). With it GoldenEye runs at 48-56 fps with
the full code and its ammo clip and count come out narrower and nearer the centre, which is their right shape at 16:9;
Paper Mario's HP bar still works. The caller hook (patching the `jal`) has the same 4-bit limit and can't reach the
cave from GoldenEye's code.

**State sweep and device check 2 (2026-12-07):** the texrect code was generated and run in a MIPS simulator (scratchpad
hudsweep.py, from the hooked entry, jr followed) for every state we have: the 200 gameplay/launch states (151 games),
the 771 attract-run states and 70 keyed states of the full compat run. Best result per game version (906): 305 squeeze
30+ rectangles in some state, 216 squeeze 1-29, 215 none, 170 can't be hooked (no texture rectangles: HUD drawn another
way; no osSpTaskLoad; no graphics task in RAM). Two tool fixes came out of it: list reads are kept inside 8 MB and the
walk stops at the end of RDRAM (Rayman 2 Europe's attract state walked to 0x80800000; cave now 118 words).

28 new games were then run on the Odin 3 Portal (compat/hud15-run.sh, 20 s from each state, 16:9 stretch alone vs +
code). The states are mostly intros, logos and attract scenes, so most show text rather than a play HUD:

| Result | Games (USA) |
|---|---|
| Text/logos come out in their right shape | WWF Attitude, WWF WrestleMania 2000, WCW-nWo Revenge, Cruis'n World, Goemon, Tony Hawk's 2 and 3 (but see below) |
| Breaks | Star Wars Racer (CPU ran through a zeroed cave into 0x80800000: core stopped), Turok 3 and South Park (stop drawing), Turok 2 (black), Cruis'n Exotica (emulation hung in a CPU loop, cause not found) |
| Mixed | F-Zero X: speed, energy and racer list squeezed, the lap counter disappears and "TIME" runs into its digits |
| Full-screen pictures squeezed too | Gretzky '98 title, Superman legal screen (stray patch at the edge) |
| No change seen in the scene | Turok, WWF War Zone, Earthworm Jim 3D, Mario Tennis, Pokemon Stadium 1/2, Spider-Man, Smash, Conker, WCW vs. nWo, Tony Hawk's 1, Mario Golf, DKR |

Every break but Cruis'n Exotica is a game whose state has data all through the Expansion Pak's 4 MB (Racer 227k words
set above 4 MB, South Park 394k, Turok 2/3 180-242k, Tony Hawk's 155-608k): the game writes over the cave. hud-texrect.py
now refuses a state with more than 64 words set above 4 MB. Lessons: a sweep number only says the code can run; each
game still needs a play state with its HUD on screen, and squeezing every rectangle under 300 px also catches tiled
full-screen pictures and HUDs that mix copy-mode and scaled pieces.

**Copy-mode HUD squeeze (2026-12-07, Joey: "Yes, try it"):** copy-mode texture rectangles (dsdx 4.0) can't be scaled by
numbers, so `hud-texrect.py <state> - copy` makes a bigger cave (341 words, 734 cheat lines with the slot template and
a command table; the core takes 2000) that turns each copy rect under 300 px into a call to a display-list slot in a ring
at cave+0x1000..0x9000. A slot sets 1-cycle, bilinear, no perspective, combine TEXEL0 and an XLU render mode, draws the
rect squeezed about the centre (copy mode's right and bottom edges are inclusive: +1 px; dsdx 1.0 * 4/3 = 0x0555), then
puts back the cycle type, filter, perspective, combine, render mode and alpha compare last seen in the walk (defaults
when none was seen). The game's rect becomes G_DL + two no-ops. The walk now follows segmented lists through a segment
table kept from G_MOVEWORD (Mario Kart 64 switches to copy mode and back in segment 0x0D lists). A list kept from frame
to frame that already calls a slot gets that slot moved up to the ring cursor. Small fill rectangles (under 300 px wide,
at most 32 px high) are squeezed too (F-Zero X's energy bar). The full mode's codes are unchanged. The Expansion Pak
refusal now counts only the top 1 MB without the memory-size probe words: F-Zero X keeps 160 KB of code at 0x80400000
and passes; Racer, Turok 2/3 and South Park (70000+ words up there) are still refused.

Device check hud16 (Odin 3 Portal, 16:9, Joey's states, 20 s each): the first version made copy rects vanish (MK64 LAP
and TIME, SM64's lives icon). Its slot set the render mode with one G_SETOTHERMODE_L of shift 0 / length 32, and the
microcode's mask (1 << 32) - 1 wraps to 0 on the RSP, so nothing changed: copy mode's blender stayed and in 1-cycle it
gave the framebuffer colour. With render mode (3, 29) and alpha compare (0, 2) as separate commands (run cp2):

Play check hud17/hud17b (Odin 3 Portal, about 4 minutes per game, button presses, pause menus): Mario Kart 64 and Super Mario 64 fine first time. F-Zero X showed two faults: the track lattice is a 1-cycle rectangle with dsdx 4.0, which the code took for a copy rectangle and redrew three times too big; and point-filtered scalable text came out garbled once squeezed. Fixes: a rectangle is only redrawn as copy when the tracked cycle type is copy (G_SETOTHERMODE_H shift 20), and point-filtered scalable rectangles go through a slot that only switches bilinear on and puts the filter back. hud17b with the fixed code: all three games alive at every shot, lattice normal, machine-select text readable, no crash.

The hud17 runs gave the HUD code alone (the logs say "widescreen / 60 fps: none"), so the 3D was stretched there. Mario Kart 64 (USA)'s Widescreen 16:9 entry in `joey64/widescreen.txt` now carries the copy-mode code (2026-12-07, Joey: "Yes, add them"; the hook lines come last, so an older core that cuts the code at 128 lines never hooks). hud18 checked it end to end on the Odin 3 Portal: dist/ lists in files/cheatlists, Video's Widescreen on Auto, no dev codes; the app logged "widescreen Widescreen 16:9", the 3D widened with lap and time at their right shape, 4 minutes with the pause menu, no crash. Super Mario 64 and F-Zero X are not added: the widescreen code Joey64 gives them comes from Project64's list (GPL-2.0-only), and an entry of ours would replace it (the app takes a game's widescreen versions from the first source that has one, joey64 first), so their HUD codes need a widen code of our own or a HUD part the app adds to whichever code is picked.

Own widen codes for Super Mario 64 (USA) and F-Zero X (USA) (2026-12-07, Joey: "Find our own widen codes"). `tools/widescreen-finder.py` on Joey's gameplay states: SM64 2 guPerspective calls (801A3E40, 8027BD20), 12 floats, 9 immediates; F-Zero X 4 projection hooks (8006C2F0, 8006C2FC, 8006D16C, 8006D340), 6 floats, 1 immediate. hud19 (Retroid Pocket 5, 32 s each, each lead with the HUD code): only SM64's 8027BD20 and F-Zero X's 8006D16C widen (Mario and the machines keep their shape, more at the sides); the others look as the HUD code alone. hud20: 4 minutes each, presses, pause, menus, machine select, no crash. Both went into `joey64/widescreen.txt` with the HUD code as their Widescreen 16:9 entries, and hud21 checked them end to end through the cheat lists. F-Zero X's race goes differently with the hook (place 14 against 20 at 32 s from the same state and presses); the three hooks that change nothing kept the race frame for frame, so it is the wider view, most likely more racers drawn and run in full. Being ours, they replace Project64's codes as the ones Joey64 gives these games.

What stayed wide (2026-12-07, Joey: "Yes, do it here"). Side by side with the stretched picture, F-Zero X's racer portraits and speed and Super Mario 64's camera icons are already squeezed by the copy-mode code (the earlier list was from hud16, before the hud17b fix). Mario Kart 64's rank portraits and "8th" are not rects: a state taken with the widescreen code (hud22) shows them drawn as triangles at the end of the frame under a y-down pixel ortho projection (x scale 2/320, a copy per frame in the graphics pool), modelview x 40 (portraits), 31 (their numbers), 52 at half size (the place number) and 282 (the map marker). `tools/hud-texrect.py ... copy - entry - mtx` adds a G_MTX case to the copy-mode walk: a projection load of an ortho matrix (w row 0 0 0 1) with x scale near 2/320 (2/640 for 640-wide games) and a negative y scale is pointed at a copy in the ring with the x scale and x translate times 3/4, so everything drawn under it squeezes about the centre like the rects; y-up orthos (Mario Kart 64's full-screen background) and perspective matrices are left alone. The code grows to 512 words (the most the layout holds); without mtx the output is byte-for-byte what it was. Simulated on Joey's state, then hud23 on the Retroid Pocket 5 with the widescreen code: portraits and "8th" at their right shape, the map marker now on the squeezed map, 4 minutes with the pause menu, no crash. Super Mario 64's and F-Zero X's states have no such projection, so the option changes nothing there.

HUD pinned to the screen edges (2026-12-07, Joey: "Yeah", after asking whether the HUD can move like in widescreen GameCube games). Squeezing by 3/4 about the centre keeps the HUD in the old 4:3 area. `edge=x0-x1:y0-y1:L,...` gives per-game boxes (pixels): a rect or fill wholly inside a box gets x' = 3/4 x (left) or 3/4 x + W/4 (right) instead of the centre squeeze, so it keeps its margin from that edge; a modelview load under a squeezed ortho projection whose translate falls in a box gets a copy with x translate moved by -C/3 or +C/3 (Mario Kart 64's portraits, "8th" and map marker). The transform has to be one per HUD part: a word whose letters fall in different boxes tears (one per-rect rule can't both pin and keep a centred word whole), so boxes are drawn tight around the race HUD. The code grows past the 0x800 limit, so with edge the data layout sits 0x800 higher (cave code up to 1024 words); without it every output is byte-for-byte unchanged. Mario Kart 64: hud25 (boxes the full height of each half) pinned the race HUD but tore the pause menu's centred text; hud26 (top strip, portrait column 0-62, map corner) left only the "M" of "MUSHROOM" moved (the menu font is drawn like the portraits, its first letter at x 60); hud27 (column 0-56) is right: race and pause menu, 4 minutes on the Retroid Pocket 5, no errors. hud28 (quit to the menus and a new race, by button presses) found the limit of position boxes: other text sits in the same spots (the race intro's "MUSHROOM CUP" title split across the top strips, Game Select's "OPTION" label and 4-player tile and Map Select's left box moved), and the intro title overlaps Lap's spot exactly, so tighter boxes can't fix it. A rule by texture (the HUD's own pictures, from G_SETTIMG addresses) would; Joey kept the centred HUD instead (2026-12-08: "Keep it centred"). The edge option stays in the tool, unused.

| Game | Squeezed now | Still stretched | fps |
|---|---|---|---|
| Mario Kart 64 (USA) | LAP, TIME (with the course map from before) | rank portraits, big place number, karts on the map | 30 as without |
| F-Zero X (USA) | TIME, lap counter, energy bar and frame, now lined up | racer portraits, speed | 60 |
| Super Mario 64 (USA) | lives (head, x, number), star counter | camera icons | 30 |

No crash in any run. The text is a little softer than copy mode's (bilinear at 3/4). The cave's walk costs about 95k
emulated instructions a frame in MK64 (simulator). Codes come from attract/play states, so no entry in widescreen.txt
until Joey's OK.

**Device checks hud29-hud32 (2026-12-08, Retroid Pocket 5, Joey: "Let's do as much centered hud as we can first"):**
widescreen code alone vs + HUD code from the same state, 16:9, Joey64 0.2.12-rc2 debug, no crash or stall in any of
94 runs (compat/hud29-run.sh to hud32-run.sh, results/hud29-32).

| Game | Code | Result |
|---|---|---|
| Wave Race 64 (USA) (Rev 1) | copy | Pass: speed, race HUD (time, rank, lap, racers, miss, power) and pause menu in their right shape. The tutorial's scrolling text runs a little past its box's left edge (the box is not squeezed). |
| Paper Mario (USA) | copy | Fails: a stray copy of the coin number "116" at the top right and, once, a garbage block: the game keeps display lists across frames, which then point at ring slots the next frames reused. |
| Paper Mario (USA) | full | Pass: the HP/FP/star/coin bar and the pause menu in their right shape, no stray pieces; the menu's smallest headings are rougher (point sampled at 3/4). |
| Star Fox 64 (USA) | copy | Title and map right; the story text drops texel columns at 1x ("Venom" reads "Venox") and at 2x as well (parallel-RDP samples texture rectangles per native pixel). Flight HUD not reached by the presses. |
| GoldenEye 007 (USA) | copy | Runs at full speed; the watch menu's small text is hard to read at 1x and still rough at 2x (same column loss). |
| Chopper Attack (USA), Wild Choppers (Japan) | copy + mtxw | Pass on the state: score, shield, weapon boxes, radar and map in their right shape (2D drawn as triangles under a centred ortho, no texture rectangles: the new mtxw option). |
| Nightmare Creatures (USA) | copy + mtxw | The intro text squeezed right. |
| Extreme-G, Mystical Ninja Starring Goemon, San Francisco Rush, Triple Play 2000, NFL Quarterback Club 98 (Europe), Beetle Adventure Racing, Star Soldier, Diddy Kong Racing (title) | copy | HUD or menu text in its right shape in the attract/demo state. |
| Paper Mario's fault also in Super Smash Bros. (stray "BACK" and panel copies), Mario Tennis, Wetrix, S.C.A.R.S. (junk at the sides) | copy | Stale ring slots. |
| California Speed and S.C.A.R.S. (title pictures), Dual Heroes and Pokemon Stadium (backgrounds), 64 Trump Collection (text box frame) | copy | Full-screen pictures built from rectangles get squeezed. |

Most of the 35 sweep states are attract or demo scenes, so with no presses the two runs drift apart and many never
show an in-game HUD (Turok, Olympic Hockey, Last Legion UX, Mario Golf: not comparable). Three tool faults to fix before
more codes: (1) copy mode's ring slots must survive display lists kept across frames; (2) skip rectangles that tile a
full-screen picture; (3) small point-sampled text needs the squeezed rectangles filtered (copy mode's converted ones
already are, scalable ones keep the game's point sampling).

Tool fault 1, stale ring slots (2026-12-08, no device; tools/hud-texrect.py): copy mode used to keep a list the game
keeps across frames alive by copying the slot it calls up to the ring's cursor on each walk. That fails when the game
replays a list it converted earlier but the walk never met in between, such as a copy of a cached list: by then the ring
has handed the slot to another rect, so the old call draws someone else's digits (Paper Mario's stray "116"). Now each
slot's last word (the end command's unused second word) holds the walk count when it was last handed out or met. A call
or matrix load into the ring renews that stamp in place, and the ring skips slots stamped in the last 3 walks. The ring
grew from 256 to 462 slots (up to 0x807FF700, short of libultra's memory-size probe word at 0x807FFFFC), and handing out
a slot is one subroutine, so mtx mode still fits in 0x800 bytes (487 words). Checked in a simulator (keptsim.py: walk 1
converts the frame, then fresh frames alternate with replays of walk 1's converted list, and each replay must draw walk
1's rects with walk 1's modes): Paper Mario 5 of 13 replays wrong before, 0 after; Mario Tennis 3 of 9 before, 0 after.
Smash and Wetrix don't reproduce it in this test (their HUDs are small, so the ring doesn't wrap in 9 walks); they need
a device. Cruis'n Exotica draws 307 rects a frame: the old ring wrapped inside one frame, the new one doesn't, but with
replays it still runs out (307 kept + 307 fresh is more than 462). Over the 63 HUD states from compat hud10-hud32, the
new tool draws the same rects, modes, projections and fills as the old one after two walks in copy, mtx, mtxw and edge
mode, except Cruis'n Exotica (the old wrap). The entries already in joey64/widescreen.txt keep the codes they were
checked with; new entries get the new code.

Tool faults 2 and 3 (2026-12-08, no device; tools/hud-texrect.py):

- Fault 3, the walk's modes: the walk followed only the exact othermode macros (G_SETOTHERMODE_H at shift 20 length 2
  for the cycle type, and so on). Star Fox 64 sets the whole H word in one command (shift 0, length 24), Mario Tennis
  the whole L word, and OoT, Conker, Turok and ISS 64 use G_RDPSETOTHERMODE (0xEF), so in those games the walk had the
  filter and cycle type wrong. Star Fox's point-sampled story text skipped the bilinear slot ("Venom" read "Venox"),
  and slots put back modes the game never set. The walk now keeps both othermode words the way the microcode does:
  any G_SETOTHERMODE_H/_L is merged with the microcode's own mask (F3DEX2: 0x80000000 shifted right arithmetically by
  len - 1, then logically by 32 - shift - len; F3D: ((1 << len) - 1) << shift; both shifts by register, so F3D's
  length 32 still wraps to an empty mask as in hud16). 0xEF sets both words whole. A slot's put-back words (cycle
  type, filter, perspective, render mode, alpha compare) are made from those two words only when the slot is filled.
- Fault 2, pictures made of rectangles: a full-screen picture built from rects was squeezed rect by rect, so it shrank
  into the middle with bars at its sides. A rect now stays as it is when the rects after it in the same list carry its
  row on edge to edge (same top and bottom, each within 1 px of the last one's right edge, at most 24 commands apart)
  until the row is wide. The row also needs three rects or more and must end no more than a quarter of the frame past
  the frame's right edge. The row's later tiles then follow without a new search. The last two conditions keep Wave
  Race 64's tutorial ticker squeezed: one strip of text in two rects, 0..435 px of a 320 frame.
- The "wide" limit, for single rects and rows, and the fill-bar limits now follow the frame's width: 300 and 32 px in a
  320 frame, 600 and 64 in a 640 one, 274 px in Conker's 292. 64 Trump Collection's and Pokemon Stadium's text box bars
  (480-528 px in their 640 frames) used to stay wide while the box corners moved in.

Size and cost: the code room grew from 0x800 to 0xA00 bytes (the ring is now 458 slots). mtx mode, the largest, is 564
of its 640 words. The walk is a little cheaper than before overall: over 63 HUD states its second-walk cost went down
in 49 (median -318 emulated instructions a frame, total -0.1%; Goemon 141.7k -> 136.9k, MK64 92.8k -> 90.2k), because
an othermode command now costs one merge instead of five compares. The dearer ones are the pictures, one row search
each: Knife Edge's title 59k -> 99k (291 tiles), BattleTanx +8k, Dual Heroes +3k.

Simulator check (copysim8.py: copysim6 plus the merge, 0xEF and the shift-by-register ops; f23regress.py, scratchpad):
the old and new tool on 70 HUD states from compat hud10-hud33, two walks, copy, mtx, mtxw and edge mode. 184 of 232
comparable runs draw the same rects, modes, projections and fills. 48 runs are states the old tool can't take (cave
not free, Expansion Pak RAM, no texture rectangles). Twelve states change, the same way in all four modes:

| Game (state) | Old tool | New tool |
|---|---|---|
| Dual Heroes (attract) | backdrop (54 copy-mode tiles) squeezed into the middle | left whole |
| BattleTanx (attract) | title picture (100 tiles of 32x24) squeezed | left whole |
| Knife Edge (attract) | 640-wide title picture (291 tiles of 32 px) squeezed | left whole |
| Conker's Bad Fur Day | a full-width line (292 px of its 292 frame) drawn in 1-cycle through a slot with a 4/3 step (garbled) | left whole; 23 HUD rects squeezed in place instead of through slots |
| 64 Trump Collection, Pokemon Stadium | text box bars (2, 3) left wide | squeezed with the box corners |
| WWF War Zone (legal screen) | the WWF and War Zone logos (8 strips, 384 px of a 512 frame) left stretched while the text around them was squeezed (hud30 shot) | squeezed like the text |
| Diddy Kong Racing (state 19) | 17 point-sampled rects at 1:1 squeezed point-sampled (columns dropped) | through the bilinear slot |
| Star Fox 64 (74), OoT, Conker | HUD rects through slots | squeezed in place, drawn the same |
| Mario Tennis (both states) | through a bilinear slot | squeezed in place with the game's own "average" filter (looks the same, fewer slots) |

Wave Race 64 draws as before. Fault 1's replay test still passes with the new tool (Paper Mario, both Mario Tennis
states, Smash: 0 of 11 replays wrong). The five entries with HUD codes in joey64/widescreen.txt (Paper Mario, Super
Mario 64, F-Zero X, Mario Kart 64, Wave Race 64) draw the same with the new tool from their states, so they keep their
checked codes. California Speed's and S.C.A.R.S.'s title pictures have no state here; they need a device.

Not a tool fault: small pixel-font text that is already filtered stays hard to read once squeezed. GoldenEye 007's
watch text is bilinear in the game. Mario Party 2's speech text sits in the box's own texture, which already goes
through the bilinear slot, yet on the device "Hello!" reads "Helb!": 1-texel strokes resampled at 3/4 smear into each
other. That happens at 1x, and at 2x too, because parallel-RDP samples texture rectangles per native pixel (hud29-32).
The options are in the queue.
