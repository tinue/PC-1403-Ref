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
[ROM:pc1403/introm.bin@000D], which fits a RESET-button input better than Xin.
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
Settled for the PC-1403 by the ROM: 0F = presence test, an answer on ACK is required (printer probe), 20 = printer select before every printed line, 10 before tape operations, 41 = CE-140F with a command byte, 45 = CE-140F with no command byte (cold start, MEM_PACK_OFF), 00 = deselect at the end of a tape operation and on BREAK [ROM:pc1403/extrom09.bin@4A72] [ROM:pc1403/extrom09.bin@4A7B] [ROM:pc1403/extrom0a.bin@6306] [ROM:pc1403/extrom0a.bin@658E] [ROM:pc1403/extrom0a.bin@630A]; details in [Shared/11-Pin-Port.md](Shared/11-Pin-Port.md). Still open: what the CE-126P does with 0F, 10 and 00 (see the cassette-remote entry below), what the CE-140F does with 45 (own entry), and the codes of the PC-1401 and PC-1360 ROMs.
*Test:* ROM: the XOUT-high loop in the PC-1401 CPU ROM (near 0B6A) and the PC-1360 ROM.

### Is 11-pin device code 10 the cassette remote?
The PC-1403 sends 10 before every tape operation and 00 after it, and reports no failure [ROM:pc1403/extrom0a.bin@6306] [ROM:pc1403/extrom0a.bin@630A]; GH-SHARPMANAGER treats 10 as the cassette device [S:GH-SHARPMANAGER]. Does a CE-126P switch its remote relay on 10 and off on 00?
*Test:* HW: CE-126P with a recorder on REM; `CSAVE` and BREAK, listen for the relay; logic analyser on pins 5/7.

### Which printer protocol the PC-1360 uses
The CE-126P manual names only PC-1245/1250/1251 (SEL scheme) and PC-1401/EL-5500 (XOUT scheme) [S:SM-CE126P p.2]. The PC-1403 prints with the XOUT scheme, settled by its ROM [ROM:pc1403/extrom09.bin@4A82] (and a working replacement interface [S:GH-SHARPMANAGER]) and the PC-1350 ROM raises XOUT for command bytes (emulator running the ROM) [S:GH-SC61BOX]; the PC-1360/1475 are still an inference.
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

### PC-1403 GOSUB level byte FF36
PC-1401: level byte 104 (0 levels) … 124 (10), low byte of a pointer into the 6068 stack [S:FISCHEL-1401-SH p.79-80]. PC-1403: Schulze gives 172 = 1 … 192 = 10, return addresses FFAC–FFBF [S:SCHULZE-1403-SPB p.209-210]; by the PC-1401 pattern 172 (AC) would mean 0 levels.
*Test:* HW/EMU: `PEEK &FF36` with no GOSUB and inside one.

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

### PC-1403 keyword-table flags and bank byte
The high nibble of an entry's length byte: bit 4 marks the first entry of a letter group [ROM:pc1403/extrom08.bin@6E91];
bits 5–7 are not read by the tokenizer, `LIST` or the statement dispatch [ROM:pc1403/extrom08.bin@6E0E]
[ROM:pc1403/extrom08.bin@5A0B] [ROM:pc1403/extrom08.bin@668B], and they do not follow the kind. Schulze gives each
entry a bank-code byte [S:SCHULZE-1403-SPB p.187]; the bank-08 tables have none [ROM:pc1403/extrom08.bin@446E]. Also
open: what sets FF57 bit 6 (a dot is then no abbreviation) around [ROM:pc1403/extrom08.bin@699C].
*Test:* ROM: search all banks for reads of the length byte that keep the high nibble; trace the code before 699C.
EMU: watch FF57 while typing, loading and merging.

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

