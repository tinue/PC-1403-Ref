# Cassette tape format

Summary: Cassette encoding, headers, checksums and file types of CSAVE, CSAVE M and PRINT#.
Scope: the CSAVE/CLOAD, CSAVE M and PRINT#/INPUT# cassette format of the SC61860 machines: old series (PC-1245, PC-1250/1250A/1251/1255, PC-1252/1253), new series (PC-1260/1261/1262, PC-1350, PC-2500, PC-1401/1402, PC-1421, PC-1403/1403H, PC-1425, PC-1450, PC-1460) and extended series (PC-1360, PC-1475, PC-1280). Not covered: writing PC-1211 files (the PC-1403 reads them, see [PC-1403 ID codes](#what-the-pc-1403-rom-reads)), PC-1500, PC-E500. What the bytes of a BASIC program mean: [BASIC-Program-Format.md](BASIC-Program-Format.md). The connector: [11-Pin-Port.md](11-Pin-Port.md).
Sources: SHARP-1250A-TAPE, SHARP-1260-TAPE, SHARP-1350-MLRM, POCKETTOOLS-EN, GH-POKECOM-GO-PLUS, GH-SC61BOX, ROM:pc1350/cpu-1350.rom, ROM:pc1350/bas-1350.rom, ROM:pc1401/cpu-1401.rom, ROM:pc1403/introm.bin, ROM:pc1403/extrom0a.bin, report-cpu
Status: cited; ROM-verified: the physical layer, the PC-1350 writer, the PC-1403 writer and reader and the PC-1403 file layouts (also emulator-verified); the PC-1360's files also emulator-verified; the PC-1475/1280 type codes, the machine-code header layout outside the PC-1403 and PC-1360 and the data-label length field rest on PocketTools only.

