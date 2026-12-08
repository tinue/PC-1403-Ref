# PC-140x family: machine overview

Summary: Model differences and chips of the PC-1401, 1402, 1403, 1403H and 1421.
Scope: PC-1401 (old and new ROM), PC-1402, PC-1421 (= EL-5510), PC-1403, PC-1403H, EL-5500II, EL-5500III. Memory maps are in [PC-1401-Memory-Map.md](PC-1401-Memory-Map.md) and [PC-1403-Memory-Map.md](PC-1403-Memory-Map.md), system variables in [PC-140x-System-RAM.md](PC-140x-System-RAM.md).
Sources: OM-1401-EN, OM-1403-EN, EL-5500II-PC-1401-INSTRUCTION-MANUAL-EN-OCR, EL-5500III-OPERATION-MANUAL-EN, EL-5510-PC-1421-INSTRUCTION-MANUAL-EN, FISCHEL-1401-SH, SCHULZE-1403-SPB (incl. its reprint of the Sharp PC-1403/04 service manual pages), LAUE-1403-SH, CT-1987-10, EDGAR-PUE-ARTROMVERS, POCKETTOOLS-EN, WIKIPEDIA-EN-SHARP-PC-1401, WIKIPEDIA-EN-SHARP-PC-1403, ROM:pc1401, ROM:pc1403, ROM:pc1421
Status: cited; the PC-1403 serial and 11-pin line use ROM-verified (PC-1403 hardware from Sharp's service-manual pages reprinted by Schulze; PC-1401/1402 hardware from web sources only).

Two hardware generations share the case and most of the keyboard:

- **PC-1401 generation** (PC-1401, PC-1402, PC-1421, EL-5500II, EL-5510): 16-character LCD, 8 KB CPU ROM + one
  32 KB BASIC ROM at 8000–FFFF, RAM at 2000/3800–47FF, LCD driver RAM at 6000. No bank switching and no gate-array
  registers: a scan of the `LIDP` operands in the dumps finds, outside RAM, only the display RAM 6000–60BF
  (e.g. [ROM:pc1401/bas-1401.rom@8A8B]).
- **PC-1403 generation** (PC-1403, PC-1403H, EL-5500III): 24-character LCD, 8 KB CPU ROM + 4 × 16 KB banked ROM at
  4000–7FFF, a gate array at 3800–3FFF (key strobes, 11-pin outputs, bank latch), RAM at the top of the address space
  [S:SCHULZE-1403-SPB p.273] [S:SCHULZE-1403-SPB p.277].

## Models

| Model | CPU mask | Clock | ROM (int + ext) | RAM user area | Display | Notes | Source |
|---|---|---|---|---|---|---|---|
| PC-1401, old ROM | ? | 576 kHz | 8 K + 32 K | 3534 bytes | 16 × 5×7 | keywords `DEC`, `FAC`; different ROM addresses | [S:FISCHEL-1401-SH p.70-71] [S:EDGAR-PUE-ARTROMVERS] |
| PC-1401, new ROM | A08 | 576 kHz | 8 K + 32 K | 3534 bytes | 16 × 5×7 | keywords `DECI`, `FACT`; this is the dump in `roms/pc1401` | [S:EDGAR-PUE-ARTROMVERS] [S:OM-1401-EN p.196] [ROM:pc1401/bas-1401.rom@AA92] |
| PC-1402 | A08 | 576 kHz | = PC-1401 | 9678 bytes | = PC-1401 | same ROM, 10 KB RAM | [S:OM-1401-EN p.196] [S:EDGAR-PUE-ARTROMVERS] |
| EL-5500II | A08 | — | 40 KB system ROM | 3534 bytes | = PC-1401 | PC-1401 under the "Scientific Computer" name | [S:EL-5500II-PC-1401-INSTRUCTION-MANUAL-EN-OCR p.98] [S:EDGAR-PUE-ARTROMVERS] |
| PC-1421 = EL-5510 | A12 | 768 kHz | 8 K + 32 K (own ROM) | 3454 bytes | 16 × 5×7 | financial functions; 80 bytes of financial registers move the variable area down | [S:EL-5510-PC-1421-INSTRUCTION-MANUAL-EN p.208] [S:EDGAR-PUE-ARTROMVERS] [S:WIKIPEDIA-EN-SHARP-PC-1401] |
| PC-1403 | A31 | 768 kHz | 8 K + 4 × 16 K | 6878 bytes (8 KB RAM) | 24 × 5×7 | matrix functions, `SML` key, 77 keys | [S:OM-1403-EN p.217] [S:SCHULZE-1403-SPB p.179] [S:SCHULZE-1403-SPB p.277] |
| PC-1403H | A31 | 768 kHz | = PC-1403 | 31454 bytes (32 KB RAM) | = PC-1403 | same ROM (own dump: all five parts identical), RAM from 8000 | [S:EDGAR-PUE-PC1403] [S:EDGAR-PUE-ARTROMVERS] [S:POCKETTOOLS-EN p.38] [HW:2026-11-28 PC-1403H] |
| EL-5500III | A31 | — | 72 KB system ROM | 6878 bytes | = PC-1403 | PC-1403 under the "Scientific Computer" name | [S:EL-5500III-OPERATION-MANUAL-EN p.217] [S:EDGAR-PUE-ARTROMVERS] |

- 31454 bytes is what MEM shows on a PC-1403 rebuilt with a 32 KB RAM [S:CT-1987-10 p.1]; it equals FB10 − 8030 − 2,
  the gap the ROM leaves between the BASIC start marker and the fixed variables when it finds 32 KB
  (see [PC-1403-Memory-Map.md](PC-1403-Memory-Map.md#ram-placement)).
- The PC-1403 user area: 6878 bytes in Sharp's manuals, Laue and Schulze [S:OM-1403-EN p.217] [S:LAUE-1403-SH p.110]
  [S:SCHULZE-1403-SPB p.203]; 6878 = FB10 − E030 − 2. Commonly misreported as 6863
  (Wikipedia [S:WIKIPEDIA-EN-SHARP-PC-1403]).
- The PC-1401's two ROM versions: Saretz's chapters in Fischel were written on the old model [S:FISCHEL-1401-SH p.44];
  his CALL addresses and the keyword-table address differ by version (keyword table 43566–44258 old, 43666–44358 new)
  [S:FISCHEL-1401-SH p.40]. The dump has the table at AA92 = 43666, so it is the new ROM [ROM:pc1401/bas-1401.rom@AA92].
  No old-ROM dump exists [R:report-pc140x].
- PC-1403 ROM versions: Schulze knows three external-ROM versions, 0223, 0229 and 0233, identified by the last byte of
  bank 4 or by `CALL &1FD0` then `PEEK &FC00` (1, 2, 3) [S:SCHULZE-1403-SPB p.178] [S:SCHULZE-1403-SPB p.205]. The
  routine at 1FD0 copies bank 09's byte 7FFF to FC00 and bank 0B's byte 7FFF to FC01 [ROM:pc1403/introm.bin@1FD0]. In the dump
  both bytes are 03, so it is version 3 (0233) [ROM:pc1403/extrom09.bin@7FFF] [ROM:pc1403/extrom0b.bin@7FFF].
- Schulze titles his book "PC-1403/04" and calls the factory 32 KB machine "1404" [S:SCHULZE-1403-SPB p.13]
  [S:SCHULZE-1403-SPB p.212]; the reprinted service-manual pages are also headed "PC-1403/04" [S:SCHULZE-1403-SPB p.277].
  Whether "1404" is the PC-1403H is not stated (unverified).
- Not this family in hardware terms: PC-1404G (24 KB ROM, 2 KB RAM, BASIC start 4000) [R:report-pc140x]
  [S:POCKETTOOLS-EN p.38]; PC-1430 (2 KB RAM, no calculator mode) [S:WIKIPEDIA-EN-SHARP-PC-1401]; PC-1425/1450/1460
  (see [../PC-14x5-1475/](../PC-14x5-1475/)). PocketTools also lists an "EL-5500-T" with BASIC start 4000
  [S:POCKETTOOLS-EN p.38]; the PC-1401 ROM has a code path for exactly that RAM size (see
  [PC-1401-Memory-Map.md](PC-1401-Memory-Map.md#ram-size-detection)).
- Sharper (1986) gives separate addresses for "PC-1421/22" [S:SHARPER-CLUBZEITSCHRIFT-02-1986 p.30]; a PC-1422 is
  not described anywhere else in the catalog (unverified).

## Chips

### PC-1403 / PC-1403H (Sharp service manual "PC-1403/04", reprinted by Schulze)

| IC | Part | Function | Source |
|---|---|---|---|
| IC1 | SC61860A31 (ESR-H CPU) | CPU, 8 KB mask ROM 0000–1FFF; drives the LCD backplates H1–H14 itself | [S:SCHULZE-1403-SPB p.275] [S:SCHULZE-1403-SPB p.277] |
| IC2 | LZ92K32 gate array | address decoder (A9–A15 → chip selects), key-strobe latch, 11-pin output latch, ROM bank latch, one input (IN1 = ACK) | [S:SCHULZE-1403-SPB p.277] |
| IC3 | SC43536LD ("DISP", SH-26) | LCD segment driver S1–S62 with its own display RAM | [S:SCHULZE-1403-SPB p.276] [S:SCHULZE-1403-SPB p.184] |
| IC4 | SC6976T-0223 (also -0229, -0233), 1 Mbit mask ROM | banked BASIC ROM; A14 = BNK1, A15 = BNK2 from the gate array | [S:SCHULZE-1403-SPB p.276] [S:SCHULZE-1403-SPB p.185] |
| IC5 | µPD4364G-15L or HM6264LF15, 8 KB SRAM | user/system RAM; selected by gate-array CS1 on the chip's high-active CE2 | [S:SCHULZE-1403-SPB p.276] [S:CT-1987-10 p.1] |
| — | "decoder", 32 KB version only | extra small IC next to the RAM in the 32 KB machine | [S:SCHULZE-1403-SPB p.222] |
| LCD | LF7259E, 1/4 duty | 24 × 5×7 dots plus status segments | [S:SCHULZE-1403-SPB p.276] |

The schematic shows the ROM's A16 pin (pin 9) tied to VGG, so only half of the 1 Mbit chip is reachable
[S:SCHULZE-1403-SPB p.276]. This matches four 16 KB banks (64 KB) [S:SCHULZE-1403-SPB p.282]. Schulze's text instead
speaks of "eight areas of 32 KB, four used" [S:SCHULZE-1403-SPB p.185] (open question).

Gate-array pins of interest [S:SCHULZE-1403-SPB p.277]:

| Pin | Signal | Dir | Function |
|---|---|---|---|
| 1 | IN1 | in | ACK from the 11-pin port; read as data bit 7 |
| 2 | OUT5 | out | "Japan/Export version selection"; latched from data bit 7 together with KO1–KO7 |
| 5–12 | A9–A15 | in | address decoder inputs |
| 16 | FO5 | in | memory enable (from CPU FO5) |
| 25–29, 32, 33 | KO1–KO7 | out | key strobes, latched from data bits 0–6 (P-channel open drain) |
| 34 | CS4N | out | display LSI enable |
| 36 | CS2N | out | system ROM enable |
| 37 | CS1 | out | RAM enable, active high |
| 38, 39 | BNK1, BNK2 | out | ROM A14, A15 (latched from data bits 0, 1) |
| 40 | BNK3 | — | latched from data bit 2, "not used" |
| 45–48 | EXT1–EXT4 | out | 11-pin outputs, latched from data bits 0–3 |
| 41–44 | SD, RS, RR, ER | — | serial-port pins, "not used" (Schulze wires them out as an RS-232 port [S:SCHULZE-1403-SPB p.221-222]) |

The service manual says FO1, FO2, FO4 and IB2 are tied between CPU and gate array only for static protection
[S:SCHULZE-1403-SPB p.277]. The ROM drives them as the serial port of the PC-1460 (the lines Schulze wires out):

| CPU line | Bit | Serial signal | Dir | Source |
|---|---|---|---|---|
| FO1 | FO b0 | ER | out | [ROM:pc1403/introm.bin@1436] [ROM:pc1403/extrom0a.bin@50D0] |
| FO2 | FO b1 | RR | out | [ROM:pc1403/introm.bin@1436] |
| FO4 | FO b3 | SD | out | [ROM:pc1403/extrom0a.bin@4875] |
| IB1 | IB b0 | CD | in | [ROM:pc1403/introm.bin@13FB] |
| IB2 | IB b1 | RS | out | [ROM:pc1403/introm.bin@1424] |
| IB3 | IB b2 | CS | in | [ROM:pc1403/introm.bin@13FB] |
| IB4 | IB b3 | RD | in | [ROM:pc1403/extrom0a.bin@47B1] |

Only LPRINT, LLIST and the printer probe reach this code from BASIC; details in
[../Shared/15-Pin-Serial.md](../Shared/15-Pin-Serial.md).

The PC-1403H RAM: a rebuild of the PC-1403 swaps the HM6264 for an HM62256 (32 KB). Because the 6264 is selected
on its high-active CS2 and the 62256 has only a low-active /CS, an inverter (HEF4049BT) is added; the two extra
address lines (A13, A14) come straight from the CPU [S:CT-1987-10 p.1-2]. Wikipedia says the same conversion
needs an inverter [S:WIKIPEDIA-EN-SHARP-PC-1403]. That the factory PC-1403H uses the same circuit is only implied
by Schulze's "decoder (32 KB version)" [S:SCHULZE-1403-SPB p.222] (unverified).

### PC-1401 / PC-1402 / PC-1421

| Part | Function | Source |
|---|---|---|
| SC61860A08 (1401 new ROM, 1402), A12 (1421) | CPU with 8 KB mask ROM | [S:EDGAR-PUE-ARTROMVERS] |
| SC613256 | 32 KB BASIC ROM at 8000–FFFF | [S:WIKIPEDIA-EN-SHARP-PC-1401] [R:report-pc140x] |
| 2 × HM6116 (2 KB each) | 4 KB RAM of the PC-1401 | [S:WIKIPEDIA-EN-SHARP-PC-1401] |
| SC43536 | LCD driver | [S:WIKIPEDIA-EN-SHARP-PC-1401] |

No service manual for the PC-1401 generation is in the catalog. The PC-1402's RAM chips are unknown.

## Clock

| Model | Crystal | Source |
|---|---|---|
| PC-1403 | 768 kHz; one CPU cycle = 3 crystal periods, so 256 000 cycles/s | [S:SCHULZE-1403-SPB p.179] [S:SCHULZE-1403-SPB p.275] [S:SCHULZE-1403-SPB p.277] |
| PC-1401, PC-1402 | 576 kHz | [S:WIKIPEDIA-EN-SHARP-PC-1401] [S:EDGAR-PUE-ARTROMVERS] |
| PC-1421 | 768 kHz | [S:WIKIPEDIA-EN-SHARP-PC-1401] |

No Sharp document for the PC-1401's 576 kHz is in the catalog.

## Power

| Item | Value | Source |
|---|---|---|
| Cells | 2 × CR-2032 lithium, 6.0 V, about 0.03 W | [S:OM-1403-EN p.217] [S:EL-5510-PC-1421-INSTRUCTION-MANUAL-EN p.208] [S:EL-5500II-PC-1401-INSTRUCTION-MANUAL-EN-OCR p.98] |
| Rails (PC-1403) | GND = battery + terminal; VGG negative (labelled −4…6 V); the logic runs between them | [S:SCHULZE-1403-SPB p.276-277] |
| Battery life | PC-1403: about 120 h (10 min compute + 50 min display per hour); PC-1401: about 300 h of `55555555.` on display | [S:OM-1403-EN p.217] [S:OM-1401-EN p.196] |
| Auto power off | about 11 minutes after the last key (PC-1403) | [S:LAUE-1403-SH p.110] |
| ALL RESET | button on the back; pressed together with a front key it keeps programs, alone it leads to `MEMORY ALL CLEAR O.K.?` | [S:LAUE-1403-SH p.108] |
| ON/OFF | the power switch is read by the CPU (PC-1403: IA7/IA8; PC-1401: IB1); the ROM powers down at once when it reads OFF (PC-1403 0F2A → 04C6), not "keeps running" as the source says; details on the Keyboard page | [S:SCHULZE-1403-SPB p.275] [ROM:pc1403/introm.bin@14A8] [ROM:pc1401/cpu-1401.rom@052D] |

## Buzzer

A bare piezo disc, glued to the inside of the back case and wired to the board by two leads (PC-1403H, case opened) [HW:2026-12-04 PC-1403H]. The case is part of what is heard, so the disc alone would sound different. The CPU drives it through Xout (control port b4–b6, [../CPU/SC61860-IO-and-Timers.md](../CPU/SC61860-IO-and-Timers.md)).

Heard and recorded with a phone microphone on a PC-1403H [HW:2026-12-04 PC-1403H]:

| What | Heard |
|---|---|
| `BEEP 3` | three tones of about 270 ms each, one every 410 ms or so (the time a tone is heard includes its ring-down) |
| `BEEP` spectrum | lines at 4, 8 and 12 kHz; 12 kHz the strongest, 2 to 6 dB above 4 kHz, 8 kHz about 20 dB below 12 kHz |
| CAL → RUN (the BASIC key from CAL) | two short, sharp clicks 70–90 ms apart: the printer probe's device select (code 0F, [ROM:pc1403/extrom09.bin@4A72]) holds Xout high for that long; broadband, 2.5 to 16 kHz |
| Back to CAL | silent |
| Leaving `MEMORY ALL CLEAR O.K.?` (ENTER after an ALL RESET) | a double click like the one leaving CAL; rarely heard, since an ALL RESET is rare |
| Click against `BEEP` | 11 to 17 dB lower in RMS over 10 ms, 5 to 11 dB lower at the peak |

The distance to the microphone and its response are unknown, so only the ratios count.

## Connectors

The 11-pin port is shared with the other families; its protocol is in [../Shared/11-Pin-Port.md](../Shared/11-Pin-Port.md).
PC-1403 wiring from the service-manual connector page (pin, name, internal signal, matched by drawing order)
[S:SCHULZE-1403-SPB p.274]:

| Pin | Name | Driven by / read on |
|---|---|---|
| 1 | MT2 | — |
| 2 | GND | GND |
| 3 | VGG | VGG |
| 4 | BUSY | CPU FO3 |
| 5 | Dout | gate array EXT3 |
| 6 | Xin | CPU Xin |
| 7 | Xout | CPU Xout |
| 8 | Din | gate array EXT4 |
| 9 | ACK | gate array IN1 |
| 10 | Dout2 | gate array EXT2 |
| 11 | Din2 | gate array EXT1 |

The pin states come back to the CPU on IB5–IB8 through transistors (CPU pin list: IB8 = Din, IB7 = Dout, IB6 = Dout2,
IB5 = Din2) [S:SCHULZE-1403-SPB p.274] [S:SCHULZE-1403-SPB p.277]. The ROM confirms part of the pairing: CE-126P
data go out on 3A00 b2 (EXT3, Dout, pin 5) and the printer's error line is read on IB b7 (IB8, Din, pin 8)
[ROM:pc1403/extrom09.bin@4A13]; the CE-140F nibbles go out on 3A00 b0–b3 and come back on IB b4–b7 in the same
order, so EXTn and IB(n+4) share a pin [ROM:pc1403/extrom0a.bin@6672] [ROM:pc1403/extrom0a.bin@6707]. Which of
EXT1/EXT2 is pin 11 or pin 10 is read off the drawing order (unverified). The PC-1403 also has unused serial-port pads (15-pin "SIO" on the PC-1460);
Schulze describes wiring them out [S:SCHULZE-1403-SPB p.218-222].

## What is banked

| Model | Banked | How | Source |
|---|---|---|---|
| PC-1401/1402/1421 | nothing | single 32 KB ROM at 8000–FFFF | [S:WIKIPEDIA-EN-SHARP-PC-1401] [S:OM-1401-EN p.196] |
| PC-1403/1403H | ROM at 4000–7FFF, 4 banks of 16 KB | write 08–0B to the latch at 3C00 (any address 3C00–3DFF) | [S:SCHULZE-1403-SPB p.186] [ROM:pc1403/introm.bin@1FD0] |

RAM and LCD RAM are never banked. Details in [PC-1403-Memory-Map.md](PC-1403-Memory-Map.md#rom-banks-4000-7fff).
