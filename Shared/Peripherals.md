# Peripherals

Summary: Printers, cassette interfaces, disk drive and RAM cards of the SC61860 family.
Scope: hardware summary of the SC61860-family peripherals CE-125, CE-126P, CE-129P, CE-130T, CE-140F and the RAM cards (CE-201M … CE-2H64M). Protocols are in [11-Pin-Port.md](11-Pin-Port.md) and [15-Pin-Serial.md](15-Pin-Serial.md).
Sources: CE-125-SERVICE-MANUAL, SEIKO-MTP201-PRINTER-TECHNICAL-REFERENCE-CE-125, SM-CE126P, CE-126P-SERVICE-MANUAL-PARTIAL-12P, SM-CE129P, SM-CE130T, SM-CE140F, CE-140F-OPERATION-MANUAL-EN-DE-FR, SM-1350, SM-1360, CE-2H64M-MANUAL, SHARP-1350-MLRM, POCKET-FREE-FR-CE-201M-E, POCKET-FREE-FR-CE-202M-E, POCKET-FREE-FR-CE-203M-E, POCKET-FREE-FR-CE-212M-E, POCKET-FREE-FR-CE-2H16M-E, POCKET-FREE-FR-CE-2H32M-E, EDGAR-PUE-HWCE126P, SCHULZE-1403-SPB
Status: cited. RAM-card compatibility lists come from a web museum (rank 4).

## Overview

| Device | Kind | Port | Hosts (per Sharp) | Detail |
|---|---|---|---|---|
| CE-125 | 24-column thermal printer + microcassette | 11-pin, SEL protocol | PC-1250/1251 | below |
| CE-126P | 24-column thermal printer + cassette interface | 11-pin, SEL or XOUT-select protocol | PC-1245, 1250, 1251, 1401 (EL-5500); also used with PC-1350/1360 | below |
| CE-129P | printer + cassette interface | 11-pin, XOUT-select protocol | EL-5500, PC-1401/1402, PC-1421, PC-1430 | below |
| CE-130T | RS-232C level converter | 15-pin | PC-1350 "etc." | below |
| CE-140F | 2.5" pocket disk drive | 11-pin, nibble protocol | PC-1360, 1403, 1425, 1460 | below |
| CE-124 | cassette interface | 11-pin (XIN/XOUT) | PC-1350, PC-1360 | [S:SM-1350 p.2] [S:SM-1360 p.2] |
| CE-516L | cable 15-pin → CE-515P plotter | 15-pin | PC-1350, PC-1360 | [S:SHARP-1350-MLRM p.194] [S:PC-1360-OPERATION-MANUAL-EN p.99] |
| CE-140P | colour dot printer, direct on the serial port | 15-pin | PC-1360 | [S:PC-1360-OPERATION-MANUAL-EN p.99] |

Host lists: [S:CE-125-SERVICE-MANUAL p.1] [S:SM-CE126P p.1] [S:SM-CE129P p.1] [S:SM-CE130T p.1]
[S:CE-140F-OPERATION-MANUAL-EN-DE-FR p.5]; the PC-1350 and PC-1360 service manuals list the CE-126P as an option
[S:SM-1350 p.2] [S:SM-1360 p.2].

## CE-125 (printer + microcassette)

| Item | Value | Source |
|---|---|---|
| Printer | thermal dot, 24 columns, ≈0.8 line/s print and feed | [S:CE-125-SERVICE-MANUAL p.2] |
| Mechanism | Seiko MTP-201 | [S:CE-125-SERVICE-MANUAL p.9] |
| Paper | thermal roll EA-1250P, 58 mm wide, ≤18 mm diameter | [S:CE-125-SERVICE-MANUAL p.2] |
| Tape | microcassette, 2-track mono, 2.4 cm/s; jack for an external recorder | [S:CE-125-SERVICE-MANUAL p.2] |
| Power | 4.8 V built-in NiCd, charged by EA-23E | [S:CE-125-SERVICE-MANUAL p.2] |
| Controller | printer control unit (PCU) with 24-character buffer, 256-character ROM, 2-to-4 decoder on SEL1/SEL2 driving PCU select, OP1 (remote) and OP3 (ACL) | [S:CE-125-SERVICE-MANUAL p.9-10] |

