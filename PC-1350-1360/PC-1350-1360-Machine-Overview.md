# PC-1350 / PC-2500 / PC-1360 family: machine overview

Summary: Model differences, chips, memory modules and ROM versions of the PC-1350, PC-2500 and PC-1360.
Scope: PC-1350, PC-2500 (PC-1350 core + plotter), PC-1360, PC-1360K, PC-1365, PC-1365K. Memory maps are in [PC-1350-Memory-Map.md](PC-1350-Memory-Map.md) and [PC-1360-Memory-Map.md](PC-1360-Memory-Map.md); the PC-1475/1280 (same gate-array generation as the PC-1360) is in [../PC-14x5-1475/](../PC-14x5-1475/).
Sources: SHARP-1350-MLRM, SM-1350, PC-1350-SERVICE-MANUAL-ALT-SCAN-29P, SM-1360, PC-1360-SERVICE-MANUAL-ALT-SCAN-15P, SM-2500, SM-1475, PC-1350-INSTRUCTION-MANUAL-EN, PC-1360-OPERATION-MANUAL-EN, SARETZ-1350-SPB-B, BERWANGER-1360-SH, GYMFAN-SHARP-PC1350-PC1360-E, LEHMAYR-PC-1360-E-RAM, LEHMAYR-PC-1360-E-TECH, LEHMAYR-PC-1360-E-HARDWARE, JAPANESE-DIGIHORI-PC-1360-1360K-KANJI-ROM, POCKET-FREE-FR-PC-1350-E, POCKET-FREE-FR-PC-1360-E, POCKET-FREE-FR-PC-1360K-E, POCKET-FREE-FR-PC-1365-E, POCKET-FREE-FR-PC-1365K-E, POCKET-FREE-FR-PC-2500-E, ROM:pc1350, ROM:pc1360, ROM:pc2500
Status: cited (chips, clocks and maps from Sharp service manuals; bank and RAM-bank switching ROM-verified; PC-1360K/1365/1365K from web pages only).

Two hardware generations share the 150 × 32 dot LCD (24 × 4 characters) and the 11-pin + 15-pin connectors:

- **PC-1350 generation** (PC-1350, PC-2500): SC61860 + gate array SC60220 (PC-2500: SC61J216F), 8 KB CPU ROM,
  32 KB BASIC ROM at 8000–FFFF (PC-2500: two 32 KB ROMs at 8000), 4 KB internal RAM at 6000–6FFF, one full-size
  RAM-card slot at 2000–5FFF, LCD RAM and key port at 7000–7FFF [S:SM-1350 p.2-3] [S:SM-2500 p.2].
- **PC-1360 generation** (PC-1360, 1360K, 1365, 1365K): SC61860 + gate array LZ92K34, 8 KB CPU ROM, one 128 KB
  ROM seen as 8 banks of 16 KB at 4000–7FFF, no internal user RAM, two half-size RAM-card slots at 8000–FFFF, LCD
  RAM and gate-array registers at 2800–3FFF [S:SM-1360 p.3] [S:SM-1360 p.6].

## Models

| Model | CPU mask | Clock | ROM (int + ext) | RAM | Notes | Source |
|---|---|---|---|---|---|---|
| PC-1350 | SC61860A13 | 768 kHz | 8 K + 32 K | 4 KB internal (2 × HM6116) + 1 card (8/16 KB) | user area 3070 bytes without card | [S:SM-1350 p.2] [S:SM-1350 p.7] [S:SHARP-1350-MLRM p.30] [S:PC-1350-INSTRUCTION-MANUAL-EN p.112] |
| PC-2500 | SC61860A14 | 768 kHz (+ 800 kHz crystal for the printer controller) | 8 K + 2 × 32 K | 4 KB internal (HM6116) + 1 card (8/16 KB) | 4-colour X-Y plotter, business ROM (ROM2) | [S:SM-2500 p.2] [S:SM-2500 p.4] [S:SM-2500 p.26] |
| PC-1360 | SC61860A23 | 768 kHz | 8 K + 128 K (8 × 16 K) | cards only, 2 slots (2–32 KB each, up to 64 KB) | 960 bytes of system RAM live in the LCD drivers | [S:SM-1360 p.2-3] [S:SM-1360 p.5] [S:SM-1360 p.18] [S:PC-1360-OPERATION-MANUAL-EN p.314] |
| PC-1360K | (unknown) | — | as PC-1360 + kanji font ROM | as PC-1360 + 2 KB RAM at 2000–27FF | Japanese version with kanji conversion keys | [S:JAPANESE-DIGIHORI-PC-1360-1360K-KANJI-ROM] [S:POCKET-FREE-FR-PC-1360K-E] |
| PC-1365 | (unknown) | — | 136 KB | as PC-1360 | "specific application computer" | [S:POCKET-FREE-FR-PC-1365-E] |
| PC-1365K | (unknown) | — | 136 KB + kanji ROM | as PC-1360 | Japanese version of the PC-1365 | [S:POCKET-FREE-FR-PC-1365K-E] |

