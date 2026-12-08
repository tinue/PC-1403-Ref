# Writing SC61860 machine code: a self-contained guide

Summary: How to write, assemble, load and call SC61860 machine code on each model (self-contained prompt document).
Scope: writing, assembling, loading and calling machine-language programs on the Sharp SC61860 pocket computers. This page is meant to be pasted into an AI chat on its own; it repeats the essentials from the other CPU pages.
Sources: SHARP-1350-MLRM, UTZ82-ISA, YAGSHI-SC61860-BASICS, per-model pages
Status: cited. The per-model table covers the PC-1350 and PC-140x; other families follow their pages.

## The machine in ten lines

- 8-bit CPU, 64 KB address space, **no interrupts**. Clock 576 or 768 kHz depending on the model.
- **Registers live in internal RAM** (96 bytes, 00–5F): I=00, J=01, A=02, B=03, XL/XH=04/05, YL/YH=06/07,
  K L M N=08–0B. BCD work registers occupy 10–2F; **30–3F belong to the BASIC interpreter: do not touch them**.
  The stack runs from 5B downward. 5C–5F are the port latches IA, IB, FO and the control port [S:SHARP-1350-MLRM p.34-36] [S:UTZ82-ISA].
- Outside internal RAM: PC, DP (16-bit pointer for every external-memory access), P and Q (7-bit pointers into
  internal RAM), R (stack pointer), flags C and Z [S:SHARP-1350-MLRM p.34].
- Most arithmetic works on **(P)**, the internal RAM byte P points to, with A as the second operand: `ADM` = (P)+A→(P).
  To work on a register by name, point P at it: `LP 03` makes P point to B. `LP` is a 1-byte instruction for 00–3F
  [S:SHARP-1350-MLRM p.75].
- External memory is reached only through DP: `LIDP nm` + `LDD`/`STD`, or through X/Y with auto-increment:
  `IXL` = X+1→X, X→DP, (DP)→A; `IYS` = Y+1→Y, Y→DP, A→(DP). **Pre-increment**: set X/Y to the address
  *one less* than the first byte [S:SHARP-1350-MLRM p.53] [S:SHARP-1350-MLRM p.136].
- 16-bit operands in code are **high byte first**; X, Y and other pairs in internal RAM are **low byte first** [S:SHARP-1350-MLRM p.35, p.116].
- Block instructions repeat **I+1** times (`…W`: MVW, EXW, ADN, SBN, ADW, SBW, SRW, SLW, FILM, FILD, MVWD, EXWD) or
  **J+1** times (`…B`: MVB, EXB, MVBD, EXBD) [S:SHARP-1350-MLRM p.84].
- Many instructions change Q (and the hidden register H) as a side effect, e.g. `INCA` sets Q = 02. Never keep a
  value in Q across other instructions [S:UTZ82-ISA].
- 0000–1FFF is the CPU's own ROM: callable (`CAL` is a 2-byte call into it), but **not readable through DP/PEEK**.
- The full opcode table with cycles and flags: [SC61860-Instruction-Set.md](SC61860-Instruction-Set.md).

## Flags and branches

- `C` is set by a carry out of an addition **and by a borrow in a subtraction/compare**: after `CPIA n`, C=1 means A < n,
  Z=1 means A = n [S:SHARP-1350-MLRM p.56] [S:SHARP-1350-MLRM p.133].
- `TSIA n`, `TSIM n`, `ANIA n` … set only Z.
- Conditional jumps exist for Z, NZ, C and NC, each as an absolute `JPx nm` (3 bytes, 6 cycles) and a relative pair
  `JRxP n` (forward) / `JRxM n` (backward) (2 bytes, 7 cycles taken, 4 not taken) [S:SHARP-1350-MLRM p.115-116].
- **Relative distance**: n = target − (address of the jump + 1) for forward jumps, (address of the jump + 1) − target
  for backward jumps; 0–255 [S:SHARP-1350-MLRM p.56]. When hand-assembling, write absolute jumps first and convert
  them once the program works [S:SHARP-1350-MLRM p.57].

## Idioms

```
; counted loop with a register: the body runs N times (N = 1..256)
        lii     N - 1           ; 00 N-1
again:  ...                     ; body
        deci                    ; 41      I-1 → I; C=1 when it wraps from 00 to FF
        jrncm   again           ; 2B xx   repeat while no borrow: N passes in total

; counted loop on the stack (loop decrements the byte at the top of the stack)
        lia     N - 1
        push
body:   ...
        loop    body            ; 2F xx   (R)-1 → (R); back while no borrow
        pop                     ; drop the counter (unverified: see Open-Questions)

; copy N bytes from external memory at SRC to DST (N ≤ 256)
        lidp    SRC             ; source
        lp      0x10            ; buffer in internal RAM (Xreg area: free while BASIC math is idle)
        lii     N - 1
        mvwd                    ; (DP)… → (P)…   I+1 bytes
        lidp    DST
        lp      0x10
        lii     N - 1
        exwd                    ; exchange: internal buffer ↔ (DP)…  (there is no "store block" instruction)

; byte to two hex digits (Sharp's sample; the result goes to a string variable via iys)
        ldd                     ; byte
        push
        swp                     ; high nibble first
        call    HEX
        pop
        call    HEX
        ...
HEX:    ania    0x0F
        push
        sbia    0x0A            ; C=1 when the nibble is 0..9
        jrcp    DIGIT
        pop
        adia    0x37            ; 'A'..'F'
        jrp     STORE
DIGIT:  pop
        adia    0x30            ; '0'..'9'
STORE:  iys
        rtn
```
The hex conversion follows Sharp's sample program 2 [S:SHARP-1350-MLRM p.53-56].