The tape signals: computer XOUT → tape ("MT in"), tape → computer XIN ("MT out 1"), and pin 1 ("MT out 2") carries
the loading sound [S:CE-125-SERVICE-MANUAL p.8].

**Seiko MTP201-24B mechanism**: thermal serial dot printing, 7 × 166 dots per line, 5 × 7 characters with 2-dot
spacing = 24 per line, 46 mm print width, ≈0.9 line/s at 5 V, 5.0 V ± 1.0 V, up to 3.2 A while printing, head timing
from a tachogenerator, home position from a mechanical switch, 58 mm paper
[S:SEIKO-MTP201-PRINTER-TECHNICAL-REFERENCE-CE-125 p.10].

## CE-126P (printer + cassette interface)

| Item | Value | Source |
|---|---|---|
| Printer | MTP-201 (identical to CE-125), 24 positions, ≈0.8 line/s | [S:SM-CE126P p.1] |
| Paper | EA-1250P thermal roll, 58 mm | [S:SM-CE126P p.1] |
| Power | 4 × AA; options EA-23E adaptor, EA-27B NiCd | [S:SM-CE126P p.1] |
| Tape | any recorder via MIC (record), EAR (play) and REMOTE plugs | [S:SM-CE126P p.1] |
| Interface CPU ("P-CPU") | NEC µPD7506 4-bit; reads SEL1, SEL2, BUSY, XOUT, DOUT; drives ACK, DIN (= printer error, high on error), remote ON/OFF pulses | [S:SM-CE126P p.3] |
| Printer controller ("PCU") | SC6994, 4-bit parallel or serial input from the P-CPU, 16/24-column select, drives head H1–H7 and motor | [S:SM-CE126P p.3-4] |
| Print density | 20 kΩ trimmer next to the battery case | [S:EDGAR-PUE-HWCE126P] |
| Extra characters | codes 1–12, 21–31, 254–255 print glyphs not reachable with plain `LPRINT` | [S:EDGAR-PUE-HWCE126P] |