- User area of the PC-1350: 3070 bytes alone, 11262 with a CE-201M, 19454 with a CE-202M; with `MEM "C"` the card
  alone holds 8142 (CE-201M) or 16334 (CE-202M) bytes [S:PC-1350-INSTRUCTION-MANUAL-EN p.112] [S:SM-1350 p.4].
- User area of the PC-1360: 6558 bytes with one 8 KB card; system area 1282 bytes and fixed variables 208 bytes
  are taken from the card, the reserve area is 144 bytes [S:PC-1360-OPERATION-MANUAL-EN p.314].
- The PC-1360 system ROM is "136 KB" = 8 KB internal + 128 KB external [S:PC-1360-OPERATION-MANUAL-EN p.314]. Saretz
  describes it as a cross between the PC-1350 (display, keyboard) and the PC-1425 (banked system ROM)
  [S:SARETZ-1350-SPB-B p.184].
- The PC-1360K and PC-1360 differ in the KS8 key-strobe jumper, which tells the firmware which model it runs on
  [S:JAPANESE-DIGIHORI-PC-1360-1360K-KANJI-ROM]. The PC-1360 dump contains the kanji-ROM access code (see below), so
  both may share one system ROM (unverified).
- The Japanese and the export PC-1350 have the same ROM: two machines with version 0, one with kanji markings on its keys, gave
  identical dumps (Patrick Zumstein, received 2026-12-23) [HW:2026-12-23 PC-1350]. The link between KO7 and IA8 tells the ROM
  which one it runs on [ROM:pc1350/cpu-1350.rom@04F2]. Both ROM versions are in PC-1403-ROM.
- No dumps exist of the PC-1360 versions 1 and 3, the PC-1360K kanji ROM or any PC-1365
  [R:report-pc1350].
- A PC-1360 with ROM version 2 was dumped on 2026-12-15 with the dumper of PC-1403-ROM (`dumper/pc1360/`, to a CE-140F):
  internal ROM and bank 6 are byte-identical to version 5, bank 5 differs in 3 bytes, the other banks by moved and
  changed code. Version 5 fixes a number of version 2 bugs: [PC-1360-ROM-Defects.md](PC-1360-ROM-Defects.md)
  [HW:2026-12-15 PC-1360].

## Chips

### PC-1350

| Part | Function | Source |
|---|---|---|
| SC61860A13 | CPU with 8 KB mask ROM 0000–1FFF; drives the LCD backplates H1–H16 | [S:SM-1350 p.7-8] [S:SHARP-1350-MLRM p.184-185] |
| SC60220 gate array | address decoder (A9–A15 → RAM card CE, RAM1, RAM2, DISP1–5), key-strobe latch KO1–KO7 (P-channel open drain), buffers FO4/IB1–IB3 to the SIO pins SD/ER/RS/RR | [S:SM-1350 p.11] [S:SHARP-1350-MLRM p.187-188] |
| SC613256 (block diagram: "FM56"), 32 KB | BASIC ROM 8000–FFFF. The parts list names two memory-board variants, ROM LH535624 or SC613256FG76 (OCR reading) | [S:SM-1350 p.2] [S:SM-1350 p.28-29] |
| 2 × HM6116 (2 KB) | internal RAM 6000–67FF (RAM1) and 6800–6FFF (RAM2) | [S:SM-1350 p.2-3] [S:SHARP-1350-MLRM p.188] |
| 5 × SC43537 | LCD segment drivers with display RAM, at 7000, 7200, 7400, 7600, 7800 | [S:SM-1350 p.2-3] [S:SM-1350 p.9] [S:SHARP-1350-MLRM p.189] |
| LF-7117E | LCD, 150 × 32 dots, 1/16 duty | [S:SM-1350 p.2] |
| crystal 768 kHz | system clock | [S:SM-1350 p.28] [S:SHARP-1350-MLRM p.30] |

