# PC-1425 / PC-1450 / PC-1460 / PC-1475 / PC-1280 family: machine overview

Summary: Model differences, chips and banking of the PC-1425, 1450, 1460, 1475 and 1280.
Scope: PC-1425, PC-1450 (= EL-5520), PC-1460, PC-1475, PC-1280, PC-1285. Memory maps: [PC-1475-Memory-Map.md](PC-1475-Memory-Map.md) (with PC-1450 and PC-1425 tables). The PC-1460's ROM: [PC-1460-ROM.md](PC-1460-ROM.md). The PC-1403, whose design the PC-1425/1460 share, is in [../PC-140x/](../PC-140x/); the PC-1360, whose gate-array design the PC-1475/1280 share, is in [../PC-1350-1360/](../PC-1350-1360/).
Sources: SM-1475, SM-1285, SCHULZE-1403-SPB, SARETZ-1350-SPB-B, PC-1460-OPERATION-MANUAL-EN, CE-2H64M-MANUAL, ROM:pc1425, ROM:pc1450, ROM:pc1475, report-pc140x, HW:2026-12-05 PC-1460
Status: cited. PC-1475/1280/1285 hardware from Sharp service manuals; PC-1425/1450 hardware from Saretz and the ROM dumps only (no service manual in the catalog); PC-1425 CPU ROM may be a PC-1403 stand-in.

These machines fall into three hardware designs:

| Design | Models | Like | Key traits | Source |
|---|---|---|---|---|
| A: PC-1350-style decoder | PC-1450 (EL-5520) | PC-1350 | 8 KB CPU ROM + 32 KB ROM at 8000–FFFF, full-size card slot at 2000–5FFF, system RAM 5C00–5FFF, LCD RAM 7000, key strobe 7E00 | [S:SARETZ-1350-SPB-B p.169] [ROM:pc1450/cpu-1450.rom@058F] |
| B: PC-1403-style gate array | PC-1425, PC-1460 | PC-1403 | 8 KB CPU ROM + 16 KB banks at 4000–7FFF (latch 3C00), LCD RAM 3000, ports 3A00/3E00, RAM (card) at the top of 8000–FFFF | [S:SCHULZE-1403-SPB p.273] [S:SARETZ-1350-SPB-B p.175] [S:SARETZ-1350-SPB-B p.181] |
| C: PC-1360-style gate array | PC-1475, PC-1280, PC-1285 | PC-1360 | 8 KB CPU ROM + 8 × 16 KB banks (register 3400), LCD RAM 2800/2A00, gate-array registers 2E00–3FFF, two half-size card slots at 8000–FFFF | [S:SM-1475 p.2] [S:SM-1285 p.2] |

The service manual's memory map for design B is headed "1403/04/25/60" [S:SCHULZE-1403-SPB p.273]; the PC-1285
manual's map names "PC-1470U/75" and "PC-1280/1285" as the two settings of one gate-array bit [S:SM-1285 p.2].

## Models

| Model | CPU mask | Clock | ROM (int + ext) | RAM | Display | Notes | Source |
|---|---|---|---|---|---|---|---|
| PC-1425 | unknown (dumped CPU ROM = PC-1403 A31 image) | 768 kHz (unverified) | 8 K + banked SC6976T (dump: 4 × 16 K) | card only, 2–32 KB full- or half-size; CE-212M supplied | 24 characters | statistics functions; 2-byte tokens | [S:SARETZ-1350-SPB-B p.172-173] [S:SARETZ-1350-SPB-B p.182] [R:report-pc140x] |
| PC-1450 (EL-5520) | unknown | 768 kHz [R:report-pc140x] | 8 K + 32 K | full-size card (CE-201M …) in 2000–5FFF; system RAM at 5C00–5FFF | 16 characters | | [S:SARETZ-1350-SPB-B p.169] [S:SARETZ-1350-SPB-B p.172] [R:report-pc140x] |
| PC-1460 | SC61860A29 (low-resolution scan) | — | "72 K bytes" (8 K + 64 K) | card only; 6878 bytes with CE-212M; CE-212M supplied | 24 characters | matrix operations, 15-pin SIO | [S:PC-1460-OPERATION-MANUAL-EN p.275-276] [S:SCHULZE-1403-SPB p.279] |
| PC-1475 | SC61860A38 | 768 kHz | 8 K + 128 K (LH5310X8, 8 × 16 K) | no internal RAM; 2 half-size slots; program/data area 6558 bytes | 24 × 2 characters (5 × 7) | double-precision BASIC, database functions | [S:SM-1475 p.1] [S:SM-1475 p.4] [S:SM-1475 p.15] |
| PC-1280 | (as PC-1285) | — | — | internal 8 KB RAM + card | 2 lines | gate-array bit 2E00 D0 = 1 | [S:SM-1285 p.1-2] |
| PC-1285 | SC61860A38 | 768 kHz | 8 K + LH5310X9 (8 × 16 K) | card only (no internal RAM, no backup cell) | 2 lines | "application only" version of the PC-1280 | [S:SM-1285 p.1-3] [S:SM-1285 p.15] |

