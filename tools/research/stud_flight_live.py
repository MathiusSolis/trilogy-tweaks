#!/usr/bin/env python3
# stud_flight_live.py PID apply KX KY | kx K | ky K | revert | status
# Flying-to-HUD effects store their start in camera units (rec+0x48 x, rec+0x4C y, written by 0x5532E0 called at
# 0x4B165F) and their start size in rec+0x60 (|x_centre - x_edge| * 0.525, computed right after). The HUD is drawn
# with a 16:9 projection, so with a wider world camera these must be scaled by K = ratio / (16/9).
# Hook at 0x4B1728 (`mov dword [esi+0x14],1.0`, 7 bytes, reached on every path, esi = rec+0x3C) -> cave 0x5DC800:
# x *= KX, size *= KX, y *= KY. KX at 0x5DC8F0, KY at 0x5DC8F4.
import os, signal, struct, sys
SITE, CAVE, KX, KY = 0x4B1728, 0x5DC800, 0x5DC8F0, 0x5DC8F4
ORIG = bytes.fromhex('c746140000803f')
OLD_SITE, OLD_ORIG = 0x4B1664, bytes.fromhex('d906d825dc2e7303')
def fmul(off, k): return bytes.fromhex('d946') + bytes([off]) + b'\xd8\x0d' + struct.pack('<I', k) + bytes.fromhex('d95e') + bytes([off])
code = fmul(0x0c, KX) + fmul(0x24, KX) + fmul(0x10, KY) + ORIG + b'\x68' + struct.pack('<I', SITE + 7) + b'\xc3'
hook = b'\xe9' + struct.pack('<i', CAVE - (SITE + 5)) + b'\x90\x90'
pid = int(sys.argv[1]); mem = open(f'/proc/{pid}/mem', 'r+b', buffering=0)
def rd(a, n): mem.seek(a); return mem.read(n)
def wr(a, b):
    os.kill(pid, signal.SIGSTOP)
    try: mem.seek(a); mem.write(b)
    finally: os.kill(pid, signal.SIGCONT)
f = lambda a: struct.unpack('<f', rd(a, 4))[0]
site, cmd = rd(SITE, 7), sys.argv[2]
if rd(OLD_SITE, 8) != OLD_ORIG: sys.exit('old 0x4B1664 hook still present: revert it first')
if cmd == 'status':
    print('site', site.hex(), 'patched' if site == hook else 'original' if site == ORIG else '?', 'KX', f(KX), 'KY', f(KY))
elif cmd == 'apply':
    if site != ORIG: sys.exit('site not original')
    wr(KX, struct.pack('<f', float(sys.argv[3]))); wr(KY, struct.pack('<f', float(sys.argv[4])))
    wr(CAVE, code); wr(SITE, hook); print('applied', sys.argv[3], sys.argv[4])
elif cmd in ('kx', 'ky'):
    wr(KX if cmd == 'kx' else KY, struct.pack('<f', float(sys.argv[3]))); print(cmd, sys.argv[3])
elif cmd == 'revert':
    wr(SITE, ORIG); print('reverted')
