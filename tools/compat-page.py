#!/usr/bin/env python3
"""compat-page.py: builds compat/games.json, the data behind the compatibility page (compat/page.html), from
Joey64's test runs, and writes compat/index.html (page.html in a full document, for static hosting).

Inputs (all read-only):
  --results  the device runs' results folder (scratchpad compat/results): fullattract/ (times-<dev>.tsv,
             states/*.proj3, keyed-<dev>.tsv, claims/) and the 82-game compat runs (<run>/status.tsv)
  --map      fullmap.tsv: n, zip, No-Intro name, "compat" for games in the compat set
  --roms     the test library (BigEndian .z64 zips); only the first 64 bytes and the MD5 of each ROM are read
  --gamedb   joey64/gamedb/games.json (per-game settings and issues)
  --app      the joey64 checkout (per-game lists in the app's code: own 16:9 modes, automatic widescreen, Expansion Pak)
Kept in this repo: compat/notes.tsv (hand-written status and notes, by No-Intro name), compat/release-check.tsv (the
games run on the latest release, by device, with their speeds), tools/mupen64plus.ini
(players, save type, paks by MD5), dist/ and joey64/widescreen.txt (widescreen and 60 fps codes). The Widescreen
and 60 fps columns come from dist/index.json's extras flags, the same ones the app's Has widescreen / Has 60 fps
filters and Picture rows use (queue 5aa, 2026-11-28; they were found by cheat names before, which found 4 of the
index's 24 60 fps games). Since 0.2.19 the widescreen codes are only in Cheats: a game's own 16:9 mode comes first, then
automatic widescreen (AutoWideGames.kt, by MD5), then a code.

Statuses: runs (passed the scripted in-game check, or a 3D scene was seen, or play in a 2D game), starts (draws, no play seen yet),
broken (crashes, hangs or draws wrong), notyet (not run yet), notgame (in the set but not a game: BIOS dumps, the
64DD modem; only from notes.tsv, 2026-11-12). notes.tsv overrides any of them.
"""
import argparse, glob, hashlib, json, os, re, zipfile, datetime

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DEVICES = {
    'o3p': {'name': 'Odin 3 Portal', 'gpu': 'Adreno 830', 'family': 'Adreno 8xx'},
    'o3': {'name': 'Odin 3', 'gpu': 'Adreno 830', 'family': 'Adreno 8xx'},
    'o2p': {'name': 'Odin 2 Portal', 'gpu': 'Adreno 740', 'family': 'Adreno 7xx'},
    'duo': {'name': 'Retroid Pocket Duo', 'gpu': 'Adreno 722', 'family': 'Adreno 7xx'},
    'flip': {'name': 'Retroid Pocket Flip', 'gpu': 'Mali-G52', 'family': 'Mali'},
    # 2026-11-26: the devices added to the release check since 0.2.3
    'rp5': {'name': 'Retroid Pocket 5', 'gpu': 'Adreno 650', 'family': 'Adreno 6xx'},
    '55g1': {'name': 'Anbernic RG 55G1', 'gpu': 'Adreno 613', 'family': 'Adreno 6xx'},
    '477': {'name': 'Anbernic RG477M', 'gpu': 'Mali-G615', 'family': 'Mali'},
    '476': {'name': 'Anbernic RG 476H', 'gpu': 'Mali-G57', 'family': 'Mali'},
    '353': {'name': 'Anbernic RG353P', 'gpu': 'Mali-G52', 'family': 'Mali'},
    'kb': {'name': 'KONKR Pocket Block', 'gpu': 'Mali-G52', 'family': 'Mali'},
    # 2026-11-29: GammaOS Next Lite, checked by hand (games launched through GammaOS Nano's app handoff)
    'duol': {'name': 'Retroid Pocket Duo Lite (GammaOS Next Lite)', 'gpu': 'Adreno 610', 'family': 'Adreno 6xx'},
    # 2026-12-24: the devices added to the release check for 0.2.19
    'dds': {'name': 'Anbernic RG DDS', 'gpu': 'Adreno 735', 'family': 'Adreno 7xx'},
    'tg': {'name': 'TRIMUI TG4070', 'gpu': 'Adreno 710', 'family': 'Adreno 7xx'},
    'airx': {'name': 'Mangmi AIR X Pro', 'gpu': 'Adreno 650', 'family': 'Adreno 6xx'},
    '47g1': {'name': 'Anbernic RG 47G1', 'gpu': 'Adreno 613', 'family': 'Adreno 6xx'},
}
# The 82-game compat runs that count, per device (later runs of a device win per game).
COMPAT_RUNS = [
    ('o3p', 'o3p-audit3-compat'), ('flip', 'flip-lists2-compat'), ('flip', 'flip-rel1-44'),
    ('duo', 'duo-rel1-compat'), ('duo', 'duo-rel2-compat'),
    ('o2p', 'odin2p-cf30-compat'), ('o2p', 'odin2p-cf30-rerun'),
    # 2026-11-12: main 3a5caf0 (core rel2 247364e)
    ('flip', 'flip-golf-compat'), ('duo', 'duo-golf-compat'), ('o2p', 'o2p-golf-compat'),
    # 2026-11-17: 0.2.3 (main 0460ca2, core 6fd1c56), the 21-game short list on five devices; the Flip's
    # rerun on the fence-wait retry build wins over its first run (Perfect Dark lost the GPU there)
    ('o3p', 'o3p-rc023'), ('o3', 'o3-rc023'), ('o2p', 'o2p-rc023'), ('duo', 'duo-rc023'),
    ('flip', 'flip-rc023'), ('flip', 'flip-rc023b'),
    # 2026-11-25: 0.2.8 (app 2f94509, core 21914ae), the 21-game release check on nine devices; the Odin 3 Portal and
    # RG 476H ran it again on the rebuilt candidates b and c (c is the published APK)
    ('o3p', 'rel028-o3p-s1'), ('o2p', 'rel028-o2p-s1'), ('flip', 'rel028-flip-s1'), ('rp5', 'rel028-rp5-s1'),
    ('55g1', 'rel028-55g1-s1'), ('477', 'rel028-477-s1'), ('476', 'rel028-476-s1'), ('353', 'rel028-353-s1'),
    ('kb', 'rel028-kb-s1'), ('o3p', 'rel028b-o3p-s1'), ('476', 'rel028b-476-s1'),
    ('o3p', 'rel028c-o3p-s1'), ('476', 'rel028c-476-s1'),
    # 2026-12-01: 0.2.11 (app rel-0.2.11 d99be4b1, core 48b8300), the 23-game short list on eight devices (debug twin of the
    # candidate; the published APK differs only by README and covers)
    ('o2p', 'rc0211-9d911cd0'), ('o3p', 'rc0211-7b49726d'), ('rp5', 'rc0211-cbef223d'), ('55g1', 'rc0211-RG55G103168972'),
    ('477', 'rc0211-RG477M03959173'), ('476', 'rc0211-RG476H03636032'), ('flip', 'rc0211-97739006836206'),
    ('353', 'rc0211-f2096c93fc640f3a'),
]
REGIONS = ['USA', 'Europe', 'Japan', 'World', 'Germany', 'France', 'Spain', 'Italy', 'Australia', 'Brazil', 'Korea',
           'China', 'Netherlands', 'Sweden', 'Canada', 'Asia', 'UK', 'Scandinavia']
