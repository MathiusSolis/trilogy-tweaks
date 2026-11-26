# VelRebuild for LSW II, replaces `call 0x590260` at 0x41F190 (hero mover: velocity = resolved move * (1/dt)).
# cdecl (dst, src, inv_dt) -> dst. Port of SagaTweaks' FixContactVelocity (TCS 0x4178D6):
#   pre = dst; dst = src*inv_dt; s = 60/inv_dt; if s < 1: s' = s*(1-c)/(1-c*s), dst = pre + s'*(dst - pre)
# c = 0.19 (fitted in TCS). At 60 fps (s = 1) nothing changes.
# Constants are read-only data after the code (.text is not writable at run time): all temporaries on the stack.
.intel_syntax noprefix
.set DATA, 0x5DCA00
.set C60,  DATA+0x00
.set ONE,  DATA+0x04
.set ZERO, DATA+0x08
.set KC,   DATA+0x0C     # c (0.19)
.set OMC,  DATA+0x10     # 1 - c
    push esi
    push edi
    mov edi, [esp+12]            # dst
    mov esi, [esp+16]            # src
    sub esp, 20                  # [esp] pre[3], [esp+12] s, [esp+16] divisor
    mov eax, [edi];   mov [esp], eax
    mov eax, [edi+4]; mov [esp+4], eax
    mov eax, [edi+8]; mov [esp+8], eax
    # inv_dt now at [esp+40]
    fld dword ptr [esi];   fmul dword ptr [esp+40]; fstp dword ptr [edi]
    fld dword ptr [esi+4]; fmul dword ptr [esp+40]; fstp dword ptr [edi+4]
    fld dword ptr [esi+8]; fmul dword ptr [esp+40]; fstp dword ptr [edi+8]
    fld dword ptr [esp+40]
    fcomp dword ptr [ZERO]
    fnstsw ax
    test ah, 0x41                # inv_dt <= 0 -> done
    jnz 9f
    fld dword ptr [C60]
    fdiv dword ptr [esp+40]      # s = 60 dt
    fst dword ptr [esp+12]
    fcomp dword ptr [ONE]
    fnstsw ax
    test ah, 0x01                # s < 1 ?
    jz 9f
    fld dword ptr [KC]
    fmul dword ptr [esp+12]
    fsubr dword ptr [ONE]        # 1 - c*s
    fstp dword ptr [esp+16]
    fld dword ptr [OMC]
    fmul dword ptr [esp+12]
    fdiv dword ptr [esp+16]      # s'
    fstp dword ptr [esp+12]
    fld dword ptr [edi];   fsub dword ptr [esp];   fmul dword ptr [esp+12]; fadd dword ptr [esp];   fstp dword ptr [edi]
    fld dword ptr [edi+4]; fsub dword ptr [esp+4]; fmul dword ptr [esp+12]; fadd dword ptr [esp+4]; fstp dword ptr [edi+4]
    fld dword ptr [edi+8]; fsub dword ptr [esp+8]; fmul dword ptr [esp+12]; fadd dword ptr [esp+8]; fstp dword ptr [edi+8]
9:  add esp, 20
    mov eax, esi                 # same return value as 0x590260 (src)
    pop edi
    pop esi
    ret