### PC-2500

| Part | Function | Source |
|---|---|---|
| SC61860A14 | CPU; FO5 low selects ROM1, FO1 low selects ROM2 | [S:SM-2500 p.4] |
| SC61J216F gate array | RAM, ROM and DISP chip selects, key strobes KO1–KO8, latches for CAPS/kana LEDs and the cassette remote (REON/REOFF) | [S:SM-2500 p.7] |
| ROM1 32 KB (613256FS43) | BASIC interpreter at 8000–FFFF | [S:SM-2500 p.2] [S:SM-2500 p.26] |
| ROM2 32 KB (613256FS44 Japan / FS45 export) | bundled business software at 8000–FFFF | [S:SM-2500 p.2] [S:SM-2500 p.26] |
| HM6116 | internal RAM (4 KB at 6000–6FFF) | [S:SM-2500 p.2] [S:SM-2500 p.26] |
| 5 × SC43537 | LCD drivers | [S:SM-2500 p.5] |
| DLG3001E (PCU) + 800 kHz crystal | plotter controller, talks to the CPU over FO2 (wake-up), FO3 (data), IB lines | [S:SM-2500 p.4] [S:SM-2500 p.8] [S:SM-2500 p.26] |

### PC-1360

| Part | Function | Source |
|---|---|---|
| SC61860A23 | CPU with 8 KB mask ROM. FO5 = chip enable for RAM, LCD and system ROM (CEC), FO4 = RAM-card enable (CER), FO3 = RAM-card bank select (BA), FO2 = SIO SD | [S:SM-1360 p.5] |
| LZ92K34 gate array (pin table: "LS82K34") | decodes A9–A15; outputs PO1–PO8 (11-pin and SIO lines), AS1–AS3 (system ROM A14–A16 and RAM-card A11–A13), SLT1/SLT2 (card slot enables), DSP1–DSP5, key strobes KS1–KS8; data inputs D0–D3 only | [S:SM-1360 p.3] [S:SM-1360 p.6] |
| SC6976S-0231 (parts list: SC69760231), 128 KB | system ROM, 8 banks at 4000–7FFF | [S:SM-1360 p.3] [S:SM-1360 p.18] |
| 5 × SC43537 (block diagram prints "SC48537") | LCD drivers at 2800, 2A00, 2C00, 2E00, 3000 | [S:SM-1360 p.3] [S:SM-1360 p.7] [S:SM-1360 p.18] |
| LF7117E or LF7247E | LCD | [S:SM-1360 p.3] |
| crystal 768 kHz | system clock | [S:SM-1360 p.18] |
| PC-1360K only: SC6976T/S kanji font ROM + 2 KB RAM | kanji ROM paged by 3600, RAM at 2000–27FF | [S:JAPANESE-DIGIHORI-PC-1360-1360K-KANJI-ROM] |

The gate array has only data inputs D0–D3, so every gate-array register is at most 4 bits wide [S:SM-1360 p.6].
The PC-1475 service manual draws the same family of gate array (LZ92K38) with a "memory mapper" fed by the register
at 3C00 and a "slot address register" (3600) driving card A15/A16 [S:SM-1475 p.5].

## Clock and power

| Item | PC-1350 | PC-2500 | PC-1360 | Source |
|---|---|---|---|---|
| Crystal | 768 kHz | 768 kHz (CPU), 800 kHz (PCU) | 768 kHz | [S:SHARP-1350-MLRM p.30] [S:SM-2500 p.26] [S:SM-1360 p.18] |
| Cells | 2 × CR-2032 | rechargeable pack + AC adaptor EA-150 | 2 × CR-2032 | [S:SM-1350 p.2] [S:SM-2500 p.2] [S:SM-1360 p.2] |
| Auto power off | about 11 min | about 14.5 min | — | [S:SM-1350 p.2] [S:SM-2500 p.2] |
| Battery life | about 250 h of `5` on 48 positions | about 100 h | about 120 h (10 min compute + 50 min display per hour) | [S:SM-1350 p.2] [S:SM-2500 p.2] [S:SM-1360 p.2] |

Lehmayr reports replacing the PC-1360's 768 kHz ceramic resonator with a 1.25 MHz part; serial rates and BEEP
scale with it [S:LEHMAYR-PC-1360-E-HARDWARE].

## RAM cards