- The PC-1475 has no internal RAM and does not run without a card [S:SM-1475 p.1].
- Saretz writes that the PC-1425 uses the whole 128 KB of its SC6976T in 8 banks, where the PC-1403 uses half
  [S:SARETZ-1350-SPB-B p.172]. The PC-1425 dump has only four 16 KB banks [ROM:pc1425/b0-1425.bin@4000]
  (open question).
- EL-5520 = PC-1450 rests on the research notes only [R:report-pc140x].

## Chips

### PC-1475 (service manual)

| Part | Function | Source |
|---|---|---|
| SC61860A38 | CPU. FO1 low-battery IC level control, FO2 SIO SD, FO3 RAM-card bank select (BA), FO4 ROM chip select, FO5 gate-array chip enable | [S:SM-1475 p.4] |
| LZ92K38 gate array | address decoder (A9–A15), ROM-bank latch → AS1–AS3 (ROM A14–A16 and card A11–A13), slot-address latch → AF15/AF16, RAM memory-map latch + memory mapper → SLT1/SLT2, 8 port outputs PO1–PO8, key strobes KS1–KS8, LCD enables DSP1/DSP2, low-battery control (RESO, KON, CAU) | [S:SM-1475 p.5] |
| LH5310X8, 128 KB | system ROM, 8 banks at 4000–7FFF | [S:SM-1475 p.15] |
| 2 × SC43536 | LCD drivers DISP1 (2800), DISP2 (2A00) | [S:SM-1475 p.2] [S:SM-1475 p.15] |
| crystal 768 kHz | | [S:SM-1475 p.15] |

### PC-1280 / PC-1285 (service manual)

Same block structure; gate array LZ92K41 (AS1–AS3 = ROM A14–A16 and RAM A11–A13), ROM LH5310X9, 2 × SC43536,
768 kHz crystal [S:SM-1285 p.4] [S:SM-1285 p.15].

### PC-1425, PC-1450, PC-1460

No service manual for the PC-1425 or PC-1450 is in the catalog; Saretz's appendix lists circuit diagrams
of both [S:SARETZ-1350-SPB-A p.7]. The PC-1460 service-manual pages reprinted by Schulze show an SC61860A29 and an LZ92K32
gate array with EXT1–EXT4 outputs, like the PC-1403 [S:SCHULZE-1403-SPB p.279]. Its CPU ROM and all four banks differ
from the PC-1403's, but the code is mostly the same (what differs, bugs: [PC-1460-ROM.md](PC-1460-ROM.md); checksums: [../Family/ROM-Identification.md](../Family/ROM-Identification.md#pc-1460-checksums-and-dump))
[HW:2026-12-05 PC-1460]. Its BASIC has `CSAVE M`, which its operation manual does not list (the PC-1403's does not
either) [HW:2026-12-05 PC-1460].
The PC-1425 uses the SC6976T system ROM [S:SARETZ-1350-SPB-B p.172].

## Bank switching

| Model | Banked area | Register and values | Evidence | Source |
|---|---|---|---|---|
| PC-1475 | ROM 4000–7FFF, 8 banks | write 0–7 to 3400 | cold start writes 03 to 3400 and jumps to 4004; other code writes 01, 06, 07; each bank begins with its own number at 4000 | [ROM:pc1475/cpu-1475.rom@00AC] [ROM:pc1475/cpu-1475.rom@1199] [ROM:pc1475/cpu-1475.rom@19D3] [ROM:pc1475/b5-1475.rom@4000] |
| PC-1475 | RAM cards 8000–FFFF, banks C0/C1 | port F bit 2 (FO3) | routines at 14C2 (C0) and 14C8 (C1) | [S:SM-1475 p.4] [ROM:pc1475/cpu-1475.rom@14C2] [ROM:pc1475/cpu-1475.rom@14C8] |
| PC-1475 | card address A15/A16 (large cards) | 3600, D0–D1 | written after selecting bank C1 and 3C00 = 04 | [S:SM-1475 p.2] [ROM:pc1475/b4-1475.rom@7E0B] |
| PC-1425 | ROM 4000–7FFF, 4 banks in the dump | write 08–0B to 3C00 (as PC-1403) | see below | [ROM:pc1425/cpu-1425.bin@00A4] |
| PC-1460 | ROM 4000–7FFF, 4 banks of 16 KB, all different | write 00–03 to 3C00 | reads back 00 in BASIC (`PEEK &3C00`) and 03 inside a machine-code `CALL`: bit 3 reads 0, where the PC-1403 gives 08 and 0B. Writing 0B before returning from a `CALL` hangs the machine (BRK restarts it in CAL mode); 03 returns normally. Dumped (PC-1403-ROM `dumps/pc1460/`) | [S:SCHULZE-1403-SPB p.273] [HW:2026-12-05 PC-1460] |
| PC-1450 | nothing | — | single 32 KB ROM | [S:SARETZ-1350-SPB-B p.169] |

