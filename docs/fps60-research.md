# 60 fps codes: research (2026-11-29)

Goal: more games under Settings › Video › Picture › 60 fps. This page lists what we have, what the
public sources hold, what our own tools found, and what is worth adding first. Nothing here has been
play-tested yet; no device was used.

**In short**

| | Games (header keys) |
|---|---|
| Have a 60 fps code today (`dist/index.json` extras) | 24 |
| New keys from porting our codes to other regions/revisions (byte-matched, untested) | 21 |
| New keys from porting the forum / GameHacking.org codes and finder leads to other copies | 31 |
| **All candidates staged for one batch play test** (`docs/fps60-staging.txt`) | **101 keys** |
| New games with a public code (old Project64 forum, no licence) | 22 |
| New keys with only an fps-finder lead (untested lead) | 31 (about 20 of them worth a look; plus GoldenEye, S.C.A.R.S., Tsumi to Batsu, Asteroids, which are covered or have a public code) |
| New games with a GameHacking.org code (no licence) | 3 (Doom 64, Quake, Top Gear Overdrive) |
| ROM patches (not codes) | 6 games, listed apart |

## 1. How a code becomes a 60 fps code

**joey64-data** (`tools/convert.py`). A cheat gets the `60fps` flag when the *last part* of its name
(after the last `\`) matches

    \b60 ?fps\b | \bsixty (frames|hack) | \bfifty frames | \b60 ?frames      (any case)

So it catches "60FPS", "60 fps", "60fps", "Sixty Frames", "Sixty Hack", "Fifty Frames",
"60 Frames". It does **not** catch "Framerate", "frame rate", "30->60", "50 fps", "FPS" alone, or
these names already in Project64's Enhancements (all in `sources/project64/enhancements/`):

| Name not flagged | Game | What it is | Should it be in the 60 fps row? |
|---|---|---|---|
| Fast Sixty | Iggy's Reckin' Balls (U) | 60 fps, "Too fast" | No as it is: game logic runs at double speed |
| WTF? Sixty?!? | Mega Man 64 (U) | the game runs at half speed by default; this doubles it; audio cut short | No as it is (too fast) |
| Double Frames | Monopoly (U) | 15 → 30 fps | Maybe: it raises the rate but isn't 60 |
| No Frameskip / No Frameskip (ASM) | Snowboard Kids (U) | multiplayer 15 → 30 | Maybe, same |
| No Frame Skip MP | Snowboard Kids 2 (U) | 15 → 30 | Maybe, same |
| Lagfix (several) | Aidyn, Big Mountain 2000, Bomberman Hero, Dual Heroes, Forsaken, Nightmare Creatures | holds the game's own rate (or shortens loads); not a higher rate | No |
| Framerate speed fix | Automobili Lamborghini (E/U), Super Speed Race 64 (J) | OnByDefault speed fix for Project64 | No |

The regex is right not to match "framerate" (GoldenEye's "Low Framerate" joke codes, Lamborghini's
fix) or bare "fps" (Paper Mario's "Infinite FPs" = flower points). `50 ?fps` would be a safe
addition for PAL names; nothing uses it yet. No change made to `tools/`.

**The app** (`video/GameExtras.kt`, `cheats/Cheats.kt`). For each kind, the first source in
`SOURCES = joey64, project64, rmg-custom, fz-retroben, libretro` that has any flagged cheat wins
*alone*: its flagged cheats become the versions offered. So a `joey64/` 60 fps code for a game hides
Project64's for that game. With 60 fps on, the app sets `mupen64plus-CountPerOp=1` (unless Overclock
or a dev option sets it). Hardcore turns 60 fps off. The row says "50 fps" for PAL keys.

**Bug found: Banjo-Tooie (U).** Project64's code comes as five cheats, "Sixty Frames - fps1" to
"- fps5", each one part of one routine (fps1 has the hook `810145EC 0C10 / 810145EE 0000`, a jump
into 0x80400000; fps2-5 write the rest of the routine there). The app offers them as five separate
versions; any one alone jumps into a half-written routine. (libretro's "Sixty Frames pt1-pt4" has the
same shape but never shows, as Project64 comes first.) **Fixed 2026-11-29:**
`convert.py` now joins numbered widescreen / 60 fps parts ("- fpsN", "ptN", "part N", numbered 1..N)
into one cheat, codes in part order; Banjo-Tooie (U) is the only game it changes (Project64: one
418-line "Sixty Frames", libretro: one 376-line one). Not yet on the `release` branch. retroben's one-cheat
version in `fz-retroben` ("60 FPS", 10 lines) would be offered if the Project64 parts weren't flagged.
Both hook codes write into 0x80400000, so they need the Expansion Pak (Joey64 always has one).

## 2. What we have (24 keys)

All from Project64's Enhancements (`sources/project64/enhancements/*.enh`, GPL-2.0-only), plus
retroben's in `fz-retroben` for the two Banjo games. "Notes" are the list's own notes.

| Game | Key | Code name(s) | Notes |
|---|---|---|---|
| Armorines (U) | 1FB5D932-3BA9481B-45 | Sixty Hack | |
| Banjo-Kazooie (U) (V1.0) | A4BF9306-BF0CDFD1-45 | Dynamic Sixty Frames (PJ64, 63 lines); 60 FPS (retroben) | |
| Banjo-Tooie (U) | C2E9AA9A-475D70AA-45 | Sixty Frames - fps1..fps5 (PJ64); 60 FPS (retroben); pt1-4 (libretro) | parts bug above |
| Body Harvest (U) | 5326696F-FE9A99C3-45 | Sixty Frames WIP | "Too fast" |
| Diddy Kong Racing (U) V1.0 / V1.1 | 53D440E7-7519B011-45 / E402430D-D2FCFC9D-45 | Sixty Frames, Alt Sixty Frames | "May freeze", slope physics |
| Diddy Kong Racing (E) V1.0 / V1.1 | FD73F775-9724755A-50 / 596E145B-F7D9879F-50 | Fifty Frames | |
| Diddy Kong Racing (J) | 7435C9BB-39763CF4-4A | Sixty Frames | |
| Excitebike 64 (U) (V1.0) | 07861842-A12EBC9F-45 | Sixty Frames | |
| F-1 Pole Position 64 (U) | AE82687A-9A3F388D-45 | Sixty Frames | "Too fast" |
| Forsaken 64 (U) | 9E330C01-8C0314BA-45 | Sixty Frames | |
| Gex 3 (U) | 3EDC7E12-E26C1CC9-45 | Sixty Frames | "too fast" |
| Gex 64 (U) | 89FED774-CAAFE21B-45 | Sixty Frames | "too fast" |
| Killer Instinct Gold (U) (V1.0) | 9E8FE2BA-8B270770-45 | Always 60fps | |
| Madden Football 64 (U) | 13836389-265B3C76-45 | Sixty Frames | animations still choppy |
| Mario Kart 64 (U) | 3E5055B6-2E92DA52-45 | Sixty Frames (1P Mode); WIP 60 FPS hack | |
| Mario Kart 64 (J) (V1.1) | C9C3A987-5810344C-4A | Sixty Frames | 1 player only |
| Mystical Ninja 2 Goemon (E) | 7F9345D3-841ECADE-50 | Fifty Frames; Fifty Frames (ASM) | "Too fast" |
| NHL 99 (U) | 591A806E-A5E6921D-45 | Sixty Frames | "too fast possibly?" |
| S.C.A.R.S. (U) | 769147F3-2033C10E-45 | Sixty Frames (odd again) | "Too fast" |
| Turok (U) (V1.0) | 2F70F10D-5C4187FF-45 | Sixty Frames | |
| Turok 2 (U) (V1.0) | 49088A11-6494957E-45 | Sixty Frames | |
| Turok 3 (U) | 89A579F1-667E97EF-45 | Sixty Frames | |

Already in the 60 fps row with "too fast" notes: Body Harvest, F-1, Gex 3, Gex 64, Goemon 2, NHL 99,
S.C.A.R.S. Worth a play-test each; a code that doubles game speed may be worse than none.

**Out until checked (2026-12-16):** none of these 31 imported codes (24 keys) was play-tested by us, and Diddy Kong
Racing's showed in the app's 60 fps menu as two options. `tools/convert.py` now leaves every 60 fps code from another
list out of `dist/` unless `joey64/60fps-approved.tsv` names it (empty for now). Each goes back by that file once it
passes the in-play speed check (same game speed with and without, no freeze); the compat page's 60 fps flag follows.

Every upstream source is current: Project64 c2c0dcb (2026-11-19) is its head; RMG d16e254 is its
head; FZ 33bf702 is its head; mupen64plus-core's own `mupencheat.txt` has no frame-rate cheats;
libretro-database has one newer commit (2026-11-28) but no N64 cheat change since our copy.

## 3. Ports to other regions (ours, untested): 21 new keys

Made with a scratch script (port.py, in this session's scratchpad) that moves an address from one ROM
to another three ways and keeps a port only when they agree: (a) the address's bytes in the boot
segment looked for in the other ROM, three windows agreeing on one shift; (b) the instructions
around it with jump targets and address immediates masked, the word itself unchanged; (c) the code
that builds the address (lui + low half), masked, found once in the other ROM. When (c) finds code
it decides (an address in BSS has unrelated ROM bytes at its image place). Checks: ported to Mario
Kart 64 (J) (Rev 1), it gives Project64's own Japan code line for line; Diddy Kong Racing (Rare,
compressed code) gives nothing rather than a guess. These are codes we made by matching code bytes,
as the widescreen ports were (`joey64/widescreen.txt`), so they can go in `joey64/60fps.txt`
(GPL-3.0-or-later) **once play-tested**; all are in `docs/fps60-staging.txt`; each inherits its source code's notes (too fast etc.).
PAL ports run at 50 fps.

| Game (No-Intro) | Key | Code | Ported from | Already | Needs / side effects |
|---|---|---|---|---|---|
| Turok - Dinosaur Hunter (USA) (Rev 1) and (Rev 2) (one header) | 2F700DCD-176CC5C9-45 | `8000A13F 0001` `8000A2FF 0001` `8000A68F 0001` | Turok (USA) | no 60 fps | same addresses |
| Turok - Dinosaur Hunter (Europe) | 2F7009DD-FC3BAC53-50 | same 3 lines | Turok (USA) | no | 50 fps |
| Turok - Dinosaur Hunter (Europe) (Rev 1) and (Rev 2) | 2F700DCD-176CC5C9-50 | same 3 lines | Turok (USA) | no | 50 fps |
| Jikuu Senshi Turok (Japan) | 916AE6B8-8817AB22-4A | same 3 lines | Turok (USA) | no | |
| Mario Kart 64 (Europe) | C3B6DE9D-65D2DE76-50 | `80000FC3 0000` `800014AF 0001` | MK64 (USA) "Sixty Frames (1P Mode)" | widescreen only | 1 player; 50 fps |
| Mario Kart 64 (Europe) (Rev 1) | 2577C7D4-D18FAAAE-50 | same | MK64 (USA) | no | 1 player; 50 fps |
| Mario Kart 64 (Japan) | 6BFF4758-E5FF5D5E-4A | same | MK64 (USA) | no | 1 player |
| Gex 3 (Europe) (En,Es,It) | 99179359-2FE7EBC3-50 | `8003292F 0001` | Gex 3 (USA) | no | too fast |
| Gex 3 (Europe) (Fr,De) | 874733A4-A823745A-58 | `8003297F 0001` | Gex 3 (USA) | no cheats at all | too fast |
| Turok 2 (Europe) (En,Fr,Es,It) | 2E0E7749-B8B49D59-58 | `8008A7CF 0001` `8008A853 0001` `8008A923 0001` `8008AA1F 0001` `8008AAA3 0001` | Turok 2 (USA) | no | 50 fps |
| Turok 2 (Germany) | FE05840B-9393320C-44 | `80089DCF 0001` `80089E53 0001` `80089F23 0001` `8008A01F 0001` `8008A0A3 0001` | Turok 2 (USA) | no cheats at all | 50 fps |
| Violence Killer - Turok New Generation (Japan) | 60006C98-2605A381-4A | `8008A9E7 0001` `8008AA6B 0001` `8008AB3B 0001` `8008AC37 0001` `8008ACBB 0001` | Turok 2 (USA) | no | |
| Body Harvest (Europe) (En,Fr,De) | 0B58B8CD-B7B291D2-50 | `8001B4BF 0004` `8001B4C7 0004` `8001B4CF 0004` `8001B4D7 0004` `8001B4DF 0004` | Body Harvest (USA) | no | too fast, WIP |
| S.C.A.R.S. (Europe) | 918E2D60-F865683E-50 | `802AE06B 0001` `802AE09B 0001` | S.C.A.R.S. (USA) | no | too fast |
| Goemon's Great Adventure (USA) | 4252A5AD-AE6FBF4E-45 | `800881E4 0001` | Goemon 2 (Europe) "Fifty Frames" | no | too fast |
| Ganbare Goemon - Dero Dero Douchuu Obake Tenkomori (Japan) | 457B9CD9-09C55352-4A | `80085FA4 0001` | Goemon 2 (Europe) | no cheats at all | too fast |
| Turok 3 (Europe) | 6A162FF2-2093704C-50 | `80085903 0001` `800859CF 0001` | Turok 3 (USA) | no | 50 fps |
| Gex 64 (Europe) | E68A000E-639166DD-50 | `8003B8B3 0001` | Gex 64 (USA) | no | too fast |
| Forsaken (Europe) (En,Fr,Es,It) | 142A17AA-13028D96-50 | `80023493 0001` | Forsaken 64 (USA) | no | 50 fps |
| Forsaken (Germany) | C3CD76FF-9B9DCBDE-44 | `80023493 0001` | Forsaken 64 (USA) | no | 50 fps |
| F1 Pole Position 64 (Europe) | FDD248B2-569A020E-50 | `800B0857 0001` | F-1 PP 64 (USA) | no cheats at all | too fast |

**Boot-segment limit (added after a false match):** a first run also matched Ocarina of Time 1.0 to
1.2 at the wrong place (801D6C31; the forum's real 1.2 address is 801C7861): identical texture or
compressed bytes far past the game's code. Methods (a) and (b) now only count inside the code the game
loads at its entry point (up to the BSS start its entry stub clears, else the 1 MB IPL3 copies), and
(c) only reads code there. That dropped Killer Instinct Gold (USA Rev 1, Rev 2, Europe) and NHL 99
(Europe), which only (a) had placed, outside the boot code: left out.

Not placed (no two methods agreed; left alone): Excitebike 64 (USA Rev 1, Europe, Japan, LodgeNet),
Madden 64 (Europe), Armorines (Europe, Germany: 1 of 3 lines), Turok (Germany, all three),
Mario Kart 64 (USA LodgeNet), Turok 2 (USA Rev 1, Europe), Goemon 2's ASM version, every Rare game
(compressed code: Banjo, Diddy Kong Racing).

## 4. Public codes for new games

**Source:** the old Project64 forum (forum.pj64-emu.com, offline; read through the Wayback Machine,
`https://web.archive.org/web/2023id_/<url>`), threads:
P1 "60fps cheat codes list" `archive/index.php/t-5208.html` (2015-20),
P2 "My 60fps Compendium" `t-6004.html` (2016-21), P3 "retroben's random new gs code topic cont."
`t-4542.html` + `-p-2`..`-p-5`, P4 retroben's requests `t-4188.html`, P5 Banjo-Tooie no frameskip
`t-3885.html`, P6 OoT 30 FPS `t-5217.html`, P7 `t-4332.html`, P8 MM codes `t-4353.html`.
Also mupen64plus-core issue 626 (Conker) and GLideN64 issue 1074 (DK64), and the Calinou gist
(Dinosaur Planet). Mostly retroben and theboy181 (who also made most of Project64's Enhancements).

**Licence: none stated** on any of these (forum posts; GitHub issue text is under GitHub's terms, not
a repo licence; the gist has none). As with the widescreen page, they are recorded here and **not
added**; they have no licence, so they stay out unless the authors agree. Code lines were copied by script from the
archived pages (scratchpad `web/`), not retyped. "Too fast" = game logic runs at double speed.
Nearly all want CountPerOp 1 (the app sets it) and many an overclock or a higher VI rate.

| Game | Key | Code | Author, where | In our data | Needs / side effects |
|---|---|---|---|---|---|
| Ocarina of Time (USA) 1.0 | EC7011B7-7616D72B-45 | `D11C8680 0000` `801C6F2D 009C` `D11C8680 0000` `801C6FA1 0003` `D31C8680 0000` `801C6F2D 00D8` `D31C8680 0000` `801C6FA1 0001` (+ draw distance `8010A711 0099`) | HyperLamer (speed), retroben (jump/crawl fix); P1/P3, Emulation General wiki | widescreen only | animations fast, crawl holes stick, Deku nuts explode at once (a required scrub game can't be passed) |
| Ocarina of Time (USA) 1.2 | 693BA2AE-B7F14E9F-45 | 30 fps: `801C7861 0002`, gravity `811DB35C BF40`, subscreen fix `801DAE8B 0001` (values disputed) | Marcelo_20xx, P6; darkludx's 19-line auto-20 version P6 #10 | widescreen only | 30 fps, not 60; crawl/hookshot issues |
| Majora's Mask (USA) | 5354631C-03A2DEF0-45 | `801F8109 0001` `801F8125 0001` `801F8141 0001` (+ lagfix `8009B252 000D`) | retroben, P3 p3 | widescreen only | too fast |
| Donkey Kong 64 (USA) | EC58EABF-AD7C7169-45 | Alt 60fps Hack: `8060F777 0001` `8074447B 0002` `8176AF00 0001` `8176AF02 0001` `8176AF04 0001` `8176AF06 0001` `8176AF08 0001` `8176AF0A 0001` `8176AF0C 0001` `8176AF0E 0001` | retroben, P3 p3 | widescreen only | too fast, timers fast; "Turbo" version breaks the DK Rap |
| Conker's Bad Fur Day (USA) | 30C7AC50-7704072D-45 | `80004FB7 0001` `8103B238 0000` | retrobenny, mupen64plus-core #626 (2019) | no | audio desync, some missions (Rock Solid, Mrs. Bee) break, a softlock |
| Star Fox 64 (USA) 1.0 | A7D015F8-2289AA43-45 | `80133488 0000` | retroben, P1 #52 | widescreen only | too fast; theboy181 later: "hard-coded" |
| Yoshi's Story (USA) | 2337D8E8-6B8E7CEC-45 | `800A8520 0001` | retroben, P1 #52 | no | menus faster |
| Pokemon Snap (USA) | CA12B547-71FA4EE4-45 | `8004979B 0001` (pace `80049799 0002`) | retroben, P4 p2 | widescreen only | with pacing, really 30 |
| Wave Race 64 (USA) (Rev 1) | 492F4B61-04E5146A-45 | `800D461F 0002` | retroben, P4 #111 | no 60 fps | 20 → 30 fps; 0001 = 60 but too fast |
| Glover (USA) | 8E6E01FF-CCB4F948-45 | `801EFC92 0002` | retroben, P4 #194 | no | 20 → 30 "kinda alright"; 00/01 = 60, too fast |
| Super Mario 64 (USA) | 635A2BFF-8B022326-45 | `A024810C 0000` | retroben | widescreen only | double speed |
| Paper Mario (USA) | 65EEE53A-ED7D733C-45 | `81060298 2400` | retroben, P3 p3 | widescreen only | unlimited, too fast |
| Jet Force Gemini (USA) | 8A6009B6-94ACE150-45 | `80002237 0004` `81045288 2404` `8104528A 0001` | retroben, P1 #124 | widescreen only | needs 200% emulation speed; enemies too fast |
| Duke Nukem - Zero Hour (USA) | 04DAF07F-0D18E688-45 | `810032A6 0002` | theboy181, P1 #117 | no | "pacing code needed" |
| WWF War Zone (USA) | CD5BEC0F-86FD1008-45 | `8011969B 0001` | retroben, P1 #63 | no | too fast |
| SpaceStation Silicon Valley (USA) (which revision not said) | BFE23884-EF48EAAF-45 / FC70E272-08FFE7AA-45 | `80204291 0001` | retroben, P1 #67 | no | way too fast |
| Castlevania (USA) (Rev 2) | 4BCDFF47-AAA3AF8F-45 | `810153BE 6002` `810166D0 240A` `810166D2 0001` | retroben, P1 #137 | no | "60 fps in a strange way" |
| Mickey's Speedway USA (USA) | FA8C4571-BBE7F9C0-45 | `8003137F 0004` `800D2F9C 0001` | P2 #33 | no | interpreter core to avoid crashes |
| Tsumi to Batsu (Japan) | B6BC0FB0-E3812198-4A | `80060C03 0001` `80060C33 0001` | P2 #84 | no | too fast (our fps-finder found the same two places) |
| Asteroids Hyper 64 (USA) | D1F7D8AB-293B0446-45 | `80081FD3 0001` `80082003 0001` | P2 | no | too fast (fps-finder found the same) |
| Fox Sports College Hoops '99 (USA) | 3261D479-ED0DBC25-45 | `8008E1CF 0000` | P2 | no | too fast |
| Dinosaur Planet (USA) (Proto) (2000-12-01) | D0F6A741-7D57761E-45 | `D103C3DA 0001` `8103C3DA 0002` | theboy181; gist.github.com/Calinou/477bc38e6c7b70231eb19ca5f9969d57 | no cheats at all | patched ROM in the guide; overclock; cutscene black screens, double-speed sections |

Not 60 fps, so not for the row: GoldenEye "Half Frames" (`80027FE3`/`80028013 0002` *halves* the
rate; theboy181 and retroben: no working 60 code, it runs far too fast); Super Smash Bros. (natively
60; lag fix only); lag-fix-only codes for Superman, Vigilante 8, Castlevania 1.0 / Legacy of
Darkness, Mario Kart 64.

**Other regions / alternatives for games we have**

| Game | Key | Code | Where | Note |
|---|---|---|---|---|
| Banjo-Tooie (Europe) | C9176D39-EA4779D1-50 | No Frameskip `80083557 0001` | P5 p2 #59 | new key; "no frameskip" = steadier, not necessarily 60 |
| Banjo-Kazooie (USA) (Rev 1) | CD7559AC-B26CF5AE-45 | `80274A92 000D` `8027F71F 0001` (Fixed Physics adds `80378181 009A` `803781A9 0081`) | P3 | new key (we have only V1.0) |
| Banjo-Kazooie (USA) V1.0 | A4BF9306-BF0CDFD1-45 | "Physics Repaired" 11 lines; a long Dec 2020 Dynamic Sixty set (P2 #103) | P2/P3 | alternatives |
| Banjo-Tooie (USA) | C2E9AA9A-475D70AA-45 | "100%-able" long ASM versions (P3 p4 #238; P2 #104-108, confirmed with 2x-4x overclock) | P2/P3 | alternatives; Expansion Pak |
| Diddy Kong Racing V1.0 / V1.1 | | "Always Smooth Pace" 5 lines each; "Smooth Framerates" (V1.1) | P2/P3 | alternatives |

## 5. fps-finder over our own states (untested leads)

`tools/fps-finder.py` was run over every attract-pass state of the full-library run (1,287 states:
`fullattract`, `attract3`, `duo-attract1`, `demo1` in the main session's compat results): 944 already
ask for every refresh (retraceCount 1; their rate is set elsewhere, so the finder can't help), 288
had no VI context found, 55 states (41 game/code pairs) gave a candidate. Each is a lead, not a code
(the finder's docstring): many games then run their logic twice as fast. Codes we made, so
GPL-3.0-or-later. "rc" = the retraceCounts found (2 = 30 fps, 3 = 20, 4 = 15).

Three leads are checks on the finder: S.C.A.R.S. (USA) `812ADD4A 0001 / 812ADD7A 0001` is
Project64's code word for word; Tsumi to Batsu and Asteroids Hyper 64 are retroben's forum codes.

| Game | Key | Lead (all `0001`) | rc | Note |
|---|---|---|---|---|
| All Star Tennis 99 (USA) | E185E291-4E50766D-45 | `81134582` `811345B2` | 2,2 | |
| Chameleon Twist (USA) | 6420535A-50028062-45 | `811151C2` `811151F2` | 2,2 | dropped 2026-12-09 with Rev 1 (same jump change) |
| Chameleon Twist (USA) (Rev 1) | D81963C7-4271A3AA-45 | `81105CC2` `81105CF2` | 2,2 | dropped 2026-12-09: the jump is 1.4x quicker (section 12) |
| Chameleon Twist (Europe) | B9AF8CC6-DEC9F19F-50 | `81115242` `81115272` | 2,2 | dropped 2026-12-09 with Rev 1 (same jump change) |
| Chameleon Twist (Japan) | A4F2F521-F0EB168E-4A | `81109E32` `81109E62` | 2,2 | dropped 2026-12-09 with Rev 1 (same jump change) |
| Flying Dragon (USA) | A92D52E5-1D26B655-45 | `81134352` `81134382` | 2,2 | |
| Hiryuu no Ken Twin (Japan) | 35FF8F1A-6E79E3BE-4A | `810E6F52` `810E6F82` | 2,2 | Flying Dragon's Japan version |
| SD Hiryuu no Ken Densetsu (Japan) | EBF5F6B7-C956D739-4A | `8112DB12` `8112DB42` | 2,2 | |
| Mike Piazza's Strike Zone (USA) | 09D53E16-3AB268B9-45 | `810E0E82` `810E0EB2` | 2,2 | |
| Power League 64 (Japan) | D7A6DCFA-CCFEB6B7-4A | `81130932` `81130962` | 2,2 | |
| Shin Nihon Pro Wrestling Toukon Road (Japan) | EF703CA4-4D4A9AC9-4A | `810DE9D2` `810DEA02` | 2,2 | |
| Shin Nihon Pro Wrestling Toukon Road 2 (Japan) | 551C7F43-9149831C-4A | `810AE8A2` `810AE8D2` | 2,2 | |
| Last Legion UX (Japan) | 7F304099-52CF5276-4A | `810A50D2` `810A5102` | 2,2 | |
| Hamster Monogatari 64 (Japan) | 95A80114-E0B72A7F-4A | `810761F2` `81076222` | 2,2 | |
| Heiwa Pachinko World 64 (Japan) | 3E70E866-4438BAE8-4A | `8107A3E2` `8107A412` | 2,2 | pachinko: little to gain |
| Ide Yosuke no Mahjong Juku (Japan) | 77DA3B8D-162B0D7C-4A | `81063412` `81063442` | 2,2 | mahjong: little to gain |
| Utchan Nanchan no Hono no Challenger (Japan) | 28D5562D-E4D5AE50-4A | `810D40D2` `810D4102` | 2,2 | |
| Cruis'n Exotica (USA) | 46A3F7AF-0F7591D0-45 | `8105D342` (or `8105D29A`+`8105D32A`, `8105D38A`: differs by state) | 1,1,2 | a third context moves between states: weak |
| Perfect Dark (USA) and (USA) (Rev 1) | DDF460CC-3CA634C0-45 / 41F2B98F-B458B466-45 | `8108DD5E` | 1,1,2 | the two main contexts are already 1: weak |
| Perfect Dark (Japan) | 96747EB4-104BB243-4A | `8108E3CE` | 1,1,2 | weak |
| Tonic Trouble (USA) (Rev 1) | EF9E9714-C03B2C7D-45 | `8113A9A6` | 1,1,2 | weak |
| GoldenEye 007 (USA) / (Europe) / (Japan) | DCBC50D1-09FD1AA3-45 / 0414CA61-2E57B8AA-50 / A24F4CF1-A82327BA-4A | `8105DBDE` / `81051F9E` / `8105DC1E` | 1,1,2 | weak; forum: GoldenEye has no working 60 code |
| Conker's Bad Fur Day betas (2000-08-26, 2000-10-25) | A08D0F77-6F82E38C-45 / 8BC3A47A-74221294-45 | `8106941A`+`8117A57A` / `8105B5DA` | 1,1,2(,2) | betas; the retail game has a forum code |
| SimCopter 64 (Proto), Sporting Clays (Demo), Whack 'n' Roll (Beta) | | see scratch fpsleads.tsv | 4 / 2 / 3 | protos and demos: low value |
| Tecto (v1.0, v1.1) (homebrew) | 9BF7486D-F686C269-45 / 61B31599-C5C01857-45 | `81013F32` `81013F62` / `81013F72` `81013FA2` | 2,2 | homebrew |

Where the two libultra contexts are already 1 and only a third struct holds 2 (marked weak), the
game paces itself elsewhere; the third is likely a different message queue, so expect little.
Kirby 64, Yoshi's Story and Conker (Europe), from FZ save states, are all retraceCount 1: no lead.

## 5b. Pacing finder: games that pace themselves (untested leads)

2026-11-29: a second finder for the 944 states whose retraceCount is already
1. These games get a frame message on every refresh and then decide in their own code how many
refreshes one game frame takes. The known codes for such games change one of two code shapes, and
the finder looks for those shapes in each state's RDRAM (code from 0x80000400 to 0x80400000):

- **gate:** a global counter, loaded and then `sltiu/slti r,r,N` (N = 2 to 4) with a branch on the
  result. The counter must be bumped by 1 inside a main loop (a backward `j` or `b`) that also holds
  the compare. This is the shape of Gex 64 (`8003B8FB`) and Gex 3 (`80031D27`).
- **clamp:** elapsed time turned into frames (a subtraction, then a multiply or divide whose
  `mfhi/mflo` is read just before), compared with N, and then `addiu r,zero,N` after the branch (the
  minimum frame step). This is Turok's shape (`8000A13F`, `8000A2FF`, `8000A68F`), Turok 2's (all five
  lines) and Turok 3's (both lines).

The lead sets each found N to 1. Checks: on those five games it finds every line of the known codes
and little else (Turok 1 gets two more lines, Gex 64 and Gex 3 exactly one each). It does not find
the codes that change a data word or a message call (Forsaken, Armorines, S.C.A.R.S., Mario Kart 64,
F-1, NHL 99, Excitebike, Iggy); for some of those it finds a different site that is worth a test.

Because the addresses come from RAM and may sit in an overlay that gets swapped out, every staged line
is guarded: `D1aaaaaa hhhh` (the instruction's upper half, which the code does not change) before
`80aaaaaa+3 0001`. When other code is loaded there, the write is skipped.

Over all states, 207 gave a lead; of the 175 games staged, 147 are clamp leads and 28 gate leads. Not staged: games
that already have a 60 fps code or another staged candidate, the bc-flip test states (no ROM name),
and Hamster Monogatari 64's 85-site hit (too wide to mean anything). **175 new games**, all in
`docs/fps60-staging.txt` with "pacing-finder lead". Many are sports, racing and Acclaim / Iguana games
(Turok Rage Wars, Armorines' engine, NFL Blitz, NHL Breakaway, Wayne Gretzky, South Park, Tony Hawk,
Top Gear Rally 2, Rush, V-Rally, Excitebike's other copies, Perfect Dark Europe, Pokemon Stadium Europe).
Expect many to do nothing or to double the game's speed; it's a list to try, not a list of codes. The
finder is `tools/pacing-finder.py` (added 2026-11-29; it prints the guarded lines).
Codes we made, so GPL-3.0-or-later.

**ROMs with no state** (2026-11-29): of the 1,220 ROMs in our set, 315 have no attract
state, so the finder read each one's first 1 MB of boot code instead (code loaded later is missed, as for
Gex 64 and Gex 3, which it found this way). 34 gave a lead; 28 are new games and are staged, marked "read
from the ROM's boot code": Armorines (Europe, Germany), Command & Conquer (USA, Europe, Germany), StarCraft
64 (USA, Australia, USA Beta, Germany Proto), Xena (USA, Europe), Destruction Derby 64 (Europe), TG Rally 2
(Europe), South Park (Brazil), Turok 2 (Demo), eight Turok 3 betas, Nuclear Strike 64 (Germany Beta), Glover
(1998-07-16 Beta), two Japanese puzzle and party games, and a homebrew demo. Their guard is read from the ROM image.

## 5c. Divider finder: retrace dividers (untested leads)

2026-11-29: `tools/divider-finder.py`, for codes that change a stored
value instead of an instruction. The one with a shape we can look for is Forsaken 64 (USA)
`800233C3 0001`: a loop that wakes on every refresh (it makes a blocking call, `jal` with a2 = 1, as
`osRecvMesg(..., OS_MESG_BLOCK)`) does `s3 += 1`, compares s3 with the word at `800233C0` (2), sends the
frame message when it gets there and resets s3 to 0. The finder looks for a register counter bumped by
1, a compare with a limit and a branch on it within 8 words, the counter reset to 0 just after, all in
such a loop. If the limit is a stored word that is now 2 to 4, the lead holds it at 1 (`80aaaaaa 0001`).
If the limit is an immediate (`sltiu/slti`), the lead sets it to 1, with a D1 guard as in 5b.

Check: it finds Forsaken's code exactly and nothing else in Forsaken. Not found, as expected:
Armorines (its word is a struct field read through a pointer), Excitebike, F-1, Iggy, Madden, NHL 99
(a different site was found, already covered), Goemon 2, and Mario Kart 64's code, which turns a
blocking wait into a non-blocking one (a third shape, too common to search for without noise).

Run over all 940 state ids and the 315 ROMs with no state: 82 gave a lead (3 stored words, all in games
already covered; 105 immediates). F-Zero X (four copies) already runs at 60 fps, so its leads were
dropped. **51 new games**, all immediate limits, in `docs/fps60-staging.txt` marked "divider-finder
lead": Perfect Dark (USA, USA Rev 1, Japan, Debug), Pilotwings 64 (USA, Europe, LodgeNet), WWF No Mercy
(Europe, Europe Rev 1, two USA betas), Vigilante 8 (four copies) and 2nd Offense (USA, Europe),
South Park Rally (six copies), Extreme-G (USA, Japan), Micro Machines 64 Turbo (USA, Europe), Rugrats
Scavenger Hunt (four copies), Knockout Kings 2000 (USA, Europe), World Cup 98 (USA, Europe), Mortal
Kombat Mythologies (USA, Europe), Bust-A-Move 2 (USA, Europe), Bottom of the 9th, and some Japanese,
homebrew and test ROMs. Codes we made, so GPL-3.0-or-later.

**Every state, not just the latest** (2026-11-29): both finders were run again over
all 1,302 state files, with each game's leads merged across its states. Only 87 of the 938 state ids have
more than one state, and none of their earlier states showed a lead the latest one missed (one bc-flip test
state did, but it has no ROM name). The staging file came out the same, line for line.

**Limits through a pointer** (2026-11-29): Armorines keeps its limit in a struct.
Its loop does `lw v0,0x80115C38; addiu v0,v0,1; lw v1,0x124(a1); sltu v0,v0,v1`, where a1 comes from a
table at `0x80115BC8` indexed by `0x80108564`. The finder now works such an address out from the state's
RAM (lui, addiu, ori, addu, sll and loads in the straight-line code above the compare) and reports it as
a third kind, "field", held at 1 when it is now 2 to 4. Check: on Armorines (USA) it finds `800F87CF`, one
of the three lines of the known code. The other two are sibling structs not in use when the state was
saved, so a field lead may need the same line at other copies of the struct.
**Sibling structs (2026-12-09):** the finder now follows the pointer table the struct came from (the word
load that gave the base) and writes the same field in every neighbouring entry that is a RAM pointer and
holds 2 to 4 too. On Armorines (USA) it now gives all three lines of the known code (`800F8697`, `800F87CF`,
`800F8907`) from one state, and every state of a game gives the same set (strides 0x108 to 0x280). In
`docs/fps60-staging.txt` 9 field versions went from 1-2 lines to 3 (South Park Europe and Germany, Turok
Rage Wars USA and Rev 1, Turok 2 Europe x3 and Germany, Violence Killer); 6 more are already in the row
through a pacing code, so their field versions were left as they were.

All 36 field leads are in Iguana / Acclaim engine games (Turok 1-3, Rage Wars, South Park, Armorines),
which already had a code or a staged lead. So the run adds no new game. Instead, a divider lead for a game
that already has a staged candidate now becomes a second version, "60 FPS (divider)", unless its lines
equal the staged ones. **36 second versions**: South Park (USA, Europe, Germany), Turok Rage Wars (four),
Turok 2 (five), Turok 3 (Europe, a beta), Turok Germany, Violence Killer, Perfect Dark (Europe, Europe
Debug), Excitebike 64 (three), Top Gear Overdrive (three), PGA European Tour (three), WWF War Zone,
Charlie Blast's Territory (two), Extreme-G (Europe), and others. Three equal a staged candidate: the
Forsaken Europe and Germany ports (found again here independently, the same `80023493`) and a WWF No Mercy
beta.

## 6. ROM patches (not codes; listed apart)

romhacking.net was behind a Cloudflare check and the Wayback Machine was down, so its entries come
from search snippets. Nothing was downloaded.

| Game | Patch | Base ROM | Needs / side effects | Licence |
|---|---|---|---|---|
| Super Mario 64 | sm64-lightning v1.0 (lulebo), github.com/lulebo/sm64-lightning | USA z64, SHA-1 9bef1128717f958171a4afac3ed78ee2bb4e86ce | 30 Hz logic + an interpolated frame (no speed-up); no Expansion Pak; console edition drops AA/filters; emulators untried | CC0-1.0 |
| Super Mario 64 | Kaze Emanuar 60 FPS Patch v2, sm64romhacks.com/hacks/60-fps-patch | USA | Expansion Pak; camera and intro demo issues | none stated |
| Ocarina of Time | OoT HFR v0.6.0 (64-bites), github.com/64-bites/oot-hfr | USA 1.0, MD5 5bd1fe107bf8106b2ab6650abecd54d6 | 20 Hz logic, interpolated up to 60; Expansion Pak; meant for overclocked hardware | MIT covers scripts, not the patch |
| Ocarina of Time / Majora's Mask | Redux "30 FPS (Experimental)" in Patcher64+ | USA Rev 0 | tool warns the game can't be finished | GPL-3.0 (tool) |
| Mario Kart 64 | Patcher64+ "60 FPS" (5 byte edits, Admentus / retroben) | USA | menus sped up | GPL-3.0 (tool) |
| Banjo-Tooie | Patcher64+ 60_fps.bps (retroben) | USA | as the codes | GPL-3.0 (tool) |
| Diddy Kong Racing | DKR Performance Patch (FazanaJ), github.com/FazanaJ/Diddy-Kong-Racing | USA 1.0 (not Rev 1) | v1.0 targets 60, v1.1 caps 30, v1.2 adds a video menu; SRAM save | CC0-1.0 |

PC ports and recompilations (Zelda64Recomp, Ship of Harkinian, Perfect Dark port, sm64ex, Starship,
Banjo Recompiled, GoldenEye ports and others) are not N64 ROMs. TASVideos' Mario Kart 64 "tempo"
codes (tasvideos.org/GameResources/N64/MarioKart64/Patches) need 200% emulation speed (music double
speed); its 30 fps multiplayer codes may interest us later (2-4 players at a steady 30).

## 7. GameHacking.org

Read in the built-in browser (WebFetch gets 403), by each game page's own name filter: all 822 N64
versions with codes (about 220,500 codes) filtered for `fps`, `sixty`, `frame`, `uncap`, and the
priority titles also for `60`, `lag`, `smooth`. Very few frame-rate codes there.

**Licence: none stated.** The only legal text is "Layout and graphics ©1999-2026 GameHacking.org";
/terms, /about, /faq and the wiki's Copyrights page are empty or 404. Each code carries its author's
credit. Recorded here, not added.

| Game | Key | Code | Author, page | In our data | Note |
|---|---|---|---|---|---|
| Doom 64 (USA) | A83E101A-E937B69D-45 | `810058D0 2F21` `810058D2 0001` `81021FF8 2401` `81021FFA 8000` `81021FFE FFFF` | Josh_7774, gamehacking.org/game/20365 ("60 FPS") | no 60 fps | no note; game speed unknown |
| Quake (USA) | 9F5BF79C-D2FE08A0-45 | `81049304 2DE1` `81049306 0001` | Josh_7774, gamehacking.org/game/20784 ("60 FPS") | no | no note |
| Top Gear Overdrive (USA) | D741CD80-ACA9B912-45 | `81051EC4 0000` `81051EC6 0000` | Chassey Blue, gamehacking.org/game/20942 ("Zero Frame Skip") | no | no note; a frame-skip removal, may not be 60 |
| Banjo-Tooie (USA) | C2E9AA9A-475D70AA-45 | "Sixty Frames pt1-pt4", 376 lines | retroben, gamehacking.org/game/20243 | yes | same start and end lines as libretro's pt1-pt4; pt1 note: needs the Expansion Pak, "you must use all 4 parts" (confirms the parts bug) |

Not frame-rate raises: GoldenEye's "Ultimate Bad Framerate Code" and intro low-framerate codes,
Super Mario 64 "Smoother Graphics" (a glitch code), Tony Hawk 2 "Smooth" (the in-game cheat).

## 7b. Ports of the forum, GameHacking.org and finder codes (untested)

The same script, run on every other copy in our ROM set of each game in sections 4, 5 and 7. Placed
(31 keys, all in `docs/fps60-staging.txt` with their lines): Conker (Europe); Star Fox 64 (USA Rev 1,
Japan, LodgeNet); Yoshi's Story (LodgeNet); Pokemon Snap (Australia, LodgeNet); Wave Race 64 (USA,
Europe, Japan Rev 1, Shindou, LodgeNet); Glover (Europe); Paper Mario (Europe, Mario Story Japan,
LodgeNet); Duke Nukem Zero Hour (Europe, France); SSSV (USA, USA Rev 1, Europe; the forum didn't say
which revision); Castlevania (USA, USA Rev 1, Europe, Japan); Mickey's Speedway (Europe); Doom 64
(USA Rev 1, Europe, Japan); Top Gear Overdrive (Europe, Japan); All Star Tennis '99 (Europe).
Not placed (code outside the boot segment, compressed, or no agreement): Ocarina of Time and Majora's
Mask other versions, DK64, Lylat Wars, Yoshi's Story Europe/Japan, Snap Europe/Japan and the others,
Super Mario 64 others, Jet Force Gemini Europe, Quake Europe, Flying Dragon Europe, Banjo-Kazooie
Europe/Japan. A port of a code with no licence stated carries that code's status.

## 8. Worth adding first

Plan (2026-11-29): find as many as possible, then play-test them all in one batch at the end. So
everything found is in `docs/fps60-staging.txt` (355 keys and 391 versions, mupencheat format, not read by
`convert.py`); the order below is for that batch.

1. **Banjo-Tooie (U)'s five-part code** (section 1): joined in `convert.py` 2026-11-29; needs a
   play-test of the joined code and then the `release` branch moved.
2. **Play-test the region ports of codes with no "too fast" note** and move the passes into
   `joey64/60fps.txt`: Turok (USA Rev 1/2, Europe, Europe Rev 1/2, Japan), Turok 2 (Europe
   En,Fr,Es,It, Germany, Japan), Turok 3 (Europe), Mario Kart 64 (Europe, Europe Rev 1, Japan;
   1 player), Forsaken (Europe, Germany), Killer Instinct Gold (USA Rev 1, Rev 2, Europe). 17 keys,
   one short test each (does the rate double, does the game keep real-time speed).
3. **The forum and GameHacking.org codes.** The best are Doom 64 (USA) and Quake (USA)
   (GameHacking.org, "60 FPS", no speed note), Conker (USA), DK64 Alt, Wave Race 64 (20 → 30),
   Glover (20 → 30), Banjo-Kazooie (USA) (Rev 1). They have no licence, so adding them
   is a separate decision (or ask retroben). Each needs a play-test.
4. **Play-test the strongest fps-finder leads:** Chameleon Twist (4 copies), Flying Dragon / Hiryuu
   no Ken Twin, All Star Tennis 99, Mike Piazza's Strike Zone, Toukon Road 1/2. Expect some to run
   too fast.
5. **Pacing-finder leads (section 5b), 175 games from states + 28 from ROMs:** try the ones from Turok's engine first (Turok
   Rage Wars, Turok 2 Rev 1 and Europe), since that shape is proven, then the rest in one pass. Each
   is a quick look: does the rate change, does the game keep real-time speed.
6. **Divider-finder leads (section 5c), 51 games and 36 second versions:** Perfect Dark and Pilotwings 64 first (games
   people would most want at 60), then the rest in the same pass.
7. Re-check the "too fast" codes already in the row (Body Harvest, F-1, Gex 3, Gex 64, Goemon 2,
   NHL 99, S.C.A.R.S.). If the game logic doubles, the row may be better without them.

## 9. Batch test (2026-11-30) and what went in

Run 2026-11-29. All 391 versions ran on the Odin 3 Portal and the RP5, each from its newest
save state (or a ROM boot when it had none) for 15 s without the code and 15 s with it, at 1x with
mupen64plus-CountPerOp=1 (what Settings > 60 fps adds). The app's own fps counts refreshes, not new game frames
(Turok 2 reads 60 either way), so new frames a second were counted from a 4 s screen recording (ffmpeg mpdecimate,
the stats overlay cut off): Turok 2 (USA) (Rev 1) gave 30 without and 60 with the code.

| result | versions |
|---|---|
| frame rate raised (at least 1.4x and 6 more) | 67 (21 forum, 11 Project64 ports, 4 GameHacking.org, 19 fps-finder, 10 pacing-finder, 2 divider-finder) |
| no change | 237 (45 of them already at 45+ in that state) |
| lower | 4 (Goemon's Great Adventure (USA), a Turok 3 beta, Wayne Gretzky's 3D Hockey '98 E/U) |
| picture froze | 11 (Paper Mario U/E, Mario Story, Fighter Destiny 2, Rally Challenge 2000, Rally '99, Rugrats, Bakushou Jinsei 64, F-Cup Maniax, Gex 64 (E), Beast Wars Metals 64) |
| didn't run either way | 2 (ROM boots of two betas) |
| still screen, can't judge | 70 (64 ROMs; they need in-play states) |

None of this says a game keeps real-time speed. Since 2026-11-30, 60 fps is marked experimental, so players can test
them. `joey64/60fps.txt` now holds the 30 finder codes (ours, GPL-3.0-or-later) that raised the rate, one a game
(South Park (USA)'s divider code 800C2867 0001 is left out; its pacing code went in), each marked "Experimental, not
play-tested". The 25 forum and GameHacking.org codes that raised it went into `joey64/60fps-community.txt` on
2026-11-30: no licence stated, so they sit apart from our GPL files, each credited to its
poster and post, with the source's own notes kept (Donkey Kong 64, Majora's Mask and Star Fox 64 are noted "too fast",
Conker "audio desync, some missions break"). The 11 Project64 ports stay out like the widescreen ports (GPL-2.0-only,
the widescreen decision of 2026-11-29). `convert.py` used to keep only the last joey64 file's codes for a game in two
files; it now keeps both (Star Fox 64 (J) and two 60 fps games had lost one to `widescreen.txt`).

## 10. Rerun from in-play states (2026-12-07)

The 70 "still screen" versions needed states taken during play. On the RP5 (lent by the main session), each of 43 ROMs was booted with a scripted Start/A press run and saved at frames 4500 and 5400; 48 of the 70
versions use those ROMs (the other 22 are protos, betas and demos with no state yet). They ran through the same
15 s A/B test, plus the shipped codes that were never measured.

| result | versions |
|---|---|
| frame rate raised | 5: Heiwa Pachinko World 64 (J) 20 to 37, Power League 64 (J) 10 to 20 (both fps-finder), Turok (Germany) and Turok Rage Wars (E) 25 to 50 (pacing-finder), Turok 2 (Germany) 15 to 25 (Project64 port, stays out) |
| no change | 31 (Beetle Adventure Racing, Destruction Derby, Vigilante 8 and HSV already at 50+ in play; Castlevania, Extreme-G, FIFA 98, Excitebike's divider at 25-30) |
| still screen again | 12 (BattleTanx GA, Battlezone, C&C on its pause menu, NHL 99 E, NHL Breakaway 98, PGA European Tour, Top Gear Rally 2 E, Xena E/U) |

The four raised finder codes went into `joey64/60fps.txt` (34 codes now). All four were measured on animated menus,
so the same "experimental" note applies.

Shipped codes, first measurement:

| code | without | with | note |
|---|---|---|---|
| Banjo-Tooie (U) Sixty Frames (the joined 418-line code) | 20.1 | 55.4 | works |
| Gex 3 (U) Sixty Frames | 30.2 | 54.1 | works |
| Gex 64 (U) Sixty Frames | 30.2 | 50.6 | works |
| Body Harvest (U) Sixty Frames WIP | 57.6 | 56.9 | state already near 60, can't judge |
| F-1 Pole Position 64 (U) Sixty Frames | 57.1 | 58.1 | state already near 60, can't judge |
| S.C.A.R.S. (U) Sixty Frames (odd again) | 26.9 | 23.9 | no gain from this state |
| NHL 99 (U) Sixty Frames | 0.2 | 0.2 | still screen |
| Mystical Ninja 2 (E) Fifty Frames and Fifty Frames (ASM) | 25.0 | 13.7 | the game went back to its title screen with either code |

Speed ("too fast") wasn't judged in this run: it counts new frames, not game speed.

## 11. Wait-off finder (2026-12-08)

2026-12-08: `tools/waitoff-finder.py`, for Mario Kart 64's shape. Its frame routine calls the
blocking message wait twice on one queue (before and after the screen swap), so it draws every second refresh; the
known code turns the second wait non-blocking (`addiu a2,zero,1` to 0) and also sets the number of logic updates per
drawn frame from 2 to 1 (`addiu t1,zero,2`, stored to a global that bounds the update loop). The finder looks for two
or three blocking waits on the same lui-built queue within 48 words of one function, and for globals that bound a
loop and are filled with an immediate 2 or 3 (in a state: holding 2 or 3 now); each such store is set to 1.

Control on the RG477M (Mario Kart 64 (USA), attract state): wait line alone 31 to 22 (two updates per frame overload
it); holding the step global at 1 with a constant write 27 (the game writes it again every frame); the finder's full
output 32 to 58.5, the same as the known code (59).

Over 1,220 ROMs and their newest states: 869 lines in 295 games, 67 step lines in 21 games. Batch (227 retail games
without a 60 fps code, one combined code each; RG477M with app-contfrom1, release core 2f68bd40, and RP5):

| result | games |
|---|---|
| raised | 8: Mario Kart 64 (Europe) 25 to 51, (Europe) (Rev 1) 25 to 52, (Japan) 31 to 61; Super Mario 64 (USA, Europe, Japan, Shindou) 27-31 to 41-60; PD Ultraman Battle Collection 64 3 to 33 |
| no change | 181 |
| still screen | 24 |
| froze | 11 (San Francisco Rush x3, California Speed, Wayne Gretzky '98 x2, Robot Poncots, Xena E, ...) |
| lower | 2 (Quake E, TG Rally 2 E) |

Only Mario Kart 64's are real. Super Mario 64 runs its logic once a drawn frame and has no step loop, so with the code
the attract demo raced to the title in 3 s (double speed). Ultraman went to a black screen with the code (a fade counted
as new frames), and Battlezone (USA) left its Rumble Pak prompt with it; neither is a gain. Mario Kart 64's other
regions are the only games built this way, so the shape is rare. The Mario Kart 64 lines the finder writes include the
same two the Project64 USA code changes (the first wait and the 1-player step), plus the second wait and the 3- and
4-player steps.

Two-line form checked the same day (RG477M): only the first wait and the 1-player step (`D1000FC0 2406`,
`80000FC3 0000`, `D10014AC 2409`, `800014AF 0001`, the same addresses in all three) gives Europe 25 to 52, Europe
Rev 1 24 to 51, Japan 31 to 61, as good as the 12 lines. Redo of three RP5 rows that may have overlapped another run:
64 Oozumou 2 froze with its code, AI Shougi 3 and Aidyn Chronicles (Europe) no change.

## 12. Odin 3 Portal loan (2026-12-09): Goemon 2, speed checks, the 34 unjudged

On the Odin 3 Portal (app-main1208, lent by the main session), one script (scratchpad o3p60.sh, 71 jobs):
press runs from boot or from the old state to get past the screen a game stopped on, then the usual 15 s A/B.

**Goemon 2 (E) "Fifty Frames" codes keep working.** From boot with either code on, the game reached the same
room as without (no return to the title). From that in-play state: plain code 23.5 to 48.2, ASM code 23.3 to 48.5.
The title screen seen on 12-07 came from an attract-demo state: the demo ends sooner with the code and goes back
to the title. Both codes stay in the row.

**Speed, without and with the code from the same state** (20 s recordings matched frame by frame, scratchpad
speedcmp.py: 1.0 = same game speed): Gex 64 0.96 (30.5 to 57.2 frames a second), Gex 3 in play (Start pressed to
leave the pause screen the old state was on) the idle loop is 0.8 s with and without the code (29.8 to 53.5),
Banjo-Tooie title screen 1.00 (20.7 to 55.2; the FZ save state turned out to be on the title). None runs fast.

**The 34 unjudged:**

| result | versions |
|---|---|
| raised, in play | 2: Chameleon Twist (USA) (Rev 1) 20.2 to 40.2 (fps-finder), Turok 2 kiosk demo (USA) 29.4 to 55.7 (pacing-finder); both added to `joey64/60fps.txt` (39 codes); Chameleon Twist later dropped (see below) |
| no change, now in play | 12: Battlezone, C&C (E) (47 already), PGA European Tour x2, Top Gear Rally 2 (E) and (USA) beta (50 / 60 already), Xena (E) and (U), Manic Miner 64, O.D.T. (E) and (U), Tony Hawk 2 beta, Twintris (60 already), Viewpoint 2064 |
| lower | PGA European Tour beta B.29, both codes: the picture stops (5 to 0.2) |
| still or black | NHL 99 (E) x2 and (U) (a controller help screen at the faceoff), NHL Breakaway 98 (its controller setup screen), Sporting Clays demo (Press Start), Dinosaur Planet proto, South Park Rally betas x3, Turok 3 betas x6 (black at full emulation speed, with or without CountPerOp=1) |
| hung | BattleTanx Global Assault (USA): hangs on its first frame with `mupen64plus-CountPerOp=1` (system driver and ARMSX2), runs without it; passed to the main session as a compat bug |

**Second loan, same day (Odin 3 Portal, 15 s A/B from the attract-mode state each lead came from, no input):**
the 9 field versions with all their sibling lines. South Park (Europe) 24.5 to 29.7, (Germany) 23.0 to 30.7;
Turok Rage Wars (USA) 8.9 to 57.7, (USA) (Rev 1) 56.3 to 58.6; Turok 2 Europe kiosk demo 6.3 to 46.6, (Europe)
(En,Fr,Es,It) 20.9 to 41.7, (Europe) 44.5 to 33.4, (Germany) 0.3 to 50.0; Violence Killer 30.2 to 60.2. **Not
judged:** in most pairs the attract sequence was at a different point after 15 s (A on the title or a logo, B
already in the demo: Rage Wars, Turok 2 Europe and Germany), which can mean the code also speeds the game up. Only
Violence Killer showed the same scene both ways. These need in-play states with input before any goes in.
Speed checks with no input (20 s from in-play states) matched too few frames to read: Chameleon Twist 14 of 400,
Turok 2 kiosk demo (USA) 18 of 399; both runs drift apart without input. Next: a speed check with a fixed press
script (the same buttons both runs), or by eye.

**Speed rerun with the same presses in both runs (Odin 3 Portal, 20 s from the in-play states):**
Turok 2 kiosk demo (USA), C-Up held to walk forward from 1 s: the two runs show the same views, B about 1 s ahead
after 12-17 s (frame-matched slope 1.08, 169 of 398 matches), so close to normal speed, not double.
Chameleon Twist (USA) (Rev 1), A every second (jump in place), the character tracked by colour: without the code
each jump is in the air 26 frames (of 60 a second, 16 jumps all 26-28), with the code 19 frames (all 19-21), and
it rises higher on screen. **With the code the jump is about 1.4x quicker and not the same shape: the game's
physics change, so it may play too fast.** That needs a check by eye before the code is pushed.
**Dropped 2026-12-09.** The Chameleon Twist (USA) (Rev 1) code is out of `joey64/60fps.txt` (38 codes);
the Turok 2 kiosk demo (USA) code stays.
The same day the released USA, Europe and Japan codes (same finder, same pair of
lines) are out too (35 codes); Chameleon Twist has no 60 fps code now.

Cruis'n Exotica (USA) is out too (2026-12-11, 34 codes): a player's session hung 7 s in with its pacing code
(`D1015DA8 2842`), and on the Retroid Pocket Duo at 2x, from boot with a Start/A press run, 3 of 3 runs with the code
hung 6.5 s in (the emulation thread looping in recompiled code), 0 of 2 without it (still racing at 95 s).

Eight more are out (2026-12-12, 26 codes): a game-speed check (attract and in-play states on the Flip, Pocket Block and
Retroid Pocket 5, 20 s from the same state with and without the code, frames compared side by side, timers read where
shown) found the game itself running faster with them, not only drawing more frames: Flying Dragon (USA), Hiryuu no Ken
Twin (Japan), Ide Yosuke no Mahjong Juku (Japan), Last Legion UX (Japan) (match timer about 2x), Mike Piazza's Strike
Zone (USA), Toukon Road 2 (Japan), Tsumi to Batsu (Japan) and Whack 'n' Roll (USA) (Beta). Toukon Road 1 and both All
Star Tennis '99 codes looked faster too (about 1.5x) but stay for now.

Six more are out (2026-12-15, 20 codes): the last unjudged codes were played in on the Retroid Pocket Duo (menus
driven by hand, 20 s from one in-play state with and without the code). Power League 64 (Japan) (about 1.7x in a
CPU-vs-CPU game), SimCopter 64 (USA) (Proto) (E3 1997) (about 2x, a pedestrian's walk) and SD Hiryuu no Ken Densetsu
(Japan) (the round timer exactly 2x) ran the game faster; they go with Toukon Road 1 (Shin Nihon Pro Wrestling Toukon
Road - Brave Spirits) and both All Star Tennis '99 codes. Heiwa Pachinko World 64 (in-game clock), both Turok Rage Wars
(Europe) codes and Turok - Legenden des Verlorenen Landes (Germany) (held-stick turn) kept the game's speed and stay.

**Field versions from in-play states (Retroid Pocket Duo, 2026-12-09):** each ROM booted with the mash3 press script
and saved at frames 5400 / 7200 / 9000 (the newest state whose screen moved was used), then 20 s A/B from it with C-Up
held from 1 s, recorded and counted on the PC (new frames a second, A without the code, B with it).

| version | state | A | B | reading |
|---|---|---|---|---|
| South Park (Europe) (En,Fr,Es) | in play (street) | 44.7 | 44.6 | not added (twice as fast, below) |
| South Park (Germany) | in play (street) | 44.6 | 44.6 | not added (twice as fast, below) |
| Turok 2 (Europe) (En,Fr,Es,It) | in play (first level) | 41.0 | 42.3 | not added (twice as fast, below) |
| Turok 2 (Europe) | in play (first level) | 40.8 | 41.8 | not added (twice as fast, below) |
| Turok 2 (Europe) (Demo) (Kiosk) | in play (first level) | 24.1 | 44.4 | raised; game speed not readable (the two walks split after 6 s, 16 frame matches) |
| Turok Rage Wars (USA), (USA) (Rev 1) | character select | 28.4 / 28.2 | 53.3 / 53.5 | raised on the menu only; play not reached |
| Turok 2 (Germany) | intro movie | 21.2 | 37.0 | raised; same pace as A (slope 1.00, 283 matches), play not reached |
| Violence Killer (Japan) | red screen | 18.6 | 27.6 | play not reached |

**Turning check, same day (Duo):** walking forward ends at a wall, which hides new frames, so each version was run
again from its in-play state with the stick held to one side (a dev STICK broadcast, 17.5 s) and the time for one full
turn read from the recording (the first lag at which the picture repeats). Turok 2 (Germany) and Violence Killer got
into play with A every half second from their menu states; Rage Wars only got back to its main menu (left).

| version | new frames a second A / B | full turn A / B | reading |
|---|---|---|---|
| South Park (Europe), (Germany) | 44.4 / 44.5, 44.5 / 44.3 | 4.40 s / 2.20 s | game runs twice as fast with the code |
| Turok 2 (Europe), (Europe) (En,Fr,Es,It) | 39.2 / 40.9, 39.3 / 40.8 | 11.3 s / 5.65 s | twice as fast |
| Turok 2 (Europe) (Demo) (Kiosk) | 23.5 / 43.5 | 2.65 s / 1.30 s | twice as fast |
| Violence Killer (Japan) | 46.0 / 49.1 | 11.3 s / 5.65 s | twice as fast |
| Turok 2 (Germany) | 30.2 / 36.6 | no clear repeat | not judged |
| Turok 2 (USA) (Demo) (Kiosk), the code in the list (pacing) | 27.4 / 47.8 | 2.60 s / 2.70 s | same speed: right |

So the staged field versions (the divider-finder's struct-field codes with their sibling lines) make these games run
twice as fast in play, and none goes in. The first pass's "no gain in play" read the frame count only. The released
pacing code for the USA kiosk demo keeps the game's speed.

