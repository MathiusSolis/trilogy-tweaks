# gdb -p PID -batch -x watch_addr.py  (env ADDR=0x..., OUT, SECS, MAXHITS): hardware write-watch on one dword;
# log EIP, old->new value, instructions before EIP and code addresses on the stack; detach after MAXHITS or SECS.
import gdb, struct, time, os
inf = gdb.selected_inferior()
def rd(a, n): return bytes(inf.read_memory(a, n))
for sig in ('SIGUSR1','SIGUSR2','SIGSEGV','SIGILL','SIGBUS','SIGFPE','SIGALRM','SIGIO','SIGPIPE','SIGCHLD','SIGQUIT','SIGPWR','SIGXCPU','SIGWINCH'):
    gdb.execute(f'handle {sig} nostop noprint pass', to_string=True)
addr = int(os.environ['ADDR'], 16)
out = open(os.environ.get('OUT', 'watch_addr.log'), 'w', buffering=1)
gdb.execute(f'watch *(int*){addr:#x}', to_string=True)
deadline = time.monotonic() + float(os.environ.get('SECS', '30')); hits = 0; maxh = int(os.environ.get('MAXHITS', '40'))
seen = {}
while time.monotonic() < deadline and hits < maxh:
    try: gdb.execute('continue', to_string=True)
    except gdb.error: break
    eip = int(gdb.parse_and_eval('$eip')) & 0xffffffff; esp = int(gdb.parse_and_eval('$esp')) & 0xffffffff
    val = struct.unpack('<f', rd(addr, 4))[0]
    hits += 1; seen[eip] = seen.get(eip, 0) + 1
    if seen[eip] <= 3:
        stk = [hex(w) for (w,) in struct.iter_unpack('<I', rd(esp, 0x100)) if 0x401000 <= w < 0x5dd000][:10]
        dis = gdb.execute(f'x/10i {eip - 30:#x}', to_string=True)
        out.write(f'HIT eip={eip:#x} new={val:.4f} stack={stk}\n{dis}\n')
out.write(f'summary {[(hex(k), v) for k, v in seen.items()]}\n')
gdb.execute('delete', to_string=True); gdb.execute('detach')
