/*
 * TrilogyTweaks for LEGO Star Wars II: The Original Trilogy (PC 1.0, LegoStarWarsII.exe).
 *
 * Widescreen: the world follows the real window shape (Hor+), the HUD and text stay a centred 16:9 layout.
 *   1. Camera setup FUN_004c1900, 16:9 mode: the aspect 9/16 (immediate of `mov ecx, 0x3F100000` at 0x4C1A32) is
 *      replaced by height / width.
 *   2. Flying-to-HUD effects (collected studs): start x and start size are computed with the world camera, the HUD
 *      is drawn with a 16:9 projection. Hook at 0x4B1728 scales record+0x48 (x) and record+0x60 (size) by K.
 *   3. Text draw FUN_00505a70(str, x, y, ...): x is a fraction of the real screen width. Its first instruction is a
 *      SecuROM "stolen bytes" jump (0x505A70 jmp 0x55FDE6: mov eax,[0x407E1BC]; jmp 0x505A75); it is redirected to
 *      TextStub, which scales x by 1/K and then does the same.
 *   4. Icons placed next to a text read the measured text size [0x374E9E4] at 0x4B3041 and 0x4B30C2: both reads go
 *      through WidthStub, which scales it by K.
 *   K = ratio / (16/9). The fixes need the game's 16:9 mode, which the mod forces on wide screens.
 *
 * Every site is checked against its original bytes; nothing is patched if they do not match.
 * Settings in TrilogyTweaks.ini next to the .asi; log in TrilogyTweaks.log.
 */
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>

#define SITE_CAMERA   0x004C1A32u   /* mov ecx, imm32 (16:9 camera aspect) */
#define SITE_STUD     0x004B1728u   /* mov dword [esi+0x14], 1.0 (7 bytes) */
#define STUD_RESUME   0x004B172Fu
#define SITE_TEXT     0x00505A70u   /* jmp 0x55FDE6 (stolen bytes) */
#define STOLEN_TEXT   0x0055FDE6u   /* mov eax, [0x407E1BC]; jmp 0x505A75 */
#define TEXT_RESUME   0x00505A75u
#define SITE_WIDTH1   0x004B3041u   /* fld dword [0x374E9E4] */
#define SITE_WIDTH2   0x004B30C2u
#define BACKBUFFER_W  0x036EC0B0u   /* present parameters: back buffer width, height */
#define BACKBUFFER_H  0x036EC0B4u
#define SETTINGS_A    0x0370E610u   /* game settings; aspect mode byte at +0x0A (0 4:3, 1 16:9, 2 16:10) */
#define SETTINGS_B    0x0370DC04u
#define WIDE_MIN      1.47f         /* below this the game is left alone (4:3, 5:4) */
#define BASE_RATIO    (16.0f / 9.0f)

static const unsigned char k_orig_camera[5] = {0xB9, 0x00, 0x00, 0x10, 0x3F};
static const unsigned char k_orig_stud[7]   = {0xC7, 0x46, 0x14, 0x00, 0x00, 0x80, 0x3F};
static const unsigned char k_orig_text[5]   = {0xE9, 0x71, 0xA3, 0x05, 0x00};
static const unsigned char k_orig_stolen[10] = {0xA1, 0xBC, 0xE1, 0x07, 0x04, 0xE9, 0x85, 0x5C, 0xFA, 0xFF};
static const unsigned char k_orig_width[6]  = {0xD9, 0x05, 0xE4, 0xE9, 0x74, 0x03};

/* Factors read by the hook stubs. 1.0 = no change. */
float g_k = 1.0f;    /* ratio / (16/9): flying-effect start x and size, measured text size */
float g_kt = 1.0f;   /* (16/9) / ratio: text x */

static FILE *g_log;
static char g_ini[MAX_PATH + 8];
static float g_fixed_ratio;   /* 0 = auto */

/* ---- hook stubs (called from game code, registers as the game left them) ------------------------------------ */

extern void StudStub(void), TextStub(void), WidthStub(void);

