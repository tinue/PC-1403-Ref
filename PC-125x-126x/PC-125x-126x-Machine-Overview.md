# PC-125x / PC-126x families: machine overview

Summary: Model differences, chips, clocks and ROM versions of the PC-125x and PC-126x families.
Scope: PC-1245, PC-1250, PC-1250A, PC-1251 (Tandy PC-3/PC-3A), PC-1251H, PC-1252/1252H, PC-1253/1253H, PC-1255, PC-1260, PC-1261, PC-1262. Memory maps are in [PC-1250-Memory-Map.md](PC-1250-Memory-Map.md) (PC-1245/1250/1251/1255 and relatives) and [PC-1260-Memory-Map.md](PC-1260-Memory-Map.md) (PC-1260/1261/1262). Not covered: PC-1246/1247/1248 and Tandy PC-8 (4-bit SC61720, see [../Family/Model-Matrix.md](../Family/Model-Matrix.md)).
Sources: SM-1250, SM-1260, SM-1262, PC-1251H-PC-1252H-TECHNICAL-MANUAL-JP, PC-1252H-SHARPPOCKETCOMPUTERS, SHARPPOCKETCOMPUTERS-PC-124X-126X-TABLE, STANGE-1260-MLH, ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I, PCN-ISSUE-24, PCN-ISSUE-26, PCN-ISSUE-39, PC-1245-OPERATION-MANUAL-EN, PC-1251-OPERATION-MANUAL-EN, TRS-80-PC-3-OWNERS-MANUAL, PC-1260-MANUAL-EN, PC-1250-BROCHURE, PC-1250A-BROCHURE, PC-1262-BROCHURE, YAGSHI-POCKETCOM-JP, POCKEMUL-PC-1251-HIDDEN-INSTRUCTIONS-1-FR, POCKEMUL-PC-1251-HIDDEN-INSTRUCTIONS-2-FR, POCKEMUL-PC-1251-ROM-INSTRUCTION-DETAIL-FR, ROM:pc1245, ROM:pc1250, ROM:pc1253, ROM:pc1260
Status: cited (PC-1250/51 and PC-1260/61/62 hardware from Sharp service manuals; PC-1245, PC-1255 and the PC-1252/1253 from manuals, ROM code and web sources only). Keyword table and ROM-version facts ROM-verified.

Two generations share the 135 × 70 × 9.5 mm case, the 11-pin port and the SC61860 CPU:

- **Old series** (PC-1245, PC-1250/1250A/1251/1251H, PC-1252/1253, PC-1255): one-line 24-character LCD (PC-1245:
  16), 8 KB CPU ROM + 16 KB BASIC ROM at 4000–7FFF, RAM below C800, one SC43536 LCD driver at F800, old (non-ASCII)
  character set [S:SM-1250 p.4] [S:PCN-ISSUE-26 p.2-3] [S:PCN-ISSUE-24 p.2].
- **New series** (PC-1260, PC-1261, PC-1262): two-line 2 × 24 LCD, 8 KB CPU ROM + 32 KB BASIC ROM at 8000–FFFF,
  RAM at 4000–67FF, two SC43536 at 2000 and 2800, ASCII, HELP key [S:SM-1260 p.1-2] [S:SM-1260 p.5]
  [S:STANGE-1260-MLH p.80] [S:PCN-ISSUE-39 p.4].

## Models

