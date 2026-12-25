# PC-1475 memory map (with PC-1280/1285, PC-1450 and PC-1425 tables)

Summary: Memory map of the PC-1475 with PC-1280/1285, PC-1450 and PC-1425 tables.
Scope: PC-1475 (main part), PC-1280/PC-1285 differences; PC-1450 (EL-5520) and PC-1425 as separate tables at the end. PC-1460: same map as the PC-1403, see [../PC-140x/PC-1403-Memory-Map.md](../PC-140x/PC-1403-Memory-Map.md). Hardware: [PC-14x5-1475-Machine-Overview.md](PC-14x5-1475-Machine-Overview.md).
Sources: SM-1475, SM-1285, SM-1360, SARETZ-1350-SPB-B, SCHULZE-1403-SPB, ROM:pc1475/cpu-1475.rom, ROM:pc1475/b0-1475.rom … b7-1475.rom, ROM:pc1450/cpu-1450.rom, ROM:pc1450/bas-1450.rom, ROM:pc1425/cpu-1425.bin, ROM:pc1425/b0-1425.bin … b3-1425.bin, report-pc140x, HT-DEKO-PC-1450, HW:2026-12-25 PC-1450
Status: cited; PC-1475 register map from the service manual, bank switching and register writes ROM-verified; PC-1475 system-RAM names assumed from the PC-1360 (same addresses used by the ROM); PC-1450/1425 from Saretz plus ROM spot checks.

## PC-1475 64 KB map

| From | To | Use | Notes | Source |
|---|---|---|---|---|
| 0000 | 1FFF | CPU mask ROM (SC61860A38) | | [S:SM-1475 p.2] |
| 2000 | 27FF | not used | | [S:SM-1475 p.2] |
| 2800 | 29FF | DISP1 (SC43536) | LCD columns + system bytes | [S:SM-1475 p.2] |
| 2A00 | 2BFF | DISP2 (SC43536) | | [S:SM-1475 p.2] |
| 2C00 | 2DFF | not used | | [S:SM-1475 p.2] |
| 2E00 | 2FFF | gate-array model switch ("G.A./P08 switch") | D0: 0 = PC-1475, 1 = PC-1280 | [S:SM-1475 p.2] [S:SM-1285 p.2] |
| 3000 | 31FF | low-battery latch (read) | | [S:SM-1475 p.2] |
| 3200 | 33FF | caution / power-on latch (write) | | [S:SM-1475 p.2] |
| 3400 | 35FF | ROM bank register, D0–D2 → ROM A14–A16 | values 0–7 | [S:SM-1475 p.2] [ROM:pc1475/cpu-1475.rom@00AC] |
| 3600 | 37FF | RAM bank address ("slot address"), D0–D1 → card A15, A16 | | [S:SM-1475 p.2] [S:SM-1475 p.5] |
| 3800 | 39FF | port latch, D0–D3 → PO5–PO8 | 11-pin BUSY; SIO ER, RR, RS | [S:SM-1475 p.2] [S:SM-1475 p.5] |
| 3A00 | 3BFF | port latch, D0–D3 → PO1–PO4 | 11-pin IO1, IO2, DOUT, DIN | [S:SM-1475 p.2] [S:SM-1475 p.5] |
| 3C00 | 3DFF | RAM memory-map register | feeds the gate array's memory mapper | [S:SM-1475 p.2] [S:SM-1475 p.5] |
| 3E00 | 3FFF | key-strobe register, D3–D0 binary: 1…8 → KS1…KS8, 1111 → all | | [S:SM-1475 p.2] |
| 4000 | 7FFF | system ROM, 8 × 16 KB (banks R0–R7) | | [S:SM-1475 p.2] |
| 8000 | FFFF | external slots S1 / S2 (RAM banks C0 / C1) | as PC-1360 | [S:SM-1475 p.2-3] |

The gate array decodes A9–A15 (512-byte blocks) and has data inputs D0–D3 only [S:SM-1475 p.5].

## Gate-array registers: ROM evidence

