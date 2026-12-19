# trilogy-tweaks

> **Hecho con IA.** Todo lo técnico de este repositorio lo hizo Claude, el asistente de IA de Anthropic: la
> ingeniería inversa, el código y la documentación. Trabajamos juntos sobre el juego en vivo: yo probé cada paso y
> decidí cómo tenía que quedar, y el resultado es el que buscaba. No revisé el código en detalle; soy programador,
> pero no especialista en bajo nivel/x86 ni en modding de juegos. Por eso dejé aquí todo lo necesario para comprobar,
> recompilar o mejorar el trabajo, por si alguien con esa experiencia quiere revisarlo o llevarlo más lejos. Ver
> [docs/RESEARCH.md](docs/RESEARCH.md) (en inglés).

[English](README.md) · **Español**

**trilogy-tweaks** es una corrección panorámica para **LEGO Star Wars II: The Original Trilogy** (PC, 2006,
versión 1.0). Se basa en [SagaTweaks](https://github.com/rootBrz/SagaTweaks), un parche para The Complete Saga: los
dos juegos usan el mismo motor de TT Games.

El juego solo conoce 4:3, 16:9 y 16:10 y estira cualquier cosa más ancha. Con trilogy-tweaks la imagen sigue la forma
real de tu pantalla (21:9, 32:9, cualquier forma). El mundo se ensancha hacia los lados, mientras que el HUD, el
texto y los menús se mantienen en una composición 16:9 centrada, así nada se estira ni se desparrama.

## Qué hace

### Pantalla panorámica

| Corrección | Resultado | Probado |
|---|---|---|
| Cámara | El mundo conserva sus proporciones y muestra más a los lados (Hor+) | 2560x1080 (21:9), 3840x1080 y 5120x1440 (32:9) |
| HUD y texto | Permanecen en un área 16:9 centrada, cada texto junto a su icono | 32:9 |
| Piezas voladoras | Una pieza recogida vuela al contador desde donde estaba, con su tamaño | 21:9, 32:9 |
| Iconos junto a un texto | El contador de piezas de la cantina mantiene su espaciado moneda, dígitos, moneda | 32:9 |

En pantallas 4:3 y 5:4 el juego queda como está.

## Otras versiones

Este mod está hecho para la versión indicada en los requisitos. Si el mod no reconoce el ejecutable, no toca nada y
lo indica en el registro. Para cualquier otra versión, el código está abierto: las direcciones y cómo se encontró
cada una están en [docs/RESEARCH.md](docs/RESEARCH.md) (en inglés), así que se puede adaptar, a mano o con ayuda de
una IA.

## Instalación

Por ahora no hay releases para descargar: hay que compilarlo (ver [Compilar desde el código fuente](#compilar-desde-el-código-fuente)).
Más adelante se publicarán releases listas para usar.

Requisitos:
- **LEGO Star Wars II: The Original Trilogy, versión 1.0 para PC** (`LegoStarWarsII.exe`). Las otras versiones se
  detectan y no se tocan (ver el registro).
- Un cargador de ASI: [Ultimate ASI Loader](https://github.com/ThirteenAG/Ultimate-ASI-Loader), compilación Win32,
  renombrado a **`dinput8.dll`** (el juego carga DirectInput 8).

Pasos:
1. Compila `TrilogyTweaks.asi` y `TrilogyTweaks.ini` (ver [Compilar desde el código fuente](#compilar-desde-el-código-fuente)).
2. Copia `dinput8.dll`, `TrilogyTweaks.asi` y `TrilogyTweaks.ini` a la carpeta del juego, junto a
   `LegoStarWarsII.exe`.
3. En las opciones del juego, activa el **modo panorámico** (`NU_PCWIDESCREEN 1` en `nuconfig.txt`). El mod también
   lo fuerza en pantallas panorámicas.
4. Inicia el juego. `TrilogyTweaks.log` aparece junto al `.asi`. Debería decir `Installed` y la relación de aspecto
   que encontró, por ejemplo `Ratio 3.5556: camera aspect 0.28125, HUD factor 2.0000` en 32:9.

Para desinstalar, borra `TrilogyTweaks.asi`.

### Linux / Steam Deck (Proton, Lutris)

- **Cargar el cargador de ASI.** Wine solo usa un `dinput8.dll` nativo si se lo indicas. Agrega esta variable de
  entorno (Lutris: opciones del juego, opciones del sistema, variables de entorno; Steam: opciones de lanzamiento
  `WINEDLLOVERRIDES="dinput8=n,b" %command%`):
  ```
  WINEDLLOVERRIDES=dinput8=n,b
  ```
- **Resoluciones que faltan.** Proton ofrece a los juegos su propia lista de modos a pantalla completa, que puede no
  incluir tu resolución (3840x1080 en un monitor de 5120x1440, por ejemplo); entonces el juego vuelve a 640x480. No
  es un problema del juego ni del mod. Agrega el modo con GE-Proton:
  ```
  WINE_FULLSCREEN_FSR=1
  WINE_FULLSCREEN_FSR_CUSTOM_MODE=3840x1080
  ```
- **Tasa de fotogramas.** Bajo Proton el juego corre a la frecuencia de refresco real del monitor (120 fps en una
  pantalla de 120 Hz, sin importar lo que diga `NU_PCREFRESH`), y algunas mecánicas fallan por encima de 60 fps (los bloques
  empujables no se deslizan). Limítala:
  ```
  DXVK_FRAME_RATE=60
  ```
- Los ajustes del juego están en `drive_c/users/<user>/AppData/Local/Lucasarts/LEGO Star Wars II/nuconfig.txt`
  (`NU_PCRESW`, `NU_PCRESH`). El juego reescribe el archivo al salir, así que edítalo con el juego cerrado.

## Configuración (`TrilogyTweaks.ini`)

```ini
[TrilogyTweaks]
AspectRatio = auto
```

| Valor | Significado |
|---|---|
| `auto` (predeterminado) | La forma de la resolución del juego. Sigue los cambios de resolución hechos en el menú de opciones. |
| `16:9`, `16:10`, `21:9`, `32:9`, cualquier `ancho:alto` (p. ej. `3840:1080`) | Fuerza esa proporción. |
| un número, p. ej. `2.37` | Fuerza esa relación ancho / alto. |

Si fuerzas una forma distinta a la de tu pantalla, la imagen se ve estirada. Sirve para jugar en ventana o para
hacer pruebas.

## Compilar desde el código fuente

En Arch / CachyOS:

```sh
sudo pacman -S mingw-w64-gcc python
make          # builds TrilogyTweaks.asi
make dist     # dist/TrilogyTweaks-1.0.zip: TrilogyTweaks.asi, TrilogyTweaks.ini, README.md, LICENSE
```

En otros sistemas sirve cualquier toolchain MinGW-w64 i686. Todo trilogy-tweaks está en `src/trilogytweaks.c`, y el
código del parche (rutinas x86 pequeñas) va dentro del mismo archivo.

## Cómo funciona (versión corta)

- Los archivos `.asi` son DLL normales de Windows con otra extensión; el cargador de ASI (`dinput8.dll`) carga todos
  los `.asi` de la carpeta.
- El juego tiene tres modos de aspecto, cada uno con un aspecto de cámara fijo (4:3 0.75, 16:9 0.5625, 16:10 0.625),
  que se define en cada fotograma en la configuración de cámara `FUN_004c1900`. En el modo 16:9 el mod escribe en su
  lugar la altura / ancho reales.
- El HUD se dibuja con una proyección 16:9 fija, así que sigue siendo una composición 16:9 centrada. Hay tres cosas que no la
  seguían, y se corrigen con K = ratio / (16/9):
  - el texto se coloca en fracciones del ancho real de la pantalla: su x se escala por 1 / K;
  - el efecto de "volar al contador" calcula su punto de partida y su tamaño con la cámara del mundo: la x inicial y el
    tamaño se escalan por K;
  - los iconos colocados junto a un texto usan el tamaño medido del texto, que se escala por K.
- El mod comprueba primero los bytes originales en cada dirección parcheada y no hace nada si difieren. Cada 200 ms
  lee el tamaño del búfer trasero del juego y actualiza los factores cuando cambia la forma.

Los detalles, las direcciones y cómo se encontró cada una están en [docs/RESEARCH.md](docs/RESEARCH.md) (en inglés).

## Planificado (no incluido en esta versión)

Esto está planeado para versiones futuras; no se ha descartado.

- **Tasas de fotogramas por encima de 60 fps** sin romper la física ni los temporizadores, como hace SagaTweaks en
  The Complete Saga. El motor ya usa un tiempo de fotograma medido, así que la mayor parte del juego funciona a
  120 fps, pero algunas mecánicas no: los bloques empujables no se deslizan. Los primeros hallazgos están en
  [docs/RESEARCH.md](docs/RESEARCH.md) (en inglés).
- **Tirones** en algunos lugares (sobre todo en el primer nivel). [complete-tweaks](https://github.com/MathiusSolis/complete-tweaks)
  ya los corrige en The Complete Saga.
- **Escenas y pantalla de título:** no se revisaron en detalle con relaciones de aspecto muy anchas; en The Complete
  Saga ambas necesitaron su propia corrección.
- Un ajuste del **campo de visión (FOV)** de la cámara. En pantallas muy panorámicas el juego puede sentirse como
  con zoom; el ajuste de FOV aleja un poco la cámara para que veas más a tu alrededor.

## Estructura del repositorio

```
src/trilogytweaks.c     the mod: checks the game, reads the INI, writes the patches, follows the resolution
TrilogyTweaks.ini       default configuration
asm/velrebuild.s        frame-rate experiment (contact velocity), not used by the mod
tools/research/         scripts used while reverse engineering, on Linux, against the running game
tools/modes/modes.c     lists the display modes Windows / Direct3D 9 report (used to find the Proton mode issue)
tools/ghidra/           headless Ghidra script used to decompile functions
docs/RESEARCH.md        reverse-engineering notes and findings
```

## Errores y colaboración

Si encuentras un error, algo que no funciona bien o un problema nuevo del juego, por ejemplo a tasas de FPS altas, abre
un [issue](https://github.com/MathiusSolis/trilogy-tweaks/issues) en este repositorio. Ayuda mucho que indiques:
- en qué nivel y en qué momento ocurre;
- a cuántos FPS juegas, y si es en Windows o Linux;
- si también pasa sin el mod;
- el archivo de registro del mod (`TrilogyTweaks.log`).

Si quieres corregirlo tú, las pull requests son bienvenidas. La idea es reunir las mejoras aquí, para que les sirvan a
todos.

## Relacionado

Correcciones del mismo tipo, hechas de la misma manera, para los otros juegos de la serie:
- LEGO Star Wars (2005): [lsw-tweaks](https://github.com/MathiusSolis/lsw-tweaks).
- LEGO Star Wars: The Complete Saga: [complete-tweaks](https://github.com/MathiusSolis/complete-tweaks).
- LEGO Pirates of the Caribbean: [pirates-tweaks](https://github.com/MathiusSolis/pirates-tweaks).
- LEGO Indiana Jones: The Original Adventures: [indy-tweaks](https://github.com/MathiusSolis/indy-tweaks).
- LEGO Indiana Jones 2: The Adventure Continues: [indy-adventures-tweaks](https://github.com/MathiusSolis/indy-adventures-tweaks).
- LEGO Batman 2: DC Super Heroes: [lego-batman2-tweaks](https://github.com/MathiusSolis/lego-batman2-tweaks).
- The LEGO Movie Videogame: [lego-movie-tweaks](https://github.com/MathiusSolis/lego-movie-tweaks).
- LEGO Jurassic World: [lego-jurassic-world-tweaks](https://github.com/MathiusSolis/lego-jurassic-world-tweaks).
- LEGO Marvel's Avengers: [lego-marvel-avengers-tweaks](https://github.com/MathiusSolis/lego-marvel-avengers-tweaks).
- LEGO Marvel Super Heroes: [lego-marvel-super-heroes-tweaks](https://github.com/MathiusSolis/lego-marvel-super-heroes-tweaks).
- LEGO Harry Potter: Years 5-7: [lego-harry-potter-years-5-7-tweaks](https://github.com/MathiusSolis/lego-harry-potter-years-5-7-tweaks).
- LEGO Harry Potter Collection: [lego-harry-potter-collection-tweaks](https://github.com/MathiusSolis/lego-harry-potter-collection-tweaks).

## Créditos

- [SagaTweaks](https://github.com/rootBrz/SagaTweaks) de rootBrz: su trabajo sobre la relación de aspecto en The
  Complete Saga sirvió para encontrar el mismo código en LEGO Star Wars II. No se incluye código de SagaTweaks.
- [Ultimate ASI Loader](https://github.com/ThirteenAG/Ultimate-ASI-Loader) de ThirteenAG.
- Herramientas: Ghidra, capstone, gdb, Linux `perf`, GNU binutils / MinGW-w64.

## Licencia

GPL-3.0-only, ver [LICENSE](LICENSE). LEGO, Star Wars y el juego pertenecen a sus respectivos propietarios. Este
repositorio no contiene archivos del juego.
