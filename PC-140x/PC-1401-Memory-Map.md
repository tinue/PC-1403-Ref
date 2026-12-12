# PC-1401 / PC-1402 / PC-1421 memory map

Summary: Memory map of the PC-1401/1402/1421.
Scope: PC-1401 (= EL-5500II), PC-1402, PC-1421 (= EL-5510). Not the PC-1403/1403H: see [PC-1403-Memory-Map.md](PC-1403-Memory-Map.md). System variables in detail: [PC-140x-System-RAM.md](PC-140x-System-RAM.md).
Sources: FISCHEL-1401-SH, OM-1401-EN, EL-5510-PC-1421-INSTRUCTION-MANUAL-EN, POCKETTOOLS-EN, SHARPER-CLUBZEITSCHRIFT-02-1986, LAUE-1403-SH, ROM:pc1401/cpu-1401.rom, ROM:pc1401/bas-1401.rom, ROM:pc1421/bas-1421.rom
Status: cited; region boundaries ROM-verified where marked; mirrors and unused areas unverified.

Fischel's authors give all addresses in decimal; they are converted here. The PC-1402 and PC-1421 differ from the
PC-1401 only in the RAM rows. Saretz's chapters were written on an old-ROM PC-1401 [S:FISCHEL-1401-SH p.44]; the
system-RAM addresses below are also referenced by the new-ROM dump, so they did not move between versions
[ROM:pc1401/bas-1401.rom@8A48].

## 64 KB map

| From | To | Size | PC-1401 | PC-1402 | PC-1421 | Source |
|---|---|---|---|---|---|---|
| 0000 | 1FFF | 8 K | CPU mask ROM (A08; 1421: A12). Not readable by `PEEK` | same | same | [S:FISCHEL-1401-SH p.40] [S:EDGAR-PUE-ARTROMVERS] |
| 2000 | 37FF | 6 K | not used (contents unknown) | RAM: program/array area | not used | [S:POCKETTOOLS-EN p.38] [ROM:pc1401/bas-1401.rom@8A5E] |
| 3800 | 45CF | 3536 | RAM: program/array area | RAM: program/array area (continued) | 3800–457F program/array area | [S:FISCHEL-1401-SH p.16] [S:FISCHEL-1401-SH p.20] |
| 45D0 | 469F | 208 | fixed variables Z…A | same | 4580–464F fixed variables | [S:FISCHEL-1401-SH p.16-17] [ROM:pc1401/cpu-1401.rom@0478] [ROM:pc1421/cpu-1421.rom@0478] |
| 46A0 | 47FF | 352 | system variables, buffers, FOR stack | same | 4650–469F work cells and flags of the financial routines, 46A0–47FF as PC-1401 | [S:FISCHEL-1401-SH p.16] [S:FISCHEL-1401-SH p.78-80] [ROM:pc1421/bas-1421.rom@933D] |
| 4800 | 5FFF | 6 K | not used (unverified) | same | same | — |
| 6000 | 60BF | 192 | display driver RAM: LCD image, status bits, GOSUB stack, scratch | same | same | [S:FISCHEL-1401-SH p.80] [ROM:pc1401/bas-1401.rom@8A8B] |
| 60C0 | 7FFF | — | images of the display RAM (see *Mirrors*) | same | same | [S:FISCHEL-1401-SH p.50] [S:FISCHEL-1401-SH p.22] |
| 8000 | FFFF | 32 K | BASIC/system ROM (SC613256); readable by `PEEK` | same | own 32 K ROM | [S:FISCHEL-1401-SH p.40] [S:WIKIPEDIA-EN-SHARP-PC-1401] |

### RAM area by model

| Model | RAM | BASIC start (pointer 46E1 default) | Program/array area | Fixed variables | User bytes (manual) | Source |
|---|---|---|---|---|---|---|
| PC-1401 | 3800–47FF (4 KB) | 3800 | 3801–45CF | 45D0–469F | 3534 | [S:FISCHEL-1401-SH p.51] [S:OM-1401-EN p.196] [ROM:pc1401/bas-1401.rom@8A7F] |
| PC-1402 | 2000–47FF (10 KB) | 2000 | 2001–45CF | 45D0–469F | 9678 | [S:POCKETTOOLS-EN p.38] [S:OM-1401-EN p.196] |
| PC-1421 | 3800–47FF (4 KB) | 3800 | 3801–457F | 4580–464F | 3454 | [S:POCKETTOOLS-EN p.38] [S:EL-5510-PC-1421-INSTRUCTION-MANUAL-EN p.208] [S:SHARPER-CLUBZEITSCHRIFT-02-1986 p.30] |
| 2 KB machine (EL-5500-T, PC-1404G?) | 4000–47FF | 4000 | 4001–45CF | 45D0–469F | — | [S:POCKETTOOLS-EN p.38] [ROM:pc1401/bas-1401.rom@8A72] |

The manual figures follow from the layout: 45D0 − 3800 − 2 = 3534, 45D0 − 2000 − 2 = 9678, 4580 − 3800 − 2 = 3454
(two bytes are the FF start and end markers). The byte at the BASIC start holds FF; the first line starts one byte
later [S:FISCHEL-1401-SH p.20-21] [S:FISCHEL-1401-SH p.54]. Arrays and two-letter variables grow down from the
fixed-variable block towards the program; MEM is the gap between program end and the lowest variable, whose address
is in 46FC/46FD (45D0 after CLEAR) [S:FISCHEL-1401-SH p.20] [S:FISCHEL-1401-SH p.51].