The two Sharp papers are internal, partly hand-corrected typescripts. SHARP-1250A-TAPE mixes in a PC-1211 example
(see [Conflicts](#conflicts-and-unknowns)). The PC-1350 manual's appendix repeats SHARP-1260-TAPE nearly word for word
[S:SHARP-1350-MLRM p.170-182]. "PocketTools" below means the C sources of PocketTools 2.1 (`bin2wav.c`, `wav2bin.c`),
a secondary source that was checked against real recordings by its author.

## Families

| Family | Models | BASIC | BASIC + password | Data | Machine code | Source |
|---|---|---|---|---|---|---|
| old | PC-1245, PC-1250/1250A, PC-1251, PC-1255 | 20 | 21 | 24 | 26 | [S:SHARP-1250A-TAPE p.3-4] |
| new | PC-1260/61/62, PC-1350, PC-140x, PC-1421, PC-1425, PC-1450, PC-1460 | 70 | 71 | 74 | 76 | [S:SHARP-1260-TAPE p.2-3] [S:SHARP-1350-MLRM p.171] |
| extended | PC-1360, PC-1475, PC-1280 | 72 | 73 | 74 | 76 | PC-1360 [ROM:pc1360/B4-1360.rom@689F] [ROM:pc1360/B4-1360.rom@657F] [EMU:Calc-U-1403 PC-1360 v5]; PC-1475, PC-1280: PocketTools `bin2wav.c` only (unverified) |

The model-to-family assignment is PocketTools' (`bin2wav.c` pc-number switch; manual [S:POCKETTOOLS-EN p.27]); the
Sharp papers name only the PC-1250A and the PC-1260/1261. The PC-2500 is not in PocketTools' list; it uses the PC-1350
ROM layout and is assumed "new" (unverified). A "reserve program" (key assignments) is saved with the BASIC code of its
family; the ID does not tell the two apart [S:SHARP-1250A-TAPE p.3] [S:SHARP-1260-TAPE p.2].

## Physical layer

| Item | Value | Source |
|---|---|---|
| Bit cell | 2 ms | [S:SHARP-1260-TAPE p.15-16] [S:SHARP-1350-MLRM p.180] |
| Bit 0 (and start bit) | 4 cycles of 2 kHz | [S:SHARP-1250A-TAPE p.17] [S:SHARP-1260-TAPE p.16] [S:SHARP-1350-MLRM p.181] |
| Bit 1 (and stop bits, leader) | 8 cycles of 4 kHz | same |
| Leader before a file | 1-bits for about 8 s | [S:SHARP-1250A-TAPE p.3] [S:SHARP-1260-TAPE p.2] |
| Gap between data blocks | 1-bits for about 2 s | [S:SHARP-1260-TAPE p.2] [S:SHARP-1350-MLRM p.171] |
| Bits per nibble | 1 start (0), 4 data bits LSB first, n stop bits (1) | [S:SHARP-1250A-TAPE p.16-17] [S:SHARP-1260-TAPE p.15-16] |

A WAV generator therefore needs whole cycles: multiples of 8 cycles at 4 kHz and of 4 cycles at 2 kHz
[S:POCKETTOOLS-EN p.8].

### How the CPU makes and reads it

| Function | Mechanism | Source |
|---|---|---|
| Tone out | control port 5F bits b4–b6 (BZ1–BZ3) drive Xout: `ORIM 20` gives 2 kHz (bit 0), `ORIM 30` gives 4 kHz (bit 1); the new value is latched with `OUTC` on the next 2 ms counter tick (`TEST 02` loop), so each OUTC starts one bit cell | [ROM:pc1350/cpu-1350.rom@094B] [S:SHARP-1350-MLRM p.124] |
| Same routine on the PC-140x | identical code; on the PC-1403 `TAPE_BIT` keeps 5F b0 and clears b1–b6 before setting the tone | [ROM:pc1401/cpu-1401.rom@0AC3] [ROM:pc1403/introm.bin@09D9] |
| Nibble writer | `RC` + call (start bit), 4 × `SR` + call (bits LSB first), `SC` + call (stop bit), twice per byte | [ROM:pc1350/cpu-1350.rom@0960] |
| Byte, high nibble first | entry 095D loads the byte and `SWP`s it before the nibble writer | [ROM:pc1350/cpu-1350.rom@095D] |
| PC-1403 byte writer | `TAPE_WRBYTE` sends A low nibble first, 12 cells; callers `SWP` the fields that go high nibble first (ID, program and machine-code bytes, checksums) | [ROM:pc1403/introm.bin@09EE] |
| Leader / gap | 4 kHz on, then count 250 × 2 ms ticks, B+1 times: B = 0F → 8 s, B = 03 → 2 s; ON/BRK (`TEST 08`) aborts | [ROM:pc1350/cpu-1350.rom@0981]; the same on the PC-1403: 8 s before every ID, 2 s between `PRINT#` blocks [ROM:pc1403/introm.bin@0A17] |
| Tape in | Xin read with `TEST 80` in a counted polling loop | [ROM:pc1350/bas-1350.rom@9CA6] [S:SHARP-1350-MLRM p.127]; PC-1403 see [below](#the-pc-1403-reader) |
| Connector | Xin = pin 6, Xout = pin 7 of the 11-pin port, Xout shared with the buzzer | [11-Pin-Port.md](11-Pin-Port.md) [S:SHARP-1350-MLRM p.185] |

A stop bit has no end of its own: the 4 kHz tone stays on until the next `OUTC`. Extra stop bits are simply the 2 ms
ticks the ROM lets pass between nibbles: on the PC-1403 each `TEST 02` wait after a byte adds exactly one, so its counts
are exact [ROM:pc1403/introm.bin@09EE] [ROM:pc1403/introm.bin@0AB1]. The `TEST 02` flag is set once per 2 ms and cleared when tested [HW:2026-11-30 PC-1403H]
(see [SC61860-IO-and-Timers.md](../CPU/SC61860-IO-and-Timers.md#test-inputs-test-n-6b)).
The PC-1250 writer does the same with the same numbers: 2 kHz and 4 kHz, 2 ms per bit, 4 and 5 stop bits (19 bits, 38 ms a
byte), 8 s leader, 2 s gap in `PRINT#` files [ROM:pc1250/bas-1250.rom@704E] [ROM:pc1250/bas-1250.rom@7077]. The F0 at the end
has 4 and 3 stop bits, then the tone goes off [ROM:pc1250/bas-1250.rom@6FBD]. Its reader takes 19 samples per bit, 19 cycles
apart, and does not look for a leader: any start bit begins a byte. It accepts 20, 21 and 80 for programs, 26 for `CLOAD M`,
24 and 8F for data [ROM:pc1250/bas-1250.rom@7400] [ROM:pc1250/bas-1250.rom@71D7].

### The PC-1403 reader

| Step | Mechanism | Source |
|---|---|---|
| Input on | 5F b4–b6 := 111: Xin on and passed through to Xout, so the buzzer sounds the tape | [ROM:pc1403/extrom0a.bin@5CCC] |
| Leader | 128 Xin periods in a row of 5–13 `CDN`/`CUP` tests each (about 47–83 cycles, 3.1–5.4 kHz), i.e. about 32 ms of 1-bits; any other period starts the count again. Then the next nibble is read | [ROM:pc1403/extrom0a.bin@5CCC] |
| Start bit | three Xin periods in a row of 13 or more tests (about 76 cycles or more, below about 3.4 kHz): 2 kHz passes, 4 kHz does not, so the rest of the leader and all stop bits are skipped. The first data window starts 513 cycles after the start bit began | [ROM:pc1403/extrom0a.bin@5B48] |
| Bit | 25 samples of Xin (`TEST 80`) 19 cycles apart, counting rising edges; a window every 512 cycles = 2.00 ms at 256 000 cycles/s, free-running from the start bit (no `TEST 02`). 6 or more edges = 1 (4 kHz gives 7–8, 2 kHz 3–4) | [ROM:pc1403/extrom0a.bin@5B8F] [ROM:pc1403/extrom0a.bin@5B03] |
| Byte | start bit + 4 bits per nibble, twice; the first nibble ends in A b0–b3, so A is the byte as `TAPE_WRBYTE` was given it | [ROM:pc1403/extrom0a.bin@5B03] |
| ID | read one nibble at a time and matched as it comes | [ROM:pc1403/extrom0a.bin@5C17] |
| Break | ON/BRK is tested while waiting for a start bit or a leader; without a signal the reader waits for ever | [ROM:pc1403/extrom0a.bin@5B48] |

### Stop bits

| Where | Stop bits after 1st / 2nd nibble | Byte time (derived) | Source |
|---|---|---|---|
| old series, every byte | ≈4 / ≈5 ("about 8 ms" / "about 10 ms") | ≈38 ms | [S:SHARP-1250A-TAPE p.16]; PocketTools Mode B19 = 4/5 |
| new series, program and data bytes | ≈1 / ≈2 ("about 2 ms" / "about 4 ms") | ≈26 ms | [S:SHARP-1260-TAPE p.15] [S:SHARP-1350-MLRM p.180]; PC-1350 "save one character" ends with one extra stop bit [ROM:pc1350/bas-1350.rom@CFB8]; 1/2 (13 bit times) in real recordings [S:GH-POKECOM-GO-PLUS]; the PC-1261 ROM ends the last byte with 1/4 and starts with a leader of 4001 one-bits (≈8 s) [S:GH-SC61BOX]; the PC-1403 ROM writes 1/2 for every body byte, block checksum and end byte of `CSAVE` and `CSAVE M`, with no pause between bytes [ROM:pc1403/extrom0a.bin@5702]; a PC-1403H `CSAVE M` of 16 KB takes 7 min 18 s, ≈26 ms per byte with checksums [HW:2026-11-28 PC-1403H] |
| new series, ID byte and file name | 1 / 5 | ≈32 ms | the PC-1403 ROM: ID, name, password or address header and their checksums for `CSAVE`, the name bytes for `PRINT#` [ROM:pc1403/extrom0a.bin@5BF0] [ROM:pc1403/extrom0a.bin@5DC7]; PocketTools Mode B16; seen in real recordings from a PC-1401 and a PC-1360K (16 bit times per byte) [S:GH-POKECOM-GO-PLUS] (`docs/reference/WAV_S1_S2_FORMAT.md` §3); written so by the PC-1261 ROM (emulator running the ROM) [S:GH-SC61BOX] (`basic/pc1261/cassette.py` 37) |
| new series, data-file body | 1 / 4 | ≈30 ms | PocketTools Mode B15; the PC-1403 ROM writes 1/4 for the ID 74, the labels, the data bytes and their checksums [ROM:pc1403/extrom0a.bin@6173] [ROM:pc1403/introm.bin@0B11] |
| PC-1401, first ROM version, program body | 1 / 1 | ≈24 ms | PocketTools Mode B12 and [S:POCKETTOOLS-EN p.46] (unverified) |

A decoder should accept any number of stop bits ≥ 1 and resynchronise on each start bit.

## Byte framing

Each byte is two nibbles. Which nibble goes first depends on the field:

| Order | Fields | Source |
|---|---|---|
| high nibble first | ID code, program and reserve-program bytes, checksums, end codes | [S:SHARP-1250A-TAPE p.15-16] [S:SHARP-1260-TAPE p.14-15] [S:SHARP-1350-MLRM p.180] |
| low nibble first | file name, password, data-memory bytes, variable labels | [S:SHARP-1260-TAPE p.15, p.17] [S:SHARP-1350-MLRM p.180-182] |
| low nibble first | machine-code header (start address, length) | PocketTools `WriteHeadToBinWav`; the PC-1403 ROM does so [EMU:c1403-csave-bytes] |
| high nibble first | machine-code data bytes | PocketTools; the PC-1403 ROM does so [EMU:c1403-csave-bytes] |

The Sharp papers draw the low-nibble-first fields with the arrow "direction of recording ←"; their examples list the
nibbles in recording order, e.g. "PROGRAM" is sent as D 4, 1 4, 2 5 … for the bytes 4D 41 52 [S:SHARP-1260-TAPE p.10].

## Checksum

One byte. Sharp's definition [S:SHARP-1250A-TAPE p.8-9] [S:SHARP-1260-TAPE p.8-9] [S:SHARP-1350-MLRM p.174]:

1. carry := 0
2. sum := sum + first nibble sent + carry; carry := carry out of bit 7
3. sum := sum + second nibble sent + carry; the carry out is dropped

"First nibble sent" is the high nibble for program bytes and the low nibble for names and data. The PC-1350 ROM routine
adds the low nibble of A with `ADM`, then the high nibble with `ADCM` [ROM:pc1350/cpu-1350.rom@0974]. The PC-1403 routine is
the same, and its callers pass the byte exactly as they hand it to the low-nibble-first byte writer (`SWP`ed for the
high-nibble-first fields), so the sum follows the sending order [ROM:pc1403/introm.bin@0A0A]. PocketTools
(`CheckSumB1`) computes the same value as `sum += first; if (sum > 0xFF) sum = (sum + 1) & 0xFF; sum = (sum + second) & 0xFF`,
where first/second are the nibbles in sending order.

| | Old series | New / extended series | Source |
|---|---|---|---|
| Sum reset to 0 | before the file name, before each data item, and before each 80-byte program block | before the file name, before each data item, and before each 120-byte program block | [S:SHARP-1250A-TAPE p.8] [S:SHARP-1260-TAPE p.8] [S:SHARP-1350-MLRM p.174] |
| Checksum written | after every 8 bytes; the running sum continues across these within an 80-byte block | after every 120 program bytes, then reset | [S:SHARP-1250A-TAPE p.2, p.5-6] [S:SHARP-1260-TAPE p.4] |
| Last, short group | no checksum if the last group has fewer than 8 bytes | see end codes | [S:SHARP-1250A-TAPE p.2, p.4] |

The ID byte is written before the first reset and is not summed [S:SHARP-1250A-TAPE p.5] [S:SHARP-1260-TAPE p.4].

## File name and password

| Item | Rule | Source |
|---|---|---|
| Length | 8 bytes: up to 7 characters plus the marker F5 | [S:SHARP-1260-TAPE p.10] [S:SHARP-1350-MLRM p.175] |
| In RAM (header buffer) | F5, then the characters, then 00 padding: "ABC12" = F5 41 42 43 31 32 00 00 | [S:SHARP-1350-MLRM p.168] |
| On tape | the 8 bytes in reverse: padding 00s first, then the characters last-to-first, F5 last; each byte low nibble first | [S:SHARP-1260-TAPE p.10, p.14] [S:SHARP-1350-MLRM p.179] |
| No name | F5 + seven 00 | [S:SHARP-1260-TAPE p.10] |
| Character codes | old series: the old character set ("PROGRAM" → 60 62 5F 57 62 51 5D); new series: ASCII | [S:SHARP-1250A-TAPE p.10] [S:SHARP-1260-TAPE p.10] |
| Password | same 8-byte format as a file name, sent after the name block | [S:SHARP-1250A-TAPE p.19] [S:SHARP-1260-TAPE p.18] |

Example, new series, name "PROGRAM", nibbles in recording order: `D4 14 25 74 F4 25 05 5F`.

## File layouts

`[cs]` = checksum byte. Nibble order per [Byte framing](#byte-framing).

### BASIC or reserve program

| Part | Old series | New / extended series | Source |
|---|---|---|---|
| Leader | 1-bits ≈ 8 s | same | [S:SHARP-1250A-TAPE p.3] [S:SHARP-1260-TAPE p.2] |
| ID | 20 (21 with password) | 70 (71 with password); extended 72/73 | [S:SHARP-1250A-TAPE p.3] [S:SHARP-1260-TAPE p.2]; PocketTools |
| Name | 8 bytes + [cs] | 8 bytes + [cs] | [S:SHARP-1250A-TAPE p.5] [S:SHARP-1260-TAPE p.4] |
| Password (71/21 only) | 8 bytes + [cs] | same | [S:SHARP-1250A-TAPE p.2] [S:SHARP-1260-TAPE p.1] |
| Body | program bytes, [cs] after every 8 | program bytes, [cs] after every 120 | [S:SHARP-1250A-TAPE p.2] [S:SHARP-1260-TAPE p.4] |
| End | F0, not summed, no checksum after it | FF (summed), FF (not summed), [cs] | [S:SHARP-1250A-TAPE p.3, p.6] [S:SHARP-1260-TAPE p.1-2, p.5] [S:SHARP-1350-MLRM p.172] |

The body is the program as stored in RAM without the start marker (line formats:
[BASIC-Program-Format.md](BASIC-Program-Format.md)). The new-series legend gives the block size as 120 bytes for a
program and 80 bytes for a reserve program, while the flowchart uses 120 for both
[S:SHARP-1350-MLRM p.171-172] [S:SHARP-1260-TAPE p.2, p.4].

Reserve-program bytes are the stored key texts; SHIFT-key labels are one byte each: old series E1–EE = SHIFT A … N
(no E5, E9), F1 = SHIFT SPC, F3 = SHIFT S, F4 = SHIFT =, F6 = SHIFT V, F8 = SHIFT X, FA = SHIFT Z
[S:SHARP-1250A-TAPE p.14]; new series the same with 81–8E in place of E1–EE [S:SHARP-1260-TAPE p.13]
[S:SHARP-1350-MLRM p.178].

### Machine code (CSAVE M)

| Part | Content | Source |
|---|---|---|
| Leader, ID | ≈ 8 s of 1, then 26 (old) / 76 (new) | [S:SHARP-1250A-TAPE p.4] [S:SHARP-1260-TAPE p.3] [S:SHARP-1350-MLRM p.171] |
| Name | 8 bytes + [cs] | same |
| Header | "start address and data length", one block + [cs] | [S:SHARP-1250A-TAPE p.4] [S:SHARP-1260-TAPE p.3] |
| Command | `CSAVE M` exists on the PC-1460, absent from its operation manual (as from the PC-1403's) | [HW:2026-12-05 PC-1460] |
| Header bytes (PocketTools) | 00 00 00 00, start hi, start lo, (length − 1) hi, (length − 1) lo; low nibble first | PocketTools `WriteHeadToBinWav`; the same layout from the PC-1403 ROM [EMU:c1403-csave-bytes] |
| Header bytes, PC-1403 ROM | internal RAM 1F 1E 1D 1C, start hi, start lo, (end − start) hi, lo. `CSAVE M` never sets 1C–1F: they hold whatever the expression evaluation left in the upper half of floatY (18–1F) | [ROM:pc1403/extrom0a.bin@5734] |
| Header bytes, real machines | PC-1251: 00 00 00 60, start hi, start lo, then by a Python tool the last address [S:GH-SC61BOX] (`basic/pc1251/cassette.py` 42); that is wrong, the ROM writes end - start as in the new series [ROM:pc1250/bas-1250.rom@6EB3], and the first four bytes are what floatY held; a PC-1360K recording has EF C0 00 00 in the four bytes PocketTools writes as 00 [S:GH-POKECOM-GO-PLUS] (`test-data/wav/hardware/RESULTS_2026-10-31.md`). A reader must not insist on zeros there. A PC-1403H wrote 33 32 32 34 in one save and 33 34 30 35 in four others (all 8500, {8192, 16384} bytes) [HW:2026-11-28 PC-1403H]. After a cold boot the PC-1403H ROM writes 00 00 00 00 [EMU:c1403-csave-bytes]; the bytes are floatY leftovers (row above). | |
| Body | data, [cs] every 8 (old) / 120 (new) | [S:SHARP-1250A-TAPE p.4] [S:SHARP-1260-TAPE p.3]; new: confirmed on 72 KB from a PC-1403H, every 120-byte block checked [HW:2026-11-28 PC-1403H] |
| End | old: F0; new: FF, FF, [cs] (the first FF is in the sum) | same; new: confirmed on a PC-1403H [HW:2026-11-28 PC-1403H] |
| Loading on the PC-1403 | `CLOAD M` takes ID 76 only, checks the name block, the header checksum and every full 120-byte block, and stops after the last byte: FF FF and the checksum of the last block are never read. The target address (header or `CLOAD M "name";addr`) is not range-checked | [ROM:pc1403/extrom0a.bin@5DE5] |

### Data (PRINT#)

| Part | Content | Source |
|---|---|---|
| Leader, ID | ≈ 8 s of 1, then 24 (old) / 74 (new) | [S:SHARP-1250A-TAPE p.3] [S:SHARP-1260-TAPE p.2] |
| Name | 8 bytes + [cs] | [S:SHARP-1260-TAPE p.6] |
| Each block | 5-byte label + [cs], then the variables | [S:SHARP-1260-TAPE p.1-2, p.17] [S:SHARP-1350-MLRM p.171, p.181]; the PC-1403 sends one extra 1-bit before each label [ROM:pc1403/extrom0a.bin@6141] [ROM:pc1403/extrom0a.bin@627B] |
| Fixed variables (A–Z, A(n)) | label FE 00 00 00 00 (nibbles E F 0 0 …); then each 8-byte variable + [cs], the sum reset before each | [S:SHARP-1260-TAPE p.6-7, p.17] [S:SHARP-1350-MLRM p.181] |
| Array or simple variable | label: total length hi, total length lo, DIM 1, DIM 2, item length; then the data with [cs] after every 8 bytes. The PC-1403 sends the label low nibble first; a simple variable has DIM 1 = DIM 2 = 0 | [S:SHARP-1260-TAPE p.6, p.17] [S:SHARP-1350-MLRM p.181-182]; PC-1403: [EMU:c1403-tape-fixtures] |
| Between blocks | ≈ 2 s of 1-bits | [S:SHARP-1260-TAPE p.2] |
| End | F0 | [S:SHARP-1250A-TAPE p.7] [S:SHARP-1260-TAPE p.7] [S:SHARP-1350-MLRM p.173]. The PC-1403 writes F0 (high nibble first) after each fixed-variable block, normally after 100 extra 1-bits (0.2 s; not after the A() extension of `A(n)*`), and none after an array or simple-variable block [ROM:pc1403/extrom0a.bin@6173] [ROM:pc1403/introm.bin@0B20] |

- Total length counts DIM 1, DIM 2, item length and the data: (DIM1 + 1) × (DIM2 + 1) × item length + 3
  (PocketTools `WriteHeadToDataWav`); the PC-1403 writer sends total length − 3 data bytes after the label
  [ROM:pc1403/introm.bin@094B]. A simple variable has DIM 1 = DIM 2 = 0
  [S:SHARP-1260-TAPE p.17].
- Byte order inside an item: a fixed variable is sent last byte first (like a file name); array data are sent first byte
  first. "BOOK" in A–Z: nibbles `00 00 00 B4 F4 F4 24 5F`; "BOOK" in an array: `24 F4 F4 B4` …
  [S:SHARP-1260-TAPE p.11, p.17] [S:SHARP-1350-MLRM p.176, p.182].
- Numbers are 8-byte BCD: 10-digit mantissa, mantissa sign (0 = +, 8 = −), 2-digit exponent with its own sign; an
  exponent below 0 is stored as 1000 − |exp| [S:SHARP-1260-TAPE p.11] [S:SHARP-1350-MLRM p.176]. π in A–Z, recording
  order: `00 45 62 95 14 13 00 00`.

### What the PC-1403 ROM sends

The tape byte writer `TAPE_WRBYTE` [ROM:pc1403/introm.bin@09EE] sends the byte in A low nibble first. `CSAVE` writes
70 (71 with a password: the password block follows the name), `CSAVE M` 76 with the address header, `PRINT#` 74
[ROM:pc1403/extrom0a.bin@5BF0] [ROM:pc1403/extrom0a.bin@6141]. The cassette remote is switched on with 11-pin device
code 10 before the leader and off with code 00 at the end (the CE-126P's relay clicks on 10 and lets go at the end [HW:2026-12-04 CE-126P])
[ROM:pc1403/extrom0a.bin@6306]. With a breakpoint
on it in Calc-U-1403 (PC-1403H, cold boot), `CSAVE M "AB";&8100,&8103` with the bytes 01 02 03 04 at 8100 sends, as A
values: `67`, name `00 00 00 00 00 42 41 F5`, `F1`, header `00 00 00 00 81 00 00 03`, `C0`, data `10 20 30 40`, `FF FF`, `82`
[EMU:c1403-csave-bytes]. So the ID and the data go high nibble first on tape (A holds them nibble-swapped), the name and
the header low nibble first (A holds their values), as in [Byte framing](#byte-framing); every checksum agrees with the
rule above, summed over the nibbles in sending order.

The same breakpoint gives the tape bytes of `CSAVE` (with and without password, a 120-byte body), `CSAVE M` (4 and
130 bytes), and `PRINT#` of fixed variables, simple variables, an array and a mix, each recorded through the CE-126P's
cassette in Calc-U-1403 and loaded back by `CLOAD`, `CLOAD M` or `INPUT#` [EMU:c1403-tape-fixtures]. The scenarios
are sde's `tests/fixtures/pc1403/make_wav_fixtures.py` (Sharp-Data-Exchange); their bytes and recordings are in
`tests/fixtures/pc1403/wav/` there.

### What the PC-1403 ROM reads

| Command | IDs taken | Notes | Source |
|---|---|---|---|
| `CLOAD`, `MERGE`, `CHAIN` | 70, 71; old series 20, 21; PC-1211 80 | old-series and PC-1211 files are read in groups of 8 + [cs] with the sum reset every 80 bytes, up to F0; names are converted from the old character set, the program afterwards (line numbers to binary, codes through a table) | [ROM:pc1403/extrom0a.bin@5C17] [ROM:pc1403/extrom0a.bin@5836] [ROM:pc1403/extrom0a.bin@5D6C] [ROM:pc1403/extrom0a.bin@63C4] |
| `CLOAD?` | as `CLOAD` | compares in the new-series block layout only, so an old-series file ends in ERROR 8 | [ROM:pc1403/extrom0a.bin@5A39] |
| `CLOAD M` | 76 | see [Machine code](#machine-code-csave-m) | [ROM:pc1403/extrom0a.bin@5DE5] |
| `INPUT#` | 74; old series 24; PC-1211 8F | a PC-1211 file has no labels and only one block; old-series strings (F5, stored as F9 while loading) are converted afterwards | [ROM:pc1403/extrom0a.bin@60EF] [ROM:pc1403/extrom0a.bin@5E84] [ROM:pc1403/introm.bin@093F] [ROM:pc1403/extrom0a.bin@6509] |

Any other ID, a wrong name or a bad name-block checksum makes the reader wait for the next leader. With no name
given, any name block (marker F5) is taken. In a new-series program body an FF is the end mark only when a second FF follows;
otherwise it is data. After a full 120-byte block, FF FF [cs] is accepted in place of the block checksum (the end mark
of a body of exactly 120 bytes) [ROM:pc1403/extrom0a.bin@5836].

**Password block not checked (suspected ROM bug).** `CLOAD` and `CLOAD?` read the 8-byte password block of a 71/21 file
and then its checksum byte, but never compare the two [ROM:pc1403/extrom0a.bin@5841] [ROM:pc1403/extrom0a.bin@5A57].

## Decoding checklist

1. Detect the leader, then the first start bit. The PC-1403 needs only 128 periods of about 4 kHz (≈32 ms) and
   skips any further 1-bits while it waits for the start bit [ROM:pc1403/extrom0a.bin@5CCC].
2. Read the ID byte high nibble first. 20/21/24/26 → old rules; 70–76 → new rules; 80/8F (PC-1211) → old rules.
3. Reset sum; read 8 name bytes low nibble first; compare [cs].
4. For 21/71/73: one more 8-byte password block + [cs].
5. For 26/76: 8-byte address/length header + [cs].
6. Body per type, with the block checksums above; stop at F0 (old, data) or at FF FF [cs] (new program/machine code).
7. Tolerate any stop-bit count and the extra 1-bits between data blocks.

## Conflicts and unknowns

- **PC-1211 example in the PC-1250A paper.** Its text and flowcharts give 20/21/24/26, but its worked example and
  §1.7 use 80 (program) and 8F (data) [S:SHARP-1250A-TAPE p.3-4, p.13, p.15]. PocketTools treats 80 as the PC-1211
  code, and so does the PC-1403 ROM, which reads 20/21/24 as old-series files and 80/8F as PC-1211 files
  [ROM:pc1403/extrom0a.bin@5C17] [ROM:pc1403/extrom0a.bin@60EF]. The 20-series codes are taken here.
- **Data ID 24 vs 74 in the new-series papers.** Legend and §1-7 say 74, the data flowchart says 24
  [S:SHARP-1260-TAPE p.2, p.6, p.14] [S:SHARP-1350-MLRM p.171, p.173]. PocketTools uses 74 for the new series; the
  PC-1403 ROM writes 74 and reads 24 as an old-series data file [ROM:pc1403/extrom0a.bin@6141]
  [ROM:pc1403/extrom0a.bin@60EF].
- **Checksum before the end mark (settled for machine code).** Sharp's flowchart writes [cs] whenever 120 bytes are
  done, before testing for the end [S:SHARP-1260-TAPE p.4]. The machines do it the PocketTools way: the last 1–120
  bytes get no block checksum of their own; they and the first FF are summed into the final [cs] after FF. Verified
  for new-series machine code on real machines by the author of the `pcwav` codec and adopted by Pokecom GO Plus
  [S:GH-POKECOM-GO-PLUS] (`docs/reference/WAV_S1_S2_FORMAT.md`, note of 2026-10-22). The PC-1403H ROM does the same
  for BASIC and machine code: after a body of exactly 120 bytes it sends `FF FF` and the final checksum, with no block
  checksum [EMU:c1403-csave-bytes] [ROM:pc1403/extrom0a.bin@5702].
- **Reserve-program block size**, new series: 80 (legend) or 120 (flowchart) [S:SHARP-1350-MLRM p.171-172].
- **Simple-variable label (settled for the PC-1403).** "DIM 1 and DIM 2 reversed" [S:SHARP-1350-MLRM p.181] vs. "put 0
  in DIM 1, DIM 2" [S:SHARP-1260-TAPE p.17]. The PC-1403H ROM puts 0 in both: `PRINT# "V";AB,CD$` sends the labels
  `00 0B 00 00 08` (AB: total length 11, item length 8) and `00 13 00 00 10` (CD$: total length 19, item length 16),
  each low nibble first like the fixed-variable label [EMU:c1403-tape-fixtures].
- **Extended-series codes.** 72 (BASIC) is confirmed: a PC-1360K saved and loaded BASIC with it in a real round trip;
  its machine code used 76, the same code as the new series [S:GH-POKECOM-GO-PLUS]
  (`test-data/wav/hardware/RESULTS_2026-10-31.md`). The PC-1360 ROM also writes 73 for a program with a password, and reads 70/71
  files of the older machines [ROM:pc1360/B4-1360.rom@689F] [ROM:pc1360/B4-1360.rom@5CBD]; `CSAVE@` writes 70/71 itself.
  In the emulator the PC-1360 ROM (version 5) writes `CSAVE` with 72 and 73, and its `CSAVE M` (76) and `PRINT#` (74)
  files are byte for byte the PC-1403's, stop bits and leader included, so those two load on either machine; the
  PC-1360 loaded every recording back [EMU:Calc-U-1403 PC-1360 v5] (tapes and WAVs in Sharp-Data-Exchange `crates/sharpdx/tests/fixtures/pc1360/`).
- The research summary's "checksum every 80 (old) / 120 (new) bytes" [R:report-cpu] is refined above: the old series
  writes a checksum every 8 bytes and resets the sum every 80.
