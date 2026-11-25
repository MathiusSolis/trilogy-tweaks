# gdb -p PID -batch -x watch_fx.py : hardware write-watch on +0x48 of the next free flying-effect slot; when the
# game writes it (collect a stud), log EIP, the instructions around it and code addresses on the stack; detach.
import gdb, struct, time, os
inf = gdb.selected_inferior()
def rd(a, n): return bytes(inf.read_memory(a, n))
for sig in ('SIGUSR1','SIGUSR2','SIGSEGV','SIGILL','SIGBUS','SIGFPE','SIGALRM','SIGIO','SIGPIPE','SIGCHLD','SIGQUIT','SIGPWR','SIGXCPU','SIGWINCH'):
    gdb.execute(f'handle {sig} nostop noprint pass', to_string=True)
last = struct.unpack('<I', rd(0x66ac14, 4))[0]
slots = []
for k in range(1, 129):
    i = (last + k) % 128
    if rd(0x36fe120 + i * 0xa0 + 0x8d, 1)[0] == 0: slots.append(i)
    if len(slots) == 4: break
out = open(os.environ.get('OUT', 'watch_fx.log'), 'w', buffering=1)
out.write(f'last={last} watching slots {slots}\n')
for i in slots:   # x86 has 4 debug registers
    gdb.execute(f'watch *(int*){0x36fe120 + i * 0xa0 + 0x48:#x}', to_string=True)
deadline = time.monotonic() + float(os.environ.get('SECS', '40')); hits = 0
while time.monotonic() < deadline and hits < 6:
    try:
        gdb.execute('continue', to_string=True)
    except gdb.error:
        break
    eip = int(gdb.parse_and_eval('$eip')) & 0xffffffff; esp = int(gdb.parse_and_eval('$esp')) & 0xffffffff
    stk = rd(esp, 0x200); fr = [hex(w) for (w,) in struct.iter_unpack('<I', stk) if 0x401000 <= w < 0x5dd000][:12]
    dis = gdb.execute(f'x/8i {eip - 24:#x}', to_string=True)
    out.write(f'HIT eip={eip:#x} stack={fr}\n{dis}\n'); hits += 1
gdb.execute('delete', to_string=True)
gdb.execute('detach')
