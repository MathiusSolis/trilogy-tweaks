#!/usr/bin/env python3
# fx_watch.py PID SECS OUT: log every active "flying to HUD" effect record (table 0x36FE120, 128 x 0xA0) with
# flags 0x12D (studs), all 40 dwords as floats, each time it changes. No ptrace stops.
import struct, sys, time
pid, secs, out = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
mem = open(f'/proc/{pid}/mem', 'rb', buffering=0); o = open(out, 'w', buffering=1)
last = {}; end = time.monotonic() + secs
while time.monotonic() < end:
    mem.seek(0x36FE120); tab = mem.read(128 * 0xA0); t = time.monotonic()
    for i in range(128):
        r = tab[i * 0xA0:(i + 1) * 0xA0]
        if r[0x8d] != 1: last.pop(i, None); continue
        if struct.unpack_from('<I', r, 0x7c)[0] & 0x12D != 0x12D: continue
        if last.get(i) == r: continue
        last[i] = r
        fl = struct.unpack('<40f', r)
        o.write(f"{t:.4f} rec{i} " + ' '.join(f'{x:.4g}' for x in fl) + '\n')
    time.sleep(0.004)