CHEAT_CARTS = re.compile(r'GameShark|Game Shark|Action Replay|GameBooster|Game Booster|Xplorer|Equalizer|Game Buster|'
                         r'Datel|Code Breaker|Gamebuster', re.I)


def tsv(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding='utf-8') as f:
        return [l.rstrip('\r\n').split('\t') for l in f if l.strip()]


def parse_name(stem):
    """No-Intro name -> title, region, tags, type, bad dump."""
    m = re.match(r'^([^(\[]+?)\s*((?:[(\[].*)?)$', stem)
    title, rest = (m.group(1).strip(), m.group(2)) if m else (stem, '')
    tags = re.findall(r'\(([^)]*)\)', rest)
    bad = '[b]' in rest
    t = re.match(r'^(.*), The( - .*)?$', title)
    if t:
        title = 'The ' + t.group(1) + (t.group(2) or '')
    region = ''
    for tg in tags:
        parts = [p.strip() for p in tg.split(',')]
        if parts and all(p in REGIONS for p in parts):
            region = tg
            break
    low = ' '.join(tags).lower()
    if CHEAT_CARTS.search(stem):
        kind = 'Cheat cart'
    elif 'hack' in low:
        kind = 'Hack'
    elif 'aftermarket' in low or ('unl' in low.split() and 'beta' not in low) or 'homebrew' in low:
        kind = 'Homebrew'
    elif 'beta' in low or 'proto' in low:
        kind = 'Beta'
    elif 'demo' in low or 'kiosk' in low or 'sample' in low:
        kind = 'Demo'
    elif 'debug' in low:
        kind = 'Debug'
    elif 'test program' in low or 'program' in low:
        kind = 'Test cart'
    elif 'add-on' in low:
        kind = 'Add-on'
    else:
        kind = 'Retail'
    other = [tg for tg in tags if tg != region and not re.fullmatch(r'(En|Fr|De|Es|It|Nl|Sv|No|Da|Fi|Pt|Ja|Zh|Ko|Pl)(,\s*\w\w)*', tg)]
    langs = next((tg for tg in tags if re.fullmatch(r'(En|Fr|De|Es|It|Nl|Sv|No|Da|Fi|Pt|Ja|Zh|Ko|Pl)(,\s*\w\w)+', tg)), '')
    return {'title': title, 'region': region, 'tags': other, 'langs': langs, 'type': kind, 'bad': bad}


