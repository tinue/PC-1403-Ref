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
| block ops | Pokecom GO Plus counts MVW/MVB 3+2I, EXW 3+3I, ADN/SBN 4+3I, MVWD 3+4I, EXWD 3+6I, SRW/SLW/FILM 4+I, DATA 7+4I, OUTA 2 — all lower than our table (5+2d, 6+3d, 7+3d …). Its values come from its predecessor, not from measurement | [S:GH-POKECOM-GO-PLUS] (`Sc61860Cpu.kt`) vs [S:SHARP-1350-MLRM p.133-136] | HW timing loop |

### TEST bit 6
Is TEST mask 40 the RESET input? Only the research report says so [R:report-cpu]. ffxx68 comments `TEST 40` in the
PC-1403 reset path as "Test Xin" [S:FFXX68-INTROM], but Sharp puts Xin at mask 80 [S:SHARP-1350-MLRM p.127]. Both
PC-1401 and PC-1403 reset routines loop on `TEST 40` and enter the external ROM when it is 0 [ROM:pc1401/cpu-1401.rom@000D]
[ROM:pc1403/introm.bin@000D], which fits a RESET-button input better than Xin. The path taken when it is set (two reads)
is a factory test: with IA = 01 a display and RAM pattern test stepped with DEF, else the byte at external address 0000
picks a control-port state; both wait for `TEST 40` to drop and restart [ROM:pc1403/introm.bin@0000]. So it may be a
test-jig input rather than the RESET button.
*Test:* EMU/HW: hold the RESET button at power-on and watch which path the reset routine takes.

### PC-14xx buzzer bits
Do the PC-14xx use control-port b4/b5 as "4 kHz/2 kHz" and "tone on" instead of the BZ1–BZ3 coding? [R:report-cpu] vs. [S:SHARP-1350-MLRM p.124].
The tape writers of the PC-1350, PC-1401 and PC-1403 all write 20 (2 kHz) and 30 (4 kHz) to 5F [ROM:pc1350/cpu-1350.rom@094B]; both readings agree on those two values. The PC-1403 also writes 70 (b4–b6: Xin on and passed to Xout) for the tape-monitor sound [ROM:pc1403/extrom0a.bin@5CD0], which fits Sharp's BZ1–BZ3 table; still unchecked: the PC-1401 and the values no ROM writes.
*Test:* HW: write each value 10–70 to 5F from ML and listen / measure Xout.

## Family


## Shared interfaces

### 11-pin ACK/DIN bit assignment (PC-125x/126x/1350)
CPU pin tables: IB8 (b7) = ACK, IB7 (b6) = Din [S:SM-1250 p.6] [S:SM-1260 p.3] [S:SM-1350 p.7]; MLRM agrees (IB7 "Error", IB8 "Data Acknowledge") [S:SHARP-1350-MLRM p.72]. Schematics and CE-125 manual: IB8 = data in, IB7 = ACK [S:SM-1250 p.12] [S:SM-1260 p.12] [S:CE-125-SERVICE-MANUAL p.8], as does [R:report-cpu]. ROM polling patterns favour ACK = b6 [ROM:pc1250/bas-1250.rom@7D0C] [ROM:pc1350/cpu-1350.rom@0A73].
*Test:* ROM: trace the PC-1350 LPRINT path to the INB/TSIA 40 and TSIA 80 routines (which bit is polled, which is shifted in). HW: drive pin 9 and read `INB`.

### Device-select byte values (XOUT protocol)
Settled for the PC-1403 by the ROM: 0F = presence test, an answer on ACK is required (printer probe), 20 = printer select before every printed line, 10 before tape operations, 41 = CE-140F with a command byte, 45 = CE-140F with no command byte (cold start, MEM_PACK_OFF), 00 = deselect at the end of a tape operation and on BREAK [ROM:pc1403/extrom09.bin@4A72] [ROM:pc1403/extrom09.bin@4A7B] [ROM:pc1403/extrom0a.bin@6306] [ROM:pc1403/extrom0a.bin@658E] [ROM:pc1403/extrom0a.bin@630A]; details in [Shared/11-Pin-Port.md](Shared/11-Pin-Port.md). The CE-126P switches its cassette relay on with 10 and off with 00 [HW:2026-12-04 CE-126P]. The PC-1401 sends 0F, 20, 10 and 00 with XOUT alone, DOUT low, and awaits no answer [ROM:pc1401/bas-1401.rom@A875] (details in [Shared/11-Pin-Port.md](Shared/11-Pin-Port.md)). Still open: what the CE-126P does with 0F and what the CE-140F does with 45 (own entry).
*Test:* HW: watch a CE-126P while 0F is sent.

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
Lehmayr: 3800 b0 drives 15-pin pin 4 (RS) and 11-pin pin 4 [S:LEHMAYR-PC-1360-E-INTERFACES]. Sharp's map: PO5 (BUSY) = b0, PO8 (RS) = b3 [S:SM-1475 p.2] [S:SM-1360 p.6]; the ROM uses it that way [ROM:pc1360/cpu-1360.rom@153D].
*Test:* HW: POKE &3800 with 1, then 8; measure both connectors.

