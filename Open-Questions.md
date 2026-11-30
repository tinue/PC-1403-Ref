# Open questions

Contradictions and unknowns, each with the sources involved and a test that would settle it. When one is
settled, move the answer into the topic file (with its citation) and delete the entry here.

Test kinds: **ROM** = read or trace the dumps in `roms/`; **HW** = run on a real machine; **EMU** = run in the
emulator (phase 4); **DOC** = read a source not yet checked.

## CPU

### CPU cycle length
Settled for the PC-140x: 3 crystal periods per cycle at both 768 kHz (PC-1403H) and 576 kHz (PC-1401), measured
[HW:2026-11-28 PC-1403H] [HW:2026-11-28 PC-1401]; the answer and the test are in
[CPU/SC61860-Instruction-Set.md](CPU/SC61860-Instruction-Set.md#timing). Still open: the 576 kHz PC-125x models
(PC-1245/1250/1251/1255, masks A01–A04), which were not measured.
*Test:* HW. The same 13-byte loop on a PC-125x (code address from [PC-125x-126x/PC-1250-Memory-Map.md](PC-125x-126x/PC-1250-Memory-Map.md)); ÷3 gives 92.9 s.

### Instruction set
| Op | Question | Sources | Test |
|---|---|---|---|
| 26, 27 | IYS/DYS: 6 cycles (MLRM) or 7 (utz82)? | [S:SHARP-1350-MLRM p.133-134] [S:UTZ82-ISA] | HW timing loop |
| 33 | `STH` (A→H) or a NOP? | [S:UTZ82-ISA] [S:YT2FSG-ISA] | HW: `LIA x; STH; LIIH n` then read I; ROM usage |
| 68 | NOPT alternate? (utz82 prints "69/6A", 69 is CASE2) | [S:UTZ82-ISA] [S:YT2FSG-ISA] | HW |
| 16, 17 | duplicates of LIDP/LIDL as MAME decodes them? | MAME scdasm.cpp | HW; ROM usage |
| 7A, 69 | CASE1 cycles 8 or 9? (Length settled: CASE1 4 bytes + CASE2 1 + 3d + 2 default, from real ROM tables in the SC61 manual and the PC-1403 disassembly; Sharp's "4+3d" leaves out CASE2 and the default) | [S:SHARP-1350-MLRM p.117-118] [S:UTZ82-ISA] | ROM: measure real tables |
| 7B | exact behaviour of "HALT" per mask revision | [S:UTZ82-ISA] | HW (careful: power draw) |
| all undoc | do untraced ROM regions use other undocumented opcodes? (traced: `DATA` everywhere, `LDPC`/`MVMP` on PC-1360 only) | `disasm/` | ROM: raise coverage |
| LOOP | does LOOP leave the counter on the stack after the last pass (so code must `POP`)? Two emulators that run real ROMs (sc61box, Pokecom GO Plus) pop it when the loop ends, MAME on every jump | [S:UTZ82-ISA] [S:GH-SC61BOX] [S:GH-POKECOM-GO-PLUS] | ROM usage; HW |
| block ops | Pokecom GO Plus counts MVW/MVB 3+2I, EXW 3+3I, ADN/SBN 4+3I, MVWD 3+4I, EXWD 3+6I, SRW/SLW/FILM 4+I, DATA 7+4I, OUTA 2 — all lower than our table (5+2d, 6+3d, 7+3d …). Its values come from its predecessor, not from measurement | [S:GH-POKECOM-GO-PLUS] (`Sc61860Cpu.kt`) vs [S:SHARP-1350-MLRM p.133-136] | HW timing loop |

### TEST bit 6
Is TEST mask 40 the RESET input? Only the research report says so [R:report-cpu]. ffxx68 comments `TEST 40` in the
PC-1403 reset path as "Test Xin" [S:FFXX68-INTROM], but Sharp puts Xin at mask 80 [S:SHARP-1350-MLRM p.127]. Both
PC-1401 and PC-1403 reset routines loop on `TEST 40` and enter the external ROM when it is 0 [ROM:pc1401/cpu-1401.rom@000D]
[ROM:pc1403/introm.bin@000D], which fits a RESET-button input better than Xin.
*Test:* EMU/HW: hold the RESET button at power-on and watch which path the reset routine takes.

### PC-14xx buzzer bits
Do the PC-14xx use control-port b4/b5 as "4 kHz/2 kHz" and "tone on" instead of the BZ1–BZ3 coding? [R:report-cpu] vs. [S:SHARP-1350-MLRM p.124].
The tape writers of the PC-1350, PC-1401 and PC-1403 all write 20 (2 kHz) and 30 (4 kHz) to 5F [ROM:pc1350/cpu-1350.rom@094B]; both readings agree on those two values, so this narrows but does not settle it.
*Test:* ROM, in the PC-1403 BEEP routine (other values).

## Family


## Shared interfaces

### 11-pin ACK/DIN bit assignment (PC-125x/126x/1350)
CPU pin tables: IB8 (b7) = ACK, IB7 (b6) = Din [S:SM-1250 p.6] [S:SM-1260 p.3] [S:SM-1350 p.7]; MLRM agrees (IB7 "Error", IB8 "Data Acknowledge") [S:SHARP-1350-MLRM p.72]. Schematics and CE-125 manual: IB8 = data in, IB7 = ACK [S:SM-1250 p.12] [S:SM-1260 p.12] [S:CE-125-SERVICE-MANUAL p.8], as does [R:report-cpu]. ROM polling patterns favour ACK = b6 [ROM:pc1250/bas-1250.rom@7D0C] [ROM:pc1350/cpu-1350.rom@0A73].
*Test:* ROM: trace the PC-1350 LPRINT path to the INB/TSIA 40 and TSIA 80 routines (which bit is polled, which is shifted in). HW: drive pin 9 and read `INB`.

### Device-select byte values (XOUT protocol)
CE-126P, CE-129P and CE-140F select a device/action with an 8-bit code sent while XOUT is high [S:SM-CE126P p.2] [S:SM-CE140F p.4]; no Sharp source gives the values. A replacement interface tested on a PC-1401/1403 answers 0F, 10, 41 and 45 and uses 10 = cassette, 41 = CE-140F [S:GH-SHARPMANAGER]; **0F and 45 are still unexplained** (printer? ACL? remote?).
*Test:* ROM: the XOUT-high + BUSY loop in the PC-1401 CPU ROM (near 0B6A) and the PC-1403/1360 ROMs; record the bytes for LPRINT, remote CALLs (PC-1401 new ROM 43107/43108 [S:EDGAR-PUE-HWCE126P]) and disk commands.

### Which printer protocol the PC-1360 uses
The CE-126P manual names only PC-1245/1250/1251 (SEL scheme) and PC-1401/EL-5500 (XOUT scheme) [S:SM-CE126P p.2]. The PC-1403 prints with the XOUT scheme (a working replacement interface) [S:GH-SHARPMANAGER] and the PC-1350 ROM raises XOUT for command bytes (emulator running the ROM) [S:GH-SC61BOX]; the PC-1360/1475 are still an inference.
*Test:* ROM: PC-1360 LPRINT routine: is XOUT raised before sending?

### Remote OFF in the SEL1/SEL2 scheme
The SEL table has only Nop, PCU select, Remote ON, ACL [S:SM-CE126P p.2] [S:CE-125-SERVICE-MANUAL p.9], yet the CE-126P has a remote-OFF pulse output [S:SM-CE126P p.3]. How does a PC-1250 switch the relay off?
*Test:* ROM: PC-1250 tape-end/remote code (writes to 5D bits 4/5).

### PC-1350 SD bit polarity wording
MLRM: writing 1 to the SD bit gives a low level, but `ORIM 08` is labelled "Setting SD high" [S:SHARP-1350-MLRM p.71]. The timing chart shows SD idling low with the start bit high [S:SHARP-1350-MLRM p.70]; the CE-130T does not invert [S:SM-CE130T p.1].
*Test:* ROM: PC-1350 SIO send routine (FO b3 for start bit and idle); HW: meter on pin 2 after `OPEN`.

### 11-pin pins 10/11 naming on PC-14xx
Compiled note: pin 10 = IO1, pin 11 = IO2, but its POKE example drives pin 11 with bit 0 (IO1) [S:PC14XX-INTERNALS]; Sharp's jig drawing: 10 = IO2, 11 = IO1 [S:SM-1360 p.9].
*Test:* HW: `POKE &3A00,1` on a PC-1403, measure which pin goes high.

### PC-1360 gate-array latch 3800 bit 0
Lehmayr: 3800 b0 drives 15-pin pin 4 (RS) and 11-pin pin 4 [S:LEHMAYR-PC-1360-E-INTERFACES]. Sharp's map: PO5 (BUSY) = b0, PO8 (RS) = b3 [S:SM-1475 p.2] [S:SM-1360 p.6].
*Test:* HW: POKE &3800 with 1, then 8; measure both connectors.

### PC-1403/1460 11-pin ACK input address (PC-1403 settled: 3C00 b7 [ROM:pc1403/introm.bin@0A68])
The PC-1460 service-manual scan reproduced by Schulze shows ACK on gate-array input IN1 and IB b4–b7 as read-back inputs [S:SCHULZE-1403-SPB p.279]; Kainka writes "iP8 + Schalt." for pin 9 [S:KAINKA-HW p.88]. The IN1 address and the PC-1460 SIO line bits (PAK/PRQ) are illegible or missing.
*Test:* DOC: a better PC-1460/1403 service-manual scan; ROM: the ACK wait in the PC-1403 ROM.

### CE-126P old-scheme timing values
The select chart marks 1.6 ms, 22 ms, 1.5 ms and ~30 ms, the data chart 500 µs and 480 µs; the edges they refer to are unclear in the scan [S:CE-126P-SERVICE-MANUAL-PARTIAL-12P p.2].
*Test:* ROM: PC-1250 printer routine WAIT counts; HW with a logic analyser.

## PC-140x

### PC-1403 bank latch width and read-back
The service manual draws a 3-bit latch (D0–D2 → BNK1–3, BNK3 unused) [S:SCHULZE-1403-SPB p.277]. Schulze argues for 4 bits and reports `PEEK` of 3C00–3DFF returns 8 [S:SCHULZE-1403-SPB p.183-186]; Laue also finds 8 [S:LAUE-1403-SH p.16]. The ROM writes 08–0B, masks with 0F and reads the bank back [ROM:pc1403/introm.bin@1FD0]. Is bit 3 stored or a constant 1? What do bits 4–6 read?
*Test:* HW: ML running from RAM writes 00–0F to 3C00 and reads back; compare 4000 under 00 and 08.

### PC-1403 external ROM size and bank count
Schulze: "eight areas of 32 KB, four used" [S:SCHULZE-1403-SPB p.185]. Schematic: 1 Mbit ROM, A16 tied to VGG, only A14/A15 switched [S:SCHULZE-1403-SPB p.276]. Dumps: 4 × 16 KB.
*Test:* DOC (full service manual); HW: latch values 0C–0F vs banks 08–0B.

### PC-1403 RAM expansion steps (24 KB)
Schulze lists system RAM at A000 for a 24 KB machine [S:SCHULZE-1403-SPB p.204]; the ROM's probe tests only F800, F000, E000, C000, 8000 [ROM:pc1403/extrom0a.bin@4507].
*Test:* ROM: trace extrom0a 4507 to the store into FF1F and introm 1173; EMU with 24 KB.

### PC-1403 GOSUB level byte FF36
PC-1401: level byte 104 (0 levels) … 124 (10), low byte of a pointer into the 6068 stack [S:FISCHEL-1401-SH p.79-80]. PC-1403: Schulze gives 172 = 1 … 192 = 10, return addresses FFAC–FFBF [S:SCHULZE-1403-SPB p.209-210]; by the PC-1401 pattern 172 (AC) would mean 0 levels.
*Test:* HW/EMU: `PEEK &FF36` with no GOSUB and inside one.

### WAIT flag value
PC-1401 46D8: 2 = WAIT on, 6 = off [S:FISCHEL-1401-SH p.78]. PC-1403 FF13: 2 = off, 6 = on [S:SCHULZE-1403-SPB p.207]; Hrast: bit value 4 = WAIT [S:HRAST-1403-NOTES p.12].
*Test:* HW/EMU: PEEK after `WAIT` and after `WAIT 0` on each machine.

### PC-1401 I/O buffer bounds
Saretz: 47B0–47FF [S:FISCHEL-1401-SH p.80]; Gindhart: 47AF–47FE [S:FISCHEL-1401-SH p.24]. The ROM loads 47B0 [ROM:pc1401/cpu-1401.rom@026C], favouring Saretz.
*Test:* ROM: buffer length in the input routine; HW: fill the input line, PEEK 47AF/47FF.

### PC-1401 display RAM decoding and mirrors
The ROM uses only 6000–60BF [ROM:pc1401/bas-1401.rom@8A8B]. Gindhart uses 703D/707C and lists 7000–719F [S:FISCHEL-1401-SH p.16] [S:FISCHEL-1401-SH p.22]; Saretz: 6000–61FF, repeating from 6200 [S:FISCHEL-1401-SH p.50]; research report: "6000–67FF, mirror 7000" [R:report-pc140x]. Two tools write the PC-1401 display at **6400–6427 /
6440–6467** instead of 6000/6040 (LittleC's pixel test, SharpTools' model converter) [S:GH-LITTLEC] [S:GH-SHARPTOOLS],
which suggests a mirror at 6400 (not tested on hardware by either). RAM mirrors in 2000–37FF and 4800–5FFF are unknown.
*Test:* HW: POKE 6000…, PEEK 6100/6200/6800/7000; PEEK 2000 and 4800 after POKEing 3800 and 4000.

### "PC-1404" and "PC-1422"
Schulze calls the factory 32 KB PC-1403 the "1404"; the reprinted service manual is headed "PC-1403/04" [S:SCHULZE-1403-SPB p.13] [S:SCHULZE-1403-SPB p.277]. Is the 1404 the PC-1403H? Sharper gives addresses for a "PC-1421/22" [S:SHARPER-CLUBZEITSCHRIFT-02-1986 p.30]; no other source mentions a PC-1422.
*Test:* DOC (price lists, PC-1403H label/manual); HW: model plate and MEM.

### Gate array 3A00 read-back
Schulze: EXT1–4 readable at 3A00 b0–3 [S:SCHULZE-1403-SPB p.183]; the service manual draws them as outputs only [S:SCHULZE-1403-SPB p.277]. The pin-to-EXT pairing in the overview is read off the drawing order [S:SCHULZE-1403-SPB p.274] (unverified).
*Test:* HW: write 0–F to 3A00, read back, measure pins 5, 8, 10, 11.

### PC-1403 keyword-table flags and bank byte
The high nibble of an entry's length byte: bit 4 marks the first entry of a letter group [ROM:pc1403/extrom08.bin@6E91];
bits 5–7 are not read by the tokenizer, `LIST` or the statement dispatch [ROM:pc1403/extrom08.bin@6E0E]
[ROM:pc1403/extrom08.bin@5A0B] [ROM:pc1403/extrom08.bin@668B], and they do not follow the kind. Schulze gives each
entry a bank-code byte [S:SCHULZE-1403-SPB p.187]; the bank-08 tables have none [ROM:pc1403/extrom08.bin@446E]. Also
open: what sets FF57 bit 6 (a dot is then no abbreviation) around [ROM:pc1403/extrom08.bin@699C].
*Test:* ROM: search all banks for reads of the length byte that keep the high nibble; trace the code before 699C.
EMU: watch FF57 while typing, loading and merging.

### PC-1403 OPEN, CLOSE, SAVE, LOAD
Most serial-port words, such as `SAVE` and `LOAD`, are blocked with error messages on the PC-1403; which ones he does
not say [S:SCHULZE-1403-SPB p.218]. In the emulator `OPEN`, `SAVE`, `LOAD` typed alone give
ERROR 1 and `LOAD "A"` ERROR 8, but `CLOSE` and `SAVE "A"` return without an error [EMU:c1403-serial-words].
*Test:* ROM: read the handlers 416E, 419E, 417E, 417A in bank 08; HW: the same lines on a PC-1403H.

## Tape and BASIC formats

### PC-1250A tape paper: type 20 or 80?
Legend and flowcharts: 20/21/24/26 [S:SHARP-1250A-TAPE p.3-4]; the worked CSAVE example and §1.7: 80 for programs, 8F for data [S:SHARP-1250A-TAPE p.13, p.15]. PocketTools treats 80 as the PC-1211 code.
*Test:* HW: CSAVE on a PC-1251, decode the first byte after the leader; ROM: the ID constant in the PC-1250 CSAVE routine.

### New-series data-file ID 74 vs 24
Legend and §1-7: 74 [S:SHARP-1260-TAPE p.2, p.14] [S:SHARP-1350-MLRM p.171]; data flowcharts: 24 [S:SHARP-1260-TAPE p.6] [S:SHARP-1350-MLRM p.173].
*Test:* ROM: PRINT# in `bas-1350.rom` near the header writer 9CF5; HW: record a PRINT# file.

### Checksum directly before FF FF
Sharp's flowchart writes a checksum after every 120 bytes even when it is the last [S:SHARP-1260-TAPE p.4]; PocketTools `bin2wav.c` never writes one right before FF FF.
*Test:* HW/EMU: save a program with exactly 120 body bytes.

### New-series reserve-program block size
Legend: 80 bytes; flowchart: 120 [S:SHARP-1350-MLRM p.171-172].
*Test:* HW: CSAVE in RESERVE mode with more than 80 bytes of key texts; where does the checksum fall?

### Simple-variable label in data files
"DIM 1 and DIM 2 reversed" [S:SHARP-1350-MLRM p.181] vs. "put 0 in DIM 1, DIM 2" [S:SHARP-1260-TAPE p.17].
*Test:* HW: PRINT# a single simple variable (e.g. `AB`), decode its 5-byte label.

### Extended-series type codes 72/73 and the machine-code header
Only PocketTools gives 72/73 for PC-1360/1475/1280 and the CSAVE M header layout (00 00 00 00, start hi/lo, (length−1) hi/lo, low nibble first).
*Test:* ROM: CSAVE / CSAVE M in `pc1360/B*-1360.rom` (now disassembled in `disasm/rom/pc1360/`); HW: record from a PC-1360.

### New-series stop-bit counts
PocketTools: 1/5 stop bits for ID and name, 1/4 for data-file bodies, 1/1 for PC-1401 v1 program bodies [S:POCKETTOOLS-EN p.46]; Sharp only gives about 2 ms / 4 ms [S:SHARP-1260-TAPE p.15].
*Test:* HW: measure; EMU: count `OUTC` ticks in the PC-1350 header writer.

### PC-1440/1445/1460 EF tokens
PocketTools lists `EF 5A` CSI, `EF 90` INP, `EF C1` OUT, `EF CC` CIRCLE, `EF CD` PAINT; none is in the PC-1403 or PC-1425 ROM tables.
*Test:* DOC/ROM: a PC-1460 manual or dump.

### Token B9: PC-2500 TEST vs PC-1260 EQU#
Same code, different keywords [ROM:pc2500/r1-2500.bin@AA91] [ROM:pc1260/bas-1260.rom@A43B]. Does a PC-1260 program using EQU# load on a PC-2500/PC-1350?
*Test:* HW/EMU.

### PC-1401 token 80 (MDF)
PocketTools puts MDF at 80 for "PC-1401 version 1"; the PC-1401 dump in `roms/` (new ROM) has no token 80.
*Test:* ROM: an old-ROM PC-1401 dump (missing).

### PC-1401 graphics CALLs land inside instructions
Fischel's new-ROM `CALL 44654` (AE6E) and `CALL 37102` (90EE) [S:FISCHEL-1401-SH p.41] [S:FISCHEL-1401-SH p.71] start inside instructions [ROM:pc1401/bas-1401.rom@AE6D] [ROM:pc1401/bas-1401.rom@90ED]. Do they switch the display on reliably, or only by side effect?
*Test:* EMU: `POKE 24576,127: CALL 44654` and `CALL 37102`, trace to the control-port write.

### Hrast: 1593 copies 38/39 → X, or X → 38/39?
Hrast: "(38,39) → X" for 1593 [S:HRAST-1403-NOTES p.8] [S:HRAST-1403-NOTES p.11]. The code is `LP 38; LIQ 04; MVB` = X → 38/39 [ROM:pc1403/introm.bin@1593], as Lehmayr's PC-1401 "LD R38,X" [S:LEHMAYR-1401-ROM p.1].
*Test:* EMU: X=1234, (38/39)=0, `CALL &1593`, read both.

### Which power-off CALL needs BRK to come back?
Fischel: `CALL 53` (0035) powers off, only BRK switches back on without losing the program [S:FISCHEL-1401-SH p.41]. Schulze says this of 04E3 and calls 0035 just "power off" [S:SCHULZE-1403-SPB p.181-182]. 0035 ends in the reset code [ROM:pc1403/introm.bin@0035]; 04E3 writes the power-off bit [ROM:pc1403/introm.bin@04E3].
*Test:* EMU: `CALL 53` and `CALL 1251`, press ON or BRK, check the program.

### Schulze's 65429 (FF95) in the bank-switch program
Schulze gives 65423 (FF8F) and 65429 (FF95) [S:SCHULZE-1403-SPB p.189]; the ROM writes `JP 40jj` to FF8C–FF8E and the bank to FF8F [ROM:pc1403/introm.bin@1D89] [ROM:pc1403/introm.bin@1D4C]. Is FF95 used?
*Test:* ROM: grep for FF95; EMU: watch FF8C–FF95 during a far call.

### Is the PC-1403 table at 1E80 a public interface?
The `JP` slots 1E80–1EAC are never called by the ROM [ROM:pc1403/introm.bin@1E80]. Who uses them (CE-140F/peripheral ROMs, Sharp ML docs)? What do 13FB/1410 wait for, and what do the "bank 0C–0E" stubs at 1E72 do [ROM:pc1403/introm.bin@1E72]?
*Test:* ROM: 1E80-range calls in the PC-1425/1450 dumps; EMU: does LPRINT use 13FB/1410?

### PC-1401 arithmetic operand order
8433/844A/8454/845E are assumed to compute Y+X, Y−X, X·Y, Y/X → X by analogy with the PC-1403 [ROM:pc1401/bas-1401.rom@8433].
*Test:* EMU: X=2, Y=10; call 844A and 845E, expect 8 and 5.

### Bank selected when BASIC CALLs user code on the PC-1403
The CALL handler runs in bank 0B [ROM:pc1403/extrom0b.bin@7937], so user code starts with bank 0B and must return with it.
*Test:* `CALL` a routine `LIDP 3C00; LDD; LIDP addr; STD; RTN` and PEEK the result.

### How dark BUSY is

BUSY shows while DIS is low, whatever its RAM bit (PC-140x-Display.md); seen that way it looks fainter than the other
symbols when lit [HW:2026-11-29 PC-1403H]. Open: is BUSY that faint also when the ROM lights it through its bit with
DIS high, i.e. is the difference the drive or the segment?
*Test:* HW: compare BUSY during `10 GOTO 10` (DIS low) with BUSY in a poke that sets 303D bit 0 with DIS high
(`POKE &303D,PEEK &303D OR 1` at the prompt, if the ROM does not redraw it away).

### Cursor test in the PC-1403 LCD writer
The mapper at 44FD compares K with M and, when equal, loads the byte at FF3E [ROM:pc1403/extrom09.bin@44FD]. Which M is safe when calling 45AD/45B1 directly?
*Test:* EMU: call 45AD with M=12 and M=F9, compare.

### PC-1403 ROM 4587: string terminator
PC14XX-INTERNALS: the input at IRAM 10 is a 0-terminated string, and a missing terminator can crash [S:PC14XX-INTERNALS]. The ROM always draws 24 positions; codes below 20 come out blank [ROM:pc1403/extrom09.bin@45B1] [ROM:pc1403/extrom09.bin@4493].
*Test:* EMU: IRAM 10–27 = 41 with 00 at 14, bank 09, `CALL 4587`; expect `AAAA` + blank + `AAAA…`, no crash.

### 303C bits 5/6: which unlabelled bar
PC14XX-INTERNALS: b5 = bar right of PRO, b6 = bar left of CAL [S:PC14XX-INTERNALS]; Laue only says "no label" [S:LAUE-1403-SH p.32]; the service manual lists no symbol on S61 H6/H7 [S:SCHULZE-1403-SPB p.277].
*Test:* HW: `POKE &303C,32`, then 64; photograph.

### PC-1401: segments on 603C other than STAT
The ROM writes 603C b3 for STAT [ROM:pc1401/bas-1401.rom@89D5]; whether b0/b1 (kana/small) and b5/b6 (bars) exist on the PC-1401 glass is undocumented.
*Test:* HW: `POKE 24636,n` for n = 1, 2, 32, 64 (with the display-on routine, Fischel p.71).

### PC-1401 key matrix (no schematic)
The matrix in PC-140x-Keyboard.md is reconstructed from the scan routine and key tables [ROM:pc1401/cpu-1401.rom@048F] [ROM:pc1401/bas-1401.rom@8220] [ROM:pc1401/bas-1401.rom@81C4]; in particular x→M = IB4×IA7, M+ = IB5×IA8, RM = IB6×IA8, +/− = IB1×IA1, and IB5×IA7 has no key.
*Test:* HW: ML loop `CAL 048F` printing A per key; or continuity-test the PCB.

### PC-1403 key-table entries for absent keys
The normal table has values 14, 16, 18, 19 at codes 3F, 1A, 47, 4F (KO5/6/7×IA5, IA6×IA7) where the panel has no key [ROM:pc1403/extrom08.bin@4240] [S:SCHULZE-1403-SPB p.275].
*Test:* ROM: trace the handling of values 14–19 after 4F72 in bank 08.

### PC-1403: what CLOAD writes into the system RAM
Typing a program moves only FF03 (FF05 stays at the start, FF07 and the variables stay) [EMU:c1403-program-pointers].
Not known: whether `CLOAD` of a BASIC file also sets FF05, clears the variables (FF07 = FB10) or arrays, and what it
does with the password when the file has none (ID 70) or one (ID 71) — whether the loaded program is protected at once.
Calc-U-1403's loader clears the password for ID 70 and sets it for ID 71, and keeps the variables (an assumption).
Also unknown: FF14 bit 3, set from the first typed line on.
*Test:* HW: `PASS "AB"`, `CSAVE`; `NEW`, `DIM B(5)`, `CLOAD`; read FF05–FF10 and FF14 with `PEEK`, try `LIST`. Then the same
with a file saved without a password onto a machine with `PASS` set. EMU: once the tape deck exists, the same scenario.

## PC-125x / PC-126x

### PC-1245/1255 clock: 576 or 512 kHz
Web table: 576 kHz [S:SHARPPOCKETCOMPUTERS-PC-124X-126X-TABLE]. Yagshi: 576 kHz for the PC-1245 but also "up to the 1255, 512 kHz", with a 512 kHz resonator in his photo [S:YAGSHI-POCKETCOM-JP]. Sharp gives 576 kHz only for the PC-1250/51 [S:SM-1250 p.12].
*Test:* HW: oscillator marking on a PC-1245/1255.

### What is the Tandy PC-3A?
The PC-3 is a PC-1250 (MEM 1438, 48-byte reserve) [S:TRS-80-PC-3-OWNERS-MANUAL p.175] [S:TRS-80-PC-3-OWNERS-MANUAL p.231]; the PC-3A is undocumented here.
*Test:* DOC: a PC-3A manual; HW: MEM.

### PC-1261 user area: 9342 or 9842
9842 [S:SM-1260 p.1] vs 9342 [S:PC-1260-MANUAL-EN p.204] [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.9] [S:SM-1262 p.1]; 64FF − 4081 = 9342.
*Test:* HW: NEW, MEM after ALL RESET.

### Old-series RAM images below C000
Early PCN: RAM 8000–87FF repeated every 2 KB up to C000 [S:PCN-ISSUE-24 p.2]; later map: RAM only C000–C7FF, image at D000, 8000–BFFF unused [S:PCN-ISSUE-26 p.2]. The RAM probe would mistake images for RAM [ROM:pc1250/bas-1250.rom@4604], favouring PCN-26.
*Test:* HW: PC-1250 `POKE &C100,&5A`, `PEEK &B900`, `PEEK &8100`.

### PC-126x display line layout
Our table, checked in the ROM, has 2000 = line 1 positions 1–12, 2800 = line 1 positions 13–24, 2040 = line 2 1–12,
2840 = line 2 13–24 ([PC-125x-126x/PC-1260-Memory-Map.md](PC-125x-126x/PC-1260-Memory-Map.md)). SharpTools' model
converter (data "given by the user") maps 2040 to line 1 positions 13–24 and 2800/2840 to line 2 [S:GH-SHARPTOOLS]
(`sharp_convert.py` 73-121). The ROM reading wins until a test says otherwise.
*Test:* HW: `POKE &2040,&7F` on a PC-1260 and look which line shows the bar.

### PC-126x display images at 3000/3800
Sharp's map and chip-enable table give images at 3000–30BF and 3800–38BF [S:SM-1260 p.5]; PCN lists 28C0–3FFF as "No memory" [S:PCN-ISSUE-39 p.4].
*Test:* HW: `POKE &2010,&55`, `PEEK &3010`.

### Old-series expansion header at 2000
If 2000–2003 = 50 51 52 53 the BASIC ROM reads vectors at 2004–200B [ROM:pc1250/bas-1250.rom@6A51] [ROM:pc1250/bas-1250.rom@4B5A] [ROM:pc1250/bas-1250.rom@4656]. Which device answers there?
*Test:* ROM: trace the vectors at 4B5A and 6A51; DOC: PC-1251H/1252H manual p.5–8.

### PC-1250 CPU mask: A02 or A06
Sharp's service manual: SC61860A02 (or A01) [S:SM-1250 p.18]; Pühringer: A06 for PC-1245 and PC-1250 [S:EDGAR-PUE-ARTROMVERS]. The two internal-ROM dumps differ in 517 bytes [ROM:pc1245/cpu-1245.rom@0000] [ROM:pc1250/cpu-1250.rom@0000], so they are different masks; Pühringer's "A06" for the PC-1250 is probably a slip.
*Test:* HW: read the CPU marking of a PC-1250.

## PC-1350 / PC-1360 / PC-14x5 / PC-1475

### PC-1360 RAM-card table: bank C0 address for 2 KB/4 KB + 32 KB
The PC-1360 service manual prints C0 as E800–FFFF and E000–FFFF, but its drawings show F800 and F000 [S:SM-1360 p.4] [S:PC-1360-SERVICE-MANUAL-ALT-SCAN-15P p.4]; the PC-1475 manual prints F800–FFFF and F000–FFFF [S:SM-1475 p.3].
*Test:* HW: 2 KB card in slot 1, 32 KB in slot 2; with C0 selected POKE/PEEK E800 and F800.

### PC-1425: 4 or 8 ROM banks? Is the CPU ROM genuine?
Saretz: the full 128 KB in 8 banks [S:SARETZ-1350-SPB-B p.172]. The dump has 4 banks [ROM:pc1425/b0-1425.bin@4000] and a CPU ROM identical to the PC-1403's [R:report-pc140x]; bank values 08–0B at 3C00 fit the dumps.
*Test:* HW: write 0C–0F and 00–07 to 3C00 from ML, dump 4000–7FFF; dump 0000–1FFF and compare with pc1403/introm.bin.

### PC-1450: is 6000–6FFF RAM fitted?
Saretz: system area 5C30–5FFF, LCD 7000–70BF, 6000–6FFF a "4 KB RAM option" [S:SARETZ-1350-SPB-B p.169]. The ROM uses 5F01 and probes 5800/5000/4000/2000 [ROM:pc1450/bas-1450.rom@991D]. Which machines have RAM at 6000?
*Test:* HW: PC-1450 without card, POKE/PEEK 6000 and 6800.

### PC-2500 ROM1/ROM2 switching
CPU pin table: FO5 low selects ROM1, FO1 low ROM2 [S:SM-2500 p.4]; research note: "write 7100 bit 1" [R:report-pc1350]. The ROM toggles port F bit 0 around single reads [ROM:pc2500/cpu-2500.bin@157C] and treats 7100 as a latch with a copy at 6D8D [ROM:pc2500/cpu-2500.bin@14F3].
*Test:* ROM: add a pc2500 target to `disasm/` and trace every OUTF and 7100 write.

### PC-1350 MLRM internal inconsistencies
Blink character 6F35 (grid) vs 6F36 (table); blink cursor high byte 788E vs 788C (also given as cursor Y); CURRENT TOP low/high 38/39 vs 39/38; RAM2 decode row shows A11 = 0 [S:SHARP-1350-MLRM p.145] [S:SHARP-1350-MLRM p.147-150] [S:SHARP-1350-MLRM p.188].
*Test:* HW/EMU: PEEK 6F35/6F36 and 788C–788E while the cursor blinks.

### PC-1360K kanji ROM size
128 KB [S:JAPANESE-DIGIHORI-PC-1360-1360K-KANJI-ROM] vs "+ 256 Kb" [S:POCKET-FREE-FR-PC-1360K-E].
*Test:* HW: read all 4 pages × 64 KB through 3600 + `LDPC`, check for mirroring.

### PC-1360 3A00/3800 bit assignment
Gymfan: 3A00 bits 4–7 = ACK, ER, RR, RS [S:GYMFAN-SHARP-PC1350-PC1360-E]; service manual and Berwanger: ER/RR/RS on 3800 bits 1–3 [S:SM-1475 p.2] [S:BERWANGER-1360-SH p.71].
*Test:* ROM: the SIO OPEN code in banks 4 and 7.

### PC-1360 3C00 value encoding
The ROM writes 04 or 07+n [ROM:pc1360/B3-1360.rom@4842]; the PC-1475 manual only calls it the "memory map" register [S:SM-1475 p.5].
*Test:* ROM: trace B3 4DA6/4842/574D with the size codes at IRAM 0C/0F.

### PC-1475 2E00 "P08/A13" note and PC-2500 "ACK 1–6" labels
Unexplained [S:SM-1475 p.2] [S:SM-1285 p.2] [S:SM-2500 p.2].
*Test:* schematic tracing.
