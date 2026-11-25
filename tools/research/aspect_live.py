#!/usr/bin/env python3
# aspect_live.py PID W H | revert | status
# Live test for LEGO Star Wars II: the 16:9 mode of the camera setup FUN_004c1900 writes aspect 9/16 (immediate
# at 0x4C1A33) into cam+0x44. Replace it with H/W of the real window. Game must use its 16:9 option.
import os, signal, struct, sys
IMM, ORIG = 0x4C1A33, struct.pack('<f', 0.5625)
pid = int(sys.argv[1]); mem = open(f'/proc/{pid}/mem', 'r+b', buffering=0)
def rd(a, n): mem.seek(a); return mem.read(n)
def wr(a, b):
    os.kill(pid, signal.SIGSTOP)
    try: mem.seek(a); mem.write(b)
    finally: os.kill(pid, signal.SIGCONT)
cur = rd(IMM, 4)
if rd(IMM - 1, 1) != b'\xb9': sys.exit('unexpected code at 0x4C1A32')
if sys.argv[2] == 'status':
    print('aspect imm', struct.unpack('<f', cur)[0])
    cam = struct.unpack('<I', rd(0x3733060, 4))[0]
    if cam: print('cam', hex(cam), 'fov', struct.unpack('<f', rd(cam + 0x40, 4))[0], 'aspect', struct.unpack('<f', rd(cam + 0x44, 4))[0])
    for base in (0x370e610, 0x370dc04): print('settings', hex(base), 'mode byte', rd(base + 10, 1)[0])
elif sys.argv[2] == 'revert':
    wr(IMM, ORIG); print('reverted to 0.5625')
else:
    w, h = float(sys.argv[2]), float(sys.argv[3]); wr(IMM, struct.pack('<f', h / w)); print('aspect', h / w)