| Card | Size | Form | Fits | Where it is mapped | Source |
|---|---|---|---|---|---|
| CE-201M | 8 KB (4 × 2 KB) | full size, CR2025 | PC-1350, PC-2500 (also 1425/1450/1460) | 4000–5FFF with an image at 2000–3FFF | [S:SM-1350 p.3] [S:SM-1350 p.12] |
| CE-202M | 16 KB | full size | PC-1350, PC-2500 | 2000–5FFF | [S:SM-1350 p.3] [S:SM-1350 p.12] |
| CE-203M | 32 KB | full size | PC-1350, PC-2500 | only 16 KB usable (2000–5FFF) | [S:POCKET-FREE-FR-PC-1350-E] [S:POCKET-FREE-FR-PC-2500-E] |
| CE-210M / 211M / 212M | 2 / 4 / 8 KB | half size | PC-1360 (2 slots) | top of 8000–FFFF, see table | [S:SM-1360 p.2] [S:SM-1360 p.4] |
| CE-2H16M / CE-2H32M | 16 / 32 KB | half size | PC-1360 | as above; two cards totalling more than 32 KB use RAM banks C0/C1 | [S:SM-1360 p.2] [S:SM-1360 p.4] |
| CE-2H64M | 64 KB | half size | PC-1475, PC-1280 (leaflet); not listed for the PC-1360 | see [../PC-14x5-1475/PC-1475-Memory-Map.md](../PC-14x5-1475/PC-1475-Memory-Map.md) | [S:CE-2H64M-MANUAL p.1] |

- PC-1350/2500: one card in the slot behind the RAM-card lock switch; the computer does not run unless the switch is
  at LOCK [S:SM-1350 p.3]. `MEM "C"` keeps program and variables on the card (the card can be removed with them);
  `MEM "B"` joins card and internal RAM into one area [S:SM-1350 p.3-4]. The reserve area always stays in internal
  RAM [S:SM-1350 p.3].