def rom_info(path, cache):
    st = os.stat(path)
    key = os.path.basename(path)
    c = cache.get(key)
    if c and c.get('size') == st.st_size and c.get('mtime') == int(st.st_mtime):
        return c
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if not n.endswith('/')]
        data = z.read(names[0])
    h = data[:64]
    info = {'size': st.st_size, 'mtime': int(st.st_mtime), 'md5': hashlib.md5(data).hexdigest().upper(),
            'crc1': h[0x10:0x14].hex().upper(), 'crc2': h[0x14:0x18].hex().upper(),
            'code': h[0x3B:0x3F].decode('latin-1'), 'cc': h[0x3E]}
    cache[key] = info
    return info


def load_ini(path):
    out, cur = {}, None
    with open(path, encoding='utf-8', errors='replace') as f:
        for line in f:
            line = line.strip()
            m = re.match(r'^\[([0-9A-Fa-f]{32})\]$', line)
            if m:
                cur = out.setdefault(m.group(1).upper(), {})
            elif cur is not None and '=' in line:
                k, v = line.split('=', 1)
                cur[k.strip()] = v.strip()
    for md5, e in out.items():  # RefMD5: inherit the referenced entry's fields
        ref = e.get('RefMD5', '').upper()
        if ref in out:
            for k, v in out[ref].items():
                e.setdefault(k, v)
    return out


def load_cheats():
    idx = json.load(open(os.path.join(HERE, 'dist', 'index.json'), encoding='utf-8'))['games']
    # Each key's extras ("widescreen", "60fps"): flags on codes the app can run, as the app reads them.
    extras = {key.upper(): set(g.get('extras', [])) for key, g in idx.items()}
    ours = set()
    wsf = os.path.join(HERE, 'joey64', 'widescreen.txt')
    if os.path.exists(wsf):
        for line in open(wsf, encoding='utf-8'):
            m = re.match(r'^crc ([0-9A-F]{8})-([0-9A-F]{8})', line.strip(), re.I)
            if m:
                ours.add((m.group(1).upper(), m.group(2).upper()))
    return extras, ours


