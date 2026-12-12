# SC61860 instruction set

Summary: Every SC61860 opcode: encoding, bytes, cycles, flags and aliases, merged from four sources.
Scope: SC61860 (ESR-H, "old SC") in every Sharp PC-12xx/13xx/14xx/2500. Not the SC62015 (ESR-L) nor the 4-bit SC61720.
Sources: SHARP-1350-MLRM (Sharp's own list), UTZ82-ISA, YT2FSG-ISA, TOLIAS-ISA, MAME scdasm.cpp; diffed by `tools/isa_diff.py`; ROM:pc1403/extrom0a.bin (LOOP), ROM:pc1403/introm.bin (PUSH, I/J after block instructions)
Status: cited. Undocumented opcodes are not yet checked against ROM code (phase 4).

The opcode data lives in [`data/sc61860-opcodes.csv`](data/sc61860-opcodes.csv), one row per opcode, which is the
**single source of truth** for this page and for the disassembler. The tables below are generated from it by
`python3 tools/render_isa.py`. Sharp's appendix, transcribed as printed, is in
[`data/mlrm-opcodes.csv`](data/mlrm-opcodes.csv). For registers and internal RAM see
[SC61860-Programmers-Model.md](SC61860-Programmers-Model.md); for ports and timers see
[SC61860-IO-and-Timers.md](SC61860-IO-and-Timers.md); for the undocumented opcodes see
[SC61860-Undocumented.md](SC61860-Undocumented.md).

## Reading the tables

- **Mnemonics** are Sharp's names from the PC-1350 Machine Language Reference Manual (MLRM) [S:SHARP-1350-MLRM p.133-136].
  Other assemblers use other names. The *Aliases* column lists them, e.g. `PTC`/`DTC` for Sharp's `CASE1`/`CASE2` and
  `IPXL`/`IPXH` for `CUP`/`CDN` [S:UTZ82-ISA].
- **Status**: `doc` = in Sharp's list; `undoc` = absent from Sharp's list but described by several independent sources
  and/or used in Sharp ROMs; `unknown` = no source documents an effect.
- **Cycles**: `d` is the repeat count taken from I (the `…W` block instructions, `MVW`, `EXW`, `ADN`, `FILM`, `DATA`, …) or
  J (the `…B` instructions `MVB`, `EXB`). The instruction processes **d+1** bytes; d = 0 means one byte
  [S:SHARP-1350-MLRM p.84]. d = FF therefore processes 256 bytes. Sharp's ROMs do that at cold start, to clear the RAM with
  `FILD` [ROM:pc1401/bas-1401.rom@8A56] [ROM:pc1403/extrom0a.bin@41C2]; PockEmul got it wrong until
  2025 [S:POCKEMUL-SC61860-BUG-SINCE-25-YEARS]. `7/4` = condition true/false. For the length of a cycle see *Timing* below.
  The block instructions leave I and J unchanged, so one `LII`/`LIJ` serves several of them. The PC-1403 ROM relies on
  this: 060C runs `MVWD` with the I = 07 left by a preceding `MVW` or `EXWD`, without a `LII` of its own
  [ROM:pc1403/introm.bin@060C], and the far call sets J = 01 once for four `EXBD`s [ROM:pc1403/introm.bin@1D84]
  (shown for `MVW`, `EXWD`, `EXBD`; assumed for the others).
- **Flags**: `c`/`z` = set by the result, `-` = unchanged, `0`/`1` = forced (from utz82's `cz` column, which agrees with the
  MLRM's per-instruction "Flags" lines where both exist).
- **Operation**: `(P)` = internal RAM at P, `(DP)` = external memory at DP, `[P+1;P]` = a 16-bit pair, low byte at P.
  Several instructions also load the hidden register H or change Q as a side effect (e.g. `INCA` sets Q=02); those
  side effects come from utz82 and are not in Sharp's manual [S:UTZ82-ISA].

## Encoding rules

| Rule | Detail | Source |
|---|---|---|
| Opcode | always 1 byte; operands follow | [S:SHARP-1350-MLRM p.37] |
| 16-bit operands (`LIDP`, `JP`, `CALL`, `CASE1`, `CASE2` targets) | **high byte first** (`n` = high, `m` = low) | [S:SHARP-1350-MLRM p.116, p.121] |
| 16-bit values in internal RAM (X, Y, `[P+1;P]`) | **low byte at the lower address** | [S:SHARP-1350-MLRM p.35] |
| `LP l` (80–BF) | 1 byte; l = opcode − 80 (internal RAM 00–3F only) | [S:SHARP-1350-MLRM p.75] |
| `CAL ln` (E0–FF) | 2 bytes; target = ((opcode − E0) << 8) + 2nd byte, i.e. 0000–1FFF, the internal ROM | [S:SHARP-1350-MLRM p.121] |
| Relative jumps | separate opcodes for forward (`…P`, plus) and backward (`…M`, minus); 8-bit unsigned distance n; target = address of the opcode + 1 ± n | [S:SHARP-1350-MLRM p.115] |
| `LIP`/`LIQ` operand | 7 bit (P and Q address the 96-byte internal RAM) | [S:SHARP-1350-MLRM p.75] |

Because operand bytes in code are big-endian while register pairs in internal RAM are little-endian, sources that
call the CPU just "little-endian" (utz82) or "big-endian" (Yagshi, for external storage) are both half right
[S:UTZ82-ISA] [S:YAGSHI-SC61860-BASICS].

### CASE1 / CASE2 (PTC / DTC): table dispatch

`CASE1` is followed by the number of cases d (1 byte) and a return address (2 bytes, high first). `CASE2` follows,
with d entries of *compare byte, target address* and one default target address. CASE2 compares A with each compare byte and
calls the matching target, or the default one, with the CASE1 return address on the stack. Sharp gives the total length
as 4 + 3d and the cycles as 8 (CASE1) and 5 + 7d (CASE2) [S:SHARP-1350-MLRM p.117-118]. Counting the layout byte by byte gives
4 (CASE1) + 1 + 3d + 2 (CASE2 with default), so Sharp's total leaves out the CASE2 opcode and the default entry. Real ROM tables confirm the byte-by-byte layout:
the PC-1403 and PC-1401 disassemblies decode every CASE table this way and rebuild byte-identical (`disasm/`). In practice it is a call, not a jump: the
subroutine's `RTN` resumes at the CASE1 return address [S:UTZ82-ISA]. In cuasm's syntax CASE1 is `ptc d, ret` (opcode,
count, return address) and CASE2 is `dtc`, followed by one `.case` line per entry and the default as `.dw`. Other
assemblers differ: most expect the operands as `.db`/`.dw` data; AS61860 takes 3 operand bytes on `PTC` [S:UTZ82-ISA].

```
        ptc     d, ret          ; 7A d nm: number of cases, return address after the called routine
        dtc                     ; 69
        .case   r0, sub0        ; r0 is compared with A
        ...                     ; d entries
        .dw     default         ; called when nothing matched
```

### LOOP / LEAVE

`LOOP n` decrements the byte at the top of the stack (R) and jumps back n bytes while no borrow occurs;
`LEAVE` writes 0 to (R) so that the next `LOOP` ends the loop [S:SHARP-1350-MLRM p.135] [S:UTZ82-ISA]. When the loop
ends (borrow), `LOOP` drops the counter from the stack (R + 1 → R); no `POP` follows.

```
        lia     COUNT - 1
        push                    ; loop counter on the stack
L1:     ...
        loop    L1              ; (R)-1 → (R); back to L1 unless it wrapped, else the counter is popped
```

The PC-1403 ROM relies on this: the 11-pin select loops pop the counter on an exit from inside the loop, but after
`LOOP` has ended they pop nothing (one routine returns with `RTN` directly) [ROM:pc1403/extrom0a.bin@63A1]
[ROM:pc1403/extrom0a.bin@6627].

## Timing

- Cycle counts are Sharp's [S:SHARP-1350-MLRM p.133-136]. The clock is a 576 kHz or 768 kHz crystal, depending on the model
  (see [../Family/Model-Matrix.md](../Family/Model-Matrix.md)) [S:SHARP-1350-MLRM p.30].
- One instruction cycle is 3 crystal periods: 256 000 cycles/s (3.9 µs) at 768 kHz, 192 000 cycles/s (5.2 µs) at
  576 kHz. Schulze states it [S:SCHULZE-1403-SPB p.179]; Sharp's PC-1360 manual gives the BEEP period as
  (90 + 4n) × 3.9 µs [S:PC-1360-OPERATION-MANUAL-EN p.125]; MAME assumes the same [R:report-cpu]. The crystal drives
  the CPU directly; the ÷3 is the length of one cycle, not a divider.
- Measured on both crystal speeds with a loop of 256 × 256 × `WAIT 255` (17 828 869 cycles by the table: bytes
  `02 00 00 00 4E FF 41 29 04 43 29 09 37`, CALLed from BASIC). Expected at ÷2 / ÷3 / ÷4: PC-1403H 46.4 / 69.6 /
  92.9 s, PC-1401 61.9 / 92.9 / 123.8 s. Stopwatch: PC-1403H about 70 s [HW:2026-11-28 PC-1403H], PC-1401 about
  92 s [HW:2026-11-28 PC-1401]. Both fit ÷3 and the cycle counts of this table to about 1 %. The PC-125x 576 kHz
  models (other masks) were not measured: see [../Open-Questions.md](../Open-Questions.md#cpu-cycle-length).
- `WAIT n` takes 6 + n cycles and is the usual delay primitive; the 2 ms and 512 ms hardware counters are tested with
  `TEST` (see [SC61860-IO-and-Timers.md](SC61860-IO-and-Timers.md)).

## Opcode matrix

`*` = undocumented, `·` = unknown. Row = high nibble, column = low nibble.

<!-- opcodes:matrix:begin -->
| | x0 | x1 | x2 | x3 | x4 | x5 | x6 | x7 | x8 | x9 | xA | xB | xC | xD | xE | xF |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **0x** | LII | LIJ | LIA | LIB | IX | DX | IY | DY | MVW | EXW | MVB | EXB | ADN | SBN | ADW | SBW |
| **1x** | LIDP | LIDL | LIP | LIQ | ADB | SBB | · | · | MVWD | EXWD | MVBD | EXBD | SRW | SLW | FILM | FILD |
| **2x** | LDP | LDQ | LDR | CLRA* | IXL | DXL | IYS | DYS | JRNZP | JRNZM | JRNCP | JRNCM | JRP | JRM | · | LOOP |
| **3x** | STP | STQ | STR | STH* | PUSH | DATA* | · | RTN | JRZP | JRZM | JRCP | JRCM | · | · | · | · |
| **4x** | INCI | DECI | INCA | DECA | ADM | SBM | ANMA | ORMA | INCK | DECK | INCM | DECM | INA | NOPW | WAIT | CUP |
| **5x** | INCP | DECP | STD | MVDM | MVMP* | MVMD | LDPC* | LDD | SWP | LDM | SL | POP | · | OUTA | · | OUTF |
| **6x** | ANIM | ORIM | TSIM | CPIM | ANIA | ORIA | TSIA | CPIA | NOPT?* | CASE2 | NOPT* | TEST | · | · | · | CDN |
| **7x** | ADIM | SBIM | LIIH* | LIIH* | ADIA | SBIA | LIIH* | LIIH* | CALL | JP | CASE1 | HALT?* | JPNZ | JPNC | JPZ | JPC |
| **8x** | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP |
| **9x** | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP |
| **Ax** | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP |
| **Bx** | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP | LP |
| **Cx** | INCJ | DECJ | INCB | DECB | ADCM | SBCM | TSMA* | CPMA | INCL | DECL | INCN | DECN | INB | NOPW* | NOPT | · |
| **Dx** | SC | RC | SR | NOPW* | ANID | ORID | TSID | CPID* | LEAVE | NOPW* | EXAB | EXAM | · | OUTB | · | OUTC |
| **Ex** | CAL | CAL | CAL | CAL | CAL | CAL | CAL | CAL | CAL | CAL | CAL | CAL | CAL | CAL | CAL | CAL |
| **Fx** | CAL | CAL | CAL | CAL | CAL | CAL | CAL | CAL | CAL | CAL | CAL | CAL | CAL | CAL | CAL | CAL |
<!-- opcodes:matrix:end -->

## Instructions (alphabetic)

<!-- opcodes:alpha:begin -->
| Mnemonic | Op | Bytes | Cycles | Flags C Z | Operation | Status | Aliases | Notes |
|---|---|---|---|---|---|---|---|---|
| **ADB** | `14` | 1 | 5 | cz | (P)+A→(P), (P+1)+B+c→(P+1), P+1→P | doc |  |  |
| **ADCM** | `C4` | 1 | 3 | cz | (P)+A+c→(P) | doc | ACDM (MAME) |  |
| **ADIA** n | `74` | 2 | 4 | cz | A+n→A | doc |  |  |
| **ADIM** n | `70` | 2 | 4 | cz | (P)+n→(P) | doc |  |  |
| **ADM** | `44` | 1 | 3 | cz | (P)+A→(P) | doc |  |  |
| **ADN** | `0C` | 1 | 7+3d | cz | (P)+A→(P)..(P-I)+c→(P-I), P-I-1→P, BCD | doc |  |  |
| **ADW** | `0E` | 1 | 7+3d | cz | (P)+(Q)→(P)..(P-I)+(Q-I)+c→(P-I), P-I-1→P, Q-I-2→Q, BCD | doc |  |  |
| **ANIA** n | `64` | 2 | 4 | -z | A&n→A | doc |  |  |
| **ANID** n | `D4` | 2 | 6 | -z | (DP)&n→(DP), (DP)→(R-1) | doc |  | (R-1) used |
| **ANIM** n | `60` | 2 | 4 | -z | (P)&n→(P) | doc |  |  |
| **ANMA** | `46` | 1 | 3 | -z | (P)&A→(P) | doc |  |  |
| **CAL** ln | `E0-FF` | 2 | 7 | -- | PC+2→(R-1,R-2), R-2→R, nm→PC | doc |  | target ln = (op-E0)*256 + 2nd byte, i.e. 0000-1FFF only |
| **CALL** nm | `78` | 3 | 8 | -- | PC+3→(R-1,R-2), R-2→R, nm→PC | doc |  | MLRM appendix says R-3→R (sic); 2 bytes are pushed |
| **CASE1** | `7A` | 4 | 8 | -- | n→d,nm→(R-1,R-2), R-2→R | doc | PTC;PTJ;CPCAL;SETT | UTZ82 gives 9?; operands k (count) + nm (return address) |
| **CASE2** | `69` | 4+3d | 5+7d | -z | FOR i=1 TO d: IF A=n nm→PC: NEXT i, A→H | doc | DTC;DTJ;DTLRA;JST;ETC | variable length: k entries of (n, nm) + default nm |
| **CDN** | `6F` | 1 | 1+4d | -z | I→d, REPEAT d-1→d, P+1→P UNTIL I=FF\ | doc | IPXH | \ |
| **CLRA** | `23` | 1 | 2 | -- | 0→A (and H) | undoc | RA;LDS |  |
| **CPIA** n | `67` | 2 | 4 | cz | A-n | doc |  |  |
| **CPID** n | `D7` | 2 | 6? | cz | (DP)-n | undoc | SZ | may not be fully implemented |
| **CPIM** n | `63` | 2 | 4 | cz | (P)-n | doc |  |  |
| **CPMA** | `C7` | 1 | 3 | cz | (P)-A | doc |  |  |
| **CUP** | `4F` | 1 | 1+4d | -z | I→d, REPT d-1→d, P+1→P UNTIL I=FF\ | doc | IPXL;WAITI | \ |
| **DATA** | `35` | 1 | 11+4d | -- | (BA)..(BA+I)→(P).. ; reads internal ROM 0000-1FFF too | undoc | MVWP | the only block read of internal ROM |
| **DECA** | `43` | 1 | 4 | cz | A-1→A, 2→Q | doc |  |  |
| **DECB** | `C3` | 1 | 4 | cz | B-1→B, 3→Q | doc |  |  |
| **DECI** | `41` | 1 | 4 | cz | I-1→I, 0→Q | doc |  |  |
| **DECJ** | `C1` | 1 | 4 | cz | J-1→J, 1→Q | doc |  |  |
| **DECK** | `49` | 1 | 4 | cz | K-1→K, 8→Q | doc |  |  |
| **DECL** | `C9` | 1 | 4 | cz | L-1→L, 9→Q | doc |  |  |
| **DECM** | `4B` | 1 | 4 | cz | M-1→M, 10→Q | doc | DECV |  |
| **DECN** | `CB` | 1 | 4 | cz | N-1→N, 11→Q | doc | DECW |  |
| **DECP** | `51` | 1 | 2 | -- | P-1→P | doc |  |  |
| **DX** | `05` | 1 | 6 | -- | X-1→X, X→DP, 5→Q, Xl→H | doc |  |  |
| **DXL** | `25` | 1 | 7 | -- | X-1→X, X→DP, (DP)→A, 5→Q, Xl→H | doc |  |  |
| **DY** | `07` | 1 | 6 | -- | Y-1→Y, Y→DP, 7→Q, Yl→H | doc |  |  |
| **DYS** | `27` | 1 | 6 | -- | Y-1→Y, Y→DP, A→(DP), 7→Q, Yl→H | doc |  | cycles: MLRM 6, UTZ82 7 (Open-Questions) |
| **EXAB** | `DA` | 1 | 3 | -- | A↔B | doc |  |  |
| **EXAM** | `DB` | 1 | 3 | -- | A↔(P) | doc |  |  |
| **EXB** | `0B` | 1 | 6+3d | -- | (P)..(P+J)↔(Q)..(Q+J), P+J+1→P, Q+J+1→Q | doc |  |  |
| **EXBD** | `1B` | 1 | 7+6d | -- | (P)..(P+J)↔(DP)..(DP+J), P+J+1→P, DP+J→DP | doc |  |  |
| **EXW** | `09` | 1 | 6+3d | ? | (P)..(P+I)↔(Q)..(Q+I), P+I+1→P, Q+I+1→Q | doc |  |  |
| **EXWD** | `19` | 1 | 7+6d | -- | (P)..(P+I)↔(DP)..(DP+I), P+I+1→P, DP+I→DP | doc |  |  |
| **FILD** | `1F` | 1 | 4+3d | -- | A→(DP)..(DP+I), DP+I→DP | doc |  |  |
| **FILM** | `1E` | 1 | 5+d | -- | A→(P)..(P+I), P+I+1→P, A→H | doc |  |  |
| **HALT?** | `7B` | 1 |  | ? | stops the CPU with side effects (PC-1245: endless memory-read test cycle) | undoc |  | not a clean HALT: use OUTC bit 2 |
| **INA** | `4C` | 1 | 2 | -z | IA-Port→A | doc |  |  |
| **INB** | `CC` | 1 | 2 | -z | IB-Port→A | doc |  |  |
| **INCA** | `42` | 1 | 4 | cz | A+1→A, 2→Q | doc |  |  |
| **INCB** | `C2` | 1 | 4 | cz | B+1→B, 3→Q | doc |  |  |
| **INCI** | `40` | 1 | 4 | cz | I+1→I, 0→Q | doc |  |  |
| **INCJ** | `C0` | 1 | 4 | cz | J+1→J, 1→Q | doc |  |  |
| **INCK** | `48` | 1 | 4 | cz | K+1→K, 8→Q | doc |  |  |
| **INCL** | `C8` | 1 | 4 | cz | L+1→L, 9→Q | doc |  |  |
| **INCM** | `4A` | 1 | 4 | cz | M+1→M, 10→Q | doc | INCV |  |
| **INCN** | `CA` | 1 | 4 | cz | N+1→N, 11→Q | doc | INCW |  |
| **INCP** | `50` | 1 | 2 | -- | P+1→P | doc |  |  |
| **IX** | `04` | 1 | 6 | -- | X+1→X, X→DP, 5→Q, Xh→H | doc |  |  |
| **IXL** | `24` | 1 | 7 | -- | X+1→X, X→DP, (DP)→A, 5→Q | doc |  |  |
| **IY** | `06` | 1 | 6 | -- | Y+1→Y, Y→DP, 7→Q, Yh→H | doc |  |  |
| **IYS** | `26` | 1 | 6 | -- | Y+1→Y, Y→DP, A→(DP), 7→Q | doc |  | cycles: MLRM 6, UTZ82 7 (Open-Questions) |
| **JP** nm | `79` | 3 | 6 | -- | nm→PC | doc |  |  |
| **JPC** nm | `7F` | 3 | 6 | -- | IF c=1 nm→PC | doc |  |  |
| **JPNC** nm | `7D` | 3 | 6 | -- | IF c=0 nm→PC | doc |  | MLRM appendix misprints the opcode as 70 [S:SHARP-1350-MLRM p.134] |
| **JPNZ** nm | `7C` | 3 | 6 | -- | IF z=0 nm→PC | doc |  |  |
| **JPZ** nm | `7E` | 3 | 6 | -- | IF z=1 nm→PC | doc |  |  |
| **JRCM** n | `3B` | 2 | 7/4 | -- | IF c=1 PC+1-n→PC | doc |  |  |
| **JRCP** n | `3A` | 2 | 7/4 | -- | IF c=1 PC+1+n→PC | doc |  |  |
| **JRM** n | `2D` | 2 | 7 | -- | PC+1-n→PC | doc |  |  |
| **JRNCM** n | `2B` | 2 | 7/4 | -- | IF c=0 PC+1-n→PC | doc |  |  |
| **JRNCP** n | `2A` | 2 | 7/4 | -- | IF c=0 PC+1+n→PC | doc |  |  |
| **JRNZM** n | `29` | 2 | 7/4 | -- | IF z=0 PC+1-n→PC | doc |  |  |
| **JRNZP** n | `28` | 2 | 7/4 | -- | IF z=0 PC+1+n→PC | doc |  |  |
| **JRP** n | `2C` | 2 | 7 | -- | PC+1+n→PC | doc |  |  |
| **JRZM** n | `39` | 2 | 7/4 | -- | IF z=1 PC+1-n→PC | doc |  |  |
| **JRZP** n | `38` | 2 | 7/4 | -- | IF z=1 PC+1+n→PC | doc |  |  |
| **LDD** | `57` | 1 | 3 | -- | (DP)→A | doc |  |  |
| **LDM** | `59` | 1 | 2 | -- | (P)→A | doc |  |  |
| **LDP** | `20` | 1 | 2 | -- | P→A | doc |  |  |
| **LDPC** | `56` | 1 | 3 | -- | (PC+1)→A | undoc | READ |  |
| **LDQ** | `21` | 1 | 2 | -- | Q→A | doc |  |  |
| **LDR** | `22` | 1 | 2 | -- | R→A | doc |  |  |
| **LEAVE** | `D8` | 1 | 2 | -- | 0→(R) | doc |  | (R-1) used |
| **LIA** n | `02` | 2 | 4 | -- | n→A | doc |  |  |
| **LIB** n | `03` | 2 | 4 | -- | n→B | doc |  |  |
| **LIDL** n | `11` | 2 | 5 | -- | m→DPl, m→H | doc |  |  |
| **LIDP** nm | `10` | 3 | 8 | -- | nm→DP, n→H | doc |  |  |
| **LII** n | `00` | 2 | 4 | -- | n→I | doc |  |  |
| **LIIH** n | `72` | 2 | 2 | -0 | H→I; n→H | undoc | RZ | alternates 73/76/77; MAME lists them as 'rz n' in a comment only |
| **LIIH** n | `73` | 2 | 2 | -0 | = 72 | undoc | RZ |  |
| **LIIH** n | `76` | 2 | 2 | -0 | = 72 | undoc | RZ |  |
| **LIIH** n | `77` | 2 | 2 | -0 | = 72 | undoc | RZ |  |
| **LIJ** n | `01` | 2 | 4 | -- | n→J | doc |  |  |
| **LIP** n | `12` | 2 | 4 | -- | n→P, 0→H | doc |  |  |
| **LIQ** n | `13` | 2 | 4 | -- | n→Q, n→H | doc |  |  |
| **LOOP** n | `2F` | 2 | 10/7 | cz | (R)-1→(R), IF c=0 PC+1-n→PC, ELSE R+1→R | doc |  | (R-1) used |
| **LP** l | `80-BF` | 1 | 2 | -- | n→P, 80+n→H | doc |  | l = op-80 (00-3F) |
| **MVB** | `0A` | 1 | 5+2d | -- | (Q)..(Q+J)→(P)..(P+J), P+J+1→P, Q+J+1→Q | doc |  |  |
| **MVBD** | `1A` | 1 | 5+4d | -- | (DP)..(DP+J)→(P)..(P+J), P+J+1→P, DP+J→DP | doc |  |  |
| **MVDM** | `53` | 1 | 3 | -- | (P)→(DP) | doc |  |  |
| **MVMD** | `55` | 1 | 3 | -- | (DP)→(P) | doc |  |  |
| **MVMP** | `54` | 1 | 3 | -- | (PC+1)→(P) | undoc | READM |  |
| **MVW** | `08` | 1 | 5+2d | -- | (Q)...(Q+I)→(P)...(P+I), P+I+1→P, Q+I+1→Q | doc |  |  |
| **MVWD** | `18` | 1 | 5+4d | -- | (DP)...(DP+I)→(P)...(P+I), P+I+1→P, DP+I→DP | doc |  |  |
| **NOPT** | `6A` | 1 | 3 | -- | no operation | undoc |  |  |
| **NOPT** | `CE` | 1 | 3 | -- | none | doc |  | alt: 69/6A |
| **NOPT?** | `68` | 1 |  | ? | no operation (unverified) | undoc |  | utz82 lists 69/6A as NOPT alternates; 69 is CASE2, so probably 68/6A |
| **NOPW** | `4D` | 1 | 2 | -- | none | doc |  | alt: CD/D3/D9 |
| **NOPW** | `CD` | 1 | 2 | -- | no operation | undoc | WRIT |  |
| **NOPW** | `D3` | 1 | 2 | -- | no operation | undoc |  |  |
| **NOPW** | `D9` | 1 | 2 | -- | no operation | undoc |  |  |
| **ORIA** n | `65` | 2 | 4 | -z | A\ | doc |  | n→A |
| **ORID** n | `D5` | 2 | 6 | -z | (DP)\ | doc |  | n→(DP), (DP)→(R-1) |
| **ORIM** n | `61` | 2 | 4 | -z | (P)\ | doc |  | n→(P) |
| **ORMA** | `47` | 1 | 3 | -z | (P)\ | doc |  | A→(P) |
| **OUTA** | `5D` | 1 | 3 | -- | (5C)→IA-Port, 5C→Q (?) | doc |  |  |
| **OUTB** | `DD` | 1 | 2 | -- | (5D)→IB-Port, 5D→Q (?) | doc |  |  |
| **OUTC** | `DF` | 1 | 2 | -- | (5F)→C-PORT | doc |  |  |
| **OUTF** | `5F` | 1 | 3 | -- | (5E)→F0-Port, 5E→Q (?) | doc |  |  |
| **POP** | `5B` | 1 | 2 | -- | (R)→A, R+1→R | doc |  |  |
| **PUSH** | `34` | 1 | 3 | -- | R-1→R, A→(R) | doc | DO (MLRM) | R is decremented first [S:SHARP-1350-MLRM p.119]: R points at the byte last pushed, which the PC-1403 ROM reads at R+4 under 4 later stack bytes [ROM:pc1403/introm.bin@182A] |
| **RC** | `D1` | 1 | 2 | 01 | 0→c, 1→z | doc |  |  |
| **RTN** | `37` | 1 | 4 | -- | (R-1,R-2)→PC, R+2→R, PC-H→H | doc |  |  |
| **SBB** | `15` | 1 | 5 | cz | (P)-A→(P), (P+1)-B-c→(P+1), P+1→P | doc |  |  |
| **SBCM** | `C5` | 1 | 3 | cz | (P)-A-c→(P) | doc |  |  |
| **SBIA** n | `75` | 2 | 4 | cz | A-n→A | doc |  |  |
| **SBIM** n | `71` | 2 | 4 | cz | (P)-n→(P) | doc |  |  |
| **SBM** | `45` | 1 | 3 | cz | (P)-A→(P) | doc |  |  |
| **SBN** | `0D` | 1 | 7+3d | cz | (P)-A→(P), (P-I)-c→(P-I), P-I-1→P, BCD | doc |  |  |
| **SBW** | `0F` | 1 | 7+3d | cz | (P)-(Q)→(P), (P-I)-(Q-I)-c→(P-I), P-I-1→P, Q-I-2→Q, BCD | doc |  |  |
| **SC** | `D0` | 1 | 2 | 11 | 1→c, 1→z | doc |  |  |
| **SL** | `5A` | 1 | 2 | c- | c→A0, A<<1, A7→c | doc |  |  |
| **SLW** | `1D` | 1 | 5+d | -- | (P)<<4 [I+1 bytes], P-I-1→P | doc |  |  |
| **SR** | `D2` | 1 | 2 | c- | c→A7, A>>1, A0→c | doc |  |  |
| **SRW** | `1C` | 1 | 5+d | -- | (P)>>4 [I+1 bytes], P+I+1→P | doc |  |  |
| **STD** | `52` | 1 | 2 | -- | A→(DP) | doc |  |  |
| **STH** | `33` | 1 | 2 | -- | A→H (theory: A→S) | undoc | STS | YT2FSG and MAME's header comment list 33 as NOPT |
| **STP** | `30` | 1 | 2 | -- | A→P, A→H | doc |  |  |
| **STQ** | `31` | 1 | 2 | -- | A→Q, A→H | doc |  |  |
| **STR** | `32` | 1 | 2 | -- | A→R, A→H | doc |  |  |
| **SWP** | `58` | 1 | 2 | -- | [A>>4\ | doc |  | A<<4]→A |
| **TEST** n | `6B` | 2 | 4 | -z | Test-byte&n | doc |  |  |
| **TSIA** n | `66` | 2 | 4 | -z | A&n | doc |  |  |
| **TSID** n | `D6` | 2 | 6 | -z | (DP)&n, (DP)→(R-1) | doc |  | (R-1) used |
| **TSIM** n | `62` | 2 | 4 | -z | (P)&n | doc |  |  |
| **TSMA** | `C6` | 1 | 3 | -z | (P) AND A; Z | undoc | TSCM;TSIP |  |
| **WAIT** n | `4E` | 2 | 6+n | -- | none | doc |  |  |

Unknown (no source documents an effect): 16, 17, 2E, 36, 3C, 3D, 3E, 3F, 5C, 5E, 6C, 6D, 6E, CF, DC, DE.
<!-- opcodes:alpha:end -->

## Disagreements between sources

`uv run --script tools/isa_diff.py` prints every opcode where the MLRM, utz82, MAME and yt2fsg
disagree. The ones that matter:

| Op | Disagreement | Resolution here |
|---|---|---|
| 7D | MLRM appendix prints JPNC as `70` | misprint: 70 is ADIM; the MLRM's own JPc page gives 7D [S:SHARP-1350-MLRM p.116] |
| 26, 27 | IYS/DYS: MLRM 6 cycles, utz82 7 | MLRM value kept; open question |
| 33 | utz82 `STH` (A→H); yt2fsg and MAME's comment `NOPT` | undocumented either way; open question |
| 4F, 6F | MAME's comments call 4F `CDN` and 6F `CUP` | MLRM: 4F = CUP (wait for XI high), 6F = CDN [S:SHARP-1350-MLRM p.128-129] |
| 16, 17 | MAME decodes them as `LIDP`/`LIDL` duplicates; no other source assigns them | unknown |
| 68, 69, 6A | utz82 lists 69/6A as NOPT alternates, yt2fsg 68/6A | 69 is CASE2 in every source; 68 is probably the intended alternate |
| 21, 22 | MAME spells LDQ/LDR as `LPQ`/`LPR` | MAME typo |
| 7A | CASE1 cycles: MLRM 8, utz82 "9?" | MLRM value kept |
| 7A, 69 | Sharp's total length 4 + 3d | layout is 4 + 1 + 3d + 2; Sharp's figure leaves out CASE2 and the default (ROM tables) |

All of them are tracked in [../Open-Questions.md](../Open-Questions.md#instruction-set).
