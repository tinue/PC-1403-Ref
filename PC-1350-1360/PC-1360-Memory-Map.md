# PC-1360 memory map

Summary: Memory map of the PC-1360: ROM banks, RAM banks, gate-array registers, module slots.
Scope: PC-1360 (ROM version 5 dump), with PC-1360K notes. PC-1365/1365K are assumed to share it (unverified). The PC-1475/1280, built on the same gate-array design, is in [../PC-14x5-1475/PC-1475-Memory-Map.md](../PC-14x5-1475/PC-1475-Memory-Map.md).
Sources: SM-1360, PC-1360-SERVICE-MANUAL-ALT-SCAN-15P, SM-1475, PC-1360-OPERATION-MANUAL-EN, BERWANGER-1360-SH, SARETZ-1350-SPB-B, GYMFAN-SHARP-PC1350-PC1360-E, LEHMAYR-PC-1360-E-RAM, LEHMAYR-PC-1360-E-MANUALS-ML, LEHMAYR-PC-1360-E-HARDWARE, JAPANESE-DIGIHORI-PC-1360-1360K-KANJI-ROM, ROM:pc1360/cpu-1360.rom, ROM:pc1360/B0-1360.rom … B7-1360.rom
Status: cited; ROM bank and RAM-bank switching, register writes at cold start and pointer use ROM-verified; 3C00 as the ROM uses it, its values 00-03 from the self-test only; most system-RAM names come from web pages (rank 4).

## 64 KB map