The `DECI`/`JRNCM` loop above relies on DECI setting C on the wrap from 00 to FF, which utz82's flags column
(`cz`) supports [S:UTZ82-ISA]. Check it on the machine before relying on the exact count.

## Turning the display, sound and power on or off

The control port latch is internal RAM 5F; change one bit and copy it out with `OUTC`, keeping the other bits:

```
        lip     0x5F
        orim    0x01            ; b0 = 1: display on   (anim 0xFE: off)
        outc
```
[S:SHARP-1350-MLRM p.62]. Bits: b0 display, b1 timer reset, b2 clock stop, b3 power off, b4–b6 buzzer/Xout
(see [SC61860-IO-and-Timers.md](SC61860-IO-and-Timers.md)). Opcode 7B is not a usable HALT.

## Getting code into the machine and running it

1. **Reserve memory** that BASIC will not overwrite (per-model table below).
2. **Load** it: `POKE addr,b1,b2,…` from BASIC [S:SHARP-1350-MLRM p.52], `CLOAD M "name";addr` from tape (with an
   optional auto-start address) [S:SHARP-1350-MLRM p.49], or a cross assembler plus a transfer tool.
3. **Run** it with `CALL addr` from BASIC; end the program with `RTN` to return to BASIC [S:SHARP-1350-MLRM p.50-52].
   Leave the stack balanced: every `PUSH` needs its `POP` before `RTN` [S:SHARP-1350-MLRM p.55].
4. Pass values through a fixed memory location ("window") or a BASIC variable whose address you know; the PC-1350
   sample uses 6DF0 and `Y$` [S:SHARP-1350-MLRM p.50, p.53].

`CSAVE M "name";start,end` saves a memory range to tape [S:SHARP-1350-MLRM p.48].

### Per model: where machine code can live

| Model | Free area / how to reserve | Call / pass data | Source |
|---|---|---|---|
| PC-1350 | between the BASIC program (from 6030) and the variable area (growing down from 6C2F); Sharp suggests 6900 if the program stays below it | `CALL &6900`; window 6DF0 | [S:SHARP-1350-MLRM p.38-39, p.50] |
| PC-1401/1402 | below the BASIC area: raise the start pointer 46E1 (low, high byte; default 3800 on the PC-1401, 2000 on the PC-1402) with `POKE`, then `NEW`; the bytes between the old and the new start are free | `CALL addr`; when BASIC calls, X holds the interpreter's program position (PC-1403, probably the same) | [S:FISCHEL-1401-SH p.54] [S:SCHULZE-1403-SPB p.258] |
| PC-1403/1403H | same with the pointer FF01: `POKE &FF01,&30,&E8` in RUN mode, then `NEW` in PRO mode (two separate entries: a direct command joined with `:` gives ERROR 1 [HW:2026-11-30 maintainer's SC61860 machines]) moves the BASIC start from E030 to E830 and frees E030–E82F (2 KB); on the 1403H the default start is 8030 | `CALL addr`; X holds the interpreter's program position | [S:PC14XX-INTERNALS] [S:SCHULZE-1403-SPB p.258] |

## Assembling on a PC

cuasm (Calc-U-Asm) assembles SC61860 code, and the PC-1403 disassemblies reassemble with it. The examples above are
in its syntax: the mnemonics of this repository's opcode table in lower case (CASE1 and CASE2 are `ptc` and `dtc`),
`.cpu sc61860` and `.org 0x6900` at the
top, labels `name:`, numbers `0x6900` (hex) or `23` (decimal), `.db`, `.dw` (big-endian), constants `NAME = value`;
relative jumps take the target label, `jrnz` and the other direction-free forms pick the forward or backward opcode
themselves; a CASE table is `ptc K, RET`, `dtc`, then K lines `.case byte, target` and a `.dw default`.
`cuasm file.asm` writes `file.bin`; with `.machine pc1403` it writes a tape image `file.tap` for `CLOAD M`.
`cuasm convert --from sc61 file.s` turns a source written for the SC61 cross assembler into this syntax.

## Checklist before running new code

- [ ] every `PUSH` has a `POP` on every path; the routine ends with `RTN`
- [ ] X/Y set to *address − 1* before the first `IXL`/`IYS`
- [ ] block counts are *n − 1* in I or J
- [ ] internal RAM 30–3F untouched; control-port bits preserved (`ORIM`/`ANIM` on 5F, then `OUTC`)
- [ ] the code area is reserved so that BASIC variables cannot grow into it
- [ ] relative distances recomputed after every edit (or let the assembler do it)