| Model | CPU mask | Clock | ROM (CPU + BASIC) | RAM / user area | Display | Notes | Source |
|---|---|---|---|---|---|---|---|
| PC-1245 | ? | 576 kHz (see [Clock](#clock)) | 8 K + 16 K (own build) | 2 KB; 1486 bytes program/data, no reserve area | 16 × 5×7 | cheaper PC-1250 with a 16-character window | [S:PC-1245-OPERATION-MANUAL-EN p.159] [S:SHARPPOCKETCOMPUTERS-PC-124X-126X-TABLE] [S:YAGSHI-POCKETCOM-JP] |
| PC-1250 | A02 (or A01) | 576 kHz | 8 K + 16 K (LH532916) | 2 KB; 1438 bytes + 48 reserve | 24 × 5×7 | "2.2k bytes of RAM, 1.7k user area" | [S:SM-1250 p.4] [S:SM-1250 p.12] [S:SM-1250 p.18] [S:PC-1250-BROCHURE p.3] |
| Tandy PC-3 | (as PC-1250) | — | 24 KB system ROM | 1438 bytes + 48 reserve | 24 chars | MEM after reset = 1438, i.e. a PC-1250 | [S:TRS-80-PC-3-OWNERS-MANUAL p.175] [S:TRS-80-PC-3-OWNERS-MANUAL p.231] |
| PC-1250A | ? | — | 24 KB | 4.2 KB; 3486 bytes + 48 reserve | 24 chars | RAM of a PC-1251 in a PC-1250 | [S:PC-1250A-BROCHURE p.3] [S:PC-1250A-BROCHURE p.6] |
| PC-1251 | A02 (or A01) | 576 kHz | = PC-1250 | 4 KB; 3486 bytes + 48 reserve | 24 chars | second 2 KB RAM on the memory module | [S:SM-1250 p.2] [S:SM-1250 p.11] [S:PC-1251-OPERATION-MANUAL-EN p.175] |
| PC-1251H | ? | — | 24 KB | 10.2 KB; 9630 bytes + 48 reserve | 24 chars | program-writing machine for the PC-1252H; comes with a link cable | [S:PC-1251H-PC-1252H-TECHNICAL-MANUAL-JP p.2-3] |
| PC-1252, 1252H, 1253, 1253H | A04 | 576 kHz | 8 K + 16 K (LH532918) | 4 / 10 KB (H) | 24 chars | run-time machines with 8 function keys; kana and lower case; 1253/1253H add a CR1620 back-up cell | [S:PC-1252H-SHARPPOCKETCOMPUTERS] [S:SHARPPOCKETCOMPUTERS-PC-124X-126X-TABLE] [S:PC-1251H-PC-1252H-TECHNICAL-MANUAL-JP p.3] |
| PC-1255 | ? | 576 or 512 kHz | = PC-1250 | 10 KB | 24 chars | RAM partly on a sub-board | [S:SHARPPOCKETCOMPUTERS-PC-124X-126X-TABLE] [S:YAGSHI-POCKETCOM-JP] |
| PC-1260 | A11 | 768 kHz | 8 K + 32 K (SC613256FG53) | 4 KB; 3198 bytes + 48 reserve + 128 ESP | 2 × 24 | "old" and "new" BASIC ROM exist | [S:SM-1260 p.1-2] [S:SM-1260 p.16] [S:STANGE-1260-MLH p.4] |
| PC-1261 | A11 | 768 kHz | = PC-1260 (FG53; FG76 on the flat memory board) | 10 KB; 9342 bytes (9842 in SM-1260, see below) | 2 × 24 | | [S:SM-1260 p.1] [S:SM-1260 p.7] [S:PC-1260-MANUAL-EN p.204] |
| PC-1262 | A11 | 768 kHz | 8 K + 32 K (SC613256FG77) | 10 KB (8 KB + 2 KB chips); 9342 bytes | 2 × 24 | Easy Simulation, HELP, ASCII table | [S:SM-1262 p.1-2] [S:SM-1262 p.11] [S:PC-1262-BROCHURE p.2] |

Notes:

- **PC-3 is a PC-1250, not a PC-1251.** The Tandy manual gives 1438 bytes after reset and 48 reserve bytes
  [S:TRS-80-PC-3-OWNERS-MANUAL p.175] [S:TRS-80-PC-3-OWNERS-MANUAL p.231]; sharppocketcomputers.com also says
  "PC-1250 also sold by Radio Shack as PC-3" [S:SHARPPOCKETCOMPUTERS-PC-124X-126X-TABLE]. The research report and the
  model matrix equate PC-3 with PC-1251 [R:report-pc125x]. Which model the PC-3A matches is not documented here (unverified).
- The user-area figures follow from the RAM layout: the program area ends at C5CF (old series) or 64FF (new series)
  and starts one byte after the start marker. PC-1250: C5CF − C031 = 1438; PC-1251/1250A: C5CF − B831 = 3486;
  PC-1251H: C5CF − A031 = 9630; PC-1245: C5CF − C001 = 1486; PC-1260: 64FF − 5881 = 3198; PC-1261/1262:
  64FF − 4081 = 9342 (see the memory maps).
- PC-1261 user area: 9342 in the operation manuals, Laue and the PC-1262 service manual
  [S:PC-1260-MANUAL-EN p.204] [S:PC-1260-PC-1261-BEDIENUNGSANLEITUNG-DE-POCKEMUL p.249]
  [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.9] [S:SM-1262 p.1]; the PC-1260/61 service manual prints
  9842 [S:SM-1260 p.1]. The address arithmetic gives 9342.
- PC-1251H RAM: "10.2 KB RAM, 9630 bytes program/data" [S:PC-1251H-PC-1252H-TECHNICAL-MANUAL-JP p.2-3]; 9630 bytes
  imply a start marker at A030, i.e. 10 KB of RAM at A000–C7FF, the same size as the PC-1255 (inference).
- PC-1252H as sold: CPU SC61860A04, ROM LH532918, LCD driver SC43536LD, RAM 1 × 2 KB + 2 × 4 KB with a 40H138
  decoder (10 KB), 576 kHz, made July 1984 [S:PC-1252H-SHARPPOCKETCOMPUTERS]. Programs for it are written on a
  PC-1251H; they must start with one of the labels A, B, C, D, J, K, L, M [S:PC-1251H-PC-1252H-TECHNICAL-MANUAL-JP p.3].
- The PC-1245, PC-1250 family and PC-1253 dumps are three different BASIC ROMs; PC-1250, 1251 and 1255 share one
  dump. The PC-1260, 1261 and 1262 folders hold one and the same dump (see [ROM versions](#rom-versions)).

## Chips

### PC-1250 / PC-1251 (Sharp service manual, December 1982)

| Part | Function | Source |
|---|---|---|
| SC61860A02 (or SC61860A01), "ESR-H", 80-pin flat | CPU, 8 KB mask ROM, 96 bytes internal RAM; drives LCD backplates H1–H14 (1/14 duty) | [S:SM-1250 p.4-5] [S:SM-1250 p.18] |
| LH532916 | 16 KB BASIC ROM, enabled by CPU FO5 | [S:SM-1250 p.4] [S:SM-1250 p.11] [S:SM-1250 p.18] |
| HM6116 or TC5517, 2 KB | "Basic RAM", enabled by FO3 (PC-1250 and PC-1251) | [S:SM-1250 p.4] [S:SM-1250 p.7] [S:SM-1250 p.11] |
| HM6116 or TC5517, 2 KB | "Expansion RAM", enabled by FO4, PC-1251 only | [S:SM-1250 p.7] [S:SM-1250 p.11] |
| SC43536 (SC43536LD), 80-pin | LCD segment driver S1–S62, 3 × 64 bytes display RAM (00–BF), enabled by BO8 (CE4) | [S:SM-1250 p.7-8] [S:SM-1250 p.11] |
| LF-8126E | LCD, 24 digits 5×7 + 8 symbols (BUSY, P, DEF, DE, G, RAD, SHIFT, E) | [S:SM-1250 p.11] |
| 2SC2812 | buzzer driver on Xout | [S:SM-1250 p.12] [S:SM-1250 p.18] |

The two RAMs sit on a separate "memory module PWB", different for PC-1250 and PC-1251 [S:SM-1250 p.18]. The CPU
decodes the chip enables itself: there is no external decoder on this board [S:SM-1250 p.4] [S:SM-1250 p.11].

### PC-1260 / PC-1261 / PC-1262 (service manuals)

| Part | Model | Function | Source |
|---|---|---|---|
| SC61860A11 ("ESR-H") | all | CPU, 8 KB mask ROM | [S:SM-1260 p.2] [S:SM-1260 p.12] [S:SM-1262 p.2] |
| SC613256FG53 | 1260, 1261 | 32 KB BASIC ROM, enabled by FO5 | [S:SM-1260 p.2] [S:SM-1260 p.12] |
| SC613256FG76 | 1261 (flat memory board) | 32 KB BASIC ROM on the later "flat type" memory board | [S:SM-1260 p.7] |
| SC613256FG77 | 1262 | 32 KB BASIC ROM | [S:SM-1262 p.2] |
| 2 × HM6116 + TC40H000F (NAND) | 1260 | 2 × 2 KB RAM; A13 picks the chip | [S:SM-1260 p.2] [S:SM-1260 p.6] |
| 5 × 2 KB RAM dice (COB "P-COS") + TC40H138F | 1261, early | 10 KB; A11–A13 select one of five chips | [S:SM-1260 p.2] [S:SM-1260 p.6-7] |
| µPD4364G-20L (8 KB) + HM6116/TC5517 (2 KB) + TC40H000F | 1261, later "flat type" | 10 KB, interchangeable with the P-COS board | [S:SM-1260 p.7] |
| HM6264LF15 (8 KB) + LH5116Z5 (2 KB) + TC40H000F | 1262 | 10 KB | [S:SM-1262 p.2] [S:SM-1262 p.11] |
| 2 × SC43536 ("DISPLAY1", "DISPLAY2") | all | LCD drivers; DISP1 enabled by FO3, DISP2 by BO8 | [S:SM-1260 p.2] [S:SM-1260 p.4] |
| LF8223E | all | LCD, 24 digits × 2 lines | [S:SM-1260 p.1] [S:SM-1260 p.16] |

### CPU pins that differ between the two boards

Both CPUs output only A0–A14: AO1–AO8 = A0–A7, BO1–BO7 = A8–A14; BO8 and FO3–FO5 are chip enables decoded inside
the CPU [S:SM-1250 p.5] [S:SM-1250 p.7] [S:SM-1260 p.3-4].

| Pin | Signal | PC-1250/51 | PC-1260/61/62 | Source |
|---|---|---|---|---|
| 61 | FO5 | system ROM CE | 32 KB ROM CE | [S:SM-1250 p.7] [S:SM-1260 p.4] |
| 62 | FO4 | expansion RAM CE (PC-1251) | RAM CE ("option RAM") | [S:SM-1250 p.7] [S:SM-1260 p.4] |
| 63 | FO3 | basic RAM CE | LCD driver DISPLAY1 CE | [S:SM-1250 p.7] [S:SM-1260 p.4] |
| 66 | BO8 | LCD driver CE | LCD driver DISPLAY2 CE | [S:SM-1250 p.7] [S:SM-1260 p.4] |
| 64, 65 | FO2, FO1 | Dout, BUSY | Dout, BUSY | [S:SM-1250 p.7] [S:SM-1260 p.4] |
| 21–24 | IB8, IB7, IB6, IB5 | ACK, Din, SEL2, SEL1 (pin table) | same | [S:SM-1250 p.6] [S:SM-1260 p.3] |
| 25 | IB4 | slide switch input | same | [S:SM-1250 p.6] [S:SM-1260 p.3] |
| 26–28 | IB3–IB1 | key strobes | same | [S:SM-1250 p.6] [S:SM-1260 p.3] |
| 13–20 | IA8–IA1 | key input/strobe | same | [S:SM-1250 p.6] [S:SM-1260 p.3] |
| 3 | ϕAL | latch clock for the low address byte on the data bus ("large capacity ROM") | same | [S:SM-1250 p.5] [S:SM-1260 p.3] |

The PC-1260 service manual prints its chip-enable PLA [S:SM-1260 p.5]; the PC-1262 manual repeats it
[S:SM-1262 p.5]:

| Output | A15 | A14 | A13 | A12 | A11 | Range |
|---|---|---|---|---|---|---|
| FO5 (ROM) | 1 | x | x | x | x | 8000–FFFF |
| FO4 (RAM) | 0 | 1 | x | x | x | 4000–7FFF |
| FO3 (DISP1) | 0 | 0 | 1 | x | 0 | 2000–27FF, 3000–37FF |
| BO8 (DISP2) | 0 | 0 | 1 | x | 1 | 2800–2FFF, 3800–3FFF |

The ACK/Din assignment of IB7/IB8 is disputed between the pin tables and the schematics; see
[../Shared/11-Pin-Port.md](../Shared/11-Pin-Port.md#ack-and-din-on-the-older-models).

## Clock

| Model | Value | Evidence | Source |
|---|---|---|---|
| PC-1250, PC-1251 | 576 kHz crystal | "576KHZ" on the oscillator in the schematic | [S:SM-1250 p.12] |
| PC-1245, PC-1252H | 576 kHz | web table, PC-1252H teardown | [S:SHARPPOCKETCOMPUTERS-PC-124X-126X-TABLE] [S:PC-1252H-SHARPPOCKETCOMPUTERS] |
| PC-1245 … PC-1255 | 512 kHz ceramic resonator | yagshi: "the 12 series up to the 1255 runs at 512 kHz", photo caption of his PC-1245; the same page also says 576 kHz for the PC-1245 | [S:YAGSHI-POCKETCOM-JP] |
| PC-1260, PC-1261 | 768 kHz crystal | "768KHz" on the oscillator in the schematic; parts list "Crystal (768KHz)" RCRSZ1063CCZZ (the PC-1250's crystal is RCRSZ1046CCZZ) | [S:SM-1260 p.12] [S:SM-1260 p.16] [S:SM-1250 p.18] |
| PC-1262 | 768 kHz crystal | parts list RCRSZ1063CCZZ "Crystal (768KHz)" | [S:SM-1262 p.11] |
| PC-1260/61/62 | 768 kHz | web table; yagshi: "from the 1260 on 768 kHz, 150 % speed" | [S:SHARPPOCKETCOMPUTERS-PC-124X-126X-TABLE] [S:YAGSHI-POCKETCOM-JP] |

- The open question [../Open-Questions.md](../Open-Questions.md#pc-126x-clock) (576 vs 768 kHz) now has three Sharp
  documents for 768 kHz: the PC-1260/61 schematic, its parts list and the PC-1262 parts list. The only 576 kHz value
  for the PC-126x is the research report [R:report-pc125x].
- ROM hint, consistent with a faster clock: the reset code of the PC-1260 CPU ROM waits `WAIT E0` where the PC-1250's
  waits `WAIT A0` [ROM:pc1260/cpu-1260.rom@0000] [ROM:pc1250/cpu-1250.rom@0000] (ratio 1.4; 768/576 = 1.33).
- PCN found the PC-1261 "a good deal faster" than the PC-1250 [S:PCN-ISSUE-39 p.4].
- PC-1245/1255: Sharp gives no value; 576 kHz (web table, yagshi text) and 512 kHz (yagshi photo note) conflict.

## Power

| Item | Value | Source |
|---|---|---|
| Cells | 2 × CR2032, 6.0 V; 0.03 W | [S:SM-1250 p.2] [S:SM-1260 p.1-2] |
| Battery life | about 300 h (PC-1251, PC-1260/61: with "5" in every digit) | [S:SM-1250 p.2] [S:SM-1260 p.1] |
| Rails | GND = + side, VGG = − side (RD6.2E8 zener and 22 Ω on VGG) | [S:SM-1250 p.12] [S:SM-1260 p.12] |
| Current (PC-1250/51, 5.8 V) | ≤ 400 µA on, ≤ 45 µA off | [S:SM-1250 p.10] |
| Auto power off | about 11 minutes (PC-1260/61); PCN: a count-down at F8BA–F8BB in the PC-1250 for its "9-minute" power-down | [S:SM-1260 p.1] [S:PCN-ISSUE-26 p.3] |
| Extra back-up cell | CR1620 in PC-1253/1253H | [S:SHARPPOCKETCOMPUTERS-PC-124X-126X-TABLE] |

The slide switch (RSV / PRO / RUN / OFF) is read on IB4 and key-matrix lines; ON/BRK has its own CPU pin (pin 9)
[S:SM-1250 p.5-6] [S:SM-1250 p.12] [S:SM-1260 p.3] [S:SM-1260 p.12].

## Connectors

- 11-pin port: protocol, pinout and CPU lines in [../Shared/11-Pin-Port.md](../Shared/11-Pin-Port.md); the PC-125x/126x
  use the SEL1/SEL2 printer protocol (CE-125, CE-126P). Peripherals in [../Shared/Peripherals.md](../Shared/Peripherals.md).
- Tape (CE-125 micro-cassette or CE-126P + recorder): [../Shared/Tape-Format.md](../Shared/Tape-Format.md); BASIC
  program bytes: [../Shared/BASIC-Program-Format.md](../Shared/BASIC-Program-Format.md).
- PC-1251H ↔ PC-1252H: a link cable ships with the PC-1251H [S:PC-1251H-PC-1252H-TECHNICAL-MANUAL-JP p.3].
- Expansion hook at 2000 (old series): the BASIC ROM checks whether 2000–2003 hold 50 51 52 53 and, if so, takes
  vectors from 2004–200A [ROM:pc1250/bas-1250.rom@6A51] [ROM:pc1250/bas-1250.rom@687D]
  [ROM:pc1250/bas-1250.rom@4656]. No source names a device that answers there (unverified; see
  [PC-1250-Memory-Map.md](PC-1250-Memory-Map.md#64-kb-map)).

## ROM versions

| Machine | Versions | How to tell | Source |
|---|---|---|---|
| PC-1260/61 | "old" (early PC-1260) and "new" (PC-1261 delivered 1986). CPU ROM identical; BASIC ROM differs in addresses only, keyword names identical | keyword table at A254 (old) or A43C (new); `JP` vector 800F → CF0F (old) or D1D4 (new); `CALL` return chain BF53/B1A1/A82C (old) or C1A9/B3AE/AA1E (new) | [S:STANGE-1260-MLH p.4] [S:STANGE-1260-MLH p.67] [S:STANGE-1260-MLH p.84-86] |
| dump `roms/pc1260` | **new** | table at A43C, 800F = `JP D1D4`, all 23 vectors equal Stange's "new" column; a 3-byte `CALL` ends just before C1A9 | [ROM:pc1260/bas-1260.rom@8000] [ROM:pc1260/bas-1260.rom@A43C] [ROM:pc1260/bas-1260.rom@C1A6] |
| PC-1261 described by PCN | old | its keyword table sits at A255–A4CE | [S:PCN-ISSUE-39 p.5] |
| PC-1260/61/62 masks | SC613256FG53, FG76, FG77 | which mask is "old" or "new" is unknown | [S:SM-1260 p.2] [S:SM-1260 p.7] [S:SM-1262 p.2] |
| PC-1245 vs PC-1250 | own CPU ROM and own BASIC ROM, see [PC-1245-ROM.md](PC-1245-ROM.md) | | [ROM:pc1245/cpu-1245.rom@0000] [R:report-pc125x] |
| PC-1252/1253 | CPU A04 and own BASIC ROM, see [PC-1253-ROM.md](PC-1253-ROM.md) | cold-start vector 43C9 instead of 44E9 | [ROM:pc1253/sc61860A04.rom@000F] [ROM:pc1250/cpu-1250.rom@000F] |

Stange's search program for unknown versions looks for the first keyword `ARE(AD)` between 8000 and A000
[S:STANGE-1260-MLH p.83]. yagshi says the PC-1262 ROM looks like the late PC-1261 ROM [S:YAGSHI-POCKETCOM-JP].

## Undocumented BASIC keywords of the old series

PCN reported in 1983 that the PC-1250 tokenises COM$, ROM, INSTAT, OUTSTAT, SETCOM and KEY (they end with ERROR 8,
"device not present", when nothing is connected) and also ERROR and DEBUG [S:PCN-ISSUE-26 p.2]. The keyword table at
412A (entry: length byte with a type nibble, name in the old character code, token, handler address high/low)
confirms them [ROM:pc1250/bas-1250.rom@412A]:

| Keyword | Token | Handler | What is known | Source |
|---|---|---|---|---|
| INSTAT | BF | 6D0F | loads A = 77 and calls the 11-pin routine at 7E5B (meaning of 77 unverified) | [ROM:pc1250/bas-1250.rom@422F] [ROM:pc1250/bas-1250.rom@6D0F] |
| OUTSTAT | BE | 6D2F | puts traffic on the 11-pin port; `OUTSTAT &41` observed in an emulator | [ROM:pc1250/bas-1250.rom@42CC] [S:POCKEMUL-PC-1251-HIDDEN-INSTRUCTIONS-2-FR] |
| SETCOM | 9B | 6B75 | `SETCOM baud,parity,bits,stop,device[,device...]` or `SETCOM OFF`: baud 300 (default), 110, 1200; parity N, E, O; 8 or 7 bits; 1 or 2 stop bits; devices KI (keyboard), DO (display), PO (printer), CI and CO (CLOAD, CSAVE), the names of SETDEV on the CE-158. Empty fields keep their commas: `SETCOM ,,,,KI`; PCN's form with three commas is ERROR 1. Settings in C6B8, devices in C6B7 | [ROM:pc1250/bas-1250.rom@4398] [ROM:pc1250/bas-1250.rom@6B75] [EMU:MAME pc1250]; [S:PCN-ISSUE-26 p.2] |
| KEY | 99 | 6D95 | `KEY ON`, `KEY OFF` are valid statements | [ROM:pc1250/bas-1250.rom@424A] [S:PCN-ISSUE-26 p.2] |
| COM$ | 89 | 1312 (function dispatcher) | function token | [ROM:pc1250/bas-1250.rom@41A9] [S:PCN-ISSUE-26 p.2] |
| ROM | 9E | 6DA2 | loads a BASIC or machine-code program through the 11-pin port: sends 7C, then receives 8-byte blocks each followed by a checksum; writes from B831 on and updates the program pointers; a last block of 8 bytes starting with F5 carries the password [ROM:pc1250/bas-1250.rom@739D] (the PockEmul text says 75) | [ROM:pc1250/bas-1250.rom@4364] [S:POCKEMUL-PC-1251-ROM-INSTRUCTION-DETAIL-FR] |
| ERROR | 96 | 1705 | handler is the CPU-ROM routine that raises error 1 | [ROM:pc1250/bas-1250.rom@41F7] [ROM:pc1250/cpu-1250.rom@1705] |
| DEBUG | B5 | 1705 | same | [ROM:pc1250/bas-1250.rom@41E0] |

- 1705 is also the handler of STEP, THEN, TO and OFF, which are only valid inside other statements
  [ROM:pc1250/bas-1250.rom@4390] [ROM:pc1250/bas-1250.rom@43A2].
- The PockEmul author observed INSTAT, ROM and `OUTSTAT 1` sending on the 11-pin port and ending with ERROR 8, and the
  other three giving ERROR 1 without parameters [S:POCKEMUL-PC-1251-HIDDEN-INSTRUCTIONS-1-FR]. These are emulator
  observations published as a blog (rank 4).
- B831 for `ROM` is the PC-1251's program start; on a PC-1250 the start is C031 (see
  [PC-1250-Memory-Map.md](PC-1250-Memory-Map.md#ram-placement)). The checksum rule (add high nibbles, then low
  nibbles with end-around carry) is the tape checksum [S:POCKEMUL-PC-1251-ROM-INSTRUCTION-DETAIL-FR]
  ([../Shared/Tape-Format.md](../Shared/Tape-Format.md#checksum)).
- Per-ROM differences (SETCOM blanked on the PC-1245, no ERROR on the PC-1253) are listed in
  [../Shared/BASIC-Program-Format.md](../Shared/BASIC-Program-Format.md#old-tokens).
- POKE, PEEK, CALL, CSAVE M and CLOAD M are not in the PC-1250 or PC-1261 manuals but work
  [S:PCN-ISSUE-26 p.2] [S:PCN-ISSUE-39 p.4]; their syntax is in the memory-map pages.
