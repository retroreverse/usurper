@ECHO OFF
REM ========================================================================
REM  Usurper v0.21a (DOS 16-bit) - Plain DOS Build Script
REM  Requires: Borland Pascal 7.01 (BPC.EXE + TPC.EXE + TASM + TPUMOVER +
REM            Turbo Vision 2.0 TPUs) and official GPL source tree.
REM  Note: Build patched CRT units from SRC\CRT_2010\ and SRC\CRT_CONV\
REM        first for byte-exact binaries (see README.md).
REM ========================================================================
IF NOT EXIST OUT MD OUT

ECHO Building converters (TPC 7.01)...
CD SRC\CONVERTERS
FOR %%P IN (017TO018 019TO020) DO (
  TPC /$F+ /$G+ /$O+ /$R+ /$Q+ /$S+ /$I+ %%P.PAS
  IF ERRORLEVEL 1 GOTO FAIL
  COPY /Y %%P.EXE ..\..\OUT\ >NUL
)
CD ..\..

ECHO Build USURPER.{EXE,OVR} and EDITOR.{EXE,OVR} with BPC.EXE using BPC.CFG
ECHO from the official GPL SOURCE.7z tree (see README.md for exact flags).
GOTO END
:FAIL
ECHO *** BUILD FAILED ***
:END
