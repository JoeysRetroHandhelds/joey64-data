"""HUD texture-rectangle squeeze, pass 1. hud-texrect.py <state.raw> [cave address]
Widescreen codes widen the 3D view, and the frontend stretches the 4:3 frame to 16:9, so 2D the game draws comes out
1.33x wide. Most HUDs and text are texture rectangles (G_TEXRECT) written inline into each frame's display list, so
instead of patching every place that writes one, this hooks libultra's osSpTaskLoad (found by the task DMA to
SP_IMEM_START - 0x40) and, for a graphics task, walks the display list it is about to run:
  - follows G_DL calls/branches into RDRAM (segment 0 / KSEG0 addresses only: segmented ones are mostly static data),
    with a 16-deep return stack and a 30000-command cap;
  - for every G_TEXRECT whose dsdx is not 4.0 (copy mode can't be scaled by numbers) and that is narrower than 300 px
    (backgrounds and fills stay; 600 px in a 640-wide frame, and in copy mode a rect whose row of tiles spans that
    much stays too), maps x about the centre: x' = C + (x - C) * 3/4 (C = 160 px, 320 for 640-wide games),
    scales dsdx by 4/3, and sets bit 31 of the rectangle's second word as a done mark (the RDP ignores it), so a
    display list kept from frame to frame is squeezed once.
The routine (a cave of about 80 words) goes in RAM that is zero in the state (default: the top of the 8 MB, so the game
needs the Expansion Pak region it doesn't use). Output: GameShark codes (81 writes) for the cave and the hook.
Microcode family comes from the state: F3D (G_DL 0x06, G_ENDDL 0xB8, texrect E4 B4 B3 or E4 B3 B2) or F3DEX2 (0xDE, 0xDF,
E4 E1 F1)."""
import struct, sys, collections

