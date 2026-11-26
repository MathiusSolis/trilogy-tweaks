#!/usr/bin/env python3
# player_watch.py PID SECS OUT: sample player 1 (ptr at 0x661B10) as raw dwords at ~100 Hz, no ptrace stop.
import struct, sys, time
pid, secs, out = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
mem = open(f'/proc/{pid}/mem', 'rb', buffering=0); o = open(out, 'wb')
mem.seek(0x661B10); p = struct.unpack('<I', mem.read(4))[0]
print('player', hex(p))
end = time.monotonic() + secs; n = 0
while time.monotonic() < end:
    t = time.monotonic(); mem.seek(p); b = mem.read(0x1400)
    o.write(struct.pack('<d', t) + b); n += 1
    time.sleep(0.01)
print('samples', n)
