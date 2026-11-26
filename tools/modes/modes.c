#include <windows.h>
#include <d3d9.h>
#include <stdio.h>
int main(void)
{
    FILE *o = fopen("modes.txt", "w");
    DEVMODEA dm; dm.dmSize = sizeof dm;
    for (DWORD i = 0; EnumDisplaySettingsA(NULL, i, &dm); i++)
        fprintf(o, "gdi %lux%lu @%lu bpp%lu\n", dm.dmPelsWidth, dm.dmPelsHeight, dm.dmDisplayFrequency, dm.dmBitsPerPel);
    IDirect3D9 *d = Direct3DCreate9(D3D_SDK_VERSION);
    if (d) {
        UINT n = d->lpVtbl->GetAdapterModeCount(d, 0, D3DFMT_X8R8G8B8);
        for (UINT i = 0; i < n; i++) {
            D3DDISPLAYMODE m;
            d->lpVtbl->EnumAdapterModes(d, 0, D3DFMT_X8R8G8B8, i, &m);
            fprintf(o, "d3d9 %ux%u @%u fmt%d\n", m.Width, m.Height, m.RefreshRate, m.Format);
        }
    }
    fclose(o);
    return 0;
}