### PC-1425 bank values: what the dump shows

The dumped CPU ROM is byte-identical to the PC-1403's, so its bank code is the PC-1403's: it writes 09 and checks
7FFE = 55, writes 0B and checks 7FFE = 55, then selects 0A and jumps to 4000 [ROM:pc1425/cpu-1425.bin@00A4]
[ROM:pc1425/cpu-1425.bin@00BE]. The four bank dumps fit that order if b0…b3 = latch 08…0B:

| Dump | Assumed latch | Evidence | Source |
|---|---|---|---|
| `b0-1425.bin` | 08 | BASIC keyword table (e.g. `GOTO` at 4537, `PRINT` at 4602), as PC-1403 bank 08 | [ROM:pc1425/b0-1425.bin@4537] [ROM:pc1425/b0-1425.bin@4602] |
| `b1-1425.bin` | 09 | 7FFE = 55, 7FFF = 01 (the CPU ROM's check byte) | [ROM:pc1425/b1-1425.bin@7FFE] |
| `b2-1425.bin` | 0A | `JP` table at 4000 used as cold-start entry; tests ACK through 3C00 bit 7 like the PC-1403 | [ROM:pc1425/b2-1425.bin@4000] [ROM:pc1425/b2-1425.bin@6585] |
| `b3-1425.bin` | 0B | 7FFE = 55, 7FFF = 01 | [ROM:pc1425/b3-1425.bin@7FFE] |

So 08–0B at 3C00 is consistent with the dumps but rests on a CPU ROM that may not be the PC-1425's own. The banks
end in 01 where the PC-1403 banks end in 03 [ROM:pc1403/extrom09.bin@7FFF], which may be a version byte (unverified).

## Clock, power

| Model | Cells | Battery life | Source |
|---|---|---|---|
| PC-1475 | 2 × CR-2032 (170 mAh), 45 µA off / 40 µA on (as printed) | about 120 h | [S:SM-1475 p.1-2] |
| PC-1285 | 2 × CR-2032 | about 120 h with CE-212M | [S:SM-1285 p.1-2] |
| PC-1460 | 2 × CR-2032, 0.03 W | about 120 h | [S:PC-1460-OPERATION-MANUAL-EN p.276] |

## RAM cards

Card list and compatibility: [../Shared/Peripherals.md](../Shared/Peripherals.md#ram-cards).

- PC-1475/1280/1285: CE-210M, 211M, 212M, 2H16M, 2H32M in two half-size slots, mapped exactly as on the PC-1360
  (table in [../PC-1350-1360/PC-1360-Memory-Map.md](../PC-1350-1360/PC-1360-Memory-Map.md#ram-cards-8000-ffff))
  [S:SM-1475 p.2-3]. The CE-2H64M (64 KB) leaflet lists the PC-1280 and PC-1475 [S:CE-2H64M-MANUAL p.1]; the slot
  address register 3600 (card A15/A16) is the likely way to reach it (unverified).
- PC-1425: one slot for full-size (CE-201M/202M/203M) or half-size (CE-210M … CE-2H32M) cards; Becker & Partner sold
  2 × 16 KB and 2 × 32 KB switchable cards [S:SARETZ-1350-SPB-B p.173-174].
- PC-1460: CE-201M/202M/203M and CE-210M/211M/212M/2H16M [S:PC-1460-OPERATION-MANUAL-EN p.276].
- PC-1450: full-size cards in 2000–5FFF (8 KB card from 4000, 16 KB from 2000) [S:SARETZ-1350-SPB-B p.169].

## Connectors

11-pin and 15-pin ports: [../Shared/11-Pin-Port.md](../Shared/11-Pin-Port.md),
[../Shared/15-Pin-Serial.md](../Shared/15-Pin-Serial.md). The PC-1475 SIO adds a PRQ (printer request) output and a
PAK input [S:SM-1475 p.1].
