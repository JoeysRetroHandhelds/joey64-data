"""Widescreen finder, pass 2. widescreen-finder.py <state.raw> [out.json]
RDRAM from a mupen64plus M64+SAVE state, then three kinds of candidate, best first:
  call  - guPerspective(F) call sites: libultra's guPerspectiveF is found by its pi/180 double, its
          fixed-point wrapper by calling it, and at each call the last instruction setting a3 (the
          aspect argument) is replaced with lui a3,0x3FE3 (1.7734, 16:9 rounded as Project64's SM64 code).
  data  - floats within 1.25..1.41 that code loads (lui + lwc1/lw at that address): x 4/3 in place.
  imm   - lui/ori|addiu pairs building such a float: x 4/3 in place.
  hook  - (2026-11-29, Joey: "Yes, add it") the way of Project64's Kirby 64 / F-Zero X codes, for games that build their
          projection matrix themselves: a float store of a just-multiplied/divided value to X(base), with another float
          store to X+0x14(base) (the matrix's [1][1]) within 16 instructions either way, and
          stores to X+0x28 and X+0x38 (the perspective terms) within 48, is replaced by a jump to a 6-word cave at 0x800003A0
          (zero in every state looked at: past libultra's NMI buffer at 0x8000031C-0x8000035B) that multiplies the value
          by 0.75, stores it and jumps back. The cave's scratch float register is one the code nearby never names.
Every candidate carries GameShark codes."""
import struct, sys, json