### CE-140F on-disk format
The CE-140F's disk is a 2.5" pocket disk of two sides, 16 tracks × 8 sectors × 512 bytes each, with 62 464 bytes in
122 units of 512 and 48 files per side [S:CE-140F-OPERATION-MANUAL-EN-DE-FR p.37] [S:CE-140F-OPERATION-MANUAL-EN-DE-FR p.33].
Those are exactly the figures of the PC-1600's 64 KB floppy layout (media ID F2H: boot sector, two FAT copies, 48
directory entries in sectors 3–5, data from sector 6, MAXCLS 7B; PC-1600-Ref `Storage/PC-1600-Filesystem.md` §5). Does
the CE-140F write that layout, so that a CE-140F disk reads in a CE-1600F and back? Calc-U-1403's emulated CE-140F
assumes so (unverified).
*Test:* HW: dump a disk the CE-140F formatted and wrote (or read it in a CE-1600F); compare its sectors 0–6.

### PC-1403 FF00 bit 0
When FF00 b0 is set, CSAVE M, CLOAD, CLOAD M and RUN give ERROR 1, CE-140F LOAD and SAVE do nothing, MEM_PACK_OFF
gives error 9 and the power-on check is short [ROM:pc1403/extrom0a.bin@5734] [ROM:pc1403/extrom0a.bin@4705]
[ROM:pc1403/extrom0a.bin@4190] (see [PC-140x/PC-140x-System-RAM.md](PC-140x/PC-140x-System-RAM.md)). The only
write found is in unreviewed bank-0B code that also sets the password bit FF14 b5: it sets b0 when the quoted string
is followed by `;` [ROM:pc1403/extrom0b.bin@7933], so it looks like an undocumented `PASS "…";` that locks the
machine harder (unverified).
*Test:* ROM: review bank 0B 78C0–7936; HW/EMU: `PASS "AB";`, then `PEEK &FF00`, `CLOAD`, `RUN`.

### PC-1403 FF16 bit 7: Japanese version link
Every start sets FF16 b7 (Japanese printer mode) when the gate array's OUT5 reads back on IA8
[ROM:pc1403/extrom0a.bin@4138]; the service manual calls OUT5 "Japan/Export version selection"
[S:SCHULZE-1403-SPB p.277]. Is there a jumper or diode from OUT5 to IA8 on Japanese boards, and does the export
PC-1403 lack it?
*Test:* HW: check the PCB for a link OUT5–IA8; `PEEK &FF16` after power-on (expect b7 clear on an export machine).

## Tape and BASIC formats

### PC-1250A tape paper: type 20 or 80?
Legend and flowcharts: 20/21/24/26 [S:SHARP-1250A-TAPE p.3-4]; the worked CSAVE example and §1.7: 80 for programs, 8F for data [S:SHARP-1250A-TAPE p.13, p.15]. PocketTools treats 80 as the PC-1211 code.
*Test:* HW: CSAVE on a PC-1251, decode the first byte after the leader; ROM: the ID constant in the PC-1250 CSAVE routine.

### New-series data-file ID 74 vs 24
Legend and §1-7: 74 [S:SHARP-1260-TAPE p.2, p.14] [S:SHARP-1350-MLRM p.171]; data flowcharts: 24 [S:SHARP-1260-TAPE p.6] [S:SHARP-1350-MLRM p.173].
The PC-1403 writes 74 and reads 24 as an old-series data file (see [Shared/Tape-Format.md](Shared/Tape-Format.md)), so 74 is the new-series value there; open for the PC-1350/1260 documents' 24.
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

### Which power-off CALL needs BRK to come back?
Fischel: `CALL 53` (0035) powers off, only BRK switches back on without losing the program [S:FISCHEL-1401-SH p.41]. Schulze says this of 04E3 and calls 0035 just "power off" [S:SCHULZE-1403-SPB p.181-182]. 0035 ends in the reset code [ROM:pc1403/introm.bin@0035]; 04E3 writes the power-off bit [ROM:pc1403/introm.bin@04E3].
*Test:* EMU: `CALL 53` and `CALL 1251`, press ON or BRK, check the program.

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
