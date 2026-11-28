# SC61860 programmer's model

Summary: Registers, internal RAM 00-5F, stack, byte order and the BCD number format of the SC61860.
Scope: the CPU as seen by machine code on every SC61860 machine; machine-specific RAM use of 30–3F and of external memory is in the per-family folders.
Sources: SHARP-1350-MLRM, UTZ82-ISA, YAGSHI-SC61860-BASICS, TOLIAS-ISA, GH-SC61BOX
Status: cited (hidden registers H, S, d: secondary sources only).

## Architecture in one paragraph

8-bit CMOS CPU, ESR-H architecture (also called "old SC"; the later SC62015 is ESR-L), 16-bit address bus (64 KB),
8-bit data bus, **no interrupts**. It has 96 bytes of internal RAM that hold the registers, the stack and the output port
latches, and an 8 KB mask ROM at 0000–1FFF holding the "command interpreter" [S:SHARP-1350-MLRM p.31, p.33] [S:UTZ82-ISA].
There is no public datasheet: Sharp's PC-1350 Machine Language Reference Manual is the official description [R:report-cpu].

## Registers outside internal RAM

| Register | Width | Use | Source |
|---|---|---|---|
| PC | 16 | program counter | [S:SHARP-1350-MLRM p.34] |
| DP | 16 | data pointer for all external-memory loads/stores; set by `LIDP`, `LIDL`, `IX`/`DX`/`IY`/`DY`, block ops | [S:SHARP-1350-MLRM p.34] |
| P | 7 | internal RAM pointer (first operand of most memory ops) | [S:SHARP-1350-MLRM p.34] |
| Q | 7 | second internal RAM pointer (block source); **set as a side effect** by many instructions, e.g. `INCA`/`DECA` set Q=02, `IX` sets Q=05 | [S:SHARP-1350-MLRM p.34] [S:UTZ82-ISA] |
| R | 7 | stack pointer into internal RAM | [S:SHARP-1350-MLRM p.34] |
| C, Z | 1 each | carry and zero flags; tested by conditional jumps; `SC` sets C=1 Z=1, `RC` sets C=0 Z=1 | [S:SHARP-1350-MLRM p.34, p.136] |
| H | 8 | hidden auxiliary register written by many instructions (`LIDP`, `LIP`, `LP`, `STP`, `FILM` …); used by `LIIH` (72). Its purpose is guesswork | [S:UTZ82-ISA] |
| d | 8 | hidden repeat counter loaded from I or J by block instructions | [S:TOLIAS-ISA p.1] [S:UTZ82-ISA] |
| S | — | listed by utz82 as "unused"; `CLRA` (23) is `LDS` with S always 0 | [S:UTZ82-ISA] |

P, Q and R are 7 bits wide internally, but read and write as bytes from the data bus [S:UTZ82-ISA].

## Internal RAM (00–5F)

| Address | Name | Use | Source |
|---|---|---|---|
| 00 | I | counter / block length for the `…W` instructions (d = I) | [S:SHARP-1350-MLRM p.35] |
| 01 | J | counter / block length for the `…B` instructions (d = J) | [S:SHARP-1350-MLRM p.35] |
| 02 | A | accumulator | [S:SHARP-1350-MLRM p.35] |
| 03 | B | second accumulator; `ADB`/`SBB` use BA as a 16-bit value, `DATA` uses BA as an address | [S:SHARP-1350-MLRM p.35] [S:UTZ82-ISA] |
| 04, 05 | XL, XH | pointer used by `IX`/`DX`/`IXL`/`DXL` (load through X) | [S:SHARP-1350-MLRM p.35] |
| 06, 07 | YL, YH | pointer used by `IY`/`DY`/`IYS`/`DYS` (store through Y) | [S:SHARP-1350-MLRM p.35] |
| 08–0B | K, L, M, N | general purpose; M and N are also called V and W | [S:SHARP-1350-MLRM p.35-36] [S:UTZ82-ISA] |
| 0C–0F | — | free / bottom of the stack area | [S:TOLIAS-ISA p.1] |
| 10–17 | Xreg | BCD operation register X (8-byte number format) | [S:SHARP-1350-MLRM p.151] |
| 18–1F | Yreg | BCD operation register Y | [S:SHARP-1350-MLRM p.151] |
| 20–27 | Zreg | BCD operation register Z | [S:SHARP-1350-MLRM p.168] |
| 28–2F | Wreg | BCD operation register W | [S:UTZ82-ISA] |
| 30–3F | — | used by the system and the BASIC interpreter; do not change | [S:UTZ82-ISA] |
| 40–5B | stack | system stack, starts at 5B and grows **down** (R points to the top) | [S:SHARP-1350-MLRM p.36] |
| 5C | IA | output latch for port IA (`OUTA`) | [S:SHARP-1350-MLRM p.36, p.125] |
| 5D | IB | output latch for port IB (`OUTB`) | [S:SHARP-1350-MLRM p.36, p.125] |
| 5E | FO | output latch for port FO (`OUTF`) | [S:SHARP-1350-MLRM p.36, p.126] |
| 5F | C | control port latch (`OUTC`): display, counter reset, halt, power off, buzzer | [S:SHARP-1350-MLRM p.124] |

