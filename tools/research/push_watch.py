#!/usr/bin/env python3
# push_watch.py PID SECS OUT: fast poll (~1 kHz) of player 1 push fields: contact flag +0xF2E, push timer +0xD04,
# velocity +0x78..+0x80, contact normal +0x684..+0x68C, speed [+0xBB0]+0x28. Logs only on change. No ptrace.
import struct, sys, time
pid, secs, out = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
mem = open(f'/proc/{pid}/mem', 'rb', buffering=0); o = open(out, 'w', buffering=1)
mem.seek(0x661B10); p = struct.unpack('<I', mem.read(4))[0]
mem.seek(p + 0xBB0); sp = struct.unpack('<I', mem.read(4))[0]
end = time.monotonic() + secs; last = None
while time.monotonic() < end:
    mem.seek(p); b = mem.read(0xF40); mem.seek(sp + 0x28); s = struct.unpack('<f', mem.read(4))[0]
    rec = (b[0xF2E], round(struct.unpack_from('<f', b, 0xD04)[0], 4),
           tuple(round(x, 3) for x in struct.unpack_from('<3f', b, 0x78)),
           tuple(round(x, 3) for x in struct.unpack_from('<3f', b, 0x684)), round(s, 3))
    if rec != last:
        o.write(f'{time.monotonic():.4f} f2e={rec[0]} d04={rec[1]} vel={rec[2]} n={rec[3]} spd={rec[4]}\n'); last = rec
    time.sleep(0.0007)