### PC-1403/1460 11-pin ACK input address (PC-1403 settled: 3C00 b7 [ROM:pc1403/introm.bin@0A68])
The PC-1460 service-manual scan reproduced by Schulze shows ACK on gate-array input IN1 and IB b4–b7 as read-back inputs [S:SCHULZE-1403-SPB p.279]; Kainka writes "iP8 + Schalt." for pin 9 [S:KAINKA-HW p.88]. The IN1 address and the PC-1460 SIO line bits (PAK/PRQ) are illegible or missing.
For the PC-1403 the ROM reads ACK as 3C00 b7 and the pins back on IB b4–b7 [ROM:pc1403/extrom09.bin@4A82] [ROM:pc1403/extrom0a.bin@6707]; only the PC-1460 remains.
*Test:* DOC: a better PC-1460 service-manual scan; ROM: a PC-1460 dump.

### CE-126P old-scheme timing values
The select chart marks 1.6 ms, 22 ms, 1.5 ms and ~30 ms, the data chart 500 µs and 480 µs; the edges they refer to are unclear in the scan [S:CE-126P-SERVICE-MANUAL-PARTIAL-12P p.2].
*Test:* ROM: PC-1250 printer routine WAIT counts; HW with a logic analyser.

### CE-126P control codes and unidentified glyphs
A test print of all 256 printer codes ([Shared/CE-126P.md](Shared/CE-126P.md#character-set)) showed 08 and 0A acting as
controls (both drop what came before them on the line, 0A also feeds a line) and 00 printing nothing [HW:2026-12-01 CE-126P].
Open: whether 00 advances the head, what 0E and 0F do, whether any other code below 20 is a control when it is not
followed by printable codes, and what the glyphs 06, 07 and 17 stand for (95–97 read as ⁻ ⁻¹ ₋; for 06/07 the theory of a character ROM shared with a dot-matrix Sharp desktop printer or cash register, memory empty / in use; not the type-wheel CS-2635H), and whether 90–94 are the operators TRACE prints.
*Test:* HW: print `0` + code + `X` lines for 00, 08, 0A, 0E, 0F with the raw-print routine and compare column positions;
DOC: a CE-126P or MTP-201/SC6994 code table, a Japanese CE-126P/CE-125 manual, the manual of a dot-matrix Sharp printing calculator or cash register of the same years.

### CE-126P line length and feed key
The PC-1403 ROM always sends 24 codes before 0D [ROM:pc1403/extrom09.bin@4C63]. What a 25th code before 0D does
(dropped, printed as a new line, overwrites the last position) is not known; nor whether the paper-feed key feeds one
line per press or keeps feeding while held [HW:2026-12-01 CE-126P].
*Test:* HW: the raw-print routine of [Shared/CE-126P.md](Shared/CE-126P.md#printing-raw-codes-from-basic-pc-1403) with
K := 29 (30 codes); hold the feed key for 5 s and count the lines.

## PC-140x

### PC-1403 bank latch width and read-back
The service manual draws a 3-bit latch (D0–D2 → BNK1–3, BNK3 unused) [S:SCHULZE-1403-SPB p.277]. Schulze argues for 4 bits and reports `PEEK` of 3C00–3DFF returns 8 [S:SCHULZE-1403-SPB p.183-186]; Laue also finds 8 [S:LAUE-1403-SH p.16]. The ROM writes 08–0B, masks with 0F and reads the bank back [ROM:pc1403/introm.bin@1FD0]. Is bit 3 stored or a constant 1? What do bits 4–6 read?
*Test:* HW: ML running from RAM writes 00–0F to 3C00 and reads back; compare 4000 under 00 and 08.

### PC-1403 external ROM size and bank count
Schulze: "eight areas of 32 KB, four used" [S:SCHULZE-1403-SPB p.185]. Schematic: 1 Mbit ROM, A16 tied to VGG, only A14/A15 switched [S:SCHULZE-1403-SPB p.276]. Dumps: 4 × 16 KB.
*Test:* DOC (full service manual); HW: latch values 0C–0F vs banks 08–0B.

### PC-1403 RAM expansion steps (24 KB)
Schulze lists system RAM at A000 for a 24 KB machine [S:SCHULZE-1403-SPB p.204]; the ROM's probe tests only F800, F000, E000, C000, 8000 [ROM:pc1403/extrom0a.bin@4507].
The probe is now read: five sizes only, the lowest block that returns its own test pattern is the base, and its code goes to FF1F [ROM:pc1403/extrom0a.bin@4507] [ROM:pc1403/extrom0a.bin@41D6]. A 24 KB machine would be taken as 16 KB (base C000) unless 8000 answers as real RAM; what Schulze's A000 figure rests on is open.
*Test:* EMU with 24 KB at A000–FFFF; DOC: Schulze's source for A000.

### WAIT flag value
Settled for the PC-1403: FF13 b2 set = `WAIT` without argument (PRINT waits for ENTER, also after RUN), clear = `WAIT n` with n in FF47 [ROM:pc1403/extrom09.bin@5ADD] [ROM:pc1403/extrom0a.bin@472F]; Hrast's "bit value 4 = WAIT" [S:HRAST-1403-NOTES p.12] agrees, Schulze's "2 off, 6 on" [S:SCHULZE-1403-SPB p.207] names the states the other way round. Open for the PC-1401 46D8: 2 = WAIT on, 6 = off [S:FISCHEL-1401-SH p.78], which would match if "WAIT on" means `WAIT n`.
*Test:* ROM: the PC-1401 WAIT handler; HW: PEEK 18136 after `WAIT` and after `WAIT 0`.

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

### PC-1403 keyword-table bank byte
Settled for the flags: bit 4 of the high nibble marks the first entry of a letter group [ROM:pc1403/extrom08.bin@6E90];
bits 5 and 6 are read by the statement dispatch as the program/direct permission of the entry before
[ROM:pc1403/extrom08.bin@66CB] [ROM:pc1403/extrom08.bin@66D3] [ROM:pc1403/extrom08.bin@67BE]; FF57 bit 6 is set
only by the unreachable PC-1425 re-tokenizer [ROM:pc1403/extrom08.bin@699C]. Still open: Schulze gives each entry a
bank-code byte [S:SCHULZE-1403-SPB p.187]; the bank-08 tables have none [ROM:pc1403/extrom08.bin@446E].
*Test:* DOC: which model's tables Schulze's description fits (compare the PC-1425 and PC-1460 keyword tables).

### PC-1403 GOTO/RETURN followed by ':'
The ROM requires the CR right after the target of `GOTO`, `ON … GOTO` and after `RETURN` in a running program, else
ERROR 1 [ROM:pc1403/extrom08.bin@7321]; the manuals show no such rule. Also from the ROM, untested: `ON` with k out of
range continues after the statement [ROM:pc1403/extrom08.bin@7298]; `TRON` stops per line, not per statement
[ROM:pc1403/extrom08.bin@7470]; `RESTORE n` needs line n and reads from it [ROM:pc1403/extrom08.bin@740D].
*Test:* HW: `10 GOTO 30:END` / `30 PRINT 1` → RUN; `10 GOSUB 30:END` / `30 RETURN:END`; `ON 5 GOTO 10,20:PRINT "X"`.

### CE-140F select code 45
At every cold start, before MEM_PACK_OFF powers down and on the internal ROM's power-off path, the PC-1403 closes the
serial port and selects code 45 with no command byte, ignoring any error [ROM:pc1403/extrom0a.bin@7C5D]
[ROM:pc1403/extrom0a.bin@43C4] [ROM:pc1403/introm.bin@1D6A]. What does the
drive do with it (reset, motor off, close all files)?
*Test:* DOC: CE-140F service manual [S:SM-CE140F p.4]; HW: logic analyser on the 11-pin port during power-on with the
drive attached.

### CE-140F parameter 01, file type 21 and statuses 01–0F
Commands 0F, 12, 16 and 17 send a parameter byte 00 or 01 (01 for CHAIN, LOAD M and the ASCII and byte reads) whose
meaning is unknown; command 0E answers type 20 or 21 and SAVE writes 21 in its header, SAVE M 10; statuses 01–0F are
accepted and passed back to the caller (EOF reads them as 1) [ROM:pc1403/extrom0a.bin@6EA4]
[ROM:pc1403/extrom0a.bin@7026] [ROM:pc1403/extrom0a.bin@7E05]. Also unknown: why the CE-126P gets data byte 0F after
its select [ROM:pc1403/extrom09.bin@4B63], and what the 0E it gets after the 0D at the end of every line does
[ROM:pc1403/extrom09.bin@4CC6].
*Test:* HW: CE-140F with a logic analyser: LOAD, CHAIN, LOAD M, EOF at the end of a file; DOC: the CE-140F service manual.

### PC-140x: defects predicted from the PC-1360 code, not tried yet
The PC-1403 has the same code as three PC-1360 defects: `RESTORE "label"` in a program of merged blocks does not set the current
block [ROM:pc1403/extrom08.bin@740D]; disk `CHAIN "X:prog","LABEL"` can lose the label when a line is longer than 64 bytes or the
variables are dropped [ROM:pc1403/extrom0a.bin@70B0]; disk LOAD with protected memory returns without a message
[ROM:pc1403/extrom0a.bin@6E43]. The causes of two defects seen in the emulator are not traced: `DIM B(A(1))` after CLEAR and the
extension A(27)… that grows only as the first variable ([PC-140x/PC-140x-ROM-Defects.md](PC-140x/PC-140x-ROM-Defects.md)).
*Test:* EMU: merged programs with RESTORE "label"; HW with a CE-140F for the other two; ROM: trace both array cases.

## Tape and BASIC formats

### PC-1250A tape paper: type 20 or 80?
Legend and flowcharts: 20/21/24/26 [S:SHARP-1250A-TAPE p.3-4]; the worked CSAVE example and §1.7: 80 for programs, 8F for data [S:SHARP-1250A-TAPE p.13, p.15]. PocketTools treats 80 as the PC-1211 code.
*Test:* HW: CSAVE on a PC-1251, decode the first byte after the leader; ROM: the ID constant in the PC-1250 CSAVE routine.

### New-series data-file ID 74 vs 24
Legend and §1-7: 74 [S:SHARP-1260-TAPE p.2, p.14] [S:SHARP-1350-MLRM p.171]; data flowcharts: 24 [S:SHARP-1260-TAPE p.6] [S:SHARP-1350-MLRM p.173].
The PC-1403 writes 74 and reads 24 as an old-series data file (see [Shared/Tape-Format.md](Shared/Tape-Format.md)), so 74 is the new-series value there; open for the PC-1350/1260 documents' 24.
*Test:* ROM: PRINT# in `bas-1350.rom` near the header writer 9CF5; HW: record a PRINT# file.

### New-series reserve-program block size
Legend: 80 bytes; flowchart: 120 [S:SHARP-1350-MLRM p.171-172].
*Test:* HW: CSAVE in RESERVE mode with more than 80 bytes of key texts; where does the checksum fall?

### Extended-series type codes 72/73 and the machine-code header
The PC-1360 ROM writes 72, 73 (password) and 76 [ROM:pc1360/B4-1360.rom@689F], and in the emulator its 74/76 files equal the PC-1403's byte for byte [EMU:Calc-U-1403 PC-1360 v5]: settled for the PC-1360. For the PC-1475/1280 only PocketTools gives them, as well as the CSAVE M header layout (00 00 00 00, start hi/lo, (length−1) hi/lo, low nibble first).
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

### Which power-off CALL needs BRK to come back?
Fischel: `CALL 53` (0035) powers off, only BRK switches back on without losing the program [S:FISCHEL-1401-SH p.41]. Schulze says this of 04E3 and calls 0035 just "power off" [S:SCHULZE-1403-SPB p.181-182]. The ROM code at 0035 (the same in both ROMs) never sets the OFF bit: it restarts through the reset code [ROM:pc1403/introm.bin@0035] [ROM:pc1401/cpu-1401.rom@0035]. 04E3 returns at once while ON/BRK is held, else writes FF1E := 5A, saves FF00–FF1F and writes the power-off bit [ROM:pc1403/introm.bin@04E3]; the cold start keeps the program after 5A. Open: what the books saw after `CALL 53` (the restart, or the prompt `MEMORY ALL CLEAR O.K.?`), and whether ON alone wakes the PC-1403 after 04E3.
*Test:* EMU/HW: `CALL 53` and `CALL 1251`, press ON or BRK, check the program.

### PC-1403: FF14 bit 3
Set from the first typed line on; `NEW` leaves it, `CLOAD` too [EMU:c1403-program-pointers] [EMU:c1403-cload-writes]. Its meaning is unknown.
*Test:* ROM: the readers of FF14 in banks 08–0A.

### Is the PC-1403 table at 1E80 a public interface?
The `JP` slots 1E80–1EAC are never called by the ROM [ROM:pc1403/introm.bin@1E80]. Who uses them (CE-140F/peripheral ROMs, Sharp ML docs)? What do the "bank 0C–0E" stubs at 1E72 do [ROM:pc1403/introm.bin@1E72]? (13FB and 1410 are the serial-port waits for CS and CD [ROM:pc1403/introm.bin@13FB].)
*Test:* ROM: 1E80-range calls in the PC-1425/1450 dumps.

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

### PC-1360 system cells without a known meaning
Read off the whole ROM, still unexplained: MODE_FLAG FFEC b2 (set at B0:4FD1 [ROM:pc1360/B0-1360.rom@4FD1], no test found); FFEB b5 and b6; FFD6 b4 (set at
B3:482C [ROM:pc1360/B3-1360.rom@482C], where the PC-1350 would hold `MEM$ = "C"`); FFED = 90 in the "C" memory template; FD01 b6 (B0:4BE1); FD0E b2; FF03
and the low bits of FF04 (kana input, bank 7). FFEE–FFEF as the address of the extended A() is a reading (unverified).
*Test:* ROM: search each cell again in all nine images; HW: PEEK them before and after SET MEM, TEXT, kana input.

### PC-1360 cursor and error row after INPUT
DRAW_LINE_AT sets FD19 only on its path for a line that is too long [ROM:pc1360/B1-1360.rom@75B5], so the error message after a wrong
INPUT answer behind CURSOR may use an old FD19. Not all two-row callers of ROW_ATTRS [ROM:pc1360/B1-1360.rom@66D9] were checked for a lead byte
in the last column.
*Test:* HW: `CURSOR 20,1:INPUT A` answered with a string, see where ERROR 9 appears.

### PC-1360 LCD off for 0.9 ms every 16th tick
The CPU key wait switches the LCD off briefly on every 16th 2 ms tick [ROM:pc1360/cpu-1360.rom@0154]; why is not known.
*Test:* HW: scope on an LCD common line.

### PC-1360: MVBD and DP
Several routines chain `MVBD` without a new `LIDP` ([ROM:pc1360/B3-1360.rom@54F5], [ROM:pc1360/cpu-1360.rom@0255]). They are right only if `MVBD` leaves DP
behind the last byte; the instruction description says DP + J, on it. `FILD` and `EXBD` are used in this ROM as if DP stays on the last
byte [ROM:pc1360/B3-1360.rom@4583]. Details: [PC-1350-1360/PC-1360-ROM-Defects.md](PC-1350-1360/PC-1360-ROM-Defects.md#mvbd-and-dp).
*Test:* HW (any SC61860 machine): `LIDP` to 01 02 03 04, `LP 10`, `LIJ 1`, `MVBD`, `LP 12`, `MVBD`; 12–13 = 02 03: on the last byte, 03 04: behind it.

### PC-1360 manual: RENUM and `RESTORE:`
The manual says RENUM gives ERROR 9 on `RESTORE:` [S:PC-1360-OPERATION-MANUAL-EN p.258]; the ROM accepts it [ROM:pc1360/B2-1360.rom@4786].
*Test:* HW: `20 RESTORE:READ A`, RENUM.

### PC-1360 kanji ROM contents
Bank 6 reads the kanji ROM (page 1: the name dictionary from FD16, page 0: the readings from 8000, 8180). Several suspected defects
depend on its contents (see the defects page, kanji functions); the order of readings decides whether KANJI_LOOKUP [ROM:pc1360/B6-1360.rom@66D5] is right.
*Test:* dump the kanji ROM of a PC-1360K (four pages through 3600, `LDPC`).

### PC-1360K kanji ROM size
128 KB [S:JAPANESE-DIGIHORI-PC-1360-1360K-KANJI-ROM] vs "+ 256 Kb" [S:POCKET-FREE-FR-PC-1360K-E].
*Test:* HW: read all 4 pages × 64 KB through 3600 + `LDPC`, check for mirroring.

### PC-1475 2E00 "P08/A13" note and PC-2500 "ACK 1–6" labels
Unexplained [S:SM-1475 p.2] [S:SM-1285 p.2] [S:SM-2500 p.2].
*Test:* schematic tracing.
