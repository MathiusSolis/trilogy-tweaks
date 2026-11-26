#!/usr/bin/env python3
# textwidth_live.py PID apply K | k K | revert | status
# The HUD places icons next to a text (cantina stud counter: coin left and right) from the measured text size the
# text draw stores in [0x374E9E4]. That size is in fractions of the real screen width, the icons are in the 16:9
# HUD space: with a wider screen the coins overlap the digits. Scale the two reads by K = ratio / (16/9).
# Each read `fld dword [0x374E9E4]` (6 bytes, at 0x4B3041 and 0x4B30C2) becomes `call stub; nop`.
# Stub at 0x5DCA40: fld [0x374E9E4]; fmul [K]; ret. K at 0x5DCA60.
import os, signal, struct, sys
SITES, STUB, KA = (0x4B3041, 0x4B30C2), 0x5DCA40, 0x5DCA60
ORIG = bytes.fromhex('d905e4e97403')
stub = ORIG + b'\xd8\x0d' + struct.pack('<I', KA) + b'\xc3'
pid = int(sys.argv[1]); mem = open(f'/proc/{pid}/mem', 'r+b', buffering=0)
def rd(a, n): mem.seek(a); return mem.read(n)
def wr(a, b):
    os.kill(pid, signal.SIGSTOP)
    try: mem.seek(a); mem.write(b)
    finally: os.kill(pid, signal.SIGCONT)
def call(site): return b'\xe8' + struct.pack('<i', STUB - (site + 5)) + b'\x90'
cmd = sys.argv[2]
if cmd == 'status':
    for s in SITES: print(hex(s), rd(s, 6).hex(), 'orig' if rd(s, 6) == ORIG else 'patched' if rd(s, 6) == call(s) else '?')
    print('K', struct.unpack('<f', rd(KA, 4))[0])
elif cmd == 'apply':
    if any(rd(s, 6) != ORIG for s in SITES): sys.exit('sites not original')
    if rd(STUB, 0x24) != b'\0' * 0x24: sys.exit('stub area not empty')
    wr(KA, struct.pack('<f', float(sys.argv[3]))); wr(STUB, stub)
    for s in SITES: wr(s, call(s))
    print('applied K', sys.argv[3])
elif cmd == 'k':
    wr(KA, struct.pack('<f', float(sys.argv[3]))); print('K', sys.argv[3])
elif cmd == 'revert':
    for s in SITES: wr(s, ORIG)
    print('reverted')
