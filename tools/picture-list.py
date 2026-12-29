"""Builds a page listing games with pictures: second-screen/ and widescreen/.

  python tools/picture-list.py --kind second-screen --list games.json --out second-screen

games.json: {"<game code>": ["<name>", "<picture>", ...]}. A picture past the
usual ones is ["<label>", "<picture>"]. The pictures are
made small (WebP) in <out>/img/, named after the game code.
"""
import argparse, html, json, pathlib, re, unicodedata
from PIL import Image

KINDS = {
    "second-screen": {
        "title": "Second screen games",
        "sub": "{n} games with a live page for the second screen",
        "names": [("title", "Title"), ("play", "In play")],
        "about": [
            "On a handheld with two screens, Joey64 can show a live page for these games: maps, items, laps, health and more. In some games the play page only shows in certain levels or matches so far. The game's pictures and text on a page are read from your own copy of the game.",
            "It is experimental and off by default. Turn it on in Settings › Video › Screens › Companion screen.",
            "Some games have more pages, such as one for each level. The button under their pictures opens them.",
            "The versions under each name are the ones that have the page. Other versions, and games that aren't here, leave the second screen as it is.",
        ],
        "width": 480,
    },
    "widescreen": {
        "title": "Automatic widescreen games",
        "sub": "{n} games that can fill a 16:9 screen without stretching",
        "names": [("wide", "In play")],
        "about": ["Joey64 widens these games by itself when Widescreen is on. It is experimental."],
        "width": 640,
    },
}

ap = argparse.ArgumentParser()
ap.add_argument("--kind", choices=KINDS, required=True)
ap.add_argument("--list", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--versions", help="json: game code to the versions that have the page")
a = ap.parse_args()
k = KINDS[a.kind]
root = pathlib.Path(__file__).resolve().parent.parent
out = pathlib.Path(a.out)
(out / "img").mkdir(parents=True, exist_ok=True)

def key(name):
    n = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"^the ", "", n)

games = sorted(json.loads(pathlib.Path(a.list).read_text(encoding="utf-8")).items(), key=lambda g: key(g[1][0]))
vers = json.loads(pathlib.Path(a.versions).read_text(encoding="utf-8")) if a.versions else {}
cards, wanted = [], set()
for code, (name, *pics) in games:
    figs, more = [], []
    usual = len(k["names"])
    shown = [(t, l, p) for (t, l), p in zip(k["names"], pics[:usual], strict=True)]
    shown += [(f"more{i}", l, p) for i, (l, p) in enumerate(pics[usual:], 1)]
    for tag, label, src in shown:
        im = Image.open(src).convert("RGB")
        w = k["width"]
        h = round(im.height * w / im.width)
        file = f"{code}-{tag}.webp"
        wanted.add(file)
        im.resize((w, h), Image.LANCZOS).save(out / "img" / file, quality=80, method=6)
        n = html.escape(name, quote=True)
        (more if len(pics) - usual > 3 and tag.startswith("more") else figs).append(f'<figure><img src="img/{file}" width="{w}" height="{h}" loading="lazy" alt="{n}, {label.lower()}"><figcaption>{label}</figcaption></figure>')
    fold = f'<details><summary>{len(more)} more pages</summary><div class="pics">{"".join(more)}</div></details>' if more else ""
    vline = f'<p class="vers">{html.escape(", ".join(vers[code]))}</p>' if code in vers else ""
    cards.append(f'<li class="game panel" data-n="{html.escape(key(name), quote=True)}"><h2>{html.escape(name)}</h2>{vline}<div class="pics">{"".join(figs)}</div>{fold}</li>')
for f in (out / "img").glob("*.webp"):
    if f.name not in wanted:
        f.unlink()