def app_lists(app):
    def ids(rel, start):
        p = os.path.join(app, rel)
        if not os.path.exists(p):
            return {}
        t = open(p, encoding='utf-8').read()
        i = t.find(start)
        seg = t[i:i + 3000] if i >= 0 else ''
        return dict(re.findall(r'"(N[A-Z0-9]{2})" to "([^"]*)"', seg)) or {k: '' for k in re.findall(r'"(N[A-Z0-9]{2})"', seg[:400])}
    own = ids('app/src/main/java/com/joeysretro/joey64/video/GameExtras.kt', 'object OwnWidescreen')
    exp = {}
    for f in glob.glob(os.path.join(app, 'app/src/main/java/**/*.kt'), recursive=True):
        t = open(f, encoding='utf-8').read()
        m = re.search(r'NEEDED_BY = setOf\(([^)]*)\)', t)
        if m:
            exp = {k: '' for k in re.findall(r'"(N[A-Z0-9]{2})"', m.group(1))}
            break
    return own, exp


# The app's per-game settings lines in a player's words, where its own are only for developers.
PLAIN = [
    (re.compile(r'^USA \(NB[QX]E\): Overclock 2x / 4x play at Normal'), 'Overclock 2x and 4x run at Normal speed (USA version)'),
    (re.compile(r'^parallel-RSP waits for the CPU to resume'), 'The faster RSP waits for the game between its tasks'),
    (re.compile(r'^its audio tasks run on the RSP'), 'Its sound is made on the emulated RSP'),
    (re.compile(r'^Widescreen is automatic widescreen'), 'Widescreen: turn it on in Joey64 only. The game\'s own 16:9 option isn\'t needed'),
    (re.compile(r'^lit 3D models on the native RSP path'), 'The lighting of its 3D models runs on a faster path'),
]


def plain(what):
    return next((t for rx, t in PLAIN if rx.match(what)), what)


# Romhacks the app and the test library name differently: the app's name -> the page's.
HACK_NAMES = {
    'Shotgun Mario 64 (hack)': 'Shotgun Mario 64 (v1.0.4)[Dan_GPTV]',
    'Super Mario Land 64 (hack)': 'Super Mario Land 64 v1.1 (Super Mario 64 Hack)',
    'Zelda - Sands of Time (hack)': 'Legend of Zelda, The - Sands of Time',
    'Zelda 64 - Dawn & Dusk (hack)': 'Zelda 64 Dawn & Dusk',
}


def auto_wide(app):
    """Automatic widescreen's games in the app: MD5 -> (its name there, the group), and the MD5s it leaves at 4:3 in Hardcore."""
    d = os.path.join(app, 'app/src/main/java/com/joeysretro/joey64/video')
    p, c = os.path.join(d, 'AutoWideGames.kt'), os.path.join(d, 'AutoWide.kt')
    if not os.path.exists(p):
        return {}, set()
    games = {}
    for m in re.finditer(r'val (\w+) = mapOf\((.*?)\n    \)', open(p, encoding='utf-8').read(), re.S):
        if m.group(1) in ('RELEASE', 'THIN_TEXT', 'ROUGH_TEXT', 'BRIEF', 'PARTS_43', 'UNOFFICIAL'):
            for md5, name in re.findall(r'"([0-9a-f]{32})" to "([^"]*)"', m.group(2)):
                games[md5.upper()] = (HACK_NAMES.get(name, name), m.group(1))
    t = open(c, encoding='utf-8').read()
    i = t.find('val CAMERA_GAMES')
    return games, {x.upper() for x in re.findall(r'"([0-9a-f]{32})" to', t[i:t.index('\n    )', i)])}


def release_check(path):
    """compat/release-check.tsv: the release it ran on, and name -> [[device, resolutions, fps or None], ...]."""
    build, out = '', {}
    for r in tsv(path):
        if r[0].startswith('#'):
            if r[0] == '# build':
                build = r[1]
            continue
        out.setdefault(r[0], []).append([r[1], r[2], int(r[3]) if len(r) > 3 and r[3] else None])
    for v in out.values():
        v.sort(key=lambda x: list(DEVICES).index(x[0]))
    return build, out