def load(state):
    st = open(state, 'rb').read()
    assert st[:8] == b'M64+SAVE'
    b = st[0x1BC:0x1BC + 0x800000]
    ram = b''.join(b[i:i + 4][::-1] for i in range(0, len(b), 4))
    return struct.unpack('>%dI' % (len(ram) // 4), ram)

def f32(w): return struct.unpack('>f', struct.pack('>I', w & 0xFFFFFFFF))[0]
def w32(f): return struct.unpack('>I', struct.pack('>f', f))[0]
def gs(addr, v): return '81%06X %04X' % (addr & 0xFFFFFF, v & 0xFFFF)
def A(i): return 0x80000000 + i * 4
def s16(x): return x - 0x10000 if x & 0x8000 else x
def rs(x): return (x >> 21) & 31
def rt(x): return (x >> 16) & 31
def op(x): return x >> 26
LUI, ORI, ADDIU, LW, LWC1, LDC1, JAL = 0x0F, 0x0D, 0x09, 0x23, 0x31, 0x35, 0x03

def refs_to(words, addr, ops=(LW, LWC1, LDC1)):
    """Indexes of loads reading addr through lui hi + load lo(base)."""
    hi = ((addr + 0x8000) >> 16) & 0xFFFF; lo = addr & 0xFFFF
    out = []
    for i, w in enumerate(words):
        if op(w) == LUI and (w & 0xFFFF) == hi:
            r = rt(w)
            for j in range(1, 12):
                if i + j >= len(words): break
                x = words[i + j]
                if op(x) in ops and rs(x) == r and (x & 0xFFFF) == lo:
                    out.append(i + j); break
    return out

def func_start(words, i):
    for k in range(i, max(i - 400, 0), -1):
        x = words[k]
        if op(x) == ADDIU and rs(x) == 29 and rt(x) == 29 and s16(x & 0xFFFF) < 0:
            return k
    return None

def callers(words, fi):
    target = 0x0C000000 | ((A(fi) >> 2) & 0x3FFFFFF)
    return [i for i, w in enumerate(words) if w == target]

def sets_a3(x):
    """Does instruction x write register a3 (7)?"""
    o = op(x)
    if o == 0 and ((x >> 11) & 31) == 7 and (x & 0x3F) not in (0x08, 0x09): return True  # SPECIAL rd
    if o in (0x08, 0x09, 0x0A, 0x0B, 0x0C, 0x0D, 0x0E, 0x0F, 0x20, 0x21, 0x23, 0x24, 0x25) and rt(x) == 7: return True
    if o == 0x11 and rs(x) == 0x00 and rt(x) == 7: return True  # mfc1 a3
    return False

def call_sites(words):
    dbl = struct.pack('>d', 3.1415926 / 180.0)
    ram = struct.pack('>%dI' % len(words), *words)
    found = []
    i = ram.find(dbl)
    while i >= 0:
        for r in refs_to(words, 0x80000000 + i, ops=(LDC1,)):
            fs = func_start(words, r)
            if fs is not None: found.append(fs)
        i = ram.find(dbl, i + 1)
    out = []
    for fF in sorted(set(found)):
        sites = callers(words, fF)
        wrappers = []
        for s in sites:
            w = func_start(words, s)
            # guPerspective: short, calls guPerspectiveF and then guMtxF2L
            if w is not None and s - w < 40: wrappers.append(w)
        for fn in [fF] + sorted(set(wrappers)):
            for s in callers(words, fn):
                if fn == fF and func_start(words, s) in wrappers: continue
                # delay slot first, then backwards
                k = None
                if sets_a3(words[s + 1]): k = s + 1
                else:
                    for j in range(s - 1, max(s - 30, 0), -1):
                        if sets_a3(words[j]): k = j; break
                        if op(words[j]) in (0x02, 0x03) or (op(words[j]) == 0 and (words[j] & 0x3F) == 0x08): break
                if k is None: continue
                out.append({'kind': 'call', 'func': '%08X' % A(fn), 'site': '%08X' % A(s), 'addr': '%08X' % A(k),
                            'was': '%08X' % words[k], 'codes': [gs(A(k), 0x3C07), gs(A(k) + 2, 0x3FE3)]})
    return out

def data_imm(words):
    out = []
    for i, w in enumerate(words):
        if 0x3FA00000 <= w <= 0x3FB47AE1:
            a = A(i); r = refs_to(words, a, ops=(LW, LWC1))
            if r:
                nw = w32(f32(w) * 4 / 3)
                out.append({'kind': 'data', 'addr': '%08X' % a, 'value': round(f32(w), 6), 'loads': len(r),
                            'codes': [gs(a, nw >> 16), gs(a + 2, nw)]})
    for i, w in enumerate(words):
        if op(w) != LUI or not (0x3FA0 <= (w & 0xFFFF) <= 0x3FB4): continue
        hi = w & 0xFFFF; r = rt(w); lo = None
        for j in range(1, 7):
            if i + j >= len(words): break
            x = words[i + j]
            if op(x) in (ORI, ADDIU) and rs(x) == r and rt(x) == r: lo = (i + j, x); break
        v = hi << 16
        if lo: v += (lo[1] & 0xFFFF) if op(lo[1]) == ORI else s16(lo[1] & 0xFFFF)
        nv = w32(f32(v) * 4 / 3); nhi, nlo = nv >> 16, nv & 0xFFFF
        codes = [gs(A(i) + 2, nhi)]
        if lo:
            if op(lo[1]) == ADDIU and nlo & 0x8000: codes = [gs(A(i) + 2, nhi + 1)]
            codes.append(gs(A(lo[0]) + 2, nlo))
        out.append({'kind': 'imm', 'addr': '%08X' % A(i), 'value': round(f32(v), 6), 'codes': codes})
    return out

CAVE = 0x800003A0
SWC1, MULS, DIVS = 0x39, 0x02, 0x03

def _fpu_s(x, funct):
    """cop1 .s op (mul.s/div.s) and its fd."""
    return op(x) == 0x11 and rs(x) == 0x10 and (x & 0x3F) == funct

def _branch(x):
    o = op(x)
    return o in (0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x14, 0x15, 0x16, 0x17) or         (o == 0 and (x & 0x3F) in (0x08, 0x09)) or (o == 0x11 and rs(x) == 0x08)

def _fregs(x):
    """Float registers an instruction names (cop1 arith, mtc1/mfc1, lwc1/swc1/ldc1/sdc1)."""
    o = op(x)
    if o == 0x11:
        if rs(x) in (0x00, 0x04, 0x02, 0x06): return {(x >> 11) & 31}
        return {(x >> 16) & 31, (x >> 11) & 31, (x >> 6) & 31}
    if o in (0x31, 0x35, 0x39, 0x3D): return {rt(x)}
    return set()

def _writes_gpr(x, r):
    o = op(x)
    if o == 0: return ((x >> 11) & 31) == r
    if o in (0x08, 0x09, 0x0A, 0x0B, 0x0C, 0x0D, 0x0E, 0x0F, 0x20, 0x21, 0x23, 0x24, 0x25): return rt(x) == r
    if o == 0x11 and rs(x) == 0x00: return rt(x) == r
    return False

def _dead(words, k, r):
    """Is float register r (and its odd half) written before it is read, from words[k] on (straight line, 30 max)?"""
    for j in range(k, min(k + 30, len(words))):
        x = words[j]
        if _branch(x): return False
        o = op(x)
        if o == 0x31 and rt(x) == r: return True  # lwc1
        if o == 0x11 and rs(x) == 0x04 and ((x >> 11) & 31) == r: return True  # mtc1
        if o == 0x11 and rs(x) in (0x10, 0x11, 0x14):
            srcs = {(x >> 16) & 31, (x >> 11) & 31}
            if r in srcs or r + 1 in srcs and rs(x) == 0x11: return False
            if ((x >> 6) & 31) == r and rs(x) == 0x10: return True
            continue
        if r in _fregs(x) or r + 1 in _fregs(x): return False
    return False

def proj_hooks(words, skip=()):
    out = []
    n = len(words)
    for k in range(8, n - 16):
        x = words[k]
        if op(x) != SWC1 or (x & 0xFFFF) > 0x7FFF or (x & 3): continue
        fd, rb, off = rt(x), rs(x), x & 0xFFFF
        if rb in (0, 26, 27, 29) or _branch(words[k - 1]): continue
        if not any(_fpu_s(words[j], f) and ((words[j] >> 6) & 31) == fd for j in range(k - 6, k) for f in (MULS, DIVS)): continue
        ok = False
        for j in range(k + 1, k + 17):  # [1][1] after
            y = words[j]
            if _branch(y) or _writes_gpr(y, rb): break
            if op(y) == SWC1 and rs(y) == rb and (y & 0xFFFF) == off + 0x14: ok = True; break
        for j in range(k - 1, k - 17, -1):  # or before
            if ok: break
            y = words[j]
            if _branch(y) or _writes_gpr(y, rb): break
            if op(y) == SWC1 and rs(y) == rb and (y & 0xFFFF) == off + 0x14: ok = True
        if not ok: continue
        # and the perspective part of the matrix nearby: stores to X+0x28 ([2][2]) and X+0x38 ([3][2]) on the same base
        near = {(words[j] & 0xFFFF) - off for j in range(max(k - 48, 0), min(k + 48, n))
                if op(words[j]) in (SWC1, 0x2B) and rs(words[j]) == rb}
        if not {0x28, 0x38} <= near: continue
        ds = words[k + 1]
        if _branch(ds) or fd in _fregs(ds) and op(ds) != SWC1 or _writes_gpr(ds, rb) or _writes_gpr(ds, 27): continue
        if any(lo <= A(k) < hi for lo, hi in skip): continue
        used = set()
        for j in range(max(k - 40, 0), min(k + 40, n)): used |= _fregs(words[j])
        # caller-saved only (f20-f30 belong to the caller); one the code names nearby is fine if, from k+2 on, it is
        # written before it is read (dead at the hook)
        ft = next((r for r in (4, 6, 8, 10, 16, 18, 2) if r not in used and r != fd and r not in _fregs(ds)), None)
        if ft is None:
            ft = next((r for r in (4, 6, 8, 10, 16, 18, 2) if r != fd and r not in _fregs(ds) and _dead(words, k + 2, r)), None)
        if ft is None: continue
        cave = [0x3C1B3F40, 0x449B0000 | (ft << 11), 0,
                0x46000002 | (ft << 16) | (fd << 11) | (fd << 6),
                0x08000000 | ((A(k + 2) >> 2) & 0x3FFFFFF), 0xE4000000 | (rb << 21) | (fd << 16) | off]
        codes = []
        for m, cw in enumerate(cave):
            codes += [gs(CAVE + 4 * m, cw >> 16), gs(CAVE + 4 * m + 2, cw)]
        j = 0x08000000 | ((CAVE >> 2) & 0x3FFFFFF)
        codes += [gs(A(k), j >> 16), gs(A(k) + 2, j)]
        out.append({'kind': 'hook', 'addr': '%08X' % A(k), 'was': '%08X' % x, 'freg': fd, 'scratch': ft, 'codes': codes})
    return out

if __name__ == '__main__':
    words = load(sys.argv[1])
    c = call_sites(words) + data_imm(words) + proj_hooks(words)
    print('%d call, %d data, %d imm, %d hook' % tuple(sum(x['kind'] == k for x in c) for k in ('call', 'data', 'imm', 'hook')))
    for x in c:
        if x['kind'] == 'call' or (x['kind'] == 'data' and abs(x['value'] - 4 / 3) < 0.03): print('  ', x)
    if len(sys.argv) > 2: json.dump(c, open(sys.argv[2], 'w'), indent=1)
