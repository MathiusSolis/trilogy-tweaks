# TrilogyTweaks: build with the i686 MinGW-w64 toolchain (Arch/CachyOS: pacman -S mingw-w64-gcc python)
CC      = i686-w64-mingw32-gcc
PYTHON  = python3
CFLAGS  = -O2 -Wall -Wextra -masm=att
LDFLAGS = -shared -s -static-libgcc
VERSION = 1.0

all: TrilogyTweaks.asi

TrilogyTweaks.asi: src/trilogytweaks.c
	$(CC) $(CFLAGS) $(LDFLAGS) -o $@ src/trilogytweaks.c

dist: TrilogyTweaks.asi
	@mkdir -p dist
	$(PYTHON) -c "import zipfile; z=zipfile.ZipFile('dist/TrilogyTweaks-$(VERSION).zip','w',zipfile.ZIP_DEFLATED); [z.write(f) for f in ('TrilogyTweaks.asi','TrilogyTweaks.ini','README.md','LICENSE')]; z.close()"
	@echo "dist/TrilogyTweaks-$(VERSION).zip"

clean:
	rm -rf TrilogyTweaks.asi dist

.PHONY: all dist clean
