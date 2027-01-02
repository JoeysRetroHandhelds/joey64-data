#!/usr/bin/env python3
"""companion-list.py: writes compat/companion.tsv, the copies on the compatibility page that have a Companion Screen
page, and which entry of second-screen/index.html shows its pictures. tools/compat-page.py reads it.

  --app   the joey64 checkout of the release (assets/companion and assets/companion-editions, both by SHA-256)
  --roms  the test library: zips, one ROM each, named as on the page
  --patch also write the result into compat/games.json, without a full rebuild

A page belongs to one exact ROM, so copies are matched by SHA-256. Romhacks are in HACKS, by their name on the page.
"""
import argparse, glob, hashlib, html, json, os, re, zipfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# A page's game code whose entry in the list has another code: the same game under another name or code.
ENTRY = {
    'NB5J': 'NREE', 'NB8J': 'NNSE', 'NFYJ': 'NFGE', 'NG6J': 'NGME', 'NGTJ': 'NGCE', 'NHKJ': 'Flying Dragon',
    'NPBJ': 'NB3E', 'NRAJ': 'NWQE', 'NRHJ': 'NM6E', 'NSAJ': 'NERE', 'NSAP': 'NERE', 'NSNJ': 'NMUE', 'NTBJ': 'NOHE',
    'NWCJ': 'NCHE', 'NWKD': 'Mia Hamm Soccer 64', 'NWKF': 'Mia Hamm Soccer 64', 'NWKX': 'Mia Hamm Soccer 64',
    'NZLP': 'CZLE', 'CP2J': 'NP3E', 'NFZP': 'CFZE', 'NGDJ': 'NGXE', 'NHYJ': 'NHVE', 'NLBP': 'CLBE', 'NTRJ': 'NGRE',
    'NTRP': 'NGRE', 'NV2J': 'N2VE', 'NVYJ': 'NVLE', 'NWUP': 'NADE',
}
HACKS = {
    'Banjo-Kazooie - The Gruntch (hack)': 'H003',
    'Donkey Kong 64 - Tag Anywhere (Hack)': 'H001',
    'Hero of Law (v1.21) (Ocarina of Time hack)': 'H005',
    'Legend of Banjo-Kazooie, The - The Jiggies of Time (v1.3) (Markus Kurko) (Hack)': 'H017',
    'The Legend of Zelda - Master of Time': 'H018',
    'Legend of Zelda, The - Sands of Time': 'H019',
    'The Legend of Zelda - The Missing Link': 'H006',
    'Legend of Zelda, The - The Sealed Palace (USA) (v1.3) (Aftermarket) (Pirate)': 'H009',
    'Sealed Palace': 'H009',
    'Mario Kart 64 - Amped Up': 'NEDE',
    'Paper Mario - Black Pit': 'H013',
    'Paper Mario - Master Quest Jr. (Hack)': 'H002',
    'Paper Mario - TTYD64': 'H010',
    'SM64 Last Impact': 'H016',
    'Smash Remix': 'H008',
    'Super Mario 64 - Elise': 'H004',
    "Super Mario 64 - Peach's Fury": 'H020',
    'Super Mario 64 - Sonic Edition Plus (v2.2.2) (Hack)': 'H007',
    'Super Mario 64 - The Missing Stars': 'H015',
    'Super Mario Land 64 v1.1 (Super Mario 64 Hack)': 'H011',
    'Super Mario Star Road Final - Deluxe Edition (Hack by Skelux)': 'H014',
    'Zelda 64 Dawn & Dusk': 'H012',
}


def sha(path):
    h = hashlib.sha256()
    with zipfile.ZipFile(path) as z, z.open(next(n for n in z.namelist() if not n.endswith('/'))) as f:
        while b := f.read(1 << 20):
            h.update(b)
    return os.path.basename(path)[:-4], h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--app', required=True)
    ap.add_argument('--roms', required=True)
    ap.add_argument('--patch', action='store_true')
    a = ap.parse_args()
    pages = {}
    for p in glob.glob(os.path.join(a.app, 'app/src/main/assets/companion/*.json')):
        pages[json.load(open(p, encoding='utf-8'))['sha256']] = os.path.basename(p)[:-5]
    entries = {}
    for m in re.finditer(r'<li class="game panel" id="(\w+)".*?<h2>(.*?)</h2>', open(os.path.join(HERE, 'second-screen', 'index.html'), encoding='utf-8').read()):
        entries[m.group(1)] = html.unescape(m.group(2))
    by3 = {k[:3]: k for k in entries if k[0] != 'H'}
    by_title = {v: k for k, v in entries.items()}
    gp = os.path.join(HERE, 'compat', 'games.json')
    data = json.load(open(gp, encoding='utf-8'))
    names = {g['name'] for g in data['games']}
    out, bad = {}, []
    with ThreadPoolExecutor(6) as ex:
        for name, h in ex.map(sha, sorted(glob.glob(os.path.join(a.roms, '*.zip')))):
            if h in pages and name in names:
                c = pages[h]
                e = c if c in entries else ENTRY.get(c, by3.get(c[:3]))
                e = by_title.get(e, e)
                out[name] = e if e in entries else bad.append(c)
    for name, e in HACKS.items():
        if name not in names or e not in entries:
            bad.append(name)
        out[name] = e
    assert not bad, bad
    with open(os.path.join(HERE, 'compat', 'companion.tsv'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('# name\tentry in second-screen/index.html (tools/companion-list.py)\n')
        f.writelines('%s\t%s\n' % (n, out[n]) for n in sorted(out))
    print(len(out), 'copies,', len(set(out.values())), 'of', len(entries), 'entries; not reached:', sorted(set(entries) - set(out.values())))
    if a.patch:
        for g in data['games']:
            g.pop('comp', None)
            if g['name'] in out:
                g['comp'] = out[g['name']]
        json.dump(data, open(gp, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    main()
