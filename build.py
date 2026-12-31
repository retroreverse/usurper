#!/usr/bin/env python3
"""Clean, deterministic byte-exact rebuild of Usurper v0.21a DOS binaries from source.

    python3 build.py [TARGET ...]

Targets (default: all):
    EDITOR      -> EDITOR.EXE, EDITOR.OVR       (from SOURCE.7z/EDITOR + COMMON)
    USURPER     -> USURPER.EXE, USURPER.OVR     (from SOURCE.7z/USURPER + DOS + COMMON)
    020to20e    -> 020to20e.EXE                 (from SOURCE.7z/USURPER/OLD/CONVERTC.PAS)
    019to020    -> 019to020.EXE                 (from src/converters/019TO020.PAS)
    017TO018    -> 017TO018.EXE                 (from src/converters/017TO018.PAS)

Every run deletes build/ and out/, verifies SHA-256 of the read-only archive and stock
Borland Pascal 7.01 toolchain, re-extracts references and GPL sources from usurp021a.7z,
builds both patched Crt RTLs from source (TASM + TPC + TPUMOVER under emu2), compiles
every binary with pure compiler/linker output (ZERO binary patching), and verifies
`cmp -s` exit 0 + SHA-256 against the freshly extracted references.
"""
import hashlib
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
TOOLS = ROOT / "toolchain" / "bp701"
BUILD = ROOT / "build"
OUT = ROOT / "out"
EMU2 = Path(os.environ.get('RETRO_WORKSPACE', '.')) / 'tools/emu2/emu2'
ARCHIVE = Path.home().joinpath("Claude/ibw/bbs/doors/usurp021a.7z")
ARCHIVE_SHA = "8b6f80d9dd845a167a6bc0abbb553e43db44ead4d1d183a9097cb6724570687f"

TOOLHASH = {
    "APP.TPU": "4aba71e1ba49392a7a4254072fa682973556c703a1f3ac29bc641ce57a5628ba",
    "BPC.EXE": "00542e7c42e444915c0427ff6b4dd5b5e908f772473a88a2431055965eff2bf6",
    "COLORSEL.TPU": "f86eca6e64f793c46e78c2bd4220f76a8100268ec47a830502b23f4865a65b4b",
    "DIALOGS.TPU": "51d6cb1166ae834c6b1348c640f898009941bb48b327247d0316a891d370594e",
    "DPMI16BI.OVL": "d6dddcdbcc7a14f6dfb8a363e2205af2ff06aba69c29f3e2f2aeb2ed66d48eb5",
    "DRIVERS.TPU": "18924d1a6305c6396936c32d58159b6c9efdfb10289df44f1109b9a571ad808d",
    "EDITORS.TPU": "ef74ed5decf35036d14d9505454cdba90f1884547773ee48b77643781fcb86f9",
    "HISTLIST.TPU": "5dabdbc8aa8a078f42268116ab1def9d55e59f34fb30900aaf975782dc245896",
    "MEMORY.TPU": "9ff14d0e5cc4d67e3a75c5aedc0929a39b6530e6cc7e560b09c45f908c8e19aa",
    "MENUS.TPU": "2b6b2175425f139b3b0c5843b00c0a0320286bacca53758fd3a3e2aeae35756e",
    "MSGBOX.TPU": "62602f6068a39697db1d6c9f8ca2b47a3f5211d19bfcda1f99941f931cfb25d7",
    "OBJECTS.TPU": "364958a6e908e7f7b51267571c61da811be8793926d5bedbd1c81b215c0ee2b5",
    "OUTLINE.TPU": "4b4c6d1d58c4ffb7b4c954751bffee21aaa5bbd85333eec71978e5b0b21b1599",
    "RTM.EXE": "bf42b4a18cdc579314fa31aee5beb99e339c6023b2367f143360fede9283b421",
    "SE.ASM": "424fd5e3570714af8d1611bec4476204b44ff5a55357e884fa799ff459d9846e",
    "STDDLG.TPU": "cdf8cda29436ad160a06cd7a24f332f76776bffb2c8ffa5de1be88f3dda34348",
    "STRINGS.TPU": "0b02f544adb90d38fb9e260a5a2f7dea937309e81a47aafe89a6b7e0d24a2f61",
    "TASM.EXE": "c2fbb4bb57a34815f337046a2ec476b6b5c8a4e29a7e65aab407b0d77b440869",
    "TEXTVIEW.TPU": "97bd93885e7819ed545f0125f8011a591aed56ba279a95e853511555a61759ee",
    "TPC.EXE": "72211facc2159c758fd6db2a6076517568d82654f1a6b92539745af50274e3f0",
    "TPUMOVER.EXE": "ef736c74752f029faf4151b9c190f81f1a4eaca189cdbcc6f5f8071f0913787b",
    "TURBO.TPL": "025cf348b34b737f7db84e98b77041d25c7d62e6210e2c410e660f5149c05896",
    "VALIDATE.TPU": "2af74fd94557a2256fcea323efd143c59ffcd41a1f5dbe438cf42a93ce4468a8",
    "VIEWS.TPU": "30903871d0b3de3c0e1427180a1e30f9113182dc3172a355c49f1cfe2ece58de",
    "WINDOS.TPU": "e7616d1492c2701f5d6af313179923d5e543dbb8cb402ee9ec59050e97991f7e",
}