The P-CPU behaves differently depending on the host: SEL1/SEL2 select for PC-1245/1250/1251, XOUT-high select byte
for PC-1401/EL-5500 [S:SM-CE126P p.2]. Remote relay: [11-Pin-Port.md](11-Pin-Port.md#remote-relay).
The 11-pin cable is wired to PCB pads A–K in a different order from the connector [S:EDGAR-PUE-HWCE126P]. The CE-140F
has a pass-through 11-pin connector for the CE-126P [S:CE-140F-OPERATION-MANUAL-EN-DE-FR p.6].

## CE-129P (printer + cassette interface)

Same printer (MTP-201, 24 digits, ≈0.8 line/s) and same two-processor design as the CE-126P; the interface CPU is a
µPD7506-family part with the same pin roles (DOUT, XOUT, BUSY in; ACK, DIN = printer error, REM1/REM2 out). SEL1/SEL2
inputs exist but are "not used in the PC-1400, EL-5500 series" [S:SM-CE129P p.1-3]. Its supply is VDD −4…−6 V
against GND [S:SM-CE129P p.3].

## CE-130T (RS-232C level converter)

| Item | Value | Source |
|---|---|---|
| Function | converts the computer's CMOS serial levels to RS-232C; logic is unchanged | [S:SM-CE130T p.1] |
| Connectors | 15-pin male to the computer; DB-25 ("DB-25W") to the device | [S:SM-CE130T p.1] |
| Levels | CMOS high +4.5…6.5 V ↔ RS-232 +5…+10 V; CMOS low 0…−0.4 V ↔ −5…−10 V (3–7 kΩ load) | [S:SM-CE130T p.1] |
| DB-25 pins | 2 SD, 3 RD, 4 RS, 5 CS, 6 DR, 7 SG, 8 CD, 11 RR (non-standard), 20 ER | [S:SM-CE130T p.1-2] |
| Power | 4.8 V NiCd, 0.45 W, ≈4 h per 15 h charge, EA-11E adaptor | [S:SM-CE130T p.1] |

## CE-140F (pocket disk drive)

| Item | Value | Source |
|---|---|---|
| Medium | 2.5" disk, single drive, single-sided use (disk is double-sided) | [S:SM-CE140F p.1] |
| Format | GCR (4/5), 16 tracks/side, 8 sectors × 512 bytes; 64 KB per side, 62464 bytes user area | [S:SM-CE140F p.1] |
| Speed | about 1700 bit/s to the host "with the ESR-H CPU" | [S:SM-CE140F p.2] |
| Power | 5 × AA (7.5 V) or EA-160; 2.5 W; ≈60 min (manganese) / ≈200 min (alkaline) | [S:SM-CE140F p.1] |
| CPU | SC63A05Y (fast SC6305Y1), 6 MHz, 8 KB external RAM | [S:SM-CE140F p.3, p.5] |
| Host interface | 11-pin, 4-bit × 2 handshake; pass-through 11-pin for CE-126P and CE-124 | [S:SM-CE140F p.2] |
| Hosts | PC-1460, PC-1403, PC-1425, PC-1360 (as of January 1987) | [S:CE-140F-OPERATION-MANUAL-EN-DE-FR p.5] |

Disks written by the PC-1360 and by the PC-1460/1403/1425 are partly incompatible
[S:CE-140F-OPERATION-MANUAL-EN-DE-FR p.15]. The busy lamp also lights during printer commands
[S:CE-140F-OPERATION-MANUAL-EN-DE-FR p.6]. Protocol: [11-Pin-Port.md](11-Pin-Port.md#protocol-3-ce-140f-nibble-transfer).

## RAM cards

| Card | Size | Form | Hosts | Source |
|---|---|---|---|---|
| CE-201M | 8 KB | 85 × 54 mm; 4 × 2 KB flat-package RAMs; CR2025 backup, ≈34 months retention | PC-1350, 1425, 1450, 1460, 2500, EL-5520 | [S:SM-1350 p.2, p.12] [S:POCKET-FREE-FR-CE-201M-E] |
| CE-202M | 16 KB | 85 × 54 mm; flat-package version (4 × 2 KB + 1 × 8 KB) or P-COS board (chip bonded to the board); ≈18 months retention | as CE-201M | [S:SM-1350 p.2, p.12] [S:POCKET-FREE-FR-CE-202M-E] |
| CE-203M | 32 KB | 85 × 54 mm | as CE-201M | [S:POCKET-FREE-FR-CE-203M-E] |
| CE-210M / CE-211M | 2 KB / 4 KB | small card | PC-1360 | [S:SM-1360 p.2] |
| CE-212M | 8 KB | 42 × 54 mm, own battery (replace below 2.5 V) | PC-1360, 1475, 1280, 1425, 1450, 1460, E500 … | [S:SM-1360 p.2-3] [S:POCKET-FREE-FR-CE-212M-E] |
| CE-2H16M | 16 KB | 42 × 54 mm | PC-1360, 1475, 1280, … | [S:SM-1360 p.2] [S:POCKET-FREE-FR-CE-2H16M-E] |
| CE-2H32M | 32 KB | 42 × 54 mm | as CE-2H16M | [S:SM-1360 p.2] [S:POCKET-FREE-FR-CE-2H32M-E] |
| CE-2H64M | 64 KB | 42 × 54 × 2.8 mm, CR1616 backup (≈5 years in the computer, ≈12 months out) | the manual's table lists PC-1280 and PC-1475 (memory / RAM-file use; table poorly legible) | [S:CE-2H64M-MANUAL p.1] |

The PC-1360 takes up to two small cards; their addresses depend on the sizes combined (table in the service manual)
[S:SM-1360 p.3]. Circuit diagrams of the CE-201M and CE-202M are in the PC-1350 machine-language manual
[S:SHARP-1350-MLRM p.191, p.193]. For the PC-1403, Schulze lists internal 32 KB / 2 × 32 KB expansions
[S:SCHULZE-1403-SPB p.18]. Memory maps with cards: see the per-family memory-map pages.