### RAM size detection

At cold start the BASIC ROM writes a pattern to 2000, 3800 and 4000, reads it back and picks the lowest RAM base
of 20, 38 or 40 (high byte) [ROM:pc1401/bas-1401.rom@8AD3]. It then clears the RAM in blocks matching that result
(2000–3FFF + 4000–47FF, or 3800–3FFF + 4000–47FF, or 4000–47FF only), sets the BASIC start pointer 46E1/46E2 to the base
and writes FF to the first two bytes (empty program) [ROM:pc1401/bas-1401.rom@8A55]. By the code the clearing stops a
few bytes short: `FILD` leaves DP on the last byte written, so the 256-byte blocks overlap by one byte each, and
3FE1–3FFF (base 2000) or 3FF9–3FFF (base 3800) and 47F9–47FF are not cleared [ROM:pc1401/bas-1401.rom@8A6E] (not tested
on a machine). The PC-1421 ROM has the same
code [ROM:pc1421/bas-1421.rom@8AC4]. The clearing blocks suggest the PC-1402 RAM is 8 KB at 2000 plus 2 KB at
4000, and the PC-1401 RAM two 2 KB chips at 3800 and 4000 (unverified; the PC-1401's two HM6116 are reported by
[S:WIKIPEDIA-EN-SHARP-PC-1401]).

## Display driver RAM 6000–60BF

The whole block (192 bytes) is cleared at cold start [ROM:pc1401/bas-1401.rom@8A8B] [ROM:pc1401/cpu-1401.rom@004B].
Bit layout of the LCD columns and the status segments belongs to the display page; the map:

| From | To | Use | Source |
|---|---|---|---|
| 6000 | 6027 | LCD columns, first part (40 bytes = characters 1–8, 5 columns each) | [S:FISCHEL-1401-SH p.80] [S:FISCHEL-1401-SH p.71] |
| 603C | 603D | status segments (603D: BUSY, DEF, SHIFT, HYP, PRO, RUN, CAL) | [S:FISCHEL-1401-SH p.49] [ROM:pc1401/bas-1401.rom@8A99] |
| 6040 | 6067 | LCD columns, second part (40 bytes) | [S:FISCHEL-1401-SH p.80] |
| 6068 | 607B | GOSUB return addresses 1–10 (low, high) | [S:FISCHEL-1401-SH p.80] |
| 607C | 607C | status segments (E, M, (), RAD, G, DE, PRINT) | [S:FISCHEL-1401-SH p.48] [ROM:pc1401/bas-1401.rom@8AA0] |
| 6080 | 609F | 8-byte BCD scratch registers used by the CPU ROM (6080, 6088, 6090, 6098) | [ROM:pc1401/cpu-1401.rom@03DE] [ROM:pc1401/cpu-1401.rom@0820] |
| 60BC | 60BD | 16-bit counter incremented by the CPU ROM | [ROM:pc1401/cpu-1401.rom@0480] |
| 60BE | 60BF | used by the CPU ROM (meaning unknown) | [ROM:pc1401/cpu-1401.rom@1A9E] |

The PC-1403 uses the matching offsets of its display RAM (3080… scratch, 30BC counter) in the same way
(see [PC-1403-Memory-Map.md](PC-1403-Memory-Map.md#display-ram-and-scratch-3000-30bf)). Laue notes that on the
PC-1401 calculations disturb the whole left half of the display [S:LAUE-1403-SH p.31].

## Mirrors

| Region | Mirror | Source |
|---|---|---|
| display RAM 6000… | 7000…: Gindhart sets status segments at 703D and 707C (28733, 28796) and lists 7000–719F as RAM | [S:FISCHEL-1401-SH p.16] [S:FISCHEL-1401-SH p.22] |
| display RAM 6000… | Saretz: 6000–61FF is "system variables", from 6200 "certain addresses repeat" | [S:FISCHEL-1401-SH p.50] |
| RAM, 2000–37FF on the PC-1401 | unknown | — |

The ROM itself only uses 6000–60BF [ROM:pc1401/bas-1401.rom@8A8B]. The exact decoding of 6000–7FFF is open.

## I/O

The PC-1401 generation has no memory-mapped I/O register: the keyboard, buzzer and 11-pin port go through the CPU
ports (IA, IB, FO, control port, TEST). See [../CPU/SC61860-IO-and-Timers.md](../CPU/SC61860-IO-and-Timers.md)
and the keyboard page. The only memory-mapped peripheral is the display driver RAM above.

## ROM landmarks

| Address | Content | Source |
|---|---|---|
| AA92–AD46 | alphabetical keyword table (name, token, ROM address); old ROM: 100 bytes lower | [S:FISCHEL-1401-SH p.40] [ROM:pc1401/bas-1401.rom@AA92] |
| AB67 | keyword `FACT` (new ROM; old ROM has `FAC`) | [S:FISCHEL-1401-SH p.70-71] [ROM:pc1401/bas-1401.rom@AB67] |
| C0CF–C457 | PC-1421 keyword table, 118 records, the first `AREAD`; letter and token index at BFA9 | [ROM:pc1421/bas-1421.rom@C0CF] [ROM:pc1421/bas-1421.rom@BFA9] |