- PC-1360: up to two cards; slot 1 is RAM bank C0, slot 2 is RAM bank C1, selected by FO3 (port F bit 2)
  [S:SM-1360 p.4-5] [ROM:pc1360/cpu-1360.rom@13A3]. RAM cards can be copied from slot 1 to slot 2
  [S:SM-1360 p.2]. `SET MEM "B"/"C"/"D"` chooses how BASIC uses the two cards [S:GYMFAN-SHARP-PC1350-PC1360-E].
  Full address table: [PC-1360-Memory-Map.md](PC-1360-Memory-Map.md#ram-cards-8000-ffff).
- Hardware summary of the cards: [../Shared/Peripherals.md](../Shared/Peripherals.md#ram-cards).

## ROM versions and how to identify them

| Model | Test | Values | This dump | Source |
|---|---|---|---|---|
| PC-1350 | `PEEK &FFF0` | CE (206) = version 0, 03 = version 1 | 03 → version 1 (`pc1350`), CE → version 0 (`pc1350v0`) | [S:SHARP-1350-MLRM p.151] [ROM:pc1350/bas-1350.rom@FFF0] [ROM:pc1350v0/bas-1350.rom@FFF0] |
| PC-1350 | ROM checksum test (RUN mode) | `CALL &802D` → 31887 (CPU ROM, both versions), `CALL &802A` → 21946 (BASIC ROM, version 0; the service manual gives only this value), 39380 (version 1) | both, seen in MAME | [S:SM-1350 p.4] [ROM:pc1350v0/bas-1350.rom@802A] [ROM:pc1350/bas-1350.rom@802A] |
| PC-1360 | `PEEK &7FFF` (bank 0) | 01, 03, 05 known; 02 dumped | 05 → version 5 (`pc1360`), 02 → version 2 (`pc1360v2`) | [S:GYMFAN-SHARP-PC1350-PC1360-E] [ROM:pc1360/B0-1360.rom@7FFF] [ROM:pc1360v2/B0-1360.rom@7FFF] |
| PC-2500 | ROM checksum test | `CALL &802A` → 11147 (CPU ROM), `CALL &8027` → 10127 (ROM1), `CALL &84F9` → 38524 (ROM2) | ROM1 7FFF = 02, ROM2 7FFF = 22 (meaning unknown) | [S:SM-2500 p.2] |

- The PC-1350 system subroutine addresses in the BASIC ROM differ between versions 0 and 1; the CPU ROM addresses are
  the same [S:SHARP-1350-MLRM p.151]. Gymfan says the CPU ROMs of v0 and v1 are identical
  [S:GYMFAN-SHARP-PC1350-PC1360-E].
- `PEEK &FFF3` is said to give 206 on a PC-1350 and 249 on a PC-1360 [R:report-pc1350].
- The test RAM card UKOGC1010CSZZ (PC-1350) runs Sharp's display/key tests [S:SM-1350 p.4-5]; the PC-1360 has a
  built-in test menu reached by holding R+V+7+1 at power on [S:LEHMAYR-PC-1360-E-RAM]: 1 display, 2 RAM card, 3 kanji
  ROM and RAM, 4 keys, 5 11-pin, 6 15-pin connector (5 and 6 need a test jig), OFF switches off
  [ROM:pc1360/B7-1360.rom@6666].

## Bank switching

| Model | What is switched | How | Source |
|---|---|---|---|
| PC-1350 | nothing | — | [S:SM-1350 p.3] |
| PC-2500 | ROM1 (BASIC) / ROM2 (business software) at 8000–FFFF | CPU FO5 low = ROM1, FO1 low = ROM2; the CPU ROM sets port F bit 0 around single reads (details open) | [S:SM-2500 p.4] [ROM:pc2500/cpu-2500.bin@157C] |
| PC-1360 | system ROM 4000–7FFF, 8 banks | write 0–7 to 3400 (bits 0–2) | [S:BERWANGER-1360-SH p.71] [ROM:pc1360/cpu-1360.rom@00AC] |
| PC-1360 | RAM cards 8000–FFFF, banks C0/C1 | port F bit 2 (FO3/BA): 0 = slot 1, 1 = slot 2 | [S:SM-1360 p.5] [ROM:pc1360/cpu-1360.rom@13A3] [ROM:pc1360/cpu-1360.rom@13A9] |
| PC-1360K | kanji font ROM, pages 0–3 | write page to 3600; read with `LDPC`/`MVMP` through DP | [S:JAPANESE-DIGIHORI-PC-1360-1360K-KANJI-ROM] |

## Kanji ROM (PC-1360K / PC-1365K)

- Chip SC6976T/S plus a 2 KB RAM, both absent on the plain PC-1360 [S:JAPANESE-DIGIHORI-PC-1360-1360K-KANJI-ROM].
- Register 3600 selects one of four pages; the gate-array lines AD16/AD17 (not the ROM-bank lines AS1–AS3) go to
  the kanji chip [S:JAPANESE-DIGIHORI-PC-1360-1360K-KANJI-ROM]. On the PC-1360 those two gate-array pins are marked
  "not used" [S:SM-1360 p.6], and the service manual labels 3600 "BANK D" [S:SM-1360 p.3].
- The font is read by loading DP with an address 0000–FFFF and executing `LDPC` (to A) or `MVMP` (to (P)); on the
  1360K these opcodes read the kanji ROM instead of program memory [S:JAPANESE-DIGIHORI-PC-1360-1360K-KANJI-ROM].
  The PC-1360 dump uses `LDPC`/`MVMP` 89 times in bank 6 and 9 times in bank 1, writes 3600 from both banks, and
  bank 6 works in RAM 2040–26FF [ROM:pc1360/B6-1360.rom@4AF8] [ROM:pc1360/B6-1360.rom@6A3E]
  [ROM:pc1360/B1-1360.rom@5099] [ROM:pc1360/B6-1360.rom@413C].
- Size: 128 KB [S:JAPANESE-DIGIHORI-PC-1360-1360K-KANJI-ROM]; pocket.free.fr says "+ 256 Kb"
  [S:POCKET-FREE-FR-PC-1360K-E] (open: kilobit or kilobyte).
- 2000–27FF is free on the PC-1360; Lehmayr solders a 2 KB SRAM (HM6116 / TC5517) there [S:LEHMAYR-PC-1360-E-HARDWARE].

## Connectors

11-pin port and 15-pin serial port on all models; protocol and pin wiring in
[../Shared/11-Pin-Port.md](../Shared/11-Pin-Port.md) and [../Shared/15-Pin-Serial.md](../Shared/15-Pin-Serial.md).
The PC-1360 also drives the CE-140P colour printer and the CE-140F disk drive [S:SM-1360 p.2]; the PC-1350 printer
lines are FO2 (data), FO3 (strobe), IB7, IB8 [S:SHARP-1350-MLRM p.72].
