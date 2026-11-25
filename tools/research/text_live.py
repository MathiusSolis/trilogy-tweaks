#!/usr/bin/env python3
# text_live.py PID apply K | k K | revert | status
# Text draw FUN_00505a70(str, x, y, ...): x,y centred (-2..2), x in fractions of the REAL screen width, so with a
# wider screen HUD text drifts away from the HUD icons (drawn in a 16:9 space). Scale x by K = (16/9)/ratio.
# The function starts with a SecuROM stolen-bytes jmp (0x505A70: jmp 0x55FDE6 -> mov eax,[0x407e1bc]; jmp 0x505A75).
# Point that jmp at a cave (0x5DC880) that does x *= K, then mov eax,[0x407e1bc]; jmp 0x505A75. K at 0x5DC8F8.
import os, signal, struct, sys
SITE, CAVE, KA = 0x505A70, 0x5DC880, 0x5DC8F8
pid = int(sys.argv[1]); mem = open(f'/proc/{pid}/mem', 'r+b', buffering=0)
def rd(a, n): mem.seek(a); return mem.read(n)
def wr(a, b):
    os.kill(pid, signal.SIGSTOP)
    try: mem.seek(a); mem.write(b)
    finally: os.kill(pid, signal.SIGCONT)
def jmp(src, dst): return b'\xe9' + struct.pack('<i', dst - (src + 5))
ORIG = jmp(SITE, 0x55FDE6)
code = (bytes.fromhex('d9442408') + b'\xd8\x0d' + struct.pack('<I', KA) + bytes.fromhex('d95c2408')   # [esp+8] *= K
        + b'\xa1' + struct.pack('<I', 0x407E1BC))                                                     # mov eax,[0x407e1bc]
code += jmp(CAVE + len(code), 0x505A75)
site, cmd = rd(SITE, 5), sys.argv[2]
if cmd == 'status':
    print('site', site.hex(), 'orig' if site == ORIG else 'patched' if site == jmp(SITE, CAVE) else '?', 'K', struct.unpack('<f', rd(KA, 4))[0])
elif cmd == 'apply':
    if site != ORIG: sys.exit('site not original: ' + site.hex())
    if rd(CAVE, 0x40) != b'\0' * 0x40: sys.exit('cave not empty')
    wr(KA, struct.pack('<f', float(sys.argv[3]))); wr(CAVE, code); wr(SITE, jmp(SITE, CAVE)); print('applied K', sys.argv[3])
elif cmd == 'k':
    wr(KA, struct.pack('<f', float(sys.argv[3]))); print('K', sys.argv[3])
elif cmd == 'revert':
    wr(SITE, ORIG); print('reverted')