| From | To | Use | Notes | Source |
|---|---|---|---|---|
| 0000 | 1FFF | CPU mask ROM (SC61860A23) | | [S:SM-1360 p.3] |
| 2000 | 27FF | PC-1360: nothing. PC-1360K: 2 KB RAM (kanji work area) | Lehmayr fits 2 KB here as a mod | [S:SM-1360 p.3] [S:JAPANESE-DIGIHORI-PC-1360-1360K-KANJI-ROM] [S:LEHMAYR-PC-1360-E-HARDWARE] |
| 2800 | 29FF | DISP1 (SC43537) | display + system RAM, image at +100 | [S:SM-1360 p.3] [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| 2A00 | 2BFF | DISP2 | | [S:SM-1360 p.3] |
| 2C00 | 2DFF | DISP3 | | [S:SM-1360 p.3] |
| 2E00 | 2FFF | DISP4 | | [S:SM-1360 p.3] |
| 3000 | 31FF | DISP5 | status bytes 303C, 307C | [S:SM-1360 p.3] |
| 3200 | 33FF | not used | | [S:SM-1360 p.3] |
| 3400 | 35FF | "BANK R": system-ROM bank register, bits 0–2 | | [S:SM-1360 p.3] [S:BERWANGER-1360-SH p.71] |
| 3600 | 37FF | "BANK D": PC-1360K kanji-ROM page (0–3) | written by banks 1 and 6 | [S:SM-1360 p.3] [S:JAPANESE-DIGIHORI-PC-1360-1360K-KANJI-ROM] [ROM:pc1360/B6-1360.rom@6A3E] |
| 3800 | 39FF | "PORT U": output latch PO5–PO8 | | [S:SM-1360 p.3] [S:SM-1475 p.2] |
| 3A00 | 3BFF | "PORT L": output latch PO1–PO4 | | [S:SM-1360 p.3] [S:SM-1475 p.2] |
| 3C00 | 3DFF | "SLOT": RAM-card memory-map register | | [S:SM-1360 p.3] [S:SM-1475 p.2] |
| 3E00 | 3FFF | "KEY": key-strobe register | | [S:SM-1360 p.3] |
| 4000 | 7FFF | system ROM, bank selected by 3400 | 8 × 16 KB | [S:SM-1360 p.3] |
| 8000 | FFFF | RAM cards, RAM bank C0 (slot 1) or C1 (slot 2) | layout depends on the card sizes | [S:SM-1360 p.3-4] |

- The gate array decodes A9–A15, so each register occupies a 512-byte block [S:SM-1360 p.6]. Berwanger and
  Lehmayr describe the register blocks as 256 bytes (3400–34FF etc.) [S:LEHMAYR-PC-1360-E-MANUALS-ML]; the service
  manual's 512-byte spacing is used here.
- Chip selects: the gate array's CEC input covers 0000–7FFF (from CPU FO5) and CER 8000–FFFF (from FO4)
  [S:SM-1360 p.5-6].
- 2800–3FFF is called the system RAM by Berwanger: display memory, ports and a small part of the interpreter's
  working storage [S:BERWANGER-1360-SH p.17]. Sharp counts 960 bytes of system RAM inside the computer
  [S:PC-1360-OPERATION-MANUAL-EN p.314], which matches 5 drivers × 192 bytes (unverified).
- Code cannot run from 2000–3FFF [S:GYMFAN-SHARP-PC1350-PC1360-E].

## Gate-array registers (3400–3FFF)

The gate array has data inputs D0–D3 only [S:SM-1360 p.6]; Gymfan and Lehmayr describe the registers as write-only
[S:GYMFAN-SHARP-PC1350-PC1360-E] [S:LEHMAYR-PC-1360-E-MANUALS-ML].

| Address | Bits | Function | Source |
|---|---|---|---|
| 3400 | D0–D2 | system-ROM bank 0–7 → ROM A14–A16 (gate-array AS1–AS3, which also drive RAM-card A11–A13) | [S:SM-1360 p.6] [S:BERWANGER-1360-SH p.71] [ROM:pc1360/cpu-1360.rom@1292] |
| 3600 | D0–D1 | PC-1360K: kanji-ROM page (gate-array AD16/AD17, "not used" on the PC-1360) | [S:SM-1360 p.6] [S:JAPANESE-DIGIHORI-PC-1360-1360K-KANJI-ROM] |
| 3800 | D0 | PO5: 11-pin BUSY / strobe | [S:SM-1475 p.2] [S:BERWANGER-1360-SH p.71] |
| 3800 | D1–D3 | PO6–PO8: SIO ER, RR, RS | [S:SM-1360 p.6] [S:BERWANGER-1360-SH p.71] |
| 3A00 | D0–D3 | PO1–PO4: 11-pin IO1, IO2, DOUT, DIN; PO3 (b2) also drives SIO PRQ | [S:SM-1360 p.6] [S:SM-1475 p.2] [ROM:pc1360/B7-1360.rom@7DA0] |
| 3C00 | D0–D3 | RAM-card memory-map code (see below) | [S:SM-1475 p.2] [S:SM-1475 p.5] |
| 3E00 | D0–D3 | key strobe, binary-coded: n = 1…8 drives KSn, 0F drives KS1–KS8 together | [S:SM-1475 p.2] [S:GYMFAN-SHARP-PC1350-PC1360-E] |

- Cold start (bank 3) clears 3800 and 3A00 [ROM:pc1360/B3-1360.rom@4131].
- The key scan at cold start writes 1, 2, … 7 to 3E00 and reads port A after each [ROM:pc1360/B3-1360.rom@4190].
  The eighth strobe line KS8 is the PC-1360/1360K model jumper [S:JAPANESE-DIGIHORI-PC-1360-1360K-KANJI-ROM]: the
  ROM drives KS8 alone and reads IA7; IA7 high is the export model, else it sets FFEC b7 (Japanese)
  [ROM:pc1360/B3-1360.rom@45A2]. The key matrix is below.
- Pin-level wiring of PO1–PO8 and the CPU's IB inputs: [../Shared/11-Pin-Port.md](../Shared/11-Pin-Port.md) and
  [../Shared/15-Pin-Serial.md](../Shared/15-Pin-Serial.md). Gymfan's 3A00 table (bits 4–7 = ACK, ER, RR, RS)
  disagrees with the service manuals [S:GYMFAN-SHARP-PC1350-PC1360-E] [S:SM-1475 p.2]. The ROM agrees with the manuals:
  it drives ER, RR and RS on 3800 b1–b3 [ROM:pc1360/cpu-1360.rom@1521] [ROM:pc1360/cpu-1360.rom@14FB]
  [ROM:pc1360/cpu-1360.rom@153D].

### 3C00: RAM-card memory map

The PC-1475 service manual draws 3C00 as the "memory map" register feeding the gate array's memory mapper, which
generates the slot enables SLT1/SLT2 [S:SM-1475 p.2] [S:SM-1475 p.5]. The ROM writes:

| Value | When | Source |
|---|---|---|
| 04 | before probing a card, and when the two cards together exceed 32 KB (banked mode C0/C1) | [ROM:pc1360/B3-1360.rom@41B3] [ROM:pc1360/B3-1360.rom@485F] [ROM:pc1360/B3-1360.rom@4DA6] |
| 08–0B | two cards of 32 KB or less together: the size of the card in slot 2 (2 KB → 08, 4 KB → 09, 8 KB → 0A, 16 KB → 0B). A 32 KB card in slot 2 never gets here, so 0C is not written | [ROM:pc1360/B3-1360.rom@4842] [ROM:pc1360/B3-1360.rom@574D] |
| 00–03 | only in the self-test: slot 1 (2, 4, 8, 16 KB) at the top, slot 2 below it | [ROM:pc1360/B7-1360.rom@7165] |

So b3 seems to choose the slot at the top of the address space and b0–b2 its size; how the gate array decodes the value
is a conclusion from these uses (unverified).

### Key matrix

Status: ROM-verified; the Calc-U-1403 emulator types and runs programs on it.

The key scan KEY_SCAN [ROM:pc1360/cpu-1360.rom@00B5] works in two phases. Phase 1 drives IA1–IA6 in turn as
outputs and reads the IA lines above the driven one; phase 2 writes 1–7 to 3E00 and reads IA1–IA7. A key's code is its
place in the scan; the export model's key table turns codes into characters and control codes
[ROM:pc1360/B0-1360.rom@46C0], its shifted table follows [ROM:pc1360/B0-1360.rom@4708]. Rows: the strobe; columns: the
IA line read (IA1 = port A b0).

| Strobe | IA1 | IA2 | IA3 | IA4 | IA5 | IA6 | IA7 |
|---|---|---|---|---|---|---|---|
| KS1 | ) | : | ; | , | SML | DEF | SHIFT |
| KS2 | ( | / | * | − | Z | A | Q |
| KS3 | 9 | 6 | 3 | + | X | S | W |
| KS4 | 8 | 5 | 2 | . | C | D | E |
| KS5 | 7 | 4 | 1 | 0 | V | F | R |
| KS6 | ↑ | ↓ | ← | → | B | G | T |
| KS7 | | | INS | DEL | N | H | Y |
| KS8 | | | | | | | export jumper |
| IA1 | | | | MODE | M | J | U |
| IA2 | | | | CLS | SPC | K | I |
| IA3 | | | | | ENTER | L | O |
| IA4 | | | | | | = | P |

- OFF joins IA7 and IA8: OFF_KEY_TEST drives IA7 and reads IA8 [ROM:pc1360/cpu-1360.rom@0139]. OFF is not a key
  but the power slide switch at the top right [S:PC-1360-OPERATION-MANUAL-EN p.14]
  [S:PC-1360-OPERATION-MANUAL-EN p.27]. BRK is not in the matrix: the ROM reads it as TEST 08 (code 46).
- SHIFT gives `?` on U, `π` on I, `√` on O, `@` on P, `>` on `)`, `!` on Q, `^` on −, `<` on `(`, `"` on W, `#` on E,
  `$` on R, `%` on T, `&` on Y; SHIFT CLS is CA, SHIFT ENTER P↔NP [ROM:pc1360/B0-1360.rom@4708].
- The rows and columns match the PC-1350's matrix (`PC-1350-Memory-Map.md`, SML in place of KANA) but for INS, DEL,
  N, H and Y, which the PC-1360 has on KS7 instead of the IA1 row.
- KEY_WAIT takes a key only after two scans agree, keeps 287C b0 set while a key is held and clears it after five
  empty scans in a row [ROM:pc1360/cpu-1360.rom@017A] [ROM:pc1360/cpu-1360.rom@01DB]. A different key pressed before
  that counts as the held one: it is ignored and starts the count again [ROM:pc1360/cpu-1360.rom@018F].

## RAM cards (8000–FFFF)

Slot 1 is RAM bank C0 and slot 2 RAM bank C1; port F bit 2 (CPU FO3, gate-array input BA) selects the bank:
`ANIM FB / OUTF` = C0, `ORIM 04 / OUTF` = C1 [S:SM-1360 p.5-6] [ROM:pc1360/cpu-1360.rom@13A3]
[ROM:pc1360/cpu-1360.rom@13A9]. With 32 KB or less in total both cards sit back to back at the top of the address
space (slot 1 below slot 2); with more, each card fills its own bank from 8000 [S:SM-1360 p.4].

| Slot 1 ↓ / slot 2 → | none | 2 KB | 4 KB | 8 KB | 16 KB | 32 KB |
|---|---|---|---|---|---|---|
| 2 KB | F800–FFFF | S1 F000–F7FF, S2 F800–FFFF | S1 E800–EFFF, S2 F000–FFFF | S1 D800–DFFF, S2 E000–FFFF | S1 B800–BFFF, S2 C000–FFFF | C0: S1 F800–FFFF; C1: S2 8000–FFFF |
| 4 KB | F000–FFFF | S1 E800–F7FF, S2 F800–FFFF | E000–FFFF | D000–FFFF | B000–FFFF | C0: F000–FFFF; C1: 8000–FFFF |
| 8 KB | E000–FFFF | D800–FFFF | D000–FFFF | C000–FFFF | A000–FFFF | C0: E000–FFFF; C1: 8000–FFFF |
| 16 KB | C000–FFFF | B800–FFFF | B000–FFFF | A000–FFFF | 8000–FFFF | C0: C000–FFFF; C1: 8000–FFFF |
| 32 KB | 8000–FFFF | C0: 8000–FFFF; C1: 8000–87FF | C0 8000–FFFF; C1 8000–8FFF | C1 8000–9FFF | C1 8000–BFFF | C0 8000–FFFF; C1 8000–FFFF |

Source: [S:SM-1360 p.4] [S:SM-1475 p.3]. In the mixed cases the lower card (slot 1) starts at the address given and
slot 2 occupies the top `size(slot 2)` bytes. For "2 KB + 32 KB" and "4 KB + 32 KB" the PC-1360 manual prints bank C0 as
E800–FFFF and E000–FFFF while its drawings show F800 and F000; the PC-1475 manual prints F800–FFFF and F000–FFFF
[S:SM-1360 p.4] [S:PC-1360-SERVICE-MANUAL-ALT-SCAN-15P p.4] [S:SM-1475 p.3]. The table uses the drawings.

- A card smaller than its window repeats: an 8 KB card is seen at 8000, A000, C000 and E000 [S:LEHMAYR-PC-1360-E-RAM].
- Autostart hook: at cold start the ROM selects bank C0, writes 04 to 3C00 and, if 8000/8001 hold A5 5A and 8002
  holds 79 (`JP`), jumps to 8002 [ROM:pc1360/B3-1360.rom@41B3].
- RAM-file layout per card: a 48-byte header 8000–802F, then FF at 8030 and the BASIC program from 8031
  [ROM:pc1360/B3-1360.rom@4AD1] [S:LEHMAYR-PC-1360-E-RAM]. `SET MEM "B"`, `"C"`, `"D"` decide whether program,
  variables and system area share one card or are split across both [S:GYMFAN-SHARP-PC1350-PC1360-E].

## System ROM banks (4000–7FFF)

Writing n (0–7) to 3400 selects bank n [S:LEHMAYR-PC-1360-E-RAM] [S:BERWANGER-1360-SH p.71]. Every bank starts with its
own number at 4000, followed by `JP` vectors at 4001, 4004, … [ROM:pc1360/B0-1360.rom@4000]
[ROM:pc1360/B3-1360.rom@4000]; the CPU ROM reads 4000 to learn the current bank and passes it as the return bank
(high nibble) to the far-call routine [ROM:pc1360/cpu-1360.rom@1A1B].

| Bank | Dump | Known content | Source |
|---|---|---|---|
| 0 | `B0-1360.rom` | BASIC keyword table from 58E9 (`ASC`, `AND`, `ABS` …); ROM version byte 7FFF = 05 | [ROM:pc1360/B0-1360.rom@58E9] [ROM:pc1360/B0-1360.rom@7FFF] [S:LEHMAYR-PC-1360-E-RAM] |
| 1 | `B1-1360.rom` | 5 × 7 character patterns (e.g. "0" at 41DB); kanji-ROM paging (3600) | [ROM:pc1360/B1-1360.rom@41DB] [ROM:pc1360/B1-1360.rom@5099] |
| 2 | `B2-1360.rom` | BASIC statements BEEP, CLEAR, CLS, CURSOR, DIM, END … | [S:LEHMAYR-PC-1360-E-RAM] |
| 3 | `B3-1360.rom` | cold start (entered at 4001 → 412D), RAM-card set-up, graphics statements (CIRCLE, COLOR, CSIZE …) | [ROM:pc1360/cpu-1360.rom@00AC] [ROM:pc1360/B3-1360.rom@412D] [S:LEHMAYR-PC-1360-E-RAM] |
| 4 | `B4-1360.rom` | CLOAD, CSAVE, CONSOLE | [S:LEHMAYR-PC-1360-E-RAM] |
| 5 | `B5-1360.rom` | CLOSE, CHAIN, COPY | [S:LEHMAYR-PC-1360-E-RAM] |
| 6 | `B6-1360.rom` | kanji routines: `LDPC`/`MVMP` reads, 3600 paging, work RAM 2040–26FF | [ROM:pc1360/B6-1360.rom@4AF8] [ROM:pc1360/B6-1360.rom@413C] |
| 7 | `B7-1360.rom` | heavy use of 3800, 3A00, 3C00, 3E00 and LCD clear (CLS-type fill of all five blocks) | [ROM:pc1360/B7-1360.rom@67D7] |

The bank assignments of banks 2–5 come from Lehmayr's keyword table (statement address + bank)
[S:LEHMAYR-PC-1360-E-RAM] (unverified against the table in bank 0).

### Bank switching in the ROM

| Step | Detail | Source |
|---|---|---|
| Cold start | port F = 01, 3400 = 03, `JP 4001` (bank 3) | [ROM:pc1360/cpu-1360.rom@00A6] |
| Far call | routine at 1283: target bank in Q (low nibble), return bank in the high nibble; builds `JP 40xx` at FF0D–FF0F, writes 3400, keeps return data on a stack whose pointer is at 2E80 | [ROM:pc1360/cpu-1360.rom@1283] [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| Bank-stack init | cold start sets 2E80/2E81 = 2E81 | [ROM:pc1360/B3-1360.rom@413B] |
| Example | 1A04: 3400 = 01, `CALL 400A`, 3400 = 03 | [ROM:pc1360/cpu-1360.rom@1A04] |

From your own code: write the bank to 3400, `CALL` its vector, and write the previous bank back (read it from 4000
first) [S:BERWANGER-1360-SH p.59].

## Display RAM

Same organisation as the PC-1350, shifted to 2800: block base `B = 2800 + 200·k` for columns 30·k+1 … 30·k+30;
line 1 at B+00–1D, line 3 at B+1E–3B, line 2 at B+40–5D, line 4 at B+5E–7B; bit 0 = top dot
[S:LEHMAYR-PC-1360-E-RAM] [S:SHARP-1350-MLRM p.141-144]. The ROM clears the display by filling B+00…3B and B+40…7B of
every block [ROM:pc1360/B7-1360.rom@67D7]. Each block is mirrored 256 bytes higher [S:GYMFAN-SHARP-PC1350-PC1360-E]
[S:SARETZ-1350-SPB-B p.187].

| Address | Use | Source |
|---|---|---|
| 303C | status symbols: b0 SHIFT, b1 DEF, b4 RUN, b5 PRO, b6 kana (Japanese), b7 SML | [S:LEHMAYR-PC-1360-E-RAM] [S:GYMFAN-SHARP-PC1350-PC1360-E] [ROM:pc1360/cpu-1360.rom@179E] |
| 303C | PC-1360K (FFEC b5 set), another layout: b0 SML, b1 SHIFT, b2 DEF, b3 RUN, b4 PRO, b5–b6 kana, b7 kanji mode | [ROM:pc1360/B0-1360.rom@47E0] [ROM:pc1360/B0-1360.rom@7BBE] |
| 307C | angle mode: b0 DEGREE, b1 RADIAN, b2 GRAD | [S:GYMFAN-SHARP-PC1350-PC1360-E] [ROM:pc1360/cpu-1360.rom@0C26] |

### System bytes in the display drivers (Gymfan)

| Address | PC-1350 equivalent | Use | Source |
|---|---|---|---|
| 283C/283D | — | TEXT BOTTOM: highest address for the BASIC program | [S:GYMFAN-SHARP-PC1350-PC1360-E] [ROM:pc1360/B0-1360.rom@5256] |
| 283E/283F | — | VARIABLE BOTTOM: lowest address for DIM variables | [S:GYMFAN-SHARP-PC1350-PC1360-E] [ROM:pc1360/B3-1360.rom@47E5] |
| 287E/287F | 70B3 | WAIT counter | [S:GYMFAN-SHARP-PC1350-PC1360-E] [S:LEHMAYR-PC-1360-E-RAM] |
| 2A7E/2A7F | (70B0) | auto-power-off counter | [S:GYMFAN-SHARP-PC1350-PC1360-E] [ROM:pc1360/cpu-1360.rom@0159] |
| 2A80–2A97 | — | manual display buffer (output in RUN mode) | [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| 2A98–2AAF | 7480 | CE-126P print buffer | [S:GYMFAN-SHARP-PC1350-PC1360-E] [ROM:pc1360/cpu-1360.rom@14DF] |
| 2AB4/2AB5 | 6F20 | address of the last byte read while running BASIC | [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| 2ABD/2ABE | (6F22) | DATA pointer | [S:LEHMAYR-PC-1360-E-RAM] [ROM:pc1360/cpu-1360.rom@17B0] |
| 2E7C | — | BASIC configured for logical addresses | [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| 2E80/2E81 | — | pointer of the bank/return stack for far calls; stack from 2E82 | [S:GYMFAN-SHARP-PC1350-PC1360-E] [ROM:pc1360/cpu-1360.rom@1298] |
| 30A8–30AF | 6F63–6F6A | LINE start X/Y, end X/Y | [S:GYMFAN-SHARP-PC1350-PC1360-E] |

## System area in the RAM card (F9D0–FFFF)

The fixed variables, buffers and pointers sit at the top of the card (bank C0 or C1 depending on `SET MEM`)
[S:GYMFAN-SHARP-PC1350-PC1360-E]. The user area of an 8 KB card is 6558 bytes [S:PC-1360-OPERATION-MANUAL-EN p.314].

| From | To | Use | PC-1350 | Source |
|---|---|---|---|---|
| F9D0 | FA9F | fixed variables Z (F9D0) … A (FA98), 8 bytes each | 6C30–6CFF | [S:SARETZ-1350-SPB-B p.190] [S:LEHMAYR-PC-1360-E-RAM] [ROM:pc1360/B2-1360.rom@4F42] |
| FAA0 | FAFF | CE-126P output buffer | — | [S:GYMFAN-SHARP-PC1350-PC1360-E] [S:LEHMAYR-PC-1360-E-RAM] |
| FB00 | FB9F | token output buffer / SIO buffer | 6D60 | [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| FC00 | FC3F | operand stack | 7680 | [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| FC40 | FC4F | operator stack, one byte an operator, `(` or `,` (pointer FE77). Gymfan gives FC40–FC5F as one stack | — | [ROM:pc1360/B0-1360.rom@6212] [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| FC50 | FC5F | byte stack: second name byte of an array (pointer FE7A) | — | [ROM:pc1360/B0-1360.rom@6212] |
| FC60 | FCAF | string buffer | 6E60 | [S:GYMFAN-SHARP-PC1350-PC1360-E] [S:LEHMAYR-PC-1360-E-RAM] |
| FD07 / FD08 | | characters per line (24; 18 in Japanese mode) / lines (4; 2) | — | [S:GYMFAN-SHARP-PC1350-PC1360-E] [S:JAPANESE-DIGIHORI-PC-1360-1360K-KANJI-ROM] |
| FD09 / FD0A | | PRINT cursor X (0–23) / Y (0–3) | 7881 / 7880 | [S:GYMFAN-SHARP-PC1350-PC1360-E] [S:LEHMAYR-PC-1360-E-RAM] |
| FD20 | FD6F | input buffer | 6EB0 | [S:LEHMAYR-PC-1360-E-RAM] [ROM:pc1360/cpu-1360.rom@14CA] |
| FD80 | FDDF | display text (4 × 24 characters) | 6D00 | [S:LEHMAYR-PC-1360-E-RAM] [ROM:pc1360/cpu-1360.rom@13DF] |
| FE00 / FE01 | | FOR-NEXT / GOSUB stack pointers | 6F2B / 6F2C | [S:GYMFAN-SHARP-PC1350-PC1360-E] [ROM:pc1360/cpu-1360.rom@18C3] |
| FE02 | FE5B | FOR-NEXT stack (5 × 18 bytes) | 6E06 | [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| FE5C | FE6F | GOSUB stack (10 × 2 bytes) | 7090 | [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| FEE0–FEE3 | | USING format bytes | 6F39–6F3C | [S:LEHMAYR-PC-1360-E-RAM] |
| FEE8–FEEB | | graphic cursor X, Y | 6F40–6F43 | [S:LEHMAYR-PC-1360-E-RAM] |
| FEEC–FEEF | | end point of the last LINE | 6F5C–6F5F | [S:LEHMAYR-PC-1360-E-RAM] |
| FEF0/FEF1 | | start of the BASIC area now running | (6F1C) | [S:LEHMAYR-PC-1360-E-RAM] |
| FEF4 / FEF6 | | BREAK address / ERROR address | 749A / 749C | [S:LEHMAYR-PC-1360-E-RAM] |
| FF00–FF02 | | blinking cursor address and character | 788D / 6F36 | [S:LEHMAYR-PC-1360-E-RAM] [ROM:pc1360/cpu-1360.rom@19CA] |
| FF0D–FF0F | | `JP nm` built for far calls | 6F59–6F5B | [S:GYMFAN-SHARP-PC1350-PC1360-E] [ROM:pc1360/cpu-1360.rom@1286] |
| FF31–FF34 | | SIO end code, baud rate, parameters, console length | 78B1–78B4 | [S:LEHMAYR-PC-1360-E-RAM] |
| FF3F | FFCF | reserve area: data from FF3F to FFCE, FFCF = FF end mark. The web pages call FF3F a length byte; the ROM clears and reads it as the first data byte | 6F6F | [ROM:pc1360/B3-1360.rom@4583] [S:LEHMAYR-PC-1360-E-RAM] [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| FFD6 | | memory flags (b0 memory protect) | 6F00 | [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| FFD7/FFD8 | | BASIC start (address of the FF before the first line) | 6F01 | [S:SARETZ-1350-SPB-B p.190] [S:LEHMAYR-PC-1360-E-RAM] [ROM:pc1360/cpu-1360.rom@11EB] |
| FFD9/FFDA | | BASIC end (address of the closing FF) | 6F03 | [S:SARETZ-1350-SPB-B p.190] [ROM:pc1360/cpu-1360.rom@11B1] |
| FFDB/FFDC | | start of the last MERGE block | 6F05 | [S:SARETZ-1350-SPB-B p.190] [ROM:pc1360/cpu-1360.rom@11AB] |
| FFDD/FFDE | | start of the array/named-variable area | 6F07 | [S:SARETZ-1350-SPB-B p.190] [ROM:pc1360/B0-1360.rom@53F3] |
| FFDF | FFE6 | password (PASS), first byte F5 | 6F09 | [S:SARETZ-1350-SPB-B p.190] [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| FFE8–FFEC | | mode flags. FFEC: b7 Japanese model, b5 K model with kanji (both set at the start from the KS8 jumper and the RAM at 2000; Gymfan: "Japanese mode"), b6 TEXT mode | 6F12–6F16 | [ROM:pc1360/B3-1360.rom@458F] [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| FFF6–FFF9 | | logical start and end of the BASIC memory (card) | — | [S:GYMFAN-SHARP-PC1350-PC1360-E] [S:LEHMAYR-PC-1360-E-RAM] |

Lehmayr counts the last byte usable for programs without DIM variables as F9CF on an 8 KB card [S:LEHMAYR-PC-1360-E-RAM].

## CPU ports used by the system

| Port | Bits | Function | Source |
|---|---|---|---|
| F (5E) | b1 (FO2) | SIO SD | [S:SM-1360 p.5] |
| F (5E) | b2 (FO3) | RAM bank C0/C1 | [S:SM-1360 p.5] [ROM:pc1360/cpu-1360.rom@13A3] |
| F (5E) | b3 (FO4), b4 (FO5) | chip enables CER, CEC to the gate array | [S:SM-1360 p.5] |
| B (5D) | IB1–IB5 | 11-pin IO1, IO2, DOUT, DIN, ACK (inputs) | [S:SM-1360 p.5] |
| B (5D) | IB6–IB8 | SIO RD, CS, CD | [S:SM-1360 p.5] |
| A (5C) | IA1–IA8 | key matrix; IA8 also SIO PAK | [S:SM-1360 p.5] |

Cold start writes port F = 01 [ROM:pc1360/cpu-1360.rom@00A6].
