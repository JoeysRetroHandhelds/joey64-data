"""Pacing finder (2026-11-29). pacing-finder.py <state.raw | rom.zip> [more...]
The second 60 fps finder, for games fps-finder.py can't help: their retraceCount is already 1, so they get a frame
message on every refresh and decide in their own code how many refreshes one game frame takes. The known codes for
such games change one of two code shapes, and this looks for both in RDRAM (code from 0x80000400 to 0x80400000):
  gate   a global counter is loaded, then sltiu/slti r,r,N (N = 2..4) and a branch on the result; the counter is
         bumped by 1 inside a main loop (a backward j or b) that also holds the compare. Gex 64 (8003B8FB), Gex 3.
  clamp  elapsed time turned into frames (a subtraction, then a multiply or divide whose mfhi/mflo is read just
         before) is compared with N, and after the branch addiu r,zero,N sets the minimum frame step. Turok 1-3.
A lead sets each N to 1. Every line is guarded by the instruction's upper half (D1), which the code does not change,
so the write is skipped while other code (another overlay) sits at that address.
A ROM argument maps its first 1 MB of boot code at the entry point (code loaded later is missing). Every candidate is
a lead, not a code: it may do nothing, double the game speed or hang, so each must be play-tested before it goes into
joey64/. The leads from the 2026-11-29 run are in docs/fps60-staging.txt (docs/fps60-research.md section 5b)."""
import struct, sys, zipfile

def u32(b, a): return struct.unpack_from('>I', b, a)[0]

def load_state(path):
    st = open(path, 'rb').read()
    assert st[:8] == b'M64+SAVE', path
    b = st[0x1BC:0x1BC + 0x800000]
    return b''.join(b[i:i + 4][::-1] for i in range(0, len(b), 4))  # big-endian RDRAM

def load_rom(path):
    z = zipfile.ZipFile(path)
    n = [i for i in z.namelist() if not i.endswith('/')][0]
    b = bytearray(z.read(n))
    if b[:4] == b'\x37\x80\x40\x12':
        b[0::2], b[1::2] = b[1::2], b[0::2]
    elif b[:4] == b'\x40\x12\x37\x80':
        for i in range(0, len(b) - 3, 4):
            b[i:i + 4] = b[i:i + 4][::-1]
    e = u32(b, 8) & 0x7FFFFF
    ram = bytearray(0x800000)
    img = b[0x1000:0x1000 + min(0x100000, 0x800000 - e)]
    ram[e:e + len(img)] = img
    return bytes(ram)

LOADS = {0x20, 0x24, 0x21, 0x25, 0x23}  # lb lbu lh lhu lw
STORES = {0x28, 0x29, 0x2B}             # sb sh sw

def s16(x): return x - 0x10000 if x & 0x8000 else x
def rt(w): return (w >> 16) & 31
def rs(w): return (w >> 21) & 31
def bump(w, r): return w >> 26 == 0x09 and rt(w) == r and rs(w) == r and (w & 0xFFFF) == 1  # addiu r,r,1

def scan(ram, lo=0x400, hi=0x400000):
    """[(kind, byte address, N, compare address or counter)]"""
    W = struct.unpack('>%dI' % ((hi - lo) // 4), ram[lo:hi])
    n = len(W)
    A = lambda i: 0x80000000 | (lo + 4 * i)

    def gload(i):
        """Global address read by a load at i whose base is a lui in the 3 words above, else None."""
        w = W[i]
        if w >> 26 not in LOADS:
            return None
        for j in range(i - 1, max(-1, i - 4), -1):
            v = W[j]
            if v >> 26 == 0x0F and rt(v) == rs(w):
                g = (((v & 0xFFFF) << 16) + s16(w & 0xFFFF)) & 0xFFFFFFFF
                return g if 0x80000400 <= g < 0x80800000 else None
        return None

    # counters: lw r,G ; addiu r,r,1 ; sw r,G
    counters = set()
    for i in range(n):
        g = gload(i)
        if g is None:
            continue
        r = rt(W[i])
        for k in range(i + 1, min(n, i + 4)):
            if bump(W[k], r):
                if any(W[m] >> 26 in STORES and rt(W[m]) == r and (W[m] & 0xFFFF) == (W[i] & 0xFFFF)
                       for m in range(k + 1, min(n, k + 4))):
                    counters.add(g)
                break

    # main loops: a j to at most 400 words back, or b (beq zero,zero) back
    loops = []
    for k in range(n):
        v = W[k]
        if v >> 26 == 0x02:
            t = ((v & 0x3FFFFFF) << 2) - lo
            t //= 4
            if 0 <= k - t <= 400:
                loops.append((t, k))
        elif v >> 26 == 0x04 and rs(v) == 0 and rt(v) == 0 and -400 <= s16(v & 0xFFFF) < 0:
            loops.append((k + 1 + s16(v & 0xFFFF), k))

    def in_loop(g, i):
        """The counter is bumped inside a main loop that also holds the compare at i."""
        for t, k in loops:
            if t <= i <= k:
                for m in range(t, k + 2):
                    if gload(m) == g and any(bump(W[q], rt(W[m])) for q in range(m + 1, min(n, m + 4))):
                        return True
        return False

    leads = []
    for i in range(n):
        w = W[i]
        if w >> 26 not in (0x0A, 0x0B):  # slti sltiu
            continue
        N = w & 0xFFFF
        if not 2 <= N <= 4:
            continue
        br = [k for k in range(i + 1, min(n, i + 5))
              if W[k] >> 26 in (0x04, 0x05, 0x14, 0x15) and rt(w) in (rs(W[k]), rt(W[k]))]
        if not br:
            continue
        b = br[0]
        before = W[max(0, i - 16):i]
        timed = (any(v >> 26 == 0 and (v & 63) in (0x10, 0x12) for v in W[max(0, i - 6):i])     # mfhi mflo
                 and any(v >> 26 == 0 and (v & 63) in (0x21, 0x23) for v in before)              # addu subu
                 and any(v >> 26 == 0 and (v & 63) in (0x18, 0x19, 0x1A, 0x1B) for v in before))  # mult div
        if timed:
            for k in range(b + 1, min(n, b + 5)):
                v = W[k]
                if v >> 26 == 0x09 and rs(v) == 0 and (v & 0xFFFF) == N:
                    leads.append(('clamp', A(k) + 3, N, A(i)))
        for j in range(i - 1, max(-1, i - 4), -1):
            g = gload(j)
            if g is not None and rt(W[j]) == rs(w):
                if g in counters and in_loop(g, i):
                    leads.append(('gate', A(i) + 3, N, g))
                break
    return leads

def code(ram, addr):
    """Guarded GameShark lines: D1 on the instruction's upper half, then the byte set to 1."""
    w = addr & 0x7FFFFC
    return 'D1%06X %04X' % (w, u32(ram, w) >> 16), '80%06X 0001' % (addr & 0xFFFFFF)

def report(path):
    ram = load_rom(path) if path.lower().endswith('.zip') else load_state(path)
    leads = scan(ram)
    print('== %s  leads %d' % (path, len(leads)))
    for kind, addr, N, at in leads:
        guard, write = code(ram, addr)
        print('  %-5s %s  %s   # N=%d, %s' % (kind, guard, write, N,
                                             ('counter %08X' if kind == 'gate' else 'compare at %08X') % at))
    if not leads:
        print('  no frame-step gate or clamp found')

if __name__ == '__main__':
    for p in sys.argv[1:]:
        report(p)
