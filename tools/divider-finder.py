"""Retrace divider finder (2026-11-29). divider-finder.py <state.raw | rom.zip> [more...]
The third 60 fps finder, for games that count retraces themselves in a loop that wakes on every refresh, and send
their frame message only every N-th time. The known code with this shape is Forsaken 64 (USA) 800233C3 0001: its
loop does s3 += 1, then lw v0,0x800233C0 (holding 2) and sltu v0,s3,v0, and sends the frame message when s3 reaches
it. This looks for that shape in RDRAM (code from 0x80000400 to 0x80400000):
  a register counter bumped by 1 (addiu s,s,1), then within 8 words a compare of it with a limit and a branch on the
  result, a reset of the counter to 0 just after, all inside a loop (a backward j or branch, at most 200 words) that also makes a blocking call
  (a jal with a2 = 1, as osRecvMesg(queue, &msg, OS_MESG_BLOCK)).
  word   the limit is a global (lui-built address) whose value now is 2..4: hold it at 1.
  field  the limit is a struct field read through a pointer, the counter a global loaded just before the bump
         (Armorines' shape: 80115C38 + 1 compared with +0x124 of a struct from a table); its address is worked
         out from this state's RAM, and a value now of 2..4 is held at 1. It is the struct in use when the state
         was saved, so other structs of the same kind (Armorines' code also sets two more) are not found.
  imm    the limit is an immediate, sltiu/slti d,s,N with N = 2..4: set it to 1 (guarded by D1 like pacing-finder.py).
A global counter compared with an immediate is pacing-finder.py's "gate" and is not repeated here. Message-call codes (Mario Kart 64's OS_MESG_BLOCK -> NOBLOCK) are not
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

    def value(reg, at, depth):
        """The value reg holds just before word `at`, from the straight-line code above and this RAM (lui, addiu,
        ori, addu, sll and loads), or None."""
        if reg == 0:
            return 0
        if depth <= 0:
            return None
        for j in range(at - 1, max(-1, at - 16), -1):
            v = W[j]
            op, f = v >> 26, v & 63
            if (op in (0x02, 0x03)) or (op == 0 and f in (8, 9)) or op in (0x04, 0x05, 0x14, 0x15, 0x06, 0x07):
                return None  # a jump or branch: not straight-line
            if op == 0 and (v >> 11) & 31 == reg:
                if f == 0x21:
                    x, y = value(rs(v), j, depth - 1), value(rt(v), j, depth - 1)
                    return None if x is None or y is None else (x + y) & 0xFFFFFFFF
                if f == 0x00:
                    x = value(rt(v), j, depth - 1)
                    return None if x is None else (x << ((v >> 6) & 31)) & 0xFFFFFFFF
                return None
            if op != 0 and rt(v) == reg and op not in (0x28, 0x29, 0x2B):
                if op == 0x0F:
                    return (v & 0xFFFF) << 16
                if op in (0x09, 0x0D):
                    x = value(rs(v), j, depth - 1)
                    if x is None:
                        return None
                    return (x + s16(v & 0xFFFF)) & 0xFFFFFFFF if op == 0x09 else x | (v & 0xFFFF)
                if op in LOADS:
                    b = value(rs(v), j, depth - 1)
                    if b is None:
                        return None
                    a = ((b + s16(v & 0xFFFF)) & 0xFFFFFFFF) - 0x80000000
                    sz = SIZE[op]
                    if not 0 <= a <= len(ram) - sz or a % sz:
                        return None
                    x = int.from_bytes(ram[a:a + sz], 'big')
                    loads.append((a, sz, x))
                    return x
                return None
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

    loads = []  # (RAM offset, size, value) of each load value() read, for field leads' sibling structs

    def siblings(base, fa):
        """The same field in the struct's siblings: base came from a pointer table (a word load that gave base);
        every neighbouring entry that is also a RAM pointer gives a sibling, up to 16 each way."""
        t = next((a for a, sz, x in reversed(loads) if sz == 4 and x == base), None)
        if t is None:
            return []
        out = []
        for step in (-4, 4):
            a = t + step
            while 0 <= a <= len(ram) - 4 and abs(a - t) <= 64:
                p = int.from_bytes(ram[a:a + 4], 'big')
                if not 0x80000400 <= p < 0x80800000:
                    break
                out.append((p + fa - base) & 0xFFFFFFFF)
                a += step
        return out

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
                kind = 'word'
                if lim is None:
                    # field: the limit is read through a pointer; work its address out from this state's RAM,
                    # and the counter must be a global loaded just before the bump (Armorines' shape)
                    j = next((j for j in range(c - 1, max(i - 6, c - 7), -1) if W[j] >> 26 in LOADS and rt(W[j]) == r), None)
                    src = next((q for q in range(i - 1, max(-1, i - 4), -1) if W[q] >> 26 in LOADS and rt(W[q]) == s), None)
                    if j is None or src is None or gload(src) is None or gload(j) is not None:
                        continue
                    loads.clear()
                    base = value(rs(W[j]), j, 12)
                    if base is None:
                        continue
                    fa = (base + s16(W[j] & 0xFFFF)) & 0xFFFFFFFF
                    if not 0x80000400 <= fa < 0x80800000:
                        continue
                    lim, kind = (fa, SIZE[W[j] >> 26]), 'field'
                    sib = siblings(base, fa)
            elif op in (0x0A, 0x0B) and rs(v) == s and 2 <= (v & 0xFFFF) <= 4:
                d, lim, kind = rt(v), None, 'imm'
            else:
                if (op == 0x09 or op in LOADS) and rt(v) == s:
                    break  # counter overwritten
                continue
            if not any(W[b] >> 26 in (0x04, 0x05, 0x14, 0x15) and d in (rs(W[b]), rt(W[b])) for b in range(c + 1, min(n, c + 3))):
                continue
            if kind == 'field':
                g, sz = lim
                a = g & 0x7FFFFF
                now = int.from_bytes(ram[a:a + sz], 'big')
                if 2 <= now <= 4 and (g, 'field') not in seen:
                    seen.add((g, 'field'))
                    leads.append(('field', g + sz - 1, now, A(c)))
                    # sibling structs (not in use in this state): their copy of the field, if it holds 2..4 too
                    for q in sib:
                        b = q & 0x7FFFFF
                        if b <= len(ram) - sz and 2 <= int.from_bytes(ram[b:b + sz], 'big') <= 4 and (q, 'field') not in seen:
                            seen.add((q, 'field'))
                            leads.append(('field', q + sz - 1, int.from_bytes(ram[b:b + sz], 'big'), A(c)))
                break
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
    if kind in ('word', 'field'):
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
