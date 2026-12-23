"""Puts tools/own-saves.ini's entries into tools/mupen64plus.ini: python tools/apply-own-saves.py [ini]

Run by update-sources.sh after it copies mupen64plus-core's file. A key given in own-saves.ini replaces the entry's own,
one the entry lacks is added at its end, and an entry the file lacks is added at the end of the file. Running it again
changes nothing.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def entries(lines):
    """[(md5, first line, one past the last non-blank line)]"""
    heads = [i for i, l in enumerate(lines) if re.fullmatch(r"\[[0-9A-F]{32}\]", l.strip())]
    out = []
    for i, end in zip(heads, heads[1:] + [len(lines)]):
        while end > i + 1 and not lines[end - 1].strip():
            end -= 1
        out.append((lines[i].strip()[1:-1], i, end))
    return out


def apply(text, own_text):
    nl = "\r\n" if "\r\n" in text else "\n"
    lines = text.replace("\r\n", "\n").rstrip("\n").split("\n")
    own_lines = [l for l in own_text.replace("\r\n", "\n").split("\n") if not l.startswith(";")]
    done = []
    for md5, a, b in entries(own_lines):
        want = [l for l in own_lines[a + 1:b] if l.strip()]
        found = next(((i, e) for m, i, e in entries(lines) if m == md5), None)
        if found is None:
            lines += ["", f"[{md5}]"] + want
            done.append(f"{want[0]}: entry added")
            continue
        i, e = found
        for l in want:
            key = l.split("=", 1)[0]
            at = next((k for k in range(i + 1, e) if lines[k].split("=", 1)[0] == key), None)
            if at is None:
                lines.insert(e, l)
                e += 1
            elif lines[at] != l:
                done.append(f"{want[0]}: {lines[at]} -> {l}")
                lines[at] = l
    return nl.join(lines) + nl, done


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "mupen64plus.ini")
    with open(path, encoding="utf-8", errors="surrogateescape", newline="") as f:
        text = f.read()
    with open(os.path.join(HERE, "own-saves.ini"), encoding="utf-8") as f:
        new, done = apply(text, f.read())
    if new != text:
        with open(path, "w", encoding="utf-8", errors="surrogateescape", newline="") as f:
            f.write(new)
    for d in done:
        print("own saves:", d)


if __name__ == "__main__":
    main()