How deep the stack can grow before it hits the BCD registers is the program's business; 0C is the lowest
address the sources name [S:TOLIAS-ISA p.1] [S:UTZ82-ISA].

## Memory and byte order

- 0000–1FFF is the CPU's internal mask ROM. It can be executed and read with `DATA` (35), `LDPC` (56) and `MVMP` (54),
  but **not** through DP: `LDD`, `MVWD` and BASIC `PEEK` cannot read it [S:UTZ82-ISA] [S:YAGSHI-SC61860-BASICS] [R:report-cpu].
- Everything else (2000–FFFF) is external and machine-specific: RAM, BASIC ROM (often banked), LCD RAM and the gate array.
  See the per-family memory maps.
- Byte order: register pairs in internal RAM are low byte first; 16-bit operands in code are high byte first
  (see [SC61860-Instruction-Set.md](SC61860-Instruction-Set.md#encoding-rules)).
- The stack holds return addresses as 2 bytes; `CALL`/`CAL` push PC+3/PC+2 to (R−1, R−2) and `RTN` pops (R) → PCL,
  (R+1) → PCH [S:SHARP-1350-MLRM p.121, p.136].

## BCD number format (operation registers and BASIC variables)

8 bytes [S:SHARP-1350-MLRM p.23]:

| Byte | Content |
|---|---|
| 0 and high nibble of 1 | exponent, 3 BCD digits; negative exponents as complement (`997` = −3; range `901` … `099`) |
| low nibble of 1 | mantissa sign: 0 = +, 8 = − |
| 2–6 | mantissa, 10 BCD digits, decimal point after the first digit |
| 7 | computation correction (rounding digits), only used during a calculation |

(Sharp's text calls the exponent "two decimal digits". The examples show the three-nibble layout above.) Examples on the PC-1350:

| Bytes | Value |
|---|---|
| `00 30 15 00 00 00 00 00` | 1500 |
| `00 00 12 34 56 00 00 00` | 1.23456 |
| `99 70 12 34 56 78 90 00` | 0.00123456789 |
| `00 88 12 34 00 00 00 00` | −1.234 × 10⁸ |

[S:SHARP-1350-MLRM p.23]. An emulator that re-implements the PC-1251/1261/1350 number routines against the real ROMs
uses the same layout: a 3-digit ten's-complement exponent (999 = −1) and the mantissa [S:GH-SC61BOX] (`doc/norom.md`).
The digits are worked on by the block BCD instructions `ADN`/`SBN`/`ADW`/`SBW`, which run
from the highest address downward (`P−I−1 → P`) [S:UTZ82-ISA].

**Non-decimal digits (A–F).** `ADN`/`SBN` add or subtract binary and then correct like a Z80 `DAA`; when the −6
correction of a subtraction borrows, the carry is *not* set. Examples (byte before, A, result, carry):
SBN F0−10 = 80 c1, 10−0F = FB c0, 00−0F = 8B c1; ADN F0+10 = 60 c1, 9F+01 = 06 c1, AA+00 = 10 c1. The vectors are
given as matching a real machine [S:GH-SC61BOX] (`tests/test_cpu.py` 117-146); the PC-1350 BASIC depends on this when
it reads `&0` (it runs `SBN` on an exponent holding an F digit).