def load(state):
    st = open(state, 'rb').read(); b = st[0x1BC:0x1BC + 0x800000]
    ram = b''.join(b[i:i + 4][::-1] for i in range(0, len(b), 4))
    return struct.unpack('>%dI' % (len(ram) // 4), ram)
op = lambda x: x >> 26; rs = lambda x: (x >> 21) & 31; rt = lambda x: (x >> 16) & 31

def find_taskload(w):
    hits = set()
    for i, x in enumerate(w):
        if op(x) in (0x0D, 0x09) and (x & 0xFFFF) == 0x0FC0:
            for k in range(i - 1, max(i - 8, 0), -1):
                y = w[k]
                if op(y) == 0x0F and rt(y) == rs(x) and (y & 0xFFFF) in (0x0400, 0xA400):
                    for s in range(i, max(i - 300, 0), -1):
                        z = w[s]
                        if op(z) == 0x09 and rs(z) == 29 and rt(z) == 29 and (z & 0x8000): hits.add(s); break
                    break
    return sorted(hits)

def family_nodl(w):
    """family() for a state with no texture rectangles (mtx='wide' only, 2026-12-08): the microcode by which G_DL
    form is commoner in RAM (F3D 0x06 / F3DEX2 0xDE, push or branch, a KSEG0 or segment address), the width from
    G_SETCIMG as family() does."""
    n = {0x06: 0, 0xDE: 0}
    for i in range(0, len(w) - 2, 2):
        a, b = w[i], w[i + 1]
        if a >> 24 in n and a & 0x00FEFFFF == 0 and (0x80000000 <= b < 0x80800000 or (b >> 24) < 16 and b & 7 == 0): n[a >> 24] += 1
    if not max(n.values()): return None
    cw = collections.Counter()
    for i in range(0, len(w) - 2, 2):
        a = w[i]
        if a >> 24 == 0xFF and (a >> 19) & 3 == 2 and (a & 0xFFF) + 1 in SCREEN_W:
            if w[i + 1] < 0x00800000 or 0x80000000 <= w[i + 1] < 0x80800000: cw[(a & 0xFFF) + 1] += 1
    width = cw.most_common(1)[0][0] if cw else 320
    return (0xDE, 0xDF, 0xF1, width * 2, collections.Counter()) if n[0xDE] > n[0x06] else (0x06, 0xB8, 0xB3, width * 2, collections.Counter())

SCREEN_W = (256, 288, 292, 320, 400, 448, 480, 512, 576, 640)
def family(w):
    """(G_DL, G_ENDDL, dsdx command byte, centre in 10.2) from the texrects left in RAM."""
    c = collections.Counter(); mx = 0
    for i in range(0, len(w) - 8, 2):
        a = w[i]
        if a >> 24 != 0xE4: continue
        pair = (w[i + 2] >> 24, w[i + 4] >> 24)
        if pair in ((0xB4, 0xB3), (0xB3, 0xB2), (0xE1, 0xF1)):
            xh, xl = (a >> 12) & 0xFFF, (w[i + 1] >> 12) & 0xFFF
            if xl <= xh: c[pair] += 1; mx = max(mx, xh)
    if not c: return None
    pair = c.most_common(1)[0][0]
    # frame width from G_SETCIMG (0xFF, width - 1 in the low 12 bits) commands: the colour image drawn into
    cw = collections.Counter()
    for i in range(0, len(w) - 2, 2):
        a = w[i]
        if a >> 24 == 0xFF and (a >> 19) & 3 == 2 and (a & 0xFFF) + 1 in SCREEN_W:
            if 0x00000000 <= w[i + 1] < 0x00800000 or 0x80000000 <= w[i + 1] < 0x80800000: cw[(a & 0xFFF) + 1] += 1
    width = cw.most_common(1)[0][0] if cw else 320
    centre = width * 2  # half the width, in 10.2
    return (0xDE, 0xDF, 0xF1, centre, c) if pair == (0xE1, 0xF1) else (0x06, 0xB8, pair[1], centre, c)

# --- a tiny MIPS assembler --------------------------------------------------------------------------------------------
R = {n: i for i, n in enumerate('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split())}
def I(o, s, t, imm): return (o << 26) | (R[s] << 21) | (R[t] << 16) | (imm & 0xFFFF)
def Rt(fn, s, t, d, sh=0): return (R[s] << 21) | (R[t] << 16) | (R[d] << 11) | (sh << 6) | fn

# --- copy mode (2026-12-07, Joey "Yes, try it"): copy-mode rectangles (dsdx 4.0: Super Mario 64's counters, most of Mario
# Kart 64's HUD) can't be scaled, so each one becomes a call to a small display list the cave writes into a ring buffer:
# 1-cycle, bilinear, no perspective, combine TEXEL0 (what copy mode shows), XLU blend (texel alpha), the rect squeezed
# (copy mode's lower-right edge is inclusive: +1 px), then the cycle type, filter, perspective, combine, render mode and
# alpha compare put back to the last values the walk saw in the game's own list (else copy / point / none / ours).
# The walk also follows segmented G_DL calls in copy mode (Mario Kart 64 switches to copy mode and back inside segment
# 0x0D lists), keeping the segment table from G_MOVEWORD as it goes. Layout from the cave start (copy mode only):
CP_STACK, CP_SEG, CP_FMUL, CP_CUR, CP_TPL, CP_DEF, CP_TAB, CP_BUF, CP_END = 0xA00, 0xA40, 0xA80, 0xAF8, 0xB00, 0xC00, 0xD00, 0x1200, 0xF700
# (code room 0xA00 since 2026-12-08: the othermode tracker and the tile check of tool faults 2 and 3 took mtx mode
# past 0x800)
# Slots kept alive (2026-12-08, tool fault 1: Paper Mario's stray "116", Smash's stray "BACK"): a game that keeps a
# display list across frames, or copies one it built earlier, still calls a ring slot after the ring has handed it to
# another rect. Each slot's last word (the end command's unused second word) holds the walk count when it was last
# handed out or met: a call into the ring renews it in place, and the ring skips slots met in the last PIN_WALKS walks.
# The walk count sits at CP_BUF - 4. The ring stops 0x100 short of the top of RDRAM (458 slots; libultra's memory-size
# probe word sits at 0x807FFFFC).
PIN_WALKS = 3
TPL_CMDS = 16; SLOT = TPL_CMDS * 8; RECT, FCR = 6, 12     # slot command indexes: the rect, the combine put back
# After the template, and like it copied from CP_DEF at each walk: the othermode words as the microcode holds them
# (H, L; a filled slot's put-back words are made from them) and the tile run the walk is in (its row's top << 12 | bottom, the last tile's right edge). Tool fault 3
# (2026-12-08): the walk used to copy only the exact macros (G_SETOTHERMODE_H shift 20 length 2 and so on), but Star
# Fox 64 sets the whole H word (shift 0, length 24), Mario Tennis the whole L word, and OoT, Conker, Turok and ISS 64
# use G_RDPSETOTHERMODE, so the walk's filter and cycle type were wrong there: Star Fox's point-sampled story text
# missed the bilinear slot (texel columns dropped, "Venom" read "Venox"), and slots put back modes the game never set.
TPL_X = 4; OM_H, OM_L, RUN_Y, RUN_E = 0x80, 0x84, 0x88, 0x8C       # offsets from CP_TPL (and from CP_DEF)
# edge (2026-12-07, Joey: "Yeah" to a HUD pinned to the screen edges): the code outgrows its room, so everything above
# moves up 0x800; CP_RA keeps the return address (the walk calls a subroutine), CP_ORT is set while a squeezed ortho
# projection is loaded, CP_BOX holds the game's boxes (count, then x0<<16|x1, y0<<16|y1 in 10.2, k in 10.2, d in 16.16).
def layout(edge):
    o = 0x800 if edge else 0
    return tuple(x + o for x in (CP_STACK, CP_SEG, CP_FMUL, CP_CUR, CP_TPL, CP_DEF, CP_TAB, CP_BUF, CP_END))
def gbi(dl):
    """Encodings for the microcode family: (G_DL, G_ENDDL, NOOP, SOH(sh, ln) w0, SOL(sh, ln) w0)."""
    if dl == 0xDE:
        return 0xDE, 0xDF, 0x00, (lambda sh, ln: 0xE3000000 | (32 - sh - ln) << 8 | (ln - 1)), (lambda sh, ln: 0xE2000000 | (32 - sh - ln) << 8 | (ln - 1))
    return 0x06, 0xB8, 0xC0, (lambda sh, ln: 0xBA000000 | sh << 8 | ln), (lambda sh, ln: 0xB9000000 | sh << 8 | ln)
FC_DECAL = (0xFCFFFFFF, 0xFFFCF279)                 # G_CC_DECALRGBA in both cycles: colour and alpha = TEXEL0
RM_XLU = 0x00504240                                 # G_RM_XLU_SURF | G_RM_XLU_SURF2, alpha compare none, z source pixel
def template(dl):
    DL, END, NOOP, SOH, SOL = gbi(dl)
    # render mode and alpha compare as two commands: one G_SETOTHERMODE_L with shift 0 / length 32 changed nothing (the
    # microcode's mask (1 << 32) - 1 wraps to 0 on the RSP), so copy mode's blender stayed and the rects came out in the
    # framebuffer's own colour: invisible (2026-12-07 hud16, MK64 LAP/TIME and SM64's lives icon gone)
    t = [(SOH(20, 2), 0), (SOH(12, 2), 0x2000), (SOH(19, 1), 0), FC_DECAL, (SOL(3, 29), RM_XLU & ~7), (SOL(0, 2), 0),
         (0, 0), (0, 0), (0, 0),                                                    # 6-8: the rect, filled per rect
         (SOH(20, 2), 0x00200000), (SOH(12, 2), 0), (SOH(19, 1), 0), FC_DECAL,     # 9-12 put back (tracked)
         (SOL(3, 29), RM_XLU & ~7), (SOL(0, 2), 0), (END << 24, 0)]                # 13-14 put back (tracked), end
    assert len(t) == TPL_CMDS
    return [x for c in t for x in c]
def build(base, entry, w0, w1, w2, dl, enddl, dscmd, centre, stack, mode='full', hook='entry', mtx=False, edge=False):
    CP_STACK, CP_SEG, CP_FMUL, CP_CUR, CP_TPL, CP_DEF, CP_TAB, CP_BUF, CP_END = layout(edge)
    CP_RA, CP_ORT, CP_BOX, CP_GEN = CP_CUR - 4, CP_CUR - 8, CP_TAB + 0x100, CP_BUF - 4
    # left alone from this width (10.2): 300 px of a 320-wide frame, 600 of a 640 one (64 Trump's and Pokemon Stadium's
    # text box bars, 480-528 px in their 640 frames, stayed wide while the box corners moved in: tool fault 2); fill
    # bars squeezed up to this height plus one (32 px of 240 lines, 64 of 480)
    WIDE = centre * 15 // 8; FILLH = centre // 5 + 1
    code, labels, fix = [], {}, []
    copy = mode == 'copy'
    if copy: mode = 'full'
    # fix B (2026-12-09): copy mode without edge boxes keeps the frame's centre, WIDE and FILLH in s0 s1 s2, set from each
    # G_SETCIMG the walk meets (Pokemon Stadium draws 320- and 640-wide images, one fixed centre squeezed its 320 menu
    # about x 320); the state's most common width is the start. s0-s2 are the caller's: kept at CP_TPL + SV and put back.
    # PARKED 2026-12-09: on the RP5 it centred Stadium and DKR right but drew a second, unsqueezed copy of Smash's
    # character select (hud42-hud44); off until that's found. Turn on: DYN = copy and not edge, tab[0xFF] = 10.
    DYN = False; SV = 0x90
    LOOK = 48       # fix C1: commands the tile rule looks ahead for a row's next tile (was 24)
    def L(name): labels[name] = len(code)
    def e(x): code.append(x)
    def br(o, s, t, lab): fix.append((len(code), lab)); e(I(o, s, t, 0))
    BEQ, BNE, BLEZ, BLTZ = 4, 5, 6, 1
    def b(lab): br(BEQ, 'zero', 'zero', lab)
    def li(r, v): e(I(0x0D, 'zero', r, v))                    # ori r, zero, v (v < 0x10000)
    def la(r, v): e(I(0x0F, 'zero', r, (v + 0x8000) >> 16 & 0xFFFF)); e(I(0x09, r, r, v & 0xFFFF))
    lw = lambda t, off, s: e(I(0x23, s, t, off)); sw = lambda t, off, s: e(I(0x2B, s, t, off))
    addiu = lambda t, s, v: e(I(0x09, s, t, v)); andi = lambda t, s, v: e(I(0x0C, s, t, v)); ori = lambda t, s, v: e(I(0x0D, s, t, v))
    lui = lambda t, v: e(I(0x0F, 'zero', t, v)); slti = lambda t, s, v: e(I(0x0A, s, t, v)); sltiu = lambda t, s, v: e(I(0x0B, s, t, v))
    srl = lambda d, t, sh: e(Rt(2, 'zero', t, d, sh)); sra = lambda d, t, sh: e(Rt(3, 'zero', t, d, sh)); sll = lambda d, t, sh: e(Rt(0, 'zero', t, d, sh))
    AND = lambda d, s, t: e(Rt(0x24, s, t, d)); OR = lambda d, s, t: e(Rt(0x25, s, t, d)); addu = lambda d, s, t: e(Rt(0x21, s, t, d)); subu = lambda d, s, t: e(Rt(0x23, s, t, d))
    mult = lambda s, t: e(Rt(0x18, s, t, 'zero')); mflo = lambda d: e(Rt(0x12, 'zero', 'zero', d))
    NOR = lambda d, s, t: e(Rt(0x27, s, t, d))
    sllv = lambda d, t, s: e(Rt(4, s, t, d)); srlv = lambda d, t, s: e(Rt(6, s, t, d)); srav = lambda d, t, s: e(Rt(7, s, t, d))
    nop = lambda: e(0)
    slt = lambda d, s_, t: e(Rt(0x2A, s_, t, d))
    wide_lt = lambda: slt('v0', 'v0', 's1') if DYN else slti('v0', 'v0', WIDE)      # v0 = v0 < WIDE
    fillh_lt = lambda: slt('v0', 'v0', 's2') if DYN else slti('v0', 'v0', FILLH)
    def bal(lab): fix.append((len(code), lab)); e(0x04110000)   # bgezal zero: links ra
    jr_ra = lambda: e(Rt(8, 'ra', 'zero', 'zero'))
    def sqx():                                                     # t2 t3 (x in 10.2) squeezed: about the centre,
        if edge:                                                   # or with edge, by the box the part sits in
            bal('boxf'); nop()
            for r in ('t2', 't3'): sll('v0', r, 1); addu(r, r, 'v0'); sra(r, r, 2); addu(r, r, 't4')
        else:
            for r in ('t2', 't3'):
                if DYN: subu(r, r, 's0'); sll('v0', r, 1); addu(r, r, 'v0'); sra(r, r, 2); addu(r, r, 's0')
                else: addiu(r, r, -centre); sll('v0', r, 1); addu(r, r, 'v0'); sra(r, r, 2); addiu(r, r, centre)
    lbu = lambda t, off, s: e(I(0x24, s, t, off)); sltu = lambda d, s, t: e(Rt(0x2B, s, t, d))
    def copy30(src, dst, tag, n=2 * TPL_CMDS - 1):                 # n words src -> dst (both advance), uses v0 v1;
        li('v1', n); L('cp' + tag)                                 # a slot's last word (its stamp) is left alone
        lw('v0', 0, src); addiu(src, src, 4); sw('v0', 0, dst); addiu('v1', 'v1', -1)
        br(BNE, 'v1', 'zero', 'cp' + tag); addiu(dst, dst, 4)
    def alloc(tag):                                                # a2 = next free ring slot, stamped (subroutine
        OR('at', 'ra', 'zero'); bal('alsub'); nop(); OR('ra', 'at', 'zero')   # 'alsub'; ra kept in at: the hook's at
    def alloc_sub():                                               # is free here). Uses v0 v1 t3. A full ring hands
        L('alsub'); li('v1', (CP_END - CP_BUF) // SLOT)            # out the next slot anyway.
        L('al0'); lw('a2', CP_CUR, 'a3'); br(BNE, 'a2', 'zero', 'al1'); nop(); la('a2', base + CP_BUF)
        L('al1'); la('t3', base + CP_END - SLOT); sltu('v0', 't3', 'a2'); br(BEQ, 'v0', 'zero', 'al2'); nop()
        la('a2', base + CP_BUF)
        L('al2'); addiu('t3', 'a2', SLOT); sw('t3', CP_CUR, 'a3')
        lw('t3', SLOT - 4, 'a2'); br(BEQ, 't3', 'zero', 'al3'); lw('v0', CP_GEN, 'a3')             # never used: free
        subu('t3', 'v0', 't3'); sltiu('t3', 't3', PIN_WALKS); br(BEQ, 't3', 'zero', 'al3'); addiu('v1', 'v1', -1)
        br(BNE, 'v1', 'zero', 'al0'); nop()
        L('al3'); lw('v0', CP_GEN, 'a3'); jr_ra(); sw('v0', SLOT - 4, 'a2')
    DLc, ENDc, NOOPc, SOH, SOL = gbi(dl)
    # entry: a0 = OSTask*. t/v/at registers are free at a function's entry (caller-saved), and so are a1-a3 and v1
    # (osSpTaskLoad takes one argument).
    # mode 'noop': straight back (tests the hook alone); 'dry': walks and decides but stores nothing (tests the walk).
    if mode == 'noop': b('out0'); nop()
    st = sw if mode == 'full' else (lambda t_, off, s: nop())
    lw('t1', 0, 'a0'); li('t2', 1); br(BNE, 't1', 't2', 'out0'); nop()
    if copy:                                                       # tracked modes start from the defaults each walk
        lui('a3', base >> 16); addiu('a1', 'a3', CP_DEF); addiu('a2', 'a3', CP_TPL); copy30('a1', 'a2', 'def', 2 * TPL_CMDS + TPL_X)
        lw('v0', CP_GEN, 'a3'); addiu('v0', 'v0', 1); sw('v0', CP_GEN, 'a3')                     # one more walk
        if edge: sw('ra', CP_RA, 'a3')
        if DYN:
            sw('s0', CP_TPL + SV, 'a3'); sw('s1', CP_TPL + SV + 4, 'a3'); sw('s2', CP_TPL + SV + 8, 'a3')
            li('s0', centre); li('s1', WIDE); li('s2', FILLH)
    lw('t0', 0x30, 'a0')                                           # data_ptr
    lui('t3', 0x007F); ori('t3', 't3', 0xFFFF); AND('t0', 't0', 't3'); lui('t3', 0x8000); OR('t0', 't0', 't3')
    la('t9', stack); li('t8', 30000)
    L('loop')
    # end of RDRAM: a list that never ends (Rayman 2 Europe's in an attract state) walked to 0x80800000
    lui('t3', 0x8080); addiu('t3', 't3', -0x20); e(Rt(0x2B, 't0', 't3', 'v0')); br(BEQ, 'v0', 'zero', 'out'); nop()  # sltu
    addiu('t8', 't8', -1); br(BLEZ, 't8', 'zero', 'out'); lw('t1', 0, 't0')
    srl('t2', 't1', 24)
    if not copy:
        li('t3', enddl); br(BEQ, 't2', 't3', 'pop'); li('t3', dl); br(BEQ, 't2', 't3', 'dl'); li('t3', 0xE4); br(BEQ, 't2', 't3', 'rect'); nop()
    else:                                                          # byte table by command: 0 = nothing to do
        addu('v0', 'a3', 't2'); lbu('v0', CP_TAB, 'v0'); br(BEQ, 'v0', 'zero', 'next'); li('t3', 1)
        br(BEQ, 'v0', 't3', 'pop'); li('t3', 2); br(BEQ, 'v0', 't3', 'dl'); li('t3', 3); br(BEQ, 'v0', 't3', 'rect'); li('t3', 4)
        br(BEQ, 'v0', 't3', 'mw'); li('t3', 6); br(BEQ, 'v0', 't3', 'fc'); li('t3', 7); br(BEQ, 'v0', 't3', 'fill'); li('t3', 9)
        br(BEQ, 'v0', 't3', 'ef')
        if DYN: li('t3', 10); br(BEQ, 'v0', 't3', 'ci')
        if mtx: li('t3', 8); br(BEQ, 'v0', 't3', 'mtx')
        nop()
        # 5: G_SETOTHERMODE_H / _L of any shift and length, merged into our copy of the word as the microcode does:
        # F3DEX2's mask is (0x80000000 >> (len - 1), arithmetic) >> (32 - shift - len), F3D's ((1 << len) - 1) << shift,
        # both shifts by register (5 bits, so F3D's length 32 wraps to an empty mask, hud16); then word & ~mask | w1
        lw('v0', 4, 't0')
        if dl == 0xDE: lui('v1', 0x8000); srav('v1', 'v1', 't1'); srl('t3', 't1', 8); srlv('v1', 'v1', 't3')
        else: li('v1', 1); sllv('v1', 'v1', 't1'); addiu('v1', 'v1', -1); srl('t3', 't1', 8); sllv('v1', 'v1', 't3')
        NOR('v1', 'v1', 'zero'); li('t3', SOH(0, 1) >> 24); br(BNE, 't2', 't3', 'om1'); addiu('t4', 'a3', CP_TPL + OM_L)
        addiu('t4', 'a3', CP_TPL + OM_H)
        L('om1'); lw('t3', 0, 't4'); AND('t3', 't3', 'v1'); OR('t3', 't3', 'v0'); b('next'); sw('t3', 0, 't4')
        L('ef'); lui('v0', 0x00FF); ori('v0', 'v0', 0xFFFF); AND('v0', 't1', 'v0'); sw('v0', CP_TPL + OM_H, 'a3')   # 9: both
        lw('v0', 4, 't0'); b('next'); sw('v0', CP_TPL + OM_L, 'a3')                                                 # words whole
        if DYN:
            # 10: G_SETCIMG, 16 or 32 bit, a screen width (SCREEN_W; others are images drawn off screen or wider than what
            # shows, Mario Tennis's 384): centre = width * 2 (10.2), WIDE = width * 15 / 4, FILLH =
            # centre / 5 + 1
            L('ci'); srl('v0', 't1', 19); andi('v0', 'v0', 3); slti('v0', 'v0', 2); br(BNE, 'v0', 'zero', 'next'); andi('v0', 't1', 0xFFF)
            addiu('v0', 'v0', 1)
            for k in SCREEN_W: li('t3', k); br(BEQ, 'v0', 't3', 'cio')
            nop(); b('next'); nop()
            L('cio')
            sll('s0', 'v0', 1); sll('s1', 'v0', 4); subu('s1', 's1', 'v0'); sra('s1', 's1', 2)
            li('t3', 0x3334); mult('s0', 't3'); mflo('s2'); sra('s2', 's2', 16); b('next'); addiu('s2', 's2', 1)
        L('fc'); lw('v0', 4, 't0'); sw('t1', CP_TPL + FCR * 8, 'a3'); b('next'); sw('v0', CP_TPL + FCR * 8 + 4, 'a3')
        L('mw')                                                    # G_MOVEWORD G_MW_SEGMENT: keep the segment table
        if dl == 0xDE: srl('v0', 't1', 16); andi('v0', 'v0', 0xFF); li('t3', 6); br(BNE, 'v0', 't3', 'next'); andi('v0', 't1', 0x3C)
        else: andi('v0', 't1', 0xFF); li('t3', 6); br(BNE, 'v0', 't3', 'next'); srl('v0', 't1', 8); andi('v0', 'v0', 0x3C)
        addu('v0', 'a3', 'v0'); lw('t3', 4, 't0'); b('next'); sw('t3', CP_SEG, 'v0')
        # 7: G_FILLRECT bars (F-Zero X's energy bar sat past its squeezed frame, 2026-12-07 hud16): under 300 px wide and
        # at most 32 px high in a 320 frame (in step with the frame's width: twice both in a 640 one), so screen clears
        # and split-screen viewports stay. Done mark: bit 31 of the second word.
        L('fill'); lw('t5', 4, 't0'); br(BLTZ, 't5', 'zero', 'next'); srl('t2', 't1', 12)
        andi('t2', 't2', 0xFFF); srl('t3', 't5', 12); andi('t3', 't3', 0xFFF); subu('v0', 't2', 't3'); wide_lt()
        br(BEQ, 'v0', 'zero', 'next'); andi('t4', 't1', 0xFFF)
        andi('v0', 't5', 0xFFF); subu('v0', 't4', 'v0'); fillh_lt(); br(BEQ, 'v0', 'zero', 'next'); nop()
        sqx()
        lui('v0', 0xFF00); ori('v0', 'v0', 0x0FFF); AND('t1', 't1', 'v0'); sll('t2', 't2', 12); OR('t1', 't1', 't2')
        AND('t5', 't5', 'v0'); sll('t3', 't3', 12); OR('t5', 't5', 't3'); lui('v0', 0x8000); OR('t5', 't5', 'v0')
        st('t1', 0, 't0'); b('next'); st('t5', 4, 't0')
        # 8: G_MTX (2026-12-07, Mario Kart 64's rank portraits and place number are triangles under a screen-space
        # ortho projection, not rects). A projection load of a y-down pixel ortho (w row 0 0 0 1, x scale 2/width,
        # y scale negative) is pointed at a copy in the ring whose x scale and x translate are 3/4: everything drawn
        # under it squeezes about the centre, as the rects do. The game's own matrix is left alone.
        if mtx:
            L('mtx')
            nx = 'mmv' if edge else 'next'
            if dl == 0xDE: andi('v0', 't1', 6); li('t3', 6); br(BNE, 'v0', 't3', nx); nop()       # projection | load
            else: srl('v0', 't1', 16); andi('v0', 'v0', 3); li('t3', 3); br(BNE, 'v0', 't3', nx); nop()
            if edge: sw('zero', CP_ORT, 'a3')
            lw('t4', 4, 't0'); srl('t5', 't4', 22); andi('t5', 't5', 0x3C); addu('t5', 'a3', 't5'); lw('t5', CP_SEG, 't5')
            lui('t3', 0x00FF); ori('t3', 't3', 0xFFFF); AND('t4', 't4', 't3'); addu('t4', 't4', 't5')
            lui('t3', 0x007F); ori('t3', 't3', 0xFFFF); AND('t4', 't4', 't3'); lui('t3', 0x8000); OR('t4', 't4', 't3')
            la('t3', base + CP_BUF); sltu('v0', 't4', 't3'); br(BNE, 'v0', 'zero', 'mtx1'); nop()
            la('t3', base + CP_END); sltu('v0', 't4', 't3'); br(BNE, 'v0', 'zero', 'fwd'); nop()     # ours: keep it
            L('mtx1')
            # ortho: m03 m13 m23 = 0 and m33 = 1 (low halves of words 1 3 5 7, fractions 9 11 13 15), m00's int half 0
            lw('v1', 28, 't4'); addiu('v1', 'v1', -1); lw('v0', 0, 't4'); srl('v0', 'v0', 16); OR('v1', 'v1', 'v0')
            for k in (1, 3, 5, 9, 11, 13, 15):
                lw('v0', 4 * k, 't4'); OR('v1', 'v1', 'v0')
            andi('v1', 'v1', 0xFFFF); br(BNE, 'v1', 'zero', 'next'); lw('v0', 8, 't4')
            if mtx == 'wide': lw('v0', 32, 't4')                    # y up or down
            else: andi('v0', 'v0', 0xFFFF); li('t3', 0xFFFF); br(BNE, 'v0', 't3', 'next'); lw('v0', 32, 't4')     # m11 < 0
            lo, hi = (0x0180, 0x01B0) if centre <= 0x280 else (0x00C0, 0x00D8)                           # 2/320, 2/640
            if mtx == 'wide': lo, hi = 0x00C0, 0x01B0                                                     # 2/640 .. 2/300
            srl('v0', 'v0', 16); slti('t3', 'v0', lo); br(BNE, 't3', 'zero', 'next'); nop()
            slti('t3', 'v0', hi + 1); br(BEQ, 't3', 'zero', 'next'); nop()
            if edge: li('v0', 1); sw('v0', CP_ORT, 'a3')
            alloc('m'); OR('t6', 'a2', 'zero'); copy30('t4', 'a2', 'mtx')
            lw('v0', 32, 't6'); srl('t2', 'v0', 16); sll('t3', 't2', 1); addu('t2', 't2', 't3'); srl('t2', 't2', 2)   # m00 * 3/4
            andi('v0', 'v0', 0xFFFF); sll('t2', 't2', 16); OR('v0', 'v0', 't2'); sw('v0', 32, 't6')
            lw('t2', 24, 't6'); lw('t3', 56, 't6'); lui('v0', 0xFFFF); AND('t5', 't2', 'v0'); srl('t7', 't3', 16); OR('t5', 't5', 't7')
            sll('t7', 't5', 1); addu('t5', 't5', 't7'); sra('t5', 't5', 2)                                # m30 * 3/4
            AND('t7', 't5', 'v0'); andi('t2', 't2', 0xFFFF); OR('t2', 't2', 't7'); sw('t2', 24, 't6')
            sll('t7', 't5', 16); andi('t3', 't3', 0xFFFF); OR('t3', 't3', 't7'); sw('t3', 56, 't6')
            lui('v0', 0x007F); ori('v0', 'v0', 0xFFFF); AND('v0', 't6', 'v0'); st('v0', 4, 't0'); b('next'); nop()
            if edge:
                # a modelview load under a squeezed ortho (Mario Kart 64's portraits: tx = where the part sits): a part
                # in a box gets a copy whose x translate moves it by d, so it lands at the edge like the rects
                L('mmv'); li('t3', 2); br(BNE, 'v0', 't3', 'next'); lw('v1', CP_ORT, 'a3')
                br(BEQ, 'v1', 'zero', 'next'); lw('t4', 4, 't0')
                srl('t5', 't4', 22); andi('t5', 't5', 0x3C); addu('t5', 'a3', 't5'); lw('t5', CP_SEG, 't5')
                lui('t3', 0x00FF); ori('t3', 't3', 0xFFFF); AND('t4', 't4', 't3'); addu('t4', 't4', 't5')
                lui('t3', 0x007F); ori('t3', 't3', 0xFFFF); AND('t4', 't4', 't3'); lui('t3', 0x8000); OR('t4', 't4', 't3')
                la('t3', base + CP_BUF); sltu('v0', 't4', 't3'); br(BNE, 'v0', 'zero', 'mmv1'); nop()
                la('t3', base + CP_END); sltu('v0', 't4', 't3'); br(BNE, 'v0', 'zero', 'fwd'); nop()
                L('mmv1')
                lw('v0', 24, 't4'); sra('t2', 'v0', 16); sll('t2', 't2', 2); OR('t3', 't2', 'zero')    # x, y in 10.2
                sll('t1', 'v0', 16); sra('t1', 't1', 14); OR('t5', 't1', 'zero'); OR('t6', 't4', 'zero')
                bal('boxf'); nop(); br(BEQ, 't7', 'zero', 'next'); nop()
                alloc('v'); OR('t4', 'a2', 'zero'); copy30('t6', 'a2', 'mv')
                lw('t2', 24, 't4'); lw('t3', 56, 't4'); lui('v0', 0xFFFF); AND('t5', 't2', 'v0'); srl('a1', 't3', 16)
                OR('t5', 't5', 'a1'); addu('t5', 't5', 't7')                                         # m30 + d
                AND('t7', 't5', 'v0'); andi('t2', 't2', 0xFFFF); OR('t2', 't2', 't7'); sw('t2', 24, 't4')
                sll('t7', 't5', 16); andi('t3', 't3', 0xFFFF); OR('t3', 't3', 't7'); sw('t3', 56, 't4')
                lui('v0', 0x007F); ori('v0', 'v0', 0xFFFF); AND('v0', 't4', 'v0'); st('v0', 4, 't0'); b('next'); nop()
    L('next'); b('loop'); addiu('t0', 't0', 8)
    L('pop'); la('t3', stack); br(BEQ, 't9', 't3', 'out'); nop(); addiu('t9', 't9', -4); b('loop'); lw('t0', 0, 't9')
    L('dl')
    if not copy:
        lw('t4', 4, 't0'); srl('t5', 't4', 24); br(BEQ, 't5', 'zero', 'dlok'); li('t3', 0x80); br(BNE, 't5', 't3', 'next'); nop()
    else:                                                          # the RSP's own rule: segment table + low 24 bits
        lw('t4', 4, 't0'); srl('t5', 't4', 22); andi('t5', 't5', 0x3C); addu('t5', 'a3', 't5'); lw('t5', CP_SEG, 't5')
        lui('t3', 0x00FF); ori('t3', 't3', 0xFFFF); AND('t4', 't4', 't3'); addu('t4', 't4', 't5')
        lui('t3', 0x007F); ori('t3', 't3', 0xFFFF); AND('t4', 't4', 't3'); lui('t3', 0x8000); OR('t4', 't4', 't3')
        # a call into our own ring (a list the game keeps from frame to frame, or a copy of one): renew the slot's stamp,
        # so the ring can't hand it to another rect while a list still calls it
        la('t3', base + CP_BUF); sltu('v0', 't4', 't3'); br(BNE, 'v0', 'zero', 'dlok'); nop()
        la('t3', base + CP_END); sltu('v0', 't4', 't3'); br(BEQ, 'v0', 'zero', 'dlok'); nop()
        L('fwd'); lw('v0', CP_GEN, 'a3'); b('next'); st('v0', SLOT - 4, 't4')
    L('dlok')
    lui('t3', 0x007F); ori('t3', 't3', 0xFFFF); AND('t4', 't4', 't3'); lui('t3', 0x8000); OR('t4', 't4', 't3')
    srl('t5', 't1', 16); andi('t5', 't5', 0xFF); br(BNE, 't5', 'zero', 'go'); nop()    # flag 1 = branch (no push)
    la('t3', stack + 64); br(BEQ, 't9', 't3', 'next'); addiu('t6', 't0', 8)           # too deep: skip the call
    sw('t6', 0, 't9'); addiu('t9', 't9', 4)
    L('go'); b('loop'); OR('t0', 't4', 'zero')
    def tiles():
        # tool fault 2 (2026-12-08): a full-screen picture built from rects (Dual Heroes' backdrop: rows of six 64 px
        # tiles in copy mode; California Speed's and S.C.A.R.S.'s titles, Pokemon Stadium's backdrop) was squeezed tile
        # by tile, so it shrank into the middle with bars at its sides. A rect stays as it is when it is WIDE, or when
        # at least two rects after it in this list go on along its row edge to edge (the same top and bottom, each
        # starting within 1 px of the last one's right edge, at most 24 commands apart) until the row is WIDE, and the
        # row ends no more than a quarter of the frame past the frame's right edge (tiles may hang over it); the tiles
        # after it then follow it (RUN_Y, RUN_E). Wave Race 64's tutorial ticker, one text strip in two rects 0..435 px
        # of a 320 frame, is no picture. Uses v0 v1 a1 a2 t2 t3 t4 t7 at, and t6 (read back).
        # 2026-12-09 (S.C.A.R.S.'s title, tiles in bands of two rows; Powerpuff Girls' backdrop, column by column): the
        # look goes LOOK commands both ways from the rect and passes over rects that aren't the row's next tile, so
        # every tile of a row sees the whole row and they all decide alike.
        srl('t2', 't1', 12); andi('t2', 't2', 0xFFF); srl('t3', 't5', 12); andi('t3', 't3', 0xFFF)    # right, left
        andi('a1', 't5', 0xFFF); sll('a1', 'a1', 12); andi('v0', 't1', 0xFFF); OR('a1', 'a1', 'v0')  # top << 12 | bottom
        subu('v0', 't2', 't3'); wide_lt(); br(BEQ, 'v0', 'zero', 'tl3'); nop()
        lw('v0', CP_TPL + RUN_Y, 'a3'); br(BNE, 'v0', 'a1', 'tl2'); lw('v0', CP_TPL + RUN_E, 'a3')
        subu('v0', 't3', 'v0'); addiu('v0', 'v0', 4); sltiu('v0', 'v0', 9); br(BNE, 'v0', 'zero', 'tl3'); nop()
        # t4: the row's right edge so far; at: rects found after this one; a2: commands left to look through
        L('tl2'); OR('t4', 't2', 'zero'); addiu('v1', 't0', 24); li('a2', LOOK); OR('at', 'zero', 'zero')
        L('tl4'); addiu('a2', 'a2', -1); br(BLEZ, 'a2', 'zero', 'tl5'); lw('t7', 0, 'v1')
        srl('v0', 't7', 24); li('t6', enddl); br(BEQ, 'v0', 't6', 'tl5'); li('t6', dl); br(BEQ, 'v0', 't6', 'tl5'); li('t6', 0xE4)
        br(BNE, 'v0', 't6', 'tl4'); addiu('v1', 'v1', 8)
        lw('t6', -4, 'v1')                                                                     # a rect's second word
        srl('v0', 't6', 12); andi('v0', 'v0', 0xFFF); subu('v0', 'v0', 't4'); addiu('v0', 'v0', 4); sltiu('v0', 'v0', 9)
        br(BEQ, 'v0', 'zero', 'tl4'); andi('v0', 't6', 0xFFF)                                  # not next to the row: look on
        sll('v0', 'v0', 12); andi('t6', 't7', 0xFFF); OR('v0', 'v0', 't6'); br(BNE, 'v0', 'a1', 'tl4'); srl('t7', 't7', 12)
        andi('t4', 't7', 0xFFF); li('a2', LOOK); addiu('at', 'at', 1); b('tl4'); addiu('v1', 'v1', 16)   # one more tile
        # a picture: a WIDE row, two rects or more after this one, and an end within a quarter frame past the frame
        # back: t2 = the row's left edge so far (fix C3)
        L('tl5'); OR('t2', 't3', 'zero'); addiu('v1', 't0', -8); li('a2', LOOK)
        L('tb4'); addiu('a2', 'a2', -1); br(BLEZ, 'a2', 'zero', 'tb5'); lw('t7', 0, 'v1')
        srl('v0', 't7', 24); li('t6', enddl); br(BEQ, 'v0', 't6', 'tb5'); li('t6', dl); br(BEQ, 'v0', 't6', 'tb5'); li('t6', 0xE4)
        br(BNE, 'v0', 't6', 'tb4'); addiu('v1', 'v1', -8)                                    # the rect is at v1 + 8
        srl('v0', 't7', 12); andi('v0', 'v0', 0xFFF); subu('v0', 'v0', 't2'); addiu('v0', 'v0', 4); sltiu('v0', 'v0', 9)
        br(BEQ, 'v0', 'zero', 'tb4'); lw('t6', 12, 'v1')                                      # its right edge at ours?
        andi('v0', 't6', 0xFFF); sll('v0', 'v0', 12); andi('t7', 't7', 0xFFF); OR('v0', 'v0', 't7'); br(BNE, 'v0', 'a1', 'tb4'); srl('t6', 't6', 12)
        andi('t2', 't6', 0xFFF); li('a2', LOOK); b('tb4'); addiu('at', 'at', 1)              # one more tile
        L('tb5'); subu('v0', 't4', 't2'); wide_lt(); br(BNE, 'v0', 'zero', 'tl6'); slti('v0', 'at', 2)
        br(BNE, 'v0', 'zero', 'tl6'); nop()
        if DYN: sll('v0', 's0', 2); addu('v0', 'v0', 's0'); sra('v0', 'v0', 1); addiu('v0', 'v0', 5); slt('v0', 't4', 'v0')
        else: slti('v0', 't4', centre * 5 // 2 + 5)
        br(BEQ, 'v0', 'zero', 'tl6'); nop()
        srl('t2', 't1', 12); andi('t2', 't2', 0xFFF)                                         # right edge again
        L('tl3'); sw('a1', CP_TPL + RUN_Y, 'a3'); b('skip'); sw('t2', CP_TPL + RUN_E, 'a3')       # stays as it is
        L('tl6'); sw('zero', CP_TPL + RUN_Y, 'a3'); lw('t6', 20, 't0')
    L('rect')
    lw('t5', 4, 't0'); br(BLTZ, 't5', 'zero', 'skip'); lw('t6', 20, 't0')            # done mark (bit 31) -> skip
    lw('t7', 16, 't0'); srl('t7', 't7', 24); li('t3', dscmd); br(BNE, 't7', 't3', 'next'); nop()
    if copy: tiles()
    srl('t7', 't6', 16); li('t3', 0x1000); br(BEQ, 't7', 't3', 'copy' if copy else 'skip'); nop()          # copy mode
    L('scal')
    srl('t2', 't1', 12); andi('t2', 't2', 0xFFF); srl('t3', 't5', 12); andi('t3', 't3', 0xFFF)
    if not copy: subu('v0', 't2', 't3'); wide_lt(); br(BEQ, 'v0', 'zero', 'skip'); nop()  # wide: leave
    sqx()                                                                             # x' = C + (x - C) * 3 / 4
    lui('v0', 0xFF00); ori('v0', 'v0', 0x0FFF)
    AND('t1', 't1', 'v0'); sll('t2', 't2', 12); OR('t1', 't1', 't2')
    AND('t5', 't5', 'v0'); sll('t3', 't3', 12); OR('t5', 't5', 't3'); lui('v0', 0x8000); OR('t5', 't5', 'v0')
    if not copy:
        st('t1', 0, 't0'); st('t5', 4, 't0')
        sra('t7', 't6', 16); li('v0', 0x5556); mult('t7', 'v0'); mflo('t7'); sra('t7', 't7', 14)   # dsdx * 4/3
        andi('t6', 't6', 0xFFFF); sll('t7', 't7', 16); OR('t6', 't6', 't7'); st('t6', 20, 't0')
    else:
        sra('t7', 't6', 16); li('v0', 0x5556); mult('t7', 'v0'); mflo('t7'); sra('t7', 't7', 14)
        andi('t6', 't6', 0xFFFF); sll('t7', 't7', 16); OR('t6', 't6', 't7')
        # point-sampled text squeezed by 3/4 drops whole columns (F-Zero X's "ACCELERATION", 2026-12-07 hud17): with the
        # filter last seen at point, the rect goes through a slot that turns bilinear on for it alone and back after
        lw('v0', CP_TPL + OM_H, 'a3'); andi('v0', 'v0', 0x3000); br(BEQ, 'v0', 'zero', 'pslot'); nop()
        st('t1', 0, 't0'); st('t5', 4, 't0'); st('t6', 20, 't0')
    L('skip'); b('loop'); addiu('t0', 't0', 24)
    if copy:
        L('pslot')
        alloc('p'); OR('t4', 'a2', 'zero'); addiu('a1', 'a3', CP_TPL); copy30('a1', 'a2', 'ptl')
        lui('v0', NOOPc << 8)
        # keep only the filter's set (1) and put back (10); Diddy Kong Racing's microcode (texrect halves B3/B2) keeps
        # neither (2026-12-09 RP5 hud39/hud40: with them its title logo and menu vanished; the rect alone draws them)
        for k in ((0, 1, 2, 3, 4, 5, 9, 10, 11, 12, 13, 14) if dscmd == 0xB2 else (0, 2, 3, 4, 5, 9, 11, 12, 13, 14)):
            sw('v0', k * 8, 't4'); sw('zero', k * 8 + 4, 't4')
        lw('v0', CP_TPL + OM_H, 'a3'); andi('v0', 'v0', 0x3000); b('sfill'); sw('v0', 10 * 8 + 4, 't4')
        L('copy')                                                  # t1 t5 = E4 words, t6 = dsdx | dtdy
        # dsdx 4.0 is copy mode only if copy mode is what the walk last saw: a 1-cycle rect shrinking its texture 4x
        # has it too (F-Zero X's trackside lattice came out 3x too big, 2026-12-07 hud17)
        lw('v0', CP_TPL + OM_H, 'a3'); lui('t3', 0x0030); AND('v0', 'v0', 't3'); lui('t3', 0x0020)
        br(BNE, 'v0', 't3', 'scal'); nop()
        srl('t2', 't1', 12); andi('t2', 't2', 0xFFF); srl('t3', 't5', 12); andi('t3', 't3', 0xFFF)
        addiu('t2', 't2', 4)                                       # copy mode's right edge is inclusive
        sqx()
        andi('v0', 't1', 0xFFF); addiu('v0', 'v0', 4); lui('t1', 0xE400); OR('t1', 't1', 'v0')   # and the bottom edge
        sll('t2', 't2', 12); OR('t1', 't1', 't2')
        lui('v0', 0xFF00); ori('v0', 'v0', 0x0FFF); AND('t5', 't5', 'v0'); sll('t3', 't3', 12); OR('t5', 't5', 't3')
        lui('v0', 0x8000); OR('t5', 't5', 'v0')
        andi('t6', 't6', 0xFFFF); lui('v0', 0x0555); OR('t6', 't6', 'v0')                       # dsdx 1.0 * 4/3
        alloc('r'); OR('t4', 'a2', 'zero'); addiu('a1', 'a3', CP_TPL); copy30('a1', 'a2', 'tpl')
        # the put-back words from the tracked othermode words: cycle type, filter, perspective (H), render mode, alpha
        # compare (L). Made here, not at each othermode command (Goemon's list has hundreds a frame).
        lw('v0', CP_TPL + OM_H, 'a3'); lui('t3', 0x0030); AND('t3', 'v0', 't3'); sw('t3', 9 * 8 + 4, 't4')
        andi('t3', 'v0', 0x3000); sw('t3', 10 * 8 + 4, 't4'); lui('t3', 0x0008); AND('t3', 'v0', 't3'); sw('t3', 11 * 8 + 4, 't4')
        lw('v0', CP_TPL + OM_L, 'a3'); addiu('t3', 'zero', -8); AND('t3', 'v0', 't3'); sw('t3', 13 * 8 + 4, 't4')
        andi('t3', 'v0', 3); sw('t3', 14 * 8 + 4, 't4')
        L('sfill')
        R8 = RECT * 8
        sw('t1', R8, 't4'); sw('t5', R8 + 4, 't4'); lw('v0', 8, 't0'); sw('v0', R8 + 8, 't4'); lw('v0', 12, 't0'); sw('v0', R8 + 12, 't4')
        lw('v0', 16, 't0'); sw('v0', R8 + 16, 't4'); sw('t6', R8 + 20, 't4')
        # the game's rect becomes a call to the slot and two no-ops
        lui('v0', DLc << 8); st('v0', 0, 't0'); lui('v0', 0x007F); ori('v0', 'v0', 0xFFFF); AND('v0', 't4', 'v0'); st('v0', 4, 't0')
        lui('v0', NOOPc << 8); st('v0', 8, 't0'); st('zero', 12, 't0'); st('v0', 16, 't0'); st('zero', 20, 't0')
        b('loop'); addiu('t0', 't0', 24)
        alloc_sub()
    if edge:
        # boxf: the first box holding x t3..t2 and y (t5 low 12)..(t1 low 12) gives t4 = k, t7 = d; none: centre, 0.
        # Uses v0 v1 a1 t4 t7.
        L('boxf'); lw('v1', CP_BOX, 'a3'); addiu('a1', 'a3', CP_BOX + 4)
        L('bx'); br(BEQ, 'v1', 'zero', 'bxd'); lw('v0', 0, 'a1')
        srl('t7', 'v0', 16); sltu('t7', 't3', 't7'); br(BNE, 't7', 'zero', 'bxn'); andi('v0', 'v0', 0xFFFF)     # x0 <= left
        sltu('t7', 'v0', 't2'); br(BNE, 't7', 'zero', 'bxn'); lw('v0', 4, 'a1')                                # right <= x1
        andi('t7', 't5', 0xFFF); srl('t4', 'v0', 16); sltu('t7', 't7', 't4'); br(BNE, 't7', 'zero', 'bxn'); andi('v0', 'v0', 0xFFFF)
        andi('t7', 't1', 0xFFF); sltu('t7', 'v0', 't7'); br(BNE, 't7', 'zero', 'bxn'); nop()
        lw('t4', 8, 'a1'); jr_ra(); lw('t7', 12, 'a1')
        L('bxn'); addiu('v1', 'v1', -1); b('bx'); addiu('a1', 'a1', 16)
        L('bxd'); li('t4', centre >> 2); jr_ra(); OR('t7', 'zero', 'zero')
    L('out')
    if edge: lw('ra', CP_RA, 'a3')
    if DYN: lw('s0', CP_TPL + SV, 'a3'); lw('s1', CP_TPL + SV + 4, 'a3'); lw('s2', CP_TPL + SV + 8, 'a3')
    L('out0')
    if hook == 'entry':
        e(w0); e(w1); e(w2); e((2 << 26) | (((entry + 12) >> 2) & 0x3FFFFFF)); nop()  # original three words, j entry+12
    else:
        e((2 << 26) | ((entry >> 2) & 0x3FFFFFF)); nop()                            # called in place of it: j entry
    for at, lab in fix:
        code[at] |= (labels[lab] - at - 1) & 0xFFFF
    return code

def fmul_stub(cvt):
    """In place of a cvt.s.w fD, fS: the convert, then fD *= 0.75 with fS as scratch (it held only the integer)."""
    fs, fd = (cvt >> 11) & 31, (cvt >> 6) & 31
    return [cvt, 0x3C013F40, 0x44810000 | fs << 11, 0x46000002 | fs << 16 | fd << 11 | fd << 6, 0x03E00008, 0]

def codes_for(state, cave=None, mode='full', guard=False, hook='entry', fmul=(), mtx=False, edge=None):
    """edge: [(x0, x1, y0, y1, 'L' or 'R'), ...] in pixels: a part wholly inside a box goes to that edge (copy mode)."""
    CP_STACK, CP_SEG, CP_FMUL, CP_CUR, CP_TPL, CP_DEF, CP_TAB, CP_BUF, CP_END = layout(edge)
    w = load(state)
    tl = find_taskload(w)
    if len(tl) != 1: return None, 'osSpTaskLoad: %d found' % len(tl)
    fam = family(w)
    if not fam and mtx == 'wide': fam = family_nodl(w)
    if not fam: return None, 'no texture rectangles in the state'
    dl, enddl, dscmd, centre, seen = fam
    s = tl[0]; entry = 0x80000000 + s * 4; w0, w1, w2 = w[s], w[s + 1], w[s + 2]
    if op(w0) != 0x09 or rs(w0) != 29: return None, 'entry is not addiu sp'
    # The hook moves the first three words into the cave: none may branch or jump, or touch at.
    for x in (w1, w2):
        if op(x) in (1, 2, 3, 4, 5, 6, 7, 0x14, 0x15, 0x16, 0x17) or (op(x) == 0 and (x & 0x3F) in (8, 9)):
            return None, 'osSpTaskLoad starts with a branch or jump'
        if rs(x) == 1 or rt(x) == 1 or (op(x) == 0 and (x >> 11) & 31 == 1):
            return None, 'osSpTaskLoad uses at in its first words'
    if cave is None:
        cave = 0x807F0000
    copy = mode == 'copy'
    need = CP_END if copy else 0x200 + 64 + (0x80 if fmul else 0)
    ci = (cave - 0x80000000) // 4
    if any(w[ci:ci + need // 4]): return None, 'cave %08X not zero in this state' % cave
    # A game that keeps data in the Expansion Pak's 4 MB can write over the cave later (2026-12-07 hud15: Star Wars Racer
    # ran into 0x80800000 through a zeroed cave, Turok 3 and South Park stopped drawing). Only the memory-size probe words
    # may be set there.
    # Counted in the top 1 MB only, without libultra's memory-size probe words (0x12345678 / 0x87654321 at each MB):
    # F-Zero X keeps 160 KB of code at 0x80400000 and nothing near the cave; the three that broke had 70000+ words there.
    up = sum(1 for x in w[0x1C0000:] if x and x not in (0x12345678, 0x87654321))
    if up > 64: return None, 'the game uses the Expansion Pak RAM (%d words set in the top 1 MB): the cave could be overwritten' % up
    if cave & 0xFFFF: return None, 'cave %08X must sit on a 64 KB boundary' % cave
    if edge and not copy: return None, 'edge needs copy mode'
    code = build(cave, entry, w0, w1, w2, dl, enddl, dscmd, centre, cave + (CP_STACK if copy else 0x200), mode, hook, mtx, bool(edge))
    assert len(code) * 4 <= (CP_STACK if copy else 0x200), len(code)
    out = []
    w32 = lambda a, x: ['81%06X %04X' % (a & 0xFFFFFF, x >> 16), '81%06X %04X' % ((a + 2) & 0xFFFFFF, x & 0xFFFF)]
    for i, x in enumerate(code):
        out += w32(cave + i * 4, x)
    if copy:
        # the slot template's defaults (copied to the live template at each walk; zero words are zero already), and the
        # command table (8-bit writes)
        for i, x in enumerate(template(dl)):
            if x: out += w32(cave + CP_DEF + 4 * i, x)
        for i, x in enumerate((0x00200000, RM_XLU & ~7)):          # the othermode words' defaults, as the template's
            out += w32(cave + CP_DEF + OM_H + 4 * i, x)            # put-back ones: copy, point, no perspective; ours
        DLc, ENDc, NOOPc, SOH, SOL = gbi(dl)
        tab = {enddl: 1, dl: 2, 0xE4: 3, 0xDB if dl == 0xDE else 0xBC: 4, SOH(0, 1) >> 24: 5, SOL(0, 1) >> 24: 5, 0xFC: 6, 0xF6: 7,
               0xEF: 9}
        if mtx: tab[0xDA if dl == 0xDE else 0x01] = 8
        if edge:
            bx = [len(edge)]
            dpx = int(round(centre / 4 / 3 * 65536))                # d = C/3 px: the squeezed ortho's 3/4 brings it to C/4
            for x0, x1, y0, y1, side in edge:
                bx += [(x0 * 4) << 16 | x1 * 4, (y0 * 4) << 16 | y1 * 4, 0 if side == 'L' else centre >> 1,
                       (-dpx if side == 'L' else dpx) & 0xFFFFFFFF]
            for i, x in enumerate(bx):
                if x: out += w32(cave + CP_TAB + 0x100 + 4 * i, x)
        for opc, v in sorted(tab.items()):
            out.append('80%06X 00%02X' % ((cave + CP_TAB + opc) & 0xFFFFFF, v))
    if hook == 'entry':
        # lui at, cave >> 16; jr at; nop. Not a j: j keeps the top 4 bits of the PC, and GoldenEye runs its code from
        # TLB-mapped 0x70000000, so "j 0x807F0000" went to 0x70700000 (unmapped: TLB refill, the game stopped drawing;
        # 2026-12-06 hud12, the same on the recompiler and both interpreters). A register jump reaches any address.
        for k, x in enumerate((0x3C010000 | (cave >> 16), 0x00200008, 0)):
            a = entry + 4 * k
            out += ['81%06X %04X' % (a & 0xFFFFFF, x >> 16), '81%06X %04X' % ((a + 2) & 0xFFFFFF, x & 0xFFFF)]
    else:
        # hook 'caller': osSpTaskLoad itself stays as it is; each jal to it becomes a jal to the cave, which ends with
        # j osSpTaskLoad. A jal keeps the top 4 bits of the PC too, so this can't reach the cave from code that runs at
        # 0x70000000 (GoldenEye); kept for games whose code runs in KSEG0.
        jal_old = (3 << 26) | ((entry >> 2) & 0x3FFFFFF); jal_new = (3 << 26) | ((cave >> 2) & 0x3FFFFFF)
        calls = [0x80000000 + i * 4 for i, x in enumerate(w) if x == jal_old]
        if not calls: return None, 'no jal to osSpTaskLoad %08X found' % entry
        for c in calls:
            out += ['81%06X %04X' % (c & 0xFFFFFF, jal_new >> 16), '81%06X %04X' % ((c + 2) & 0xFFFFFF, jal_new & 0xFFFF)]
    # fmul: a game that places a 2D mark through a matrix (OoT's minimap arrows: (offset + pos / scale) / 10.0f as the
    # translate's x, in an ortho centred on the screen) gets that x times 3/4 by hooking the cvt.s.w before the divide.
    # Each address must hold a cvt.s.w (checked); its jal's delay slot is the instruction after it, which must not read
    # the converted register (the caller checks the listing). Stubs at cave + 0x240.
    stubs = {}
    for k, at in enumerate(fmul):
        x = w[(at - 0x80000000) // 4]
        if x & 0xFFE0003F != 0x46800020: return None, 'fmul %08X: not a cvt.s.w (%08X)' % (at, x)
        if x not in stubs:
            stubs[x] = cave + (CP_FMUL if copy else 0x240) + 0x20 * len(stubs)
            for i, y in enumerate(fmul_stub(x)):
                a = stubs[x] + 4 * i
                out += ['81%06X %04X' % (a & 0xFFFFFF, y >> 16), '81%06X %04X' % ((a + 2) & 0xFFFFFF, y & 0xFFFF)]
        j = (3 << 26) | ((stubs[x] >> 2) & 0x3FFFFFF)
        out += ['81%06X %04X' % (at & 0xFFFFFF, j >> 16), '81%06X %04X' % ((at + 2) & 0xFFFFFF, j & 0xFFFF)]
    if guard:
        # D3 (16-bit not equal) before each write: a word is written only while it differs, so after the first frame the
        # cheat engine stops rewriting the code, and stops dropping the recompiled code of the hook's page every frame.
        out = [x for c in out for x in (('D2' if c[:2] == '80' else 'D3') + c[2:], c)]
    info = 'osSpTaskLoad %08X, %s, centre %d px, cave %08X, %d words, texrects in state %s' % (
        entry, 'F3DEX2' if dl == 0xDE else 'F3D', centre // 4, cave, len(code), dict(seen))
    return out, info

if __name__ == '__main__':
    # hud-texrect.py <state.raw> [cave hex or -] [full|copy|dry|noop] [guard|-] [entry|caller] [fmul=ADDR,ADDR] [mtx|mtxw]
    #   mtxw: mtx for any ortho 2/640 .. 2/300 wide, y up or down, and allowed with no texture rectangles in the state
    #   [edge=x0-x1:y0-y1:L,x0-x1:y0-y1:R] (pixels)
    if len(sys.argv) < 2: sys.exit(__doc__)
    cv = int(sys.argv[2], 16) if len(sys.argv) > 2 and sys.argv[2] != '-' else None
    c, info = codes_for(sys.argv[1], cv, sys.argv[3] if len(sys.argv) > 3 else 'full', len(sys.argv) > 4 and sys.argv[4] == 'guard',
                         sys.argv[5] if len(sys.argv) > 5 else 'entry',
                         [int(a, 16) for a in sys.argv[6][5:].split(',')] if len(sys.argv) > 6 and sys.argv[6].startswith('fmul=') else (),
                         'wide' if 'mtxw' in sys.argv[2:] else 'mtx' in sys.argv[2:],
                         [tuple(int(v) for v in b[:-2].replace(':', '-').split('-')) + (b[-1],) for a in sys.argv[2:] if a.startswith('edge=')
                          for b in a[5:].split(',')] or None)
    print(info)
    if c: print(','.join(c))