__asm__(
    ".intel_syntax noprefix\n"
    ".text\n"
    ".globl _StudStub\n"
    "_StudStub:\n"                         /* esi = effect record + 0x3C */
    "    fld dword ptr [esi+0x0c]\n"
    "    fmul dword ptr [_g_k]\n"
    "    fstp dword ptr [esi+0x0c]\n"      /* record+0x48: start x */
    "    fld dword ptr [esi+0x24]\n"
    "    fmul dword ptr [_g_k]\n"
    "    fstp dword ptr [esi+0x24]\n"      /* record+0x60: start size */
    "    mov dword ptr [esi+0x14], 0x3f800000\n"   /* displaced instruction */
    "    push 0x4B172F\n"
    "    ret\n"
    ".globl _TextStub\n"
    "_TextStub:\n"                         /* entry of FUN_00505a70: [esp+4] str, [esp+8] x */
    "    fld dword ptr [esp+8]\n"
    "    fmul dword ptr [_g_kt]\n"
    "    fstp dword ptr [esp+8]\n"
    "    mov eax, dword ptr ds:[0x407E1BC]\n"      /* the stolen instruction: stack frame size for __chkstk */
    "    push 0x505A75\n"
    "    ret\n"
    ".globl _WidthStub\n"
    "_WidthStub:\n"
    "    fld dword ptr ds:[0x374E9E4]\n"
    "    fmul dword ptr [_g_k]\n"
    "    ret\n"
    ".att_syntax\n");

/* ---- helpers --------------------------------------------------------------------------------------------- */

static void Log(const char *fmt, ...)
{
    va_list ap;

    if (!g_log)
        return;
    va_start(ap, fmt);
    vfprintf(g_log, fmt, ap);
    va_end(ap);
    fputc('\n', g_log);
    fflush(g_log);
}

static int Write(uintptr_t addr, const void *bytes, size_t len)
{
    DWORD old;

    if (!VirtualProtect((void *)addr, len, PAGE_EXECUTE_READWRITE, &old))
        return 0;
    memcpy((void *)addr, bytes, len);
    VirtualProtect((void *)addr, len, old, &old);
    FlushInstructionCache(GetCurrentProcess(), (void *)addr, len);
    return 1;
}

static int Branch(uintptr_t site, unsigned char op, const void *target, size_t len)
{
    unsigned char b[8];
    int rel = (int)((uintptr_t)target - (site + 5));

    b[0] = op;                      /* 0xE9 jmp or 0xE8 call */
    memcpy(b + 1, &rel, 4);
    memset(b + 5, 0x90, len - 5);
    return Write(site, b, len);
}

/* "auto", "16:9", "21:9", "3840:1080", "2.37" -> ratio (0 = auto) */
static float ParseRatio(const char *s)
{
    float a, b;

    while (*s == ' ' || *s == '\t')
        s++;
    if (!*s || !_strnicmp(s, "auto", 4))
        return 0.0f;
    if (sscanf(s, "%f:%f", &a, &b) == 2 && a > 0 && b > 0)
        return a / b;
    if (sscanf(s, "%f", &a) == 1 && a > 0.5f && a < 10.0f)
        return a;
    return 0.0f;
}

static float CurrentRatio(void)
{
    int w, h;

    if (g_fixed_ratio > 0.0f)
        return g_fixed_ratio;
    w = *(volatile int *)BACKBUFFER_W;
    h = *(volatile int *)BACKBUFFER_H;
    if (w < 320 || h < 200 || w > 16384 || h > 16384)
        return 0.0f;
    return (float)w / (float)h;
}