BPC_CFG = (
    "/EOUT\r\n/R\r\n"
    "/$A+\r\n/$B-\r\n/$D+\r\n/$E+\r\n/$F+\r\n/$G+\r\n/$I-\r\n/$L+\r\n/$N-\r\n"
    "/$O+\r\n/$P-\r\n/$Q-\r\n/$R-\r\n/$S-\r\n/$T-\r\n/$V-\r\n/$X+\r\n/$Y+\r\n"
    "/B\r\n/GD\r\n"
)

CRT_2010_MODS = [
    "CRTINIT", "CRTDELAY", "CRTTCOL", "CRTTBG", "CRTBRK", "CRTIO",
    "CRTKEY", "CRTCLS", "CRTVID", "CRTWIN", "CRTMODE", "CRTGOTO",
    "CRTWX", "CRTWY", "CRTEOL", "CRTUNUS",
]

ALL_TARGETS = ["EDITOR", "USURPER", "020to20e", "019to020", "017TO018"]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_emu2(cwd: Path, args: list[str]) -> None:
    env = dict(os.environ, EMU2_DRIVE_C=str(cwd))
    r = subprocess.run(
        [str(EMU2), *args],
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
    )
    if r.returncode != 0:
        raise RuntimeError(f"emu2 {args} failed (rc={r.returncode}):\n{r.stdout}{r.stderr}")


def run_dosbox(work: Path, lines: list[str], timeout: int = 180) -> None:
    """Run DPMI Borland Pascal 7.01 (BPC.EXE) inside headless dosbox-staging."""
    (work / "RUN.BAT").write_bytes(
        ("\r\n".join(["@echo off", *lines, ""])).encode("cp437")
    )
    env = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", TZ="UTC")
    for k in ("DISPLAY", "WAYLAND_DISPLAY"):
        env.pop(k, None)
    cmd = [
        "timeout", str(timeout), "dosbox-staging", "--noprimaryconf", "--nolocalconf",
        "-set", "output=surface", "-set", "nosound=true",
        "-set", "cpu_cycles=max", "-set", "memsize=32",
        "-c", f"mount c {work}", "-c", "c:", "-c", "call RUN.BAT", "-c", "exit",
    ]
    with open(work / "dosbox.log", "w") as log:
        r = subprocess.run(cmd, env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT)
    if r.returncode != 0:
        raise RuntimeError(f"dosbox-staging failed (rc={r.returncode}) in {work}")