| Register | ROM behaviour | Source |
|---|---|---|
| 2E00 | cold start writes 00 if bit 5 or 6 of 7FFE (bank 3) is set, else 01; the dump has 7FFE = 20, so it selects PC-1475 mode | [ROM:pc1475/b3-1475.rom@4126] [ROM:pc1475/b3-1475.rom@7FFE] |
| 3000 | read, bit 0 tested twice with a delay (low battery) | [ROM:pc1475/b3-1475.rom@5E66] |
| 3200 | written 02, then `ORID 03`, later 01 (caution / power-on latch) | [ROM:pc1475/b3-1475.rom@5E5A] [ROM:pc1475/b3-1475.rom@5E7B] |
| 3400 | cold start: port F = 01, 3400 = 03, `JP 4004`; also 01, 06, 07; far-call code reads the current bank from 4000 and restores it | [ROM:pc1475/cpu-1475.rom@00A6] [ROM:pc1475/cpu-1475.rom@1199] [ROM:pc1475/cpu-1475.rom@11A2] [ROM:pc1475/cpu-1475.rom@1E47] |
| 3600 | cold start writes 00; written with a value after selecting RAM bank C1 and 3C00 = 04 | [ROM:pc1475/b3-1475.rom@4120] [ROM:pc1475/b4-1475.rom@7E0B] |
| 3800, 3A00 | cold start writes 00 | [ROM:pc1475/b3-1475.rom@4116] |
| 3C00 | 04 or 0E (chosen by 2ABF bit 2); 07 + n from a card size, as on the PC-1360 | [ROM:pc1475/b3-1475.rom@5108] [ROM:pc1475/b3-1475.rom@5C25] |
| 3E00 | 3F written before the low-battery check (all strobes) | [ROM:pc1475/b3-1475.rom@5E75] |

The far-call routine at 138F has the same shape as the PC-1360's: target bank in Q, `JP 40xx` built in RAM
[ROM:pc1475/cpu-1475.rom@138F]. Bank 3 starts `03 4D 4D 52` and bank 7 `07 4D 4D 4D`, so their first vector is at
4004; the other banks have `JP` vectors from 4001 [ROM:pc1475/b3-1475.rom@4000] [ROM:pc1475/b7-1475.rom@4000]
[ROM:pc1475/b0-1475.rom@4001].

## PC-1475 ROM banks

| Bank | Dump | Known content | Source |
|---|---|---|---|
| 0 | `b0-1475.rom` | keyword text (`ASC` at 4C98) | [ROM:pc1475/b0-1475.rom@4C98] |
| 1 | `b1-1475.rom` | 5 × 7 character patterns ("0" at 4263) | [ROM:pc1475/b1-1475.rom@4263] |
| 3 | `b3-1475.rom` | cold start (4004 → 410D), register initialisation, RAM-card messages ("RAM CARD S2 CLEAR O.K. ?" at 5309) | [ROM:pc1475/b3-1475.rom@410D] [ROM:pc1475/b3-1475.rom@5309] |
| 7 | `b7-1475.rom` | heavy use of 3800–3E00, LCD clear | [ROM:pc1475/b7-1475.rom@6904] |
| all | | bytes 7FFE/7FFF = 20 05 in every bank (7FFE tested at cold start, see 2E00) | [ROM:pc1475/b0-1475.rom@7FFE] [ROM:pc1475/b3-1475.rom@4126] |

## PC-1475 RAM cards and RAM banks

- Slot S1 = RAM bank C0, slot S2 = C1; port F bit 2 (CPU FO3, "BA") selects: 14C2 clears it (C0), 14C8 sets it
  (C1) [S:SM-1475 p.4] [ROM:pc1475/cpu-1475.rom@14C2] [ROM:pc1475/cpu-1475.rom@14C8].
