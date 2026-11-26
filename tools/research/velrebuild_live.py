#!/usr/bin/env python3
# velrebuild_live.py PID apply [c] | c C | revert | status
# Contact-velocity fix (port of SagaTweaks FixContactVelocity): redirect `call 0x590260` at 0x41F190 (hero mover,
# velocity = move * 1/dt) to build/velrebuild.bin at 0x5DC900. Data at 0x5DCA00: 60, 1, 0, c, 1-c, temps.
import os, signal, struct, sys
SITE, CAVE, DATA, ORIG_FN = 0x41F190, 0x5DC900, 0x5DCA00, 0x590260
BIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'velrebuild.bin')
pid = int(sys.argv[1]); mem = open(f'/proc/{pid}/mem', 'r+b', buffering=0)
def rd(a, n): mem.seek(a); return mem.read(n)
def wr(a, b):
    os.kill(pid, signal.SIGSTOP)
    try: mem.seek(a); mem.write(b)
    finally: os.kill(pid, signal.SIGCONT)
def call(dst): return b'\xe8' + struct.pack('<i', dst - (SITE + 5))
def data(c): return struct.pack('<5f', 60.0, 1.0, 0.0, c, 1.0 - c)
site, cmd = rd(SITE, 5), sys.argv[2]
if cmd == 'status':
    c = struct.unpack('<f', rd(DATA + 12, 4))[0]
    print('site', site.hex(), 'orig' if site == call(ORIG_FN) else 'patched' if site == call(CAVE) else '?', 'c', c)
elif cmd == 'apply':
    c = float(sys.argv[3]) if len(sys.argv) > 3 else 0.19
    if site != call(ORIG_FN): sys.exit('site not original')
    if rd(CAVE, 0x120) != b'\0' * 0x120: sys.exit('cave not empty')
    wr(DATA, data(c)); wr(CAVE, open(BIN, 'rb').read()); wr(SITE, call(CAVE)); print('applied c', c)
elif cmd == 'c':
    c = float(sys.argv[3]); wr(DATA, data(c)); print('c', c)
elif cmd == 'revert':
    wr(SITE, call(ORIG_FN)); print('reverted')
