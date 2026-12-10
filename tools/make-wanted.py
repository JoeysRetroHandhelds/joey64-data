"""Builds wanted/wanted.json, the games the app asks players to send a save state for (StateRequests; the server's
POST /v1/state takes only these). Joey 2026-11-12: "yes do all the games we need"; rebuilt from the day's gaps
2026-11-29 (Joey: "Yes, rebuild it"; it had stayed at 11-12's 339 and no state had arrived).

  python -I tools/make-wanted.py --roms <folder of the full-run .zip ROMs> --map <fullmap.tsv: id, zip, name>
      [--add <why>=<file> ...] [--drop <file>] [--compat-starts]

Keeps every game already in wanted.json. --add takes a file of games (one a line: a full-run id fNNNN, a ROM file
name or a No-Intro name; text after a tab is ignored; or a ROM md5, 32 hex in .z64 order, then a tab and its title,
for games outside the full run such as romhacks) and adds each with that why (widescreen, 60fps, compat, ...).
--compat-starts adds every compatibility-page game whose status is "starts" (runs never saw gameplay), as the 11-12
build did. --drop removes the games in a file (they have a gameplay state now). Broken games (status "broken" on the
compatibility page) are never added: they stop before any gameplay. md5 = the ROM in .z64 order, lowercase, as the
app's library keys games."""
import argparse, hashlib, json, os, sys, zipfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WANTED = os.path.join(HERE, 'wanted', 'wanted.json')
COMPAT = os.path.join(HERE, 'compat', 'games.json')
PLAY = 'A save state while playing, out in a level, a race or a match (not a menu, a title screen or a cut scene)'
ENOUGH = {'compat': 3}  # states wanted per game; others 5


def z64(data):
    m = data[:4]
    if m == b'\x80\x37\x12\x40': return data
    if m == b'\x37\x80\x40\x12': return bytes(b for i in range(0, len(data) - 1, 2) for b in (data[i + 1], data[i]))
    if m == b'\x40\x12\x37\x80':
        out = bytearray(len(data))
        for i in range(0, len(data) - 3, 4): out[i:i + 4] = data[i:i + 4][::-1]
        return bytes(out)
    raise ValueError('not an N64 ROM')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--roms', required=True)
    ap.add_argument('--map', required=True)
    ap.add_argument('--add', action='append', default=[])
    ap.add_argument('--drop')
    ap.add_argument('--compat-starts', action='store_true')
    a = ap.parse_args()
    rows = [l.rstrip('\n').split('\t') for l in open(a.map, encoding='utf-8') if l.strip()]
    find = {}
    for r in rows:
        for k in (r[0], r[1], r[2], os.path.splitext(r[1])[0]): find[k] = r
    compat = json.load(open(COMPAT, encoding='utf-8'))['games']
    status = {g['name']: g['status'] for g in compat}
    title = {g['name']: g['title'] for g in compat}
    kind = {g['name']: g['type'] for g in compat}
    cache = {}

    def md5(r):
        if r[0] == 'md5': return r[1]
        if r[0] not in cache:
            with zipfile.ZipFile(os.path.join(a.roms, r[1])) as zf:
                data = zf.read([n for n in zf.namelist() if not n.endswith('/')][0])
            cache[r[0]] = hashlib.md5(z64(data)).hexdigest()
        return cache[r[0]]

    def games_in(path):
        out, missing = [], []
        for l in open(path, encoding='utf-8'):
            p = l.rstrip('\n').split('\t'); k = p[0].strip()
            if not k or k.startswith('#'): continue
            if len(k) == 32 and all(c in '0123456789abcdefABCDEF' for c in k):
                out.append(('md5', k.lower(), p[1] if len(p) > 1 else k)); continue
            (out if k in find else missing).append(find.get(k, k))
        if missing: print(f'{path}: {len(missing)} not in the map, e.g. {missing[:3]}', file=sys.stderr)
        return out

    old = json.load(open(WANTED, encoding='utf-8'))
    games = {g['md5']: g for g in old['games']}
    before = len(games)
    added, broken = {}, 0
    todo = [(w, r) for spec in a.add for w, f in [spec.split('=', 1)] for r in games_in(f)]
    if a.compat_starts:
        todo += [('compat', find[g['name']]) for g in compat
                 if g['status'] == 'starts' and g['type'] != 'Test cart' and g['name'] in find]
    for why, r in todo:
        if status.get(r[2]) == 'broken': broken += 1; continue
        if status.get(r[2]) == 'notgame' or kind.get(r[2]) == 'Test cart': continue  # nothing to play
        try: m = md5(r)
        except ValueError: print(f'{r[1]}: not an N64 ROM, left out', file=sys.stderr); continue
        if m in games: continue
        games[m] = {'md5': m, 'title': title.get(r[2], r[2]), 'kind': 'gameplay', 'need': PLAY, 'why': why,
                    'enough': ENOUGH.get(why, 5)}
        added[why] = added.get(why, 0) + 1
    dropped = 0
    if a.drop:
        for r in games_in(a.drop):
            if games.pop(md5(r), None): dropped += 1
    out = {'version': old.get('version', 1),
           'games': sorted(games.values(), key=lambda g: (g['title'].lower(), g['md5']))}
    open(WANTED, 'w', encoding='utf-8', newline='\n').write(json.dumps(out, indent=1, ensure_ascii=False) + '\n')
    print(f'{before} -> {len(out["games"])} games; added {added}; dropped {dropped}; broken left out {broken}')


if __name__ == '__main__':
    main()