def extract_archive() -> None:
    """Freshly extract reference binaries and official GPL SOURCE.7z from usurp021a.7z."""
    ref_dir = BUILD / "ref"
    src_dir = BUILD / "src"
    ref_dir.mkdir(parents=True)
    src_dir.mkdir(parents=True)
    subprocess.run(
        ["7z", "x", "-y", f"-o{ref_dir}", str(ARCHIVE)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
    )
    subprocess.run(
        ["7z", "x", "-y", f"-o{src_dir}", str(ref_dir / "SOURCE.7z")],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
    )


def build_tpl_2010() -> Path:
    """Build TURBO.TPL with the 2010 smart-linking Crt unit (enhanced kbd + VESA check + 32-bit DelayCnt)."""
    w = BUILD / "tpl_2010"
    w.mkdir(parents=True)
    for f in ("TASM.EXE", "TPC.EXE", "TPUMOVER.EXE", "TURBO.TPL"):
        shutil.copyfile(TOOLS / f, w / f)
    for p in (SRC / "crt_2010").iterdir():
        shutil.copyfile(p, w / p.name.upper())
    for m in CRT_2010_MODS:
        run_emu2(w, ["TASM.EXE", "/m2", f"{m}.ASM"])
    run_emu2(w, ["TPC.EXE", "/$D-", "CRT.PAS"])
    run_emu2(w, ["TPUMOVER.EXE", "TURBO", "-CRT", "+CRT.TPU"])
    tpl = w / "TURBO.TPL"
    if sha256(tpl) == TOOLHASH["TURBO.TPL"]:
        raise RuntimeError("Crt was not replaced in tpl_2010/TURBO.TPL")
    return tpl


def build_tpl_conv() -> Path:
    """Build TURBO.TPL with stock Borland Crt + 32-bit DelayCnt Runtime Error 200 fix."""
    w = BUILD / "tpl_conv"
    w.mkdir(parents=True)
    for f in ("TASM.EXE", "TPC.EXE", "TPUMOVER.EXE", "TURBO.TPL", "SE.ASM"):
        shutil.copyfile(TOOLS / f, w / f)
    for p in (SRC / "crt_conv").iterdir():
        shutil.copyfile(p, w / p.name.upper())
    run_emu2(w, ["TASM.EXE", "/m2", "CRT.ASM"])
    run_emu2(w, ["TPC.EXE", "/$D-", "CRT.PAS"])
    run_emu2(w, ["TPUMOVER.EXE", "TURBO", "-CRT", "+CRT.TPU"])
    tpl = w / "TURBO.TPL"
    if sha256(tpl) == TOOLHASH["TURBO.TPL"]:
        raise RuntimeError("Crt was not replaced in tpl_conv/TURBO.TPL")
    return tpl


def build_editor(tpl_2010: Path) -> list[tuple[str, str]]:
    w = BUILD / "editor"
    (w / "OUT").mkdir(parents=True)
    for p in (BUILD / "src" / "EDITOR").iterdir():
        if p.is_file() and p.suffix.upper() == ".PAS":
            shutil.copyfile(p, w / p.name.upper())
    for p in (BUILD / "src" / "COMMON").iterdir():
        if p.is_file():
            shutil.copyfile(p, w / p.name.upper())
    for p in TOOLS.iterdir():
        if p.suffix.upper() == ".TPU" or p.name.upper() in ("BPC.EXE", "DPMI16BI.OVL", "RTM.EXE"):
            shutil.copyfile(p, w / p.name.upper())
    shutil.copyfile(tpl_2010, w / "TURBO.TPL")
    (w / "BPC.CFG").write_bytes(BPC_CFG.encode("ascii"))
    run_dosbox(w, ["BPC EDITOR > LOG.TXT"])
    for fn in ("EDITOR.EXE", "EDITOR.OVR"):
        p = w / "OUT" / fn
        if not p.exists() or not p.stat().st_size:
            log = (w / "LOG.TXT").read_bytes().decode("cp437", errors="replace") if (w / "LOG.TXT").exists() else ""
            raise RuntimeError(f"EDITOR build did not produce {fn}:\n{log[-1500:]}")
        shutil.copyfile(p, OUT / fn)
    return [("EDITOR.EXE", "EDITOR.EXE"), ("EDITOR.OVR", "EDITOR.OVR")]


def build_usurper(tpl_2010: Path) -> list[tuple[str, str]]:
    w = BUILD / "usurper"
    (w / "OUT").mkdir(parents=True)
    for p in (BUILD / "src" / "USURPER").iterdir():
        if p.is_file() and p.suffix.upper() == ".PAS":
            shutil.copyfile(p, w / p.name.upper())
    for p in (BUILD / "src" / "USURPER" / "DOS").iterdir():
        if p.is_file():
            shutil.copyfile(p, w / p.name.upper())
    for p in (BUILD / "src" / "COMMON").iterdir():
        if p.is_file():
            shutil.copyfile(p, w / p.name.upper())
    for f in ("BPC.EXE", "DPMI16BI.OVL", "RTM.EXE", "STRINGS.TPU"):
        shutil.copyfile(TOOLS / f, w / f)
    shutil.copyfile(tpl_2010, w / "TURBO.TPL")
    (w / "BPC.CFG").write_bytes(BPC_CFG.encode("ascii"))
    run_dosbox(w, ["BPC USURPER > LOG.TXT"])
    for fn in ("USURPER.EXE", "USURPER.OVR"):
        p = w / "OUT" / fn
        if not p.exists() or not p.stat().st_size:
            log = (w / "LOG.TXT").read_bytes().decode("cp437", errors="replace") if (w / "LOG.TXT").exists() else ""
            raise RuntimeError(f"USURPER build did not produce {fn}:\n{log[-1500:]}")
        shutil.copyfile(p, OUT / fn)
    return [("USURPER.EXE", "USURPER.EXE"), ("USURPER.OVR", "USURPER.OVR")]


def build_converter(name: str, src_pas: Path, out_name: str, tpl_conv: Path) -> list[tuple[str, str]]:
    w = BUILD / name.lower()
    w.mkdir(parents=True)
    shutil.copyfile(TOOLS / "TPC.EXE", w / "TPC.EXE")
    shutil.copyfile(tpl_conv, w / "TURBO.TPL")
    shutil.copyfile(src_pas, w / "CONV.PAS")
    run_emu2(w, ["TPC.EXE", "/$F+", "/$G+", "/$O+", "/$R+", "/$Q+", "/$S+", "/$I+", "CONV.PAS"])
    exe = next((p for p in w.iterdir() if p.name.upper() == "CONV.EXE"), None)
    if not exe:
        raise RuntimeError(f"{name}: CONV.EXE was not produced")
    shutil.copyfile(exe, OUT / out_name)
    return [(out_name, out_name)]


def verify(built_name: str, ref_name: str) -> bool:
    built = OUT / built_name
    ref = BUILD / "ref" / ref_name
    rc = subprocess.run(["cmp", "-s", str(built), str(ref)]).returncode
    hb = sha256(built)
    hr = sha256(ref)
    ok = rc == 0 and hb == hr
    status = "PASS" if ok else "FAIL"
    print(f"{status}  {built_name:14} {built.stat().st_size:9d} B  cmp -s = {rc}  sha256 = {hb}", flush=True)
    if not ok:
        print(f"      EXPECTED       {ref.stat().st_size:9d} B               sha256 = {hr}", flush=True)
    return ok


def main(argv: list[str]) -> int:
    t0 = time.monotonic()
    # Verify archive & stock toolchain integrity
    if sha256(ARCHIVE) != ARCHIVE_SHA:
        sys.exit(f"Unexpected SHA-256 for {ARCHIVE}")
    for fname, expected in TOOLHASH.items():
        p = TOOLS / fname
        if not p.exists() or sha256(p) != expected:
            sys.exit(f"Unexpected or missing toolchain file: {p}")

    # Normalize requested targets
    norm = {t.lower(): t for t in ALL_TARGETS}
    if argv:
        want = []
        for a in argv:
            k = a.lower().replace(".exe", "").replace(".ovr", "")
            if k not in norm:
                sys.exit(f"Unknown target {a!r}; choose from: {', '.join(ALL_TARGETS)}")
            if norm[k] not in want:
                want.append(norm[k])
    else:
        want = list(ALL_TARGETS)

    # Clean build/ and out/
    for d in (BUILD, OUT):
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)

    extract_archive()

    # Build RTL TURBO.TPL variants under emu2
    tpl_2010 = build_tpl_2010() if any(t in want for t in ("EDITOR", "USURPER")) else None
    tpl_conv = build_tpl_conv() if any(t in want for t in ("020to20e", "019to020", "017TO018")) else None

    jobs = []
    for t in want:
        if t == "EDITOR":
            jobs.append((t, lambda: build_editor(tpl_2010)))
        elif t == "USURPER":
            jobs.append((t, lambda: build_usurper(tpl_2010)))
        elif t == "020to20e":
            jobs.append((t, lambda: build_converter(
                "020to20e", BUILD / "src" / "USURPER" / "OLD" / "CONVERTC.PAS", "020to20e.EXE", tpl_conv
            )))
        elif t == "019to020":
            jobs.append((t, lambda: build_converter(
                "019to020", SRC / "converters" / "019TO020.PAS", "019to020.EXE", tpl_conv
            )))
        elif t == "017TO018":
            jobs.append((t, lambda: build_converter(
                "017TO018", SRC / "converters" / "017TO018.PAS", "017TO018.EXE", tpl_conv
            )))

    outputs: list[tuple[str, str]] = []
    with ThreadPoolExecutor(max_workers=min(4, len(jobs))) as ex:
        futs = [(name, ex.submit(fn)) for name, fn in jobs]
        for name, fut in futs:
            outputs.extend(fut.result())

    fails = sum(not verify(b, r) for b, r in outputs)
    elapsed = time.monotonic() - t0
    print(f"\nCompleted {len(outputs)} files ({len(outputs) - fails}/{len(outputs)} PASS) in {elapsed:.2f}s")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
