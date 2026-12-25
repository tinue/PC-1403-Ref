# SC61860 model matrix

Summary: Which SC61860 model has which CPU mask, clock, ROM/RAM layout and ROM dump.
Scope: every Sharp/Tandy pocket computer with an SC61860, grouped by family. Not covered: the PC-1246/1247/1248, PC-1405G and Tandy PC-8 (4-bit SC61720), and the SC62015 machines (PC-E500, PC-1350's successors).
Sources: SM-1250, SM-1260, SM-1262, SM-1285, SM-1350, SM-1360, SM-1475, SM-2500, SHARP-1350-MLRM, PC-1252H-SHARPPOCKETCOMPUTERS, research reports, roms/README.md
Status: draft; masks and clocks cited from service manuals where one exists; the rest is [R:…] until a primary source is added.

## Families at a glance

| Family | Models | Display | External ROM | Detailed in |
|---|---|---|---|---|
| PC-125x | PC-1245, 1250 (= Tandy PC-3), 1250A, 1251, 1251H, 1252/52H, 1253/53H, 1255 | 1 × 24 chars (1245: 16) | 16 KB at 4000 | [../PC-125x-126x/](../PC-125x-126x/) |
| PC-126x | PC-1260, 1261, 1262 | 2 × 24 chars | 32 KB at 8000 | [../PC-125x-126x/](../PC-125x-126x/) |
| PC-1350 | PC-1350, PC-2500 (+ plotter) | 150 × 32 dots (4 × 24) | 32 KB at 8000 (2500: 2 × 32 KB) | [../PC-1350-1360/](../PC-1350-1360/) |
| PC-1360 | PC-1360, 1360K, 1365, 1365K | 150 × 32 dots | 8 × 16 KB banks at 4000 | [../PC-1350-1360/](../PC-1350-1360/) |
| PC-140x | PC-1401, 1402, 1421 (EL-5510), 1403, 1403H, EL-5500II/III | 1 × 16 (1401/02/21), 1 × 24 (1403) | 32 KB (1401) / 4 × 16 KB banks (1403) | [../PC-140x/](../PC-140x/) |
| PC-14x5 | PC-1425, 1450 (EL-5520), 1460, 1475, 1280, 1285 | 1–2 lines | 32 KB or banked | [../PC-14x5-1475/](../PC-14x5-1475/) |

## Per model

Mask = the suffix printed after `SC61860` (e.g. `SC61860A13`). ROM dump = folder under `roms/`.

| Model | Year | Mask | Clock | Int + ext ROM | RAM (user) | ROM dump | Sources |
|---|---|---|---|---|---|---|---|
| PC-1245 | 1983 | ? | 576 kHz [R:report-pc125x] | 8 K + 16 K | 2 K | pc1245 | [R:report-pc125x] |
| PC-1250 / 1250A | 1982 | A02 (or A01) | 576 kHz | 8 K + 16 K | 2 K / 4.2 K | pc1250 | [S:SM-1250 p.4, p.12, p.18] |
| PC-1251 | 1982 | A02 | 576 kHz | = 1250 | 4 K (3486) | pc1251 = pc1250 | [S:SM-1250 p.18] [R:report-pc125x] |
| Tandy PC-3 | | as PC-1250 | 576 kHz | = 1250 | 2 K (MEM 1438, the PC-1250 figure) | trs80pc3 | [S:TRS-80-PC-3-OWNERS-MANUAL p.175, p.231] |
| PC-1252H / 1253 | | A04 | 576 kHz | 8 K + 16 K | | pc1253 | [S:PC-1252H-SHARPPOCKETCOMPUTERS] |
| PC-1255 | | ? | 576 kHz | = 1250 | 10 K | pc1255 = pc1250 | [R:report-pc125x] |
| PC-1260 | 1984 | A11 | 768 kHz | 8 K + 32 K | 4 K (3198) | pc1260 | [S:SM-1260 p.2, p.16] |
| PC-1261 | 1984 | A11 | 768 kHz | = 1260 | 10 K (9342; SM-1260 p.1 says 9842) | pc1261 = pc1260 | [S:SM-1260 p.2, p.16] |
| PC-1262 | | A11 | 768 kHz | = 1260 | 10 K (9342) | pc1262 = pc1260 | [S:SM-1262 p.2, p.11] |
| PC-1350 | 1984 | A13 | 768 kHz | 8 K + 32 K | 4 K + card | pc1350 | [S:SM-1350 p.29] [S:SHARP-1350-MLRM p.30] |
| PC-2500 | 1985 | A14 | 768 kHz | 8 K + 2 × 32 K | as 1350 | pc2500 | [S:SM-2500 p.4, p.26] |
| PC-1360 | 1987 | A23 | 768 kHz | 8 K + 8 × 16 K | cards only | pc1360 | [S:SM-1360 p.18] |
| PC-1401 (EL-5500II) | 1983 | A08 (new ROM) | 576 kHz | 8 K + 32 K | 4 K (3534) | pc1401 | [R:report-pc140x] |
| PC-1402 | 1984 | A08 | 576 kHz | = 1401 | 10 K | pc1402 = pc1401 | [R:report-pc140x] |
| PC-1421 (EL-5510) | | A12 | 768 kHz | 8 K + 32 K | 4 K | pc1421 | [R:report-pc140x] |
| PC-1403 (EL-5500III) | 1986 | A31 | 768 kHz | 8 K + 4 × 16 K (1 Mbit chip, 64 KB reachable) | 8 K (6878) | pc1403 | [S:SCHULZE-1403-SPB p.203, p.273-277] [S:OM-1403-EN p.217] |
| PC-1403H | | A31 | 768 kHz | = 1403 | 32 K | pc1403h = pc1403 | [R:report-pc140x] |
| PC-1425 | | A31 (by the ROM contents) | 768 kHz | 8 K + 8 × 16 K | card | pc1425 (4 of 8 banks) | [R:report-pc140x] [ROM:pc1425/b1-1425.bin@6901] |
| PC-1450 (EL-5520) | | ? | 768 kHz | 8 K + 32 K | cards only (no internal RAM) | pc1450 | [R:report-pc140x] [HW:2026-12-25 PC-1450] [S:HT-DEKO-PC-1450] |
| PC-1475 | 1987 | A38 | 768 kHz | 8 K + 8 × 16 K | cards only (no internal RAM) | pc1475 | [S:SM-1475 p.4, p.15] |
| PC-1285 | | A38 | 768 kHz | | | — | [S:SM-1285 p.3, p.15] |

Note on the PC-1260/61 clock: 768 kHz per the schematic and the parts lists [S:SM-1260 p.12] [S:SM-1260 p.16] [S:SM-1262 p.11]; the reset code waits `WAIT E0` where the 576 kHz PC-1250 waits `WAIT A0` [ROM:pc1260/cpu-1260.rom@0000] [ROM:pc1250/cpu-1250.rom@0000].

## Not in this family

- PC-1246, 1247, 1248, Tandy PC-8 and PC-1405G use the **4-bit SC61720** [R:report-cpu]. The NAS holds some of their
  manuals (PC-125x-126x folder) for completeness only.
- PC-1404G: 768 kHz, 24 K ROM, 2 K RAM [S:RSWARTZ-PC-1404G-1405G]. It does have an SC61860, mask A09: the chip and a 768K
  resonator can be read on the board photo at <http://retropc.net/ohishi/museum/pc1404g.htm>. Listed here only because no ROM
  dump exists.
