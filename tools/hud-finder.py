"""HUD finder: hud-finder.py <state.raw> [more states...]
For widescreen codes that leave the frontend stretching the 4:3 frame to 16:9, the game's own 2D (HUD, text) comes out
1.33x wide. Many games draw their HUD through an orthographic matrix built by libultra's guOrtho / guOrthoF with
left/right 0/320 (or -160/160). Widening that range by 4/3 about the centre (0..320 -> -53.25..372, -160..160 ->
-213..213) draws everything that uses the matrix 3/4 as wide, so it looks right once stretched.

Candidates: a jal whose argument set-up, within the 12 instructions before it (or its delay slot), puts 0.0 or -160.0 in
a1 and 320.0 or 160.0 in a2 (floats passed in integer registers), with a3 a typical bottom/top (0, 240, -120, 120,
224, 232). Each instruction setting a1/a2 is replaced by lui a1/a2 with the widened value: GameShark codes per call site.
Texture-rectangle HUDs (gSPTextureRectangle written inline) are not found by this; see docs/widescreen-research.md."""
import struct, sys

def load(state):
    st = open(state, 'rb').read()
    assert st[:8] == b'M64+SAVE'
    b = st[0x1BC:0x1BC + 0x800000]
    ram = b''.join(b[i:i + 4][::-1] for i in range(0, len(b), 4))
    return struct.unpack('>%dI' % (len(ram) // 4), ram)

def A(i): return 0x80000000 + i * 4
def op(x): return x >> 26
def rs(x): return (x >> 21) & 31
def rt(x): return (x >> 16) & 31
def rd(x): return (x >> 11) & 31
def gs(addr, v): return '81%06X %04X' % (addr & 0xFFFFFF, v & 0xFFFF)
LUI, ORI, ADDIU, JAL = 0x0F, 0x0D, 0x09, 0x03
A1, A2, A3 = 5, 6, 7

def setter(x, r):
    """(kind, upper16) when x sets register r: lui r,imm -> ('lui', imm); move/or/addu r,zero,zero -> ('zero', 0)."""
    if op(x) == LUI and rt(x) == r: return ('lui', x & 0xFFFF)
    if op(x) == 0 and rd(x) == r and (x & 0x3F) in (0x21, 0x25, 0x2D) and rs(x) == 0 and rt(x) == 0: return ('zero', 0)
    if op(x) in (ADDIU, ORI) and rt(x) == r and rs(x) == 0 and (x & 0xFFFF) == 0: return ('zero', 0)
    if op(x) == 0 and rd(x) == r: return ('other', None)
    if op(x) in (ADDIU, ORI, LUI, 0x23, 0x0C) and rt(x) == r: return ('other', None)
    return None

# float upper halves
LEFT = {0x0000: 0xC255, 0xC320: 0xC355}     # 0 -> -53.25, -160 -> -213
RIGHT = {0x43A0: 0x43BA, 0x4320: 0x4355}    # 320 -> 372, 160 -> 213
BT = {0x0000, 0x4370, 0xC2F0, 0x42F0, 0x4360, 0x4368}

def find(words):
    out = []
    for j, w in enumerate(words):
        if op(w) != JAL: continue
        lo = max(j - 12, 0); seen = {}
        for k in list(range(j + 1, j - 1 - 12, -1)):  # delay slot first, then backwards
            if k < lo or k >= len(words) or k == j: continue
            for r in (A1, A2, A3):
                if r in seen: continue
                s = setter(words[k], r)
                if s: seen[r] = (k, s)
            if k < j and op(words[k]) in (JAL, 0x02) or (k < j and op(words[k]) == 0 and (words[k] & 0x3F) in (8, 9)): break
        if A1 not in seen or A2 not in seen: continue
        (k1, s1), (k2, s2) = seen[A1], seen[A2]
        if s1[0] == 'other' or s2[0] == 'other': continue
        if s1[1] not in LEFT or s2[1] not in RIGHT: continue
        if s1[1] == 0 and s2[1] != 0x43A0: continue
        if s1[1] == 0xC320 and s2[1] != 0x4320: continue
        a3 = seen.get(A3)
        if not a3 or a3[1][0] == 'other' or a3[1][1] not in BT: continue
        codes = []
        for k, r, v in ((k1, A1, LEFT[s1[1]]), (k2, A2, RIGHT[s2[1]])):
            new = (LUI << 26) | (r << 16) | v
            codes += [gs(A(k), new >> 16), gs(A(k) + 2, new & 0xFFFF)]
        target = 0x80000000 | ((w & 0x3FFFFFF) << 2)
        out.append(dict(site=A(j), func=target, a1=s1[1], a2=s2[1], a3=a3[1][1], codes=codes))
    return out

if __name__ == '__main__':
    for st in sys.argv[1:]:
        try: words = load(st)
        except Exception as e: print(st, 'ERR', e); continue
        c = find(words)
        print('%s\t%d' % (st, len(c)))
        for x in c:
            print('  jal %08X at %08X  l %04X r %04X bt %04X  %s' % (x['func'], x['site'], x['a1'], x['a2'], x['a3'], ','.join(x['codes'])))