/* Apply a ratio: camera aspect, factors, 16:9 mode. Below WIDE_MIN everything goes back to the game's values. */
static void ApplyRatio(float r)
{
    unsigned char imm[5] = {0xB9, 0, 0, 0, 0};
    float aspect = 0.5625f;

    if (r >= WIDE_MIN) {
        aspect = 1.0f / r;
        g_k = r / BASE_RATIO;
        g_kt = BASE_RATIO / r;
        *(volatile unsigned char *)(SETTINGS_A + 0x0A) = 1;
        *(volatile unsigned char *)(SETTINGS_B + 0x0A) = 1;
    } else {
        g_k = 1.0f;
        g_kt = 1.0f;
    }
    memcpy(imm + 1, &aspect, 4);
    Write(SITE_CAMERA, imm, sizeof imm);
}

static DWORD WINAPI Install(LPVOID unused)
{
    char buf[64];
    float last = -1.0f;
    (void)unused;

    if (memcmp((void *)SITE_CAMERA, k_orig_camera, sizeof k_orig_camera) ||
        memcmp((void *)SITE_STUD, k_orig_stud, sizeof k_orig_stud) ||
        memcmp((void *)SITE_TEXT, k_orig_text, sizeof k_orig_text) ||
        memcmp((void *)STOLEN_TEXT, k_orig_stolen, sizeof k_orig_stolen) ||
        memcmp((void *)SITE_WIDTH1, k_orig_width, sizeof k_orig_width) ||
        memcmp((void *)SITE_WIDTH2, k_orig_width, sizeof k_orig_width)) {
        Log("Expected code not found, not patching (not LEGO Star Wars II 1.0?)");
        return 0;
    }

    GetPrivateProfileStringA("TrilogyTweaks", "AspectRatio", "auto", buf, sizeof buf, g_ini);
    g_fixed_ratio = ParseRatio(buf);

    if (!Branch(SITE_STUD, 0xE9, (void *)StudStub, sizeof k_orig_stud) ||
        !Branch(SITE_TEXT, 0xE9, (void *)TextStub, sizeof k_orig_text) ||
        !Branch(SITE_WIDTH1, 0xE8, (void *)WidthStub, sizeof k_orig_width) ||
        !Branch(SITE_WIDTH2, 0xE8, (void *)WidthStub, sizeof k_orig_width)) {
        Log("VirtualProtect failed, patch incomplete");
        return 0;
    }
    if (g_fixed_ratio > 0.0f)
        Log("Installed: AspectRatio %s (%.4f)", buf, g_fixed_ratio);
    else
        Log("Installed: AspectRatio auto (from the game's resolution)");

    /* Follow the resolution: the back buffer size is known only once the device exists, and can change in the
     * options menu. Cheap: a few reads every 200 ms, a write only when the ratio changes. */
    for (;;) {
        float r = CurrentRatio();

        if (r > 0.0f && (r < last - 0.001f || r > last + 0.001f)) {
            ApplyRatio(r);
            if (r >= WIDE_MIN)
                Log("Ratio %.4f: camera aspect %.5f, HUD factor %.4f", r, 1.0f / r, g_k);
            else
                Log("Ratio %.4f: narrower than %.2f, game left unchanged", r, WIDE_MIN);
            last = r;
        } else if (r >= WIDE_MIN) {
            /* keep the game's 16:9 mode on (the options menu can switch it off) */
            *(volatile unsigned char *)(SETTINGS_A + 0x0A) = 1;
            *(volatile unsigned char *)(SETTINGS_B + 0x0A) = 1;
        }
        Sleep(200);
    }
    return 0;
}

BOOL WINAPI DllMain(HINSTANCE inst, DWORD reason, LPVOID reserved)
{
    (void)reserved;
    if (reason == DLL_PROCESS_ATTACH) {
        char path[MAX_PATH];
        char *dot;

        DisableThreadLibraryCalls(inst);
        GetModuleFileNameA(inst, path, MAX_PATH);
        dot = strrchr(path, '.');
        if (dot) *dot = 0;
        snprintf(g_ini, sizeof g_ini, "%s.ini", path);
        strncat(path, ".log", MAX_PATH - strlen(path) - 1);
        g_log = fopen(path, "w");
        Log("TrilogyTweaks 1.0");
        CloseHandle(CreateThread(NULL, 0, Install, NULL, 0, NULL));
    }
    return TRUE;
}