def notes_only(notes, seen):
    """Rows for titles outside the test library. The optional fifth column describes the evidence,
    including automatic play reports for titles that have not had a hand check."""
    rows = []
    for stem, nt in notes.items():
        if stem in seen:
            continue
        nm = parse_name(stem)
        on = [d for d in (nt[2].split(',') if len(nt) > 2 else []) if d in DEVICES]
        evidence = nt[3] if len(nt) > 3 else ''
        if not evidence:
            evidence = 'Checked by hand on ' + ', '.join(DEVICES[d]['name'] for d in on) + '.' if on else 'Checked by hand.'
        rows.append({'name': stem, 'title': nm['title'], 'region': nm['region'], 'tags': nm['tags'], 'langs': nm['langs'],
                     'type': nm['type'], 'bad': nm['bad'], 'on': on, 'set': [], 'iss': [], 'players': '', 'save': '',
                     'paks': [], 'ws': '', 'f60': False, 'exp': False, 'status': nt[0] or 'notyet',
                     'ev': evidence,
                     **({'note': nt[1]} if len(nt) > 1 and nt[1] else {})})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--results', required=True)
    ap.add_argument('--map', required=True)
    ap.add_argument('--roms', required=True)
    ap.add_argument('--gamedb', required=True)
    ap.add_argument('--app', required=True)
    ap.add_argument('--cache', help='ROM header cache (JSON), kept between runs')
    ap.add_argument('--build', default='', help='the app build the results come from, for the page header')
    a = ap.parse_args()

    cache = json.load(open(a.cache, encoding='utf-8')) if a.cache and os.path.exists(a.cache) else {}
    ini = load_ini(os.path.join(HERE, 'tools', 'mupen64plus.ini'))
    cheats, ours = load_cheats()
    own16, exppak = app_lists(a.app)
    wide, wide_hc = auto_wide(a.app)
    wide_seen = set()
    comp = {r[0]: r[1] for r in tsv(os.path.join(HERE, 'compat', 'companion.tsv')) if len(r) > 1 and not r[0].startswith('#')}
    rel_build, rel = release_check(os.path.join(HERE, 'compat', 'release-check.tsv'))
    gamedb = json.load(open(a.gamedb, encoding='utf-8'))['games']
    notes = {r[0]: r[1:] for r in tsv(os.path.join(HERE, 'compat', 'notes.tsv')) if r and not r[0].startswith('#')}
    # wanted/wanted.json: games Joey64 asks players for a save state of (the state-request popup, 2026-11-12)
    wp = os.path.join(HERE, 'wanted', 'wanted.json')
    wanted = {w['md5'].upper(): w for w in json.load(open(wp, encoding='utf-8')).get('games', [])} if os.path.exists(wp) else {}

    fa = os.path.join(a.results, 'fullattract')
    times, keyed = {}, {}
    for dev in DEVICES:
        for r in tsv(os.path.join(fa, 'times-%s.tsv' % dev))[1:]:
            if len(r) >= 7:
                times[r[0]] = {'secs': r[2], 'fps': r[3], 'states': r[4], 'end': r[5], 'dev': r[6]}
        for r in tsv(os.path.join(fa, 'keyed-%s.tsv' % dev))[1:]:
            if len(r) >= 4:
                keyed[r[0]] = {'status': r[1], 'k3': int(r[3] or 0), 'dev': dev}
    proj = {}
    for p in glob.glob(os.path.join(fa, 'states', '*.proj3')):
        n = os.path.basename(p).split('-')[0]
        proj.setdefault(n, [0, 0])
        proj[n][1] += 1
        if 'ratio' in open(p, encoding='utf-8', errors='replace').read():
            proj[n][0] += 1
    compat = {}  # name -> {dev: status}
    for dev, run in COMPAT_RUNS:
        for r in tsv(os.path.join(a.results, run, 'status.tsv')):
            if len(r) >= 3:
                compat.setdefault(r[2], {})[dev] = r[1]

    games, seen = [], set()
    rows = tsv(a.map)
    for r in rows + [[None, None, name, 'compat-only'] for name in compat]:
        n, zf, stem = r[0], r[1], r[2]
        flag = r[3] if len(r) > 3 else ''
        if stem in seen:
            continue
        seen.add(stem)
        nm = parse_name(stem)
        g = {'name': stem, 'title': nm['title'], 'region': nm['region'], 'tags': nm['tags'], 'langs': nm['langs'],
             'type': nm['type'], 'bad': nm['bad'], 'on': [], 'set': [], 'iss': []}
        info = None
        if zf:
            try:
                info = rom_info(os.path.join(a.roms, zf), cache)
            except Exception as e:
                g['iss'].append('ROM not read: %s' % e)
            if a.cache and len(cache) % 100 == 0:
                json.dump(cache, open(a.cache, 'w', encoding='utf-8'))
        code = info['code'][1:3] if info else ''
        gid = ('N' + code) if info else ''
        if info:
            e = ini.get(info['md5'], {})
            g['players'] = e.get('Players', '')
            g['save'] = e.get('SaveType', '')
            g['paks'] = [p for p, k in (('Controller Pak', 'Mempak'), ('Rumble Pak', 'Rumble'), ('Transfer Pak', 'Transferpak'))
                         if e.get(k, '').lower() == 'yes']
            key = '%s-%s-%02X' % (info['crc1'], info['crc2'], info['cc'])
            ex = cheats.get(key) or cheats.get('%s-%s' % (info['crc1'], info['crc2'])) or set()
            ws = 'widescreen' in ex or (info['crc1'], info['crc2']) in ours
            g['ws'] = 'own' if gid in own16 else 'auto' if info['md5'] in wide else ('code' if ws else '')
            if ws and g['ws'] in ('own', 'auto'):
                g['wsCode'] = True
            if gid in own16 and own16[gid]:
                g['wsWhere'] = own16[gid].split(', ', 1)[-1]
            g['f60'] = '60fps' in ex
            g['exp'] = gid in exppak
            if info['md5'] in wanted:
                g['want'] = wanted[info['md5']]['need']
            for d in gamedb:
                if d.get('id') == gid and (not d.get('crc') or d['crc'].upper() == info['crc1'] + info['crc2']):
                    # The own 16:9 mode has its own line on the page (ws, wsWhere).
                    g['set'] += [plain(s['what']) for s in d.get('settings', []) if not s['what'].startswith("Widescreen's ")]
            md5 = info['md5']
        else:
            g.update({'players': '', 'save': '', 'paks': [], 'ws': '', 'f60': False, 'exp': False})
            # No ROM in the library: a hack is known by its name, which the page may follow with who made it.
            md5 = next((k for k, v in wide.items() if stem in (v[0], v[0].removesuffix(' (hack)')) or stem.startswith(v[0] + ' (')), '')
            if md5:
                g['ws'] = 'auto'
        if md5 in wide:
            wide_seen.add(md5)
        if g['ws'] == 'auto':
            group = {'THIN_TEXT': 'thin', 'ROUGH_TEXT': 'rough', 'BRIEF': 'brief', 'PARTS_43': 'parts'}.get(wide[md5][1])
            if group:
                g['wsNote'] = group
            if md5 in wide_hc:
                g['wsHc'] = True
        # status
        cs = compat.get(stem, {})
        t = times.get(n) if n else None
        st, ev = 'notyet', ''
        if cs:
            okd = [d for d, s in cs.items() if s == 'ok']
            g['on'] = sorted(okd, key=list(DEVICES).index)
            if okd:
                st = 'runs'
                ev = 'Passed the scripted in-game check (button presses, frames compared with reference) on ' + \
                     ', '.join(DEVICES[d]['name'] for d in g['on']) + '.'
            else:
                st, ev = 'broken', 'Failed the scripted in-game check.'
        if t and st == 'notyet':
            g['on'] = [t['dev']]
            y = proj.get(n, [0, 0])
            k = keyed.get(n)
            if t['end'] == 'ok':
                if y[0] > 0:
                    st, ev = 'runs', 'Started with no buttons pressed; a 3D scene was seen in its first 150 s.'
                elif k and k['k3'] > 0:
                    st, ev = 'runs', 'No 3D in its intro; with scripted button presses a 3D scene was seen.'
                else:
                    st = 'starts'
                    ev = ('Draws, but no 3D scene was seen, even with scripted button presses.' if k else
                          'Draws, but no 3D scene in its first 150 s without input; the pass with button presses comes next.')
            elif t['end'].startswith('died'):
                st, ev = 'broken', 'The app closed %s s in.' % t['end'].split('@')[-1]
            else:
                st, ev = 'broken', 'No progress in 300 s.'
        if t and t['fps'].isdigit():
            g['fps'], g['fpsDev'] = int(t['fps']), t['dev']
        nt = notes.get(stem)
        if nt:
            if nt[0]:
                st = nt[0]
            if len(nt) > 1 and nt[1]:
                g['note'] = nt[1]
            # Devices checked by hand (the third column) add to the runs' for every game, not only those no run has: a
            # rebuild dropped Hey You, Pikachu!'s RG477M and Retroid Pocket 5 (2026-12-14).
            hand = [d for d in (nt[2].split(',') if len(nt) > 2 else []) if d in DEVICES and d not in g['on']]
            if hand:
                g['on'] = sorted(g['on'] + hand, key=list(DEVICES).index)
            if len(nt) > 3 and nt[3]:
                ev = nt[3]
        if stem in rel:
            g['rel'] = rel[stem]
            g['on'] = sorted(set(g['on']) | {r[0] for r in rel[stem]}, key=list(DEVICES).index)
        g['status'], g['ev'] = st, ev
        if flag == 'compat-only':
            g['type'] = g['type'] if g['type'] != 'Retail' else 'Hack'
        games.append(g)

    by_hand = notes_only(notes, seen)
    for g in by_hand:
        md5 = next((k for k, v in wide.items() if g['name'] == v[0]), '')
        if md5:
            wide_seen.add(md5)
            g['ws'] = 'auto'
            if md5 in wide_hc:
                g['wsHc'] = True
    games += by_hand
    for g in games:
        if g['name'] in comp:
            g['comp'] = comp[g['name']]
    for md5 in set(wide) - wide_seen:
        print('automatic widescreen, not on the page:', wide[md5][0])
    for name in set(rel) - {g['name'] for g in games}:
        print('release check, not on the page:', name)
    games.sort(key=lambda g: (re.sub(r'^the ', '', g['title'].lower()), g['region'], g['name']))
    out = {'generated': datetime.date.today().isoformat(), 'build': a.build, 'relBuild': rel_build, 'devices': DEVICES,
           'counts': {s: sum(1 for g in games if g['status'] == s) for s in ('runs', 'starts', 'broken', 'notyet', 'notgame')},
           'games': games}
    os.makedirs(os.path.join(HERE, 'compat'), exist_ok=True)
    with open(os.path.join(HERE, 'compat', 'games.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
    page = os.path.join(HERE, 'compat', 'page.html')
    if os.path.exists(page):
        body = open(page, encoding='utf-8').read()
        with open(os.path.join(HERE, 'compat', 'index.html'), 'w', encoding='utf-8', newline='\n') as f:
            f.write('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
                    '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
                    '</head>\n<body>\n' + body + '\n</body>\n</html>\n')
    if a.cache:
        json.dump(cache, open(a.cache, 'w', encoding='utf-8'))
    print(len(games), 'games', out['counts'])


if __name__ == '__main__':
    main()
