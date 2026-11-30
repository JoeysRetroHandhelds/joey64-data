"""Retrace divider finder (2026-11-29). divider-finder.py <state.raw | rom.zip> [more...]
The third 60 fps finder, for games that count retraces themselves in a loop that wakes on every refresh, and send
their frame message only every N-th time. The known code with this shape is Forsaken 64 (USA) 800233C3 0001: its
loop does s3 += 1, then lw v0,0x800233C0 (holding 2) and sltu v0,s3,v0, and sends the frame message when s3 reaches
it. This looks for that shape in RDRAM (code from 0x80000400 to 0x80400000):
  a register counter bumped by 1 (addiu s,s,1), then within 8 words a compare of it with a limit and a branch on the
  result, a reset of the counter to 0 just after, all inside a loop (a backward j or branch, at most 200 words) that also makes a blocking call
  (a jal with a2 = 1, as osRecvMesg(queue, &msg, OS_MESG_BLOCK)).
  word   the limit is a global (lui-built address) whose value now is 2..4: hold it at 1.
  imm    the limit is an immediate, sltiu/slti d,s,N with N = 2..4: set it to 1 (guarded by D1 like pacing-finder.py).
A global counter compared with an immediate is pacing-finder.py's "gate" and is not repeated here. Struct fields
read through a pointer (Armorines' 800F8697) and message-call codes (Mario Kart 64's OS_MESG_BLOCK -> NOBLOCK) are not
found. Every candidate is a lead, not a code: it may do nothing, double the game speed or hang."""
import importlib.util, os, struct, sys

_spec = importlib.util.spec_from_file_location('pf', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pacing-finder.py'))
pf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pf)
u32, s16, rt, rs, LOADS = pf.u32, pf.s16, pf.rt, pf.rs, pf.LOADS
SIZE = {0x20: 1, 0x24: 1, 0x21: 2, 0x25: 2, 0x23: 4}

def scan(ram, lo=0x400, hi=0x400000):
    """[(kind, address to write, value now, compare address)]"""
    W = struct.unpack('>%dI' % ((hi - lo) // 4), ram[lo:hi])
    n = len(W)
    A = lambda i: 0x80000000 | (lo + 4 * i)

    def gload(i):
        w = W[i]
        if w >> 26 not in LOADS:
            return None
        for j in range(i - 1, max(-1, i - 4), -1):
            v = W[j]
            if v >> 26 == 0x0F and rt(v) == rs(w):
                g = (((v & 0xFFFF) << 16) + s16(w & 0xFFFF)) & 0xFFFFFFFF
                return g if 0x80000400 <= g < 0x80800000 else None
        return None

    blocking = [i for i in range(n) if W[i] >> 26 == 0x03 and 0x24060001 in W[max(0, i - 3):i + 2]]
    loops = []
    for k in range(n):
        v = W[k]
        if v >> 26 == 0x02:
            t = (((v & 0x3FFFFFF) << 2) - lo) // 4
            if 0 <= k - t <= 200:
                loops.append((t, k))
        elif v >> 26 in (0x04, 0x05, 0x14, 0x15) and -200 <= s16(v & 0xFFFF) < 0:
            loops.append((k + 1 + s16(v & 0xFFFF), k))
    import bisect

    def woken(i):
        for t, k in loops:
            if t <= i <= k:
                p = bisect.bisect_left(blocking, t)
                if p < len(blocking) and blocking[p] <= k + 1:
                    return True
        return False

    leads, seen = [], set()
    for i in range(n):
        w = W[i]
        if w >> 26 != 0x09 or (w & 0xFFFF) != 1:
            continue
        s = rt(w)
        if s == 0 or rs(w) != s or s in (29, 31):  # not sp / ra
            continue
        for c in range(i + 1, min(n, i + 9)):
            v = W[c]
            op = v >> 26
            if op == 0 and (v & 63) in (0x2A, 0x2B) and rs(v) == s:  # slt/sltu d,s,r
                d, r = (v >> 11) & 31, rt(v)
                lim = None
                for j in range(c - 1, max(i, c - 5), -1):
                    if W[j] >> 26 in LOADS and rt(W[j]) == r:
                        g = gload(j)
                        if g is not None:
                            lim = (g, SIZE[W[j] >> 26])
                        break
                if lim is None:
                    continue
                kind = 'word'
            elif op in (0x0A, 0x0B) and rs(v) == s and 2 <= (v & 0xFFFF) <= 4:
                d, lim, kind = rt(v), None, 'imm'
            else:
                if (op == 0x09 or op in LOADS) and rt(v) == s:
                    break  # counter overwritten
                continue
            if not any(W[b] >> 26 in (0x04, 0x05, 0x14, 0x15) and d in (rs(W[b]), rt(W[b])) for b in range(c + 1, min(n, c + 3))):
                continue
            # the divider resets its counter when it fires (addu/or s,zero,zero or addiu s,zero,0 just after)
            if not any((W[q] >> 26 == 0 and (W[q] & 63) in (0x21, 0x25) and (W[q] >> 11) & 31 == s
                        and rs(W[q]) == 0 and rt(W[q]) == 0) or W[q] == (0x24000000 | (s << 16))
                       for q in range(c + 1, min(n, c + 10))):
                continue
            if not woken(i):
                continue
            if kind == 'word':
                g, sz = lim
                a = g & 0x7FFFFF
                now = int.from_bytes(ram[a:a + sz], 'big')
                if 2 <= now <= 4 and (g, 'word') not in seen:
                    seen.add((g, 'word'))
                    leads.append(('word', g + sz - 1, now, A(c)))
            elif (A(c), 'imm') not in seen:
                seen.add((A(c), 'imm'))
                leads.append(('imm', A(c) + 3, v & 0xFFFF, A(c)))
            break
    return leads

def code(ram, kind, addr):
    if kind == 'word':
        return ('80%06X 0001' % (addr & 0xFFFFFF),)
    return pf.code(ram, addr)

def report(path):
    ram = pf.load_rom(path) if path.lower().endswith('.zip') else pf.load_state(path)
    leads = scan(ram)
    print('== %s  leads %d' % (path, len(leads)))
    for kind, addr, N, at in leads:
        print('  %-4s %s   # now %d, compare at %08X' % (kind, '  '.join(code(ram, kind, addr)), N, at))
    if not leads:
        print('  no retrace divider found')

if __name__ == '__main__':
    for p in sys.argv[1:]:
        report(p)