- Address table for all card combinations: identical to the PC-1360's
  ([../PC-1350-1360/PC-1360-Memory-Map.md](../PC-1350-1360/PC-1360-Memory-Map.md#ram-cards-8000-ffff))
  [S:SM-1475 p.3] [S:SM-1360 p.4]. The PC-1475 manual prints bank C0 for "2 KB + 32 KB" as F800–FFFF and for
  "4 KB + 32 KB" as F000–FFFF [S:SM-1475 p.3].
- 3600 drives card address lines A15/A16 beyond the 32 KB window [S:SM-1475 p.5]. The ROM uses it for the RAM file
  card (`F:`) only, always the card in slot 2: bank C1 (port F bit 2 := 1), 3C00 := 04, 3600 := page 0–3 of 32 KB;
  back with 3600 := 00 [ROM:pc1475/b4-1475.rom@7E0B] [ROM:pc1475/b5-1475.rom@7F32].
- As BASIC memory a card counts for the 32 KB at 8000–FFFF of page 0; the size is measured with 3600 = 00, so a
  CE-2H64M gives 32 KB there [ROM:pc1475/b3-1475.rom@4F82].
- Size of a file card: marks are written at the ends of 128, 64, 32 … 2 KB from the top down and read back. A smaller
  card answers there with its own last byte, so it repeats: byte = (page × 8000 + address − 8000) mod size
  [ROM:pc1475/b4-1475.rom@7D47]. The table of layouts has rows up to 128 KB [ROM:pc1475/b4-1475.rom@7CC2].
- Room for files: 64 KB: 128 directory entries, 229 clusters of 256 bytes, `DSKF 3` = 58624; 32 KB: 110 clusters,
  28160 [ROM:pc1475/b4-1475.rom@7CC2].

## PC-1475 display RAM

Two drivers, 24 × 2 characters of 5 × 7 dots [S:SM-1475 p.1]. The ROM clears 2800–283B, 2840–287B, 2A00–2A3B and
2A40–2A7B: four 60-byte rows of LCD columns [ROM:pc1475/b3-1475.rom@5323] [ROM:pc1475/b7-1475.rom@6904].

| Row | Columns 0–11 | Columns 12–23 | Source |
|---|---|---|---|
| upper | 2800–283B | 2A00–2A3B | [ROM:pc1475/cpu-1475.rom@174E] |
| lower | 2840–287B | 2A40–2A7B | [ROM:pc1475/cpu-1475.rom@174E] |

Five bytes per character, the leftmost column first, bit 0 the top dot [ROM:pc1475/cpu-1475.rom@174E].

Status marks:

| Byte | b0 | b1 | b2 | b3 | b4 | b5 | b6 | Source |
|---|---|---|---|---|---|---|---|---|
| 283C | battery | ( ) | HYP | RSV | PRO | RUN | CAL | [ROM:pc1475/b6-1475.rom@5987] [ROM:pc1475/b3-1475.rom@5EE6] |
| 283D | BUSY | DEF | SHIFT | DBL | | | | [ROM:pc1475/b0-1475.rom@46A3] [ROM:pc1475/b0-1475.rom@7DF8] |
| 287C | E | M | RAD | G | MATRIX | STAT | PRINT | [ROM:pc1475/b6-1475.rom@595A] [ROM:pc1475/b0-1475.rom@467B] |
| 287D | kana | small kana | SML | DE | | flag, no mark: error message shown | | [ROM:pc1475/b6-1475.rom@5982] |

Angle: DEG = 287C b3 and 287D b3, RAD = 287C b2, GRAD = 287C b2 and b3 [ROM:pc1475/b0-1475.rom@467B].

Low battery: the key wait and the start read 3000; b0 or b1 = 1 means too low [ROM:pc1475/cpu-1475.rom@1BC4] [ROM:pc1475/b3-1475.rom@5EBC].

## PC-1475 key matrix

Lines as in the ROM's key tables [ROM:pc1475/b0-1475.rom@434D] [ROM:pc1475/b6-1475.rom@58F1], from IA8 on the left to the lowest line on the right; two
names: BASIC / CAL mode. Scan and codes: [ROM:pc1475/cpu-1475.rom@1B27].

| Drive | Keys, IA8 first |
|---|---|
| IA1 | N, H, Y, ↓, FSE, STAT / x↔y, C·CE |
| IA2 | M, J, U, ↑, RCP, ) |
| IA3 | SPC, K, I, ←, ( |
| IA4 | ENTER, L, O, → |
| IA5 | BASIC, `,`, P |
| IA6 | CAL, none |
| IA7 | OFF (joins IA7 and IA8, code 1B) |

| Strobe | IA8 | IA7 | IA6 | IA5 | IA4 | IA3 | IA2 | IA1 |
|---|---|---|---|---|---|---|---|---|
| KS1 | none | none | none | DEL / x→M | / | 9 | 8 | 7 |
| KS2 | SML | DEF | SHIFT | BS / RM | * | 6 | 5 | 4 |
| KS3 | Z | A | Q | INS / M+ | - | 3 | 2 | 1 |
| KS4 | X | S | W | = | + | . | +/- | 0 |
| KS5 | C | D | E | kana | TAN | COS | SIN | HYP |
| KS6 | V | F | R | kana | LOG | LN | DEG | HEX |
| KS7 | B | G | T | kana | SQU | √ | ^ | EXP |

KS8 × IA8 is the model jumper: closed (IA8 low) = Japanese model, open = export model [ROM:pc1475/b1-1475.rom@462C].

## PC-1475 system area (top of the card)

The PC-1475 ROM uses the same pointer and variable addresses as the PC-1360, e.g. FFD7, FFD9, FFDB, FFDD
[ROM:pc1475/cpu-1475.rom@12E8] [ROM:pc1475/cpu-1475.rom@12AE] [ROM:pc1475/cpu-1475.rom@12A8]
[ROM:pc1475/b2-1475.rom@4DC4], fixed variables from F9D0 [ROM:pc1475/b2-1475.rom@4D7B], input buffer FD20 and
display text FD80 [ROM:pc1475/cpu-1475.rom@158B] [ROM:pc1475/cpu-1475.rom@1BA3]. The PC-1360 table
([../PC-1350-1360/PC-1360-Memory-Map.md](../PC-1350-1360/PC-1360-Memory-Map.md#system-area-in-the-ram-card-f9d0-ffff))
is therefore a working assumption for the PC-1475 (unverified field by field). Sharp gives about 1.3 KB system area,
208 bytes fixed variables and 144 bytes reserve area [S:SM-1475 p.1].

## PC-1280 / PC-1285 differences

| Item | PC-1280 / PC-1285 | Source |
|---|---|---|
| Map | same register map 2800–3FFF and banks 4000–7FFF as the PC-1475 | [S:SM-1285 p.2] |
| 2E00 D0 | 1 = PC-1280/PC-1285 (0 = PC-1470U/1475) | [S:SM-1285 p.2] |
| Internal RAM | PC-1280: 8 KB internal RAM (address not given); PC-1285: none, card required | [S:SM-1285 p.1] |
| Gate array | LZ92K41 (AS1–AS3 = ROM A14–A16 and RAM A11–A13) | [S:SM-1285 p.4] |

The 2E00 box also carries a note about P08 and A13 ("A13 output on P06" in the PC-1475 manual, "A13 sent on P08" in
the PC-1285 manual) [S:SM-1475 p.2] [S:SM-1285 p.2]; its meaning is not clear.

## PC-1450 (EL-5520)

Saretz's memory map (decimal in the book) [S:SARETZ-1350-SPB-B p.169], with ROM checks. The machine has no RAM of its own: everything in 2000–5FFF,
the system RAM included, is on the card, and without one it does not work [HW:2026-12-25 PC-1450] [S:HT-DEKO-PC-1450].

| From | To | Use | Source |
|---|---|---|---|
| 0000 | 1FFF | CPU ROM | [S:SARETZ-1350-SPB-B p.169] |
| 2000 | 3FFF | second 8 KB RAM (16 KB card) | [S:SARETZ-1350-SPB-B p.169] |
| 4000 | 5C2F | first 8 KB RAM, or 5000–5C2F with a 4 KB extension (program area) | [S:SARETZ-1350-SPB-B p.169] |
| 5C30 | 5CFF | fixed variables | [S:SARETZ-1350-SPB-B p.169] |
| 5D00 | 5FFF | system RAM 1 (FOR stack 5E06, string buffer 5E60–5EAF, input buffer 5EB0–5EFF, pointers 5F01…) | [S:SARETZ-1350-SPB-B p.144-145] [S:SARETZ-1350-SPB-B p.169] |
| 6000 | 6FFF | "4 KB RAM option for machine code (internal)"; an option, not fitted in the bare machine | [S:SARETZ-1350-SPB-B p.169] |
| 7000 | 70BF | system RAM 2: LCD driver RAM (cleared by the CPU ROM) | [S:SARETZ-1350-SPB-B p.169] [ROM:pc1450/cpu-1450.rom@004B] |
| 70C0 | 7FFF | unused / images | [S:SARETZ-1350-SPB-B p.169] |
| 7E00 | | key strobe (write) | [ROM:pc1450/cpu-1450.rom@058F] |
| 8000 | FFFF | 32 KB BASIC ROM | [S:SARETZ-1350-SPB-B p.169] |

- The layout of 5C30–5FFF is the PC-1350's 6C30–6FFF moved down by 1000: BASIC start pointer 5F01/5F02 (PC-1350
  6F01), end 5F03, variables 5F07 [S:SARETZ-1350-SPB-B p.144-145] [ROM:pc1450/cpu-1450.rom@0B37]
  [ROM:pc1450/cpu-1450.rom@0961].
- RAM blocks are recognised by headers at 5800, 5000, 4000 and 2000 (the ROM checks them in that order); the system
  area 5C00–5FFF is cleared at cold start [ROM:pc1450/bas-1450.rom@991D] [ROM:pc1450/bas-1450.rom@9972]
  [ROM:pc1450/cpu-1450.rom@094D].
- A start-up path of the CPU ROM clears 7000–70BF [ROM:pc1450/cpu-1450.rom@004B]; the ROM uses 703C, 703D and 707C
  like the PC-1403's status bytes 303C/303D/307C [ROM:pc1450/cpu-1450.rom@0ACD]. Status bits, start-up, signature of the card:
  [PC-1450-ROM.md](PC-1450-ROM.md).
- The research notes give "6000–6FFF RAM" and "LCD 7000–708F" [R:report-pc140x]; the ROM and Saretz put the system
  RAM at 5C30–5FFF and the driver RAM at 7000–70BF. All RAM is on the card, so none is fitted at 6000 [S:HT-DEKO-PC-1450].

## PC-1425

Same design as the PC-1403 (see [../PC-140x/PC-1403-Memory-Map.md](../PC-140x/PC-1403-Memory-Map.md)); Saretz says
the PC-1403 differs only in SIO, card slot and some functions [S:SARETZ-1350-SPB-B p.182].

| From | To | Use | Source |
|---|---|---|---|
| 0000 | 1FFF | CPU ROM, the PC-1403's | [ROM:pc1425/cpu-1425.bin@0000] |
| 3000 | 307B | LCD columns of the 24 characters, block order as the PC-1403 (1–6 at 3000–301D, 10–12 at 301E–302C, 7–9 at 302D–303B, 24–19 at 3040–305D, 15–13 at 305E–306C, 18–16 at 306D–307B) | [S:SARETZ-1350-SPB-B p.175] |
| 303C / 303D / 307C | | status symbols (kana, SML, STAT, PRO / DEF, SHIFT, HYP, CAL, RUN / DEG, RAD, (, ), M, E, PRINT) | [S:SARETZ-1350-SPB-B p.175] |
| 3100 | 31BF | image of 3000–30BF | [S:SARETZ-1350-SPB-B p.175] |
| 3A00, 3C00, 3E00 | | 11-pin outputs, bank latch (08–0B; bit 7 = ACK), key strobes, as PC-1403 | [ROM:pc1425/cpu-1425.bin@0A68] [ROM:pc1425/b2-1425.bin@6585] |
| 4000 | 7FFF | 8 banks 08–0F, in the dump 08–0B ([PC-1425-ROM.md](PC-1425-ROM.md)) | [ROM:pc1425/cpu-1425.bin@00A4] [ROM:pc1425/b1-1425.bin@6901] |
| 8000 | FFFF | RAM card; first 48 bytes reserved, last 1266 bytes system (incl. fixed variables) | [S:SARETZ-1350-SPB-B p.181] |
| FB10 | FBDF | fixed variables | [S:SARETZ-1350-SPB-B p.181] |
| FF01–FF08 | | BASIC start, BASIC end, MERGE start, array start (low byte first) | [S:SARETZ-1350-SPB-B p.181] |
| FF09–FF10 | | password | [S:SARETZ-1350-SPB-B p.181] |
| FF13 / FF14 | | WAIT flag (02/06), PASS flag (48/24) | [S:SARETZ-1350-SPB-B p.181] |
| FF9C–FF9F | | SIO open flag (80/00), end code, baud rate, parameters | [S:SARETZ-1350-SPB-B p.181] |

The FB10/FF01 addresses are the PC-1403's [S:SARETZ-1350-SPB-B p.181] (compare
[../PC-140x/PC-140x-System-RAM.md](../PC-140x/PC-140x-System-RAM.md)). Saretz gives `CALL 5311` and `CALL 1208` for
switching on the display graphics [S:SARETZ-1350-SPB-B p.174].