compat = (root / "compat" / "index.html").read_text(encoding="utf-8")
colours = compat[compat.index(":root {"):compat.index("body { background")]
page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Joey64 · {k["title"]}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Rubik:ital,wght@0,400;0,600;0,700;1,800&display=swap">
<style>
{colours}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--bg); color: var(--fg); font-family: var(--font); font-size: 15px; }}
a {{ color: var(--link); }}
:focus-visible {{ outline: 3px solid var(--link); outline-offset: 2px; }}
.wrap {{ max-width: 1240px; margin: 0 auto; padding-inline: max(16px, env(safe-area-inset-left, 0px)) max(16px, env(safe-area-inset-right, 0px)); }}
.band {{ background: var(--band); color: var(--band-fg); }}
.band .wrap {{ padding-block: 20px; display: flex; align-items: center; gap: 18px; }}
.mark {{ width: 48px; height: 48px; border-radius: 12px; background: var(--brand); color: var(--brand-fg); display: flex; align-items: center; justify-content: center; font-weight: 800; font-style: italic; font-size: 19px; flex: none; }}
.vers {{ margin: -6px 0 10px; font-size: 13px; color: var(--muted); }}
h1 {{ margin: 0; font-size: 26px; font-weight: 700; }}
.band p {{ margin: 3px 0 0; font-size: 14px; color: var(--band-sub); }}
main.wrap {{ padding-block: 20px 40px; display: flex; flex-direction: column; gap: 18px; }}
.panel {{ background: var(--card); border-radius: 14px; box-shadow: 0 1px 2px rgba(15,20,36,0.08); }}
.about {{ padding: 18px; }}
.about p {{ margin: 0 0 8px; line-height: 1.55; color: var(--fg2); max-width: 75ch; }}
.about label {{ display: block; margin: 14px 0 6px; font-size: 13px; font-weight: 600; color: var(--label); }}
.about input {{ width: 100%; max-width: 420px; height: 44px; border: 1px solid var(--input-line); border-radius: 10px; padding: 0 12px; font: inherit; font-size: 16px; color: var(--fg); background: var(--input); }}
.games {{ list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 380px), 1fr)); gap: 16px; }}
.game {{ padding: 14px; }}
.game[hidden] {{ display: none; }}
.game h2 {{ margin: 0 0 10px; font-size: 16px; font-weight: 600; overflow-wrap: anywhere; }}
.pics {{ display: grid; grid-template-columns: repeat({len(k["names"])}, minmax(0, 1fr)); gap: 10px; }}
details {{ margin-top: 12px; }}
summary {{ min-height: 44px; display: flex; align-items: center; justify-content: center; border: 1px solid var(--input-line); border-radius: 10px; font-size: 14px; font-weight: 600; color: var(--link); cursor: pointer; list-style: none; }}
summary::-webkit-details-marker {{ display: none; }}
details[open] summary {{ margin-bottom: 12px; }}
.game:has(details[open]) {{ grid-column: 1 / -1; }}
details .pics {{ grid-template-columns: repeat(auto-fill, minmax(min(46%, 200px), 1fr)); }}
.game:has(details[open]) > .pics {{ max-width: 620px; }}
figure {{ margin: 0; min-width: 0; }}
img {{ display: block; width: 100%; height: auto; border-radius: 8px; background: var(--bar); }}
figcaption {{ margin-top: 6px; font-size: 13px; color: var(--muted); }}
#none {{ margin: 0; color: var(--muted); }}
</style>
</head>
<body>
<header class="band"><div class="wrap"><div class="mark" aria-hidden="true">J64</div><div><h1>{k["title"]}</h1><p>{k["sub"].format(n=len(games))}</p></div></div></header>
<main class="wrap">
<section class="panel about">
{"".join(f"<p>{html.escape(p)}</p>" for p in k["about"])}
<p><a href="../compat/">Every game's compatibility</a></p>
<label for="q">Search</label><input id="q" type="search" placeholder="Game name" autocomplete="off">
</section>
<ul class="games">
{chr(10).join(cards)}
</ul>
<p id="none" role="status" hidden>No game with that name in this list.</p>
</main>
<script>
const q = document.getElementById('q'), items = [...document.querySelectorAll('.game')], none = document.getElementById('none');
const plain = s => s.normalize('NFKD').replace(/[\\u0300-\\u036f]/g, '').toLowerCase().trim();
function find() {{ const t = plain(q.value); let n = 0; for (const g of items) {{ const on = plain(g.querySelector('h2').textContent).includes(t); g.hidden = !on; n += on; }} none.hidden = n > 0; }}
q.addEventListener('input', find); find();
</script>
</body>
</html>
"""
(out / "index.html").write_text(page, encoding="utf-8", newline="\n")
print(len(games), "games")
