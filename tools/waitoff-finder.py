"""Wait-off finder (2026-12-08). waitoff-finder.py <state.raw | rom.zip> [more...]
The fourth 60 fps finder, for games that wait for two refreshes by asking twice. Mario Kart 64's code has this shape:
its main loop calls osRecvMesg(queue, &msg, OS_MESG_BLOCK) on the retrace queue, swaps the screen, then calls it
again on the same queue before drawing the next frame, so each frame takes two refreshes. The code turns the second
wait into a non-blocking one (OS_MESG_NOBLOCK): MK64 (Europe) 80000FC3 0000 changes addiu a2,zero,1 to 0.
A blocking wait alone is in every game, so this looks only for the double: in RDRAM (code from 0x80000400 to
0x80400000), two or three calls to the same function with a2 = 1 and the same first argument (a lui-built address)
within 48 words of each other, in one function (no jr ra between them). Data loads wait four or more times in a row,
or on a queue held in a register, so those are left out. MK64's waits sit in a function the game calls once a frame,
so no loop is required. Run 2026-12-08 over 1,220 ROMs and their newest states: 802 leads in 295 games.
Every wait after the first is a lead: its addiu a2,zero,1 is set to 0, guarded by the instruction's upper half (D1)
like pacing-finder.py. Games whose game logic counts frames (MK64's other line, a step of 2 set to 1) may run too
fast with it. Every candidate is a lead, not a code: it may do nothing, double the game speed or hang."""
import importlib.util, os, struct, sys

_spec = importlib.util.spec_from_file_location('pf', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pacing-finder.py'))
pf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pf)
s16, rt, rs = pf.s16, pf.rt, pf.rs
A2_1 = 0x24060001  # addiu a2,zero,1
GAP = 48

def scan(ram, lo=0x400, hi=0x400000):
    """[(address of the addiu a2 to clear, first wait's address, call target, queue)]"""
    W = struct.unpack('>%dI' % ((hi - lo) // 4), ram[lo:hi])
    n = len(W)
    A = lambda i: 0x80000000 | (lo + 4 * i)

    def first_arg(j, stop):
        """What a0 holds at the jal at j: ('addr', x) from lui/addiu/ori, ('reg', r) from a move, else None."""
        lo16, reg = None, None
        for k in range(j + 1, max(stop, j - 10), -1):  # the delay slot, then upwards
            v = W[k]
            op = v >> 26
            if k < j and (op in (0x02, 0x03, 0x04, 0x05, 0x14, 0x15, 0x06, 0x07) or (op == 0 and (v & 63) in (8, 9))):
                return None
            if op == 0 and (v >> 11) & 31 == 4:
                if (v & 63) in (0x21, 0x25) and rt(v) == 0 and lo16 is None:
                    return ('reg', rs(v))  # move a0,r
                return None
            if op != 0 and rt(v) == 4 and op not in pf.STORES:
                if op in (0x09, 0x0D) and rs(v) == 4 and lo16 is None:
                    lo16 = (op, v & 0xFFFF)
                    continue
                if op == 0x0F:
                    hi16 = (v & 0xFFFF) << 16
                    if lo16 is None:
                        return ('addr', hi16)
                    return ('addr', (hi16 + s16(lo16[1])) & 0xFFFFFFFF if lo16[0] == 0x09 else hi16 | lo16[1])
                return None
        return None

    calls = []  # (index of the addiu a2, index of the jal, target, queue)
    for j in range(n):
        v = W[j]
        if v >> 26 != 0x03:
            continue
        a2 = next((k for k in (j + 1, j - 1, j - 2, j - 3) if 0 <= k < n and W[k] == A2_1), None)
        if a2 is None or any(W[k] >> 26 in (0x02, 0x03) for k in range(a2 + 1, j)):
            continue
        q = first_arg(j, j - 12)
        if q is not None:
            calls.append((a2, j, v & 0x3FFFFFF, q))

    leads, done = [], set()
    for x, (a2, j, tgt, q) in enumerate(calls):
        if a2 in done:
            continue
        group = [(a2, j)]
        for a2b, jb, tgtb, qb in calls[x + 1:]:
            if jb - group[-1][1] > GAP:
                break
            if tgtb == tgt and qb == q:
                group.append((a2b, jb))
        if any(W[k] == 0x03E00008 for k in range(group[0][1], group[-1][1])):
            continue
        for a2b, jb in group:
            done.add(a2b)
        # a double or triple wait on a global queue; data loads wait on a queue in a register, or 4+ times in a row
        if not 2 <= len(group) <= 3 or q[0] != 'addr':
            continue
        for a2b, jb in group[1:]:
            leads.append((A(a2b), A(group[0][1]), 0x80000000 | (tgt << 2), q))
    return leads

def code(ram, addr):
    """Guarded GameShark lines: D1 on the instruction's upper half, then its low byte set to 0 (NOBLOCK)."""
    w = addr & 0x7FFFFC
    return 'D1%06X %04X' % (w, pf.u32(ram, w) >> 16), '80%06X 0000' % ((addr & 0xFFFFFF) + 3)

def report(path):
    ram = pf.load_rom(path) if path.lower().endswith('.zip') else pf.load_state(path)
    leads = scan(ram)
    print('== %s  leads %d' % (path, len(leads)))
    for addr, first, tgt, q in leads:
        guard, write = code(ram, addr)
        qs = ('queue %08X' % q[1]) if q[0] == 'addr' else ('queue in r%d' % q[1])
        print('  wait  %s  %s   # first wait at %08X, calls %08X, %s' % (guard, write, first, tgt, qs))
    if not leads:
        print('  no double wait found')

if __name__ == '__main__':
    for p in sys.argv[1:]:
        report(p)
