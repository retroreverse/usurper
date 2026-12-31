# Usurper v0.21a DOS Byte-Exact Reconstruction

<!-- RECONSTRUCTION_STATUS -->
## Reconstruction Status

- **Version:** v0.21a
- **Platform & Compiler:** DOS 16-bit; Borland Pascal 7.01 (`BPC.EXE` + `TPC.EXE` + `TASM`)
- **Byte-Exact Status:** Byte-exact for DOS 16-bit (`cmp -s` exit 0 on all 7 DOS binaries: `USURPER.{EXE,OVR}`, `EDITOR.{EXE,OVR}`, `020to20e`, `019to020`, `017TO018`). Win32 Virtual Pascal `USURPER32.exe` & `EDITOR32.exe` are not built.
- **Humanization Status:** Humanized (official GPL source) — main game and editor compile from unmodified official GPL Pascal source; reconstructed converters and `CRT` units are cleanly named.
<!-- /RECONSTRUCTION_STATUS -->

Clean, deterministic, zero-patch rebuild of all seven 16-bit DOS binaries shipped in `/home/retroreverse/Claude/ibw/bbs/doors/usurp021a.7z` (`SOURCE.7z`).

## Run

```bash
python3 build.py
```

Every run deletes `build/` and `out/`, verifies SHA-256 of `usurp021a.7z` and the stock Borland Pascal 7.01 toolchain in `toolchain/bp701/`, re-extracts references and `SOURCE.7z`, compiles both `Crt` RTL variants from source, builds every binary without any post-compile binary patching, and checks `cmp -s` (exit 0) + SHA-256.

## Toolchain & Compiler Details

- **Compiler / RTL:** Borland Pascal 7.01 (`BPC.EXE` + `TPC.EXE` + `TURBO.TPL` 48,464 B + BP 7.01 Turbo Vision 2.0 `.TPU`s + `STRINGS.TPU`), Borland Turbo Assembler 3.2 (`TASM.EXE`), and `TPUMOVER.EXE` 7.0.
- **Emulators:**
  - `emu2` (`/home/retroreverse/agent/dedos/tools/emu2/emu2`) executes all real-mode steps: `TASM.EXE`, `TPC.EXE` (both `CRT.PAS` builds and all three converter EXEs), and `TPUMOVER.EXE`.
  - Headless `dosbox-staging` executes DPMI `BPC.EXE` for `EDITOR` and `USURPER`, because real-mode `TPC.EXE` hits `Error 1: Out of memory.` even with `/$D- /$L- /$Y-` and precompiled `.TPU`s, matching the official `BuildBP.bat` which invokes `BPC.EXE` (and `emu2` is real-mode 8086/186 only without DPMI).
- **Flags:**
  - `EDITOR` and `USURPER`: exact `BPC.CFG` from `SOURCE.7z` (`/R /$A+ /$B- /$D+ /$E+ /$F+ /$G+ /$I- /$L+ /$N- /$O+ /$P- /$Q- /$R- /$S- /$T- /$V- /$X+ /$Y+ /B /GD`).
  - `020to20e.EXE`, `019to020.EXE`, `017TO018.EXE`: `TPC.EXE /$F+ /$G+ /$O+ /$R+ /$Q+ /$S+ /$I+`.
- **Two `Crt` RTL Variants (both built from source via `TASM` + `TPC` + `TPUMOVER`):**
  1. `src/crt_2010/` (used by `EDITOR` and `USURPER`, built in 2010): smart-linking `Crt` unit split into 16 `.OBJ` modules with enhanced 101-key BIOS detection (`InitKeyboard` via `INT 16h AX=$1200` + `Seg0040:$17`), non-standard/VESA text-mode direct-video probe, EGA/VGA snow check (`INT 10h AH=$12 BL=$10`), and 32-bit `DelayCnt` Runtime Error 200 fix (+10 bytes `DSEG` over stock BP 7.01 `Crt`).
  2. `src/crt_conv/` (used by `017TO018`, `019to020`, `020to20e`, built in 2003–2007): stock Borland `CRT.PAS` + `CRT.ASM` with the 3-line 32-bit `DelayCnt` Runtime Error 200 fix (+2 bytes `DSEG`, +13 bytes code).
- **Sources:**
  - `EDITOR.{EXE,OVR}`, `USURPER.{EXE,OVR}`, and `020to20e.EXE` (`USURPER/OLD/CONVERTC.PAS`) compile directly from unmodified official GPL sources freshly extracted from `usurp021a.7z` (`SOURCE.7z`).
  - `019to020.EXE` (`src/converters/019TO020.PAS`) and `017TO018.EXE` (`src/converters/017TO018.PAS`) are earlier revisions of `CONVERTC.PAS` reconstructed from `CONVERTC.PAS` (whose unused helper routines and file-conversion blocks were carried forward from 0.17→0.18).

## Win32 Targets (Not Built)

- `USURPER32.exe` (1,936,384 B, SHA-256 `8e47d5cd66c7e33b7ad35c52f5e1d584b4b9b51d352b65a39ecbdf78d4b431b1`)
- `EDITOR32.exe` (504,832 B, SHA-256 `14c7f851a279cd7a9211c347e880cd04dccea8221f5d51f4a9bf5bc91d9ce106`)

Both are Win32 PE executables compiled with **Virtual Pascal 2.1** (`C:\VP21\BIN.W32\VPC.EXE`, `Copyright (C) 1996-2000 vpascal.com`, per `BuildVP.bat` and `VPC.CFG`). Virtual Pascal 2.1 is not installed in `/home/retroreverse/agent/dedos/toolchains/` or on the host.

### Plain DOS Build

On MS-DOS / FreeDOS / DOSBox with the period toolchain on `PATH`, run [`BUILD.BAT`](BUILD.BAT).
