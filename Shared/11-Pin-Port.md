# The 11-pin peripheral port

Summary: The 11-pin peripheral port: pinout, per-model port bits, CE-126P and CE-140F protocols.
Scope: the 11-pin connector on the left side of the SC61860 pocket computers (PC-125x, PC-126x, PC-1350, PC-1360/1475/1280, PC-140x/1425/1460) and the protocols spoken over it by CE-125, CE-126P, CE-129P and CE-140F. The 15-pin serial port is in [15-Pin-Serial.md](15-Pin-Serial.md); peripheral hardware in [Peripherals.md](Peripherals.md); the CPU ports themselves in [../CPU/SC61860-IO-and-Timers.md](../CPU/SC61860-IO-and-Timers.md).
Sources: SM-1250, SM-1260, SM-1350, SM-1360, SM-1475, SHARP-1350-MLRM, GH-SHARPMANAGER, GH-SC61BOX, SM-CE126P, CE-126P-SERVICE-MANUAL-PARTIAL-12P, SM-CE129P, SM-CE140F, CE-140F-OPERATION-MANUAL-EN-DE-FR, CE-125-SERVICE-MANUAL, KAINKA-HW, SCHULZE-1403-SPB, PC14XX-INTERNALS, LEHMAYR-PC-1360-E-INTERFACES, EDGAR-PUE-HWCE126P, ROM:pc1250/bas-1250.rom, ROM:pc1350/cpu-1350.rom, ROM:pc1401/cpu-1401.rom, ROM:pc1403/introm.bin, ROM:pc1403/extrom09.bin, ROM:pc1403/extrom0a.bin, ROM:pc1360/B4-1360.rom, ROM:pc1360/B5-1360.rom
Status: cited; ROM-verified: the PC-1403 and PC-1360 device select, the PC-1403 CE-126P output and CE-140F byte layer and frames. Port lines of the other PC-14xx models and the PC-1350 printer protocol rest on books/web pages or inference; time-outs in seconds assume latching TEST flags (unverified).

Bit numbers are **0-based** (b0 = LSB). Sharp's service manuals name port lines 1-based: `IB8` = IB b7, `FO2` = FO b1.
Signal names are from the **computer's** side (DOUT = computer → device) unless a source is quoted otherwise; some
peripheral manuals name the same wires from their own side (CE-125: "Din" on the computer's DOUT wire).

## Pinout

Pin 1 is the top pin with the computer seen from the left side, display up [S:EDGAR-PUE-HWCE126P]. The order below
is the order of the connector in the PC-1360 service manual's test-jig drawing, which marks pin 1 [S:SM-1360 p.9]; the
PC-1250 and PC-1260 schematics list the connector in the same order [S:SM-1250 p.12] [S:SM-1260 p.12].

| Pin | Sharp name | Dir (computer) | Function | Source |
|---|---|---|---|---|
| 1 | MT out 2 (MT2) | in | CE-125 "sound of loading": tape signal fed to the computer's buzzer driver (via 100 kΩ on PC-1245/1251) | [S:CE-125-SERVICE-MANUAL p.8] [S:KAINKA-HW p.15] |
| 2 | GND | — | **positive** supply rail (Sharp's GND is +, VGG is −); +6 V w.r.t. pin 3 | [S:SM-1360 p.5, p.9] [S:CE-125-SERVICE-MANUAL p.9] [S:LEHMAYR-PC-1360-E-INTERFACES] |
| 3 | VGG | — | negative supply rail (0 V for external logic) | [S:SM-1360 p.5, p.9] |
| 4 | BUSY | out | handshake strobe from the computer | [S:SM-1260 p.12] [S:SM-1360 p.9] |
| 5 | DOUT | out (in on 136x/14xx) | serial data / device-select bits to the device; nibble bit 2 for CE-140F | [S:SM-1260 p.12] [S:SM-CE140F p.4] |
| 6 | XIN (MT in) | in | cassette input; read with `TEST 80` | [S:SM-1260 p.3, p.12] [S:LEHMAYR-PC-1360-E-INTERFACES] |
| 7 | XOUT (MT out 1) | out | cassette output, shared with the buzzer; driven by control-port b4–b6; high = "device select" phase on PC-1401 and later | [S:SM-1260 p.3, p.12] [S:SM-CE126P p.2] |
| 8 | DIN | in (out on 136x/14xx) | data from the device; on CE-126P/CE-129P this is the printer-error line; nibble bit 3 for CE-140F | [S:SM-1260 p.12] [S:SM-CE126P p.3] |
| 9 | ACK | in | handshake answer from the device; wired-OR between devices | [S:SM-1260 p.12] [S:SM-CE140F p.4] |
| 10 | SEL2 / IO2 | out (in/out) | PC-125x/126x: device select 2; later: IO2 = CE-140F nibble bit 1 | [S:SM-1250 p.6] [S:SM-1360 p.9] [S:SM-CE140F p.4] |
| 11 | SEL1 / IO1 | out (in/out) | PC-125x/126x: device select 1; later: IO1 = CE-140F nibble bit 0 | [S:SM-1250 p.6] [S:SM-1360 p.9] [S:SM-CE140F p.4] |

Kainka numbers the connector the other way round (his pin 11 = pin 1 here); his table matches this one once
reversed [S:KAINKA-HW p.15, p.88]. A compiled PC-14xx note lists pin 10 = IO1, pin 11 = IO2, but its own POKE example
drives pin 11 with bit 0 (IO1) [S:PC14XX-INTERNALS]; the Sharp jig drawing (10 = IO2, 11 = IO1) is followed here.

## Which CPU line drives each pin

| Pin | PC-1245/50/51, PC-1260/61/62 | PC-1401/02/21 | PC-1350/1450 | PC-1403/1425/1460 | PC-1360/1475/1280 |
|---|---|---|---|---|---|
| 4 BUSY | FO b0 (`FO1`) | FO b0 | FO b2 (`FO3`) | FO b2 (`FO3`) | gate array PO5 = 3800 b0 |
| 5 DOUT | FO b1 (`FO2`) | FO b1 | FO b1 | gate array EXT3 = 3A00 b2; read back on IB b6 | PO3 = 3A00 b2; read back IB b2 |
| 6 XIN | `TEST 80` | `TEST 80` | `TEST 80` | `TEST 80` | `TEST 80` |
| 7 XOUT | control port b4–b6 | same | same | same | same |
| 8 DIN | IB b7 (`IB8`) | IB b7 | IB b7 / b6 (conflict) | EXT4 = 3A00 b3 out; IB b7 in | PO4 = 3A00 b3 out; IB b3 in |
| 9 ACK | IB b6 (`IB7`) | IB b6 | IB b6 / b7 (conflict) | gate array IN1, read as 3C00 b7 [ROM:pc1403/introm.bin@0A68] | IB b4 (`IB5`) |
| 10 SEL2/IO2 | IB b5 (`IB6`), out | not connected | not connected | EXT2 = 3A00 b1; IB b5 | PO2 = 3A00 b1; IB b1 |
| 11 SEL1/IO1 | IB b4 (`IB5`), out | not connected | not connected | EXT1 = 3A00 b0; IB b4 | PO1 = 3A00 b0; IB b0 |

Sources per column:
- PC-125x/126x: CPU pin tables [S:SM-1250 p.5-7] [S:SM-1260 p.3-4]; schematics [S:SM-1250 p.12] [S:SM-1260 p.12];
  CE-125 interface text "FO1 (BUSY), IB7 (ACK), FO2, IB8, IB5 (SEL1), IB6 (SEL2)" [S:CE-125-SERVICE-MANUAL p.8].
  Kainka confirms PC-1245/51/60/62 use B5–B8, F1, F2 [S:KAINKA-HW p.88].
- PC-1401/02/21: Kainka only (no service manual in the corpus): F1, F2, B7, B8; B5/B6 not on the connector
  [S:KAINKA-HW p.87-88].
- PC-1350: BUSY on FO3, DOUT on FO2 [S:SM-1350 p.8] [S:SHARP-1350-MLRM p.72], ACK = IB b6, DIN = IB b7 (below); Kainka: pins 4/5 = F3/F2, pins 8/9 = B8/B7,
  pins 10/11 unused [S:KAINKA-HW p.88]. IB b0–b5 are taken by the serial port (see 15-Pin-Serial.md) [S:SM-1350 p.7].
  The MLRM warns that FO b0 must be written as 0 with `OUTF` [S:SHARP-1350-MLRM p.72].
- PC-1403/1425/1460: the PC-1460 service manual (reproduced by Schulze) gives FO3 = BUSY, IB8 = DIN, IB7 = DOUT input,
  IB6/IB5 = "DOUT2/DIN2" inputs, and an LZ92K32 gate array with outputs EXT1–EXT4 "to option unit" and input IN1
  "acknowledge" [S:SCHULZE-1403-SPB p.279] (low-resolution scan). On the PC-1403 `POKE &3A00,1/2/4/8` sets pins
  11/10/5/8 high [S:PC14XX-INTERNALS]. Kainka's table agrees (P1–P4 outputs plus B5–B8 inputs, F3 = BUSY) [S:KAINKA-HW p.88].
  The PC-1403 ROM uses exactly these lines: BUSY = FO b2, XOUT = 5F b4, DOUT = 3A00 b2, DIN in = IB b7
  [ROM:pc1403/extrom09.bin@4A82], ACK = 3C00 b7 [ROM:pc1403/introm.bin@0A68], CE-140F nibbles out on 3A00 b0–b3 and
  in on IB b4–b7 [ROM:pc1403/extrom0a.bin@6672] [ROM:pc1403/extrom0a.bin@6707].
- PC-1360/1475/1280: LS82K34 gate array outputs PO1–PO5 (P-channel open drain) and CPU inputs IB1–IB5
  [S:SM-1360 p.5-6] [S:SM-1475 p.4-5]; latches "PORT U" at 3800 and "PORT L" at 3A00 [S:SM-1360 p.3]; bit
  mapping 3A00 D0–D3 → PO1–PO4 and 3800 D0–D3 → PO5–PO8 [S:SM-1475 p.2]. Lehmayr's PC-1360 page agrees for 3A00
  and for IB b3/b4 = pins 8/9 [S:LEHMAYR-PC-1360-E-INTERFACES]. Both latches are write-only
  [S:LEHMAYR-PC-1360-E-INTERFACES]; 3800 b1–b3 belong to the serial port (ER, RR, RS).

### ACK and DIN on the older models

Two kinds of Sharp document disagree about IB b6/b7:

| Claim | Sources |
|---|---|
| IB8 (b7) = ACK, IB7 (b6) = Din | CPU pin tables [S:SM-1250 p.6] [S:SM-1260 p.3] [S:SM-1350 p.7]; MLRM: IB7 "Error", IB8 "Data Acknowledge" [S:SHARP-1350-MLRM p.72] |
| IB8 (b7) = data from device, IB7 (b6) = ACK | schematics [S:SM-1250 p.12] [S:SM-1260 p.12]; CE-125 text [S:CE-125-SERVICE-MANUAL p.8]; [R:report-cpu] |

The ROMs side with the schematics: the PC-1250 BASIC ROM and the PC-1401 and PC-1350 CPU ROMs contain a pair of
routines that poll IB b6 twice with a `WAIT` between and return C=1/C=0 — the shape of an ACK-high / ACK-low wait —
while IB b7 is read only once per call [ROM:pc1250/bas-1250.rom@7D0C] [ROM:pc1250/bas-1250.rom@7CDF]
[ROM:pc1401/cpu-1401.rom@0B6A] [ROM:pc1350/cpu-1350.rom@0A73]. This page therefore uses ACK = IB b6, DIN = IB b7
for PC-125x/126x/1401. On the PC-1350 the ROM settles it: its device select waits for ACK on IB b6 after XOUT and after each bit
of the code, and tests DIN on IB b7 after the byte [ROM:pc1350/bas-1350.rom@A3E8] [ROM:pc1350/cpu-1350.rom@0A73], against the
pin table and the MLRM. For the PC-125x/126x see Open Questions.

## Electrical notes

| Item | Value | Source |
|---|---|---|
| Logic levels | CMOS, between the two supply pins; high = near pin 2 | [S:SHARP-1350-MLRM p.66] (serial port, same chip) |
| SEL1/SEL2 outputs (PC-125x/126x) | P-channel open drain | [S:SM-1250 p.6] [S:SM-1260 p.3] |
| PO1–PO5 (PC-1360/1475) | P-channel open drain (drive high only); same pins read back on IB | [S:SM-1360 p.6] [S:SM-1475 p.5] |
| CE-140F inputs | XOUT and BUSY pulled to its GND with 220 kΩ; outputs driven high by PNP transistors, diodes in the data lines | [S:SM-CE140F p.3, p.5] |
| CE-140F DIN guard | CE-140F cuts the pass-through DIN line (PA4 "DIN CUT") while its CPU runs | [S:SM-CE140F p.3, p.5] |
| CE-129P supply | VDD −4…−6 V w.r.t. its GND (i.e. the computer's pin 3 is negative) | [S:SM-CE129P p.3] |
| Zener | PC-1245/1251 have a 6.2 V zener across the supply pins; other models do not | [S:KAINKA-HW p.15] |
| Power sharing | the computer battery can feed small devices through pins 2/3, or be fed from outside | [S:KAINKA-HW p.15] |
| Pitch | 2.5 mm | [S:KAINKA-HW p.15] |

ACK is wired-OR: a high from any attached device pulls the computer's ACK high [S:SM-CE140F p.4].

## Protocol 1: SEL1/SEL2 select (PC-1245/1250/1251, PC-126x)

Used with CE-125 and CE-126P on hosts that have SEL lines [S:SM-CE126P p.2] [S:CE-125-SERVICE-MANUAL p.9].

**Device select** (SEL lines decoded by the device):

| SEL1 | SEL2 | Action (CE-126P) | CE-125 output |
|---|---|---|---|
| L | L | none | — |
| L | H | select printer (PCU) | PCU |
| H | L | tape remote ON | OP1 (remote) |
| H | H | ACL (printer clear) | OP3 (ACL) |

[S:SM-CE126P p.2] [S:CE-125-SERVICE-MANUAL p.9]. The CE-125 forces ACK low externally whenever SEL2 is low, so the
computer sees no ACK unless the printer is selected [S:CE-125-SERVICE-MANUAL p.9]. Remote OFF is SEL1 low again: the PC-1250 ROM
switches on with SEL1 = H, SEL2 = L and off with both low [ROM:pc1250/bas-1250.rom@7EF8] [ROM:pc1250/bas-1250.rom@7F0B].

Timing drawn for the device-select phase: SEL2 high; SEL1 pulses high 1.6 ms, low 22 ms, high 1.5 ms (each SEL1+SEL2
pulse = ACL); BUSY rises about 30 ms after the first pulse and ACK answers ("PCU select")
[S:CE-126P-SERVICE-MANUAL-PARTIAL-12P p.2]. The PC-1250 ROM sends two pulses of 1.4 ms with about 3 to 6 ms between them, so the 22 ms do not come
from it [ROM:pc1250/bas-1250.rom@7E21].

**Data transfer** (SEL1 = L, SEL2 = H, bit-serial):

1. Computer puts a bit on DOUT and raises BUSY.
2. Device sees BUSY, reads DOUT, raises ACK.
3. Computer drops BUSY; device drops ACK. Repeat 8 times per byte.

[S:SM-CE126P p.2] [S:CE-125-SERVICE-MANUAL p.9]. The chart marks 500 µs and 480 µs intervals in the BUSY/ACK cycle
[S:CE-126P-SERVICE-MANUAL-PARTIAL-12P p.2]. A print line is 24 characters = 192 BUSY pulses, followed by the print
command code 0D [S:SM-CE126P p.2] [S:CE-125-SERVICE-MANUAL p.9]. Bytes go LSB first [ROM:pc1250/bas-1250.rom@7C7D].

**Lines in the PC-1250 ROM**: BUSY = FO b0, DOUT = FO b1; SEL1, SEL2, ACK, DIN = IB b4, b5, b6, b7. DIN low = printer busy, the computer then waits without limit;
high = error, given up after 3 s [ROM:pc1250/bas-1250.rom@7C7D].

**A serial device on the same port** (`SETCOM`, PC-1250/1251/1255) is called with a command byte. The device is unknown:

1. SEL2 high; SEL1, BUSY, DOUT low. ACK must be low; tried for 1.4 s, else ERROR 8.
2. SEL1 high for 1.4 ms, then SEL1 low and SEL2 low; both stay low from now on. The CE-125 holds ACK low in this state and cannot answer.
3. The command byte, LSB first: DOUT, wait for ACK low, BUSY high, wait for ACK high (0.1 s), BUSY low.
4. DIN must be low, ACK low again. Data follow in either direction; 0D ends a text.

[ROM:pc1250/bas-1250.rom@7E5B]. The commands: [PC-1250-ROM.md](../PC-125x-126x/PC-1250-ROM.md).

## Timer ticks used below

The PC-1403 ROM times the 11-pin port with the two TEST counters (see
[../CPU/SC61860-IO-and-Timers.md](../CPU/SC61860-IO-and-Timers.md)): a **tick** is one `TEST 02` (2 ms) or one
`TEST 01` (512 ms) event that a polling loop counts. The basic delay waits for three `TEST 02` ticks
[ROM:pc1403/introm.bin@0AB1]; time-outs count `TEST 01` ticks. Each flag is set once per period and cleared when
tested [HW:2026-11-30 PC-1403H], so times in seconds below are tick counts times the period. Delays given in µs/ms without ticks are instruction-cycle loops, as the
ROM disassembly times them.

## Protocol 2: XOUT device select, bit-serial (PC-1401/EL-5500 and later, CE-126P/CE-129P)

The PC-1401 and EL-5500 have no SEL lines; the device is chosen by a byte sent while XOUT is high
[S:SM-CE126P p.2] [S:SM-CE129P p.2-3]. The CE-140F service manual describes the same select phase as generic to all
devices on the bus, with DOUT also held high so a device can tell it from a beep or tape tone on XOUT; XOUT and DOUT
are held for more than 40 ms, every device that sees XOUT raises ACK, the byte goes LSB first with a BUSY/ACK
handshake per bit, and after XOUT drops the addressed device answers with an ACK pulse within 5 ms
[S:SM-CE140F p.4] [S:SM-CE126P p.2]. The PC-1403 ROM does it as follows.

### Device select in the PC-1403 ROM

Three routines share the sequence: DEV_SELECT (bank 09, codes 0F and 20) [ROM:pc1403/extrom09.bin@4A82], DEV_SELCORE
(bank 0A, codes 10 and 00) [ROM:pc1403/extrom0a.bin@6312] and FDD_SELECT (bank 0A, codes 41 and 45)
[ROM:pc1403/extrom0a.bin@658E].

| Step | Computer | Wait / time-out |
|---|---|---|
| 1 | BUSY, XOUT and 3A00 b0–b3 (IO1, IO2, DOUT, DIN) low | 9 `TEST 02` ticks (16–18 ms) |
| 2 | XOUT (5F b4) high and DOUT (3A00 b2) high | hold 21 `TEST 02` ticks (40–42 ms) |
| 3 | poll ACK (3C00 b7) for high | 6 polls, 3 `TEST 02` ticks apart (about 30–36 ms); none: no device |
| 4 | per bit, LSB first: DOUT := bit | then 3 `TEST 02` ticks (4–6 ms); FDD_SELECT: a 6.0 ms loop |
| 5 | wait for ACK high (device ready) | 6 `TEST 01` ticks (2.6–3.1 s) |
| 6 | BUSY (FO b2) high; wait for ACK low (bit taken) | 6 `TEST 01` ticks |
| 7 | about 27 µs, BUSY low; next bit from step 4 | — |
| 8 | after 8 bits: DOUT low; DIN (IB b7) must be low, else error | — |
| 9 | XOUT low; the answer phase depends on the routine (next table) | — |

[ROM:pc1403/extrom09.bin@4A82] [ROM:pc1403/extrom0a.bin@6312] [ROM:pc1403/extrom0a.bin@658E]. So the bit goes on DOUT
**before** the computer waits for ACK high, not after. ACK is read twice a few cycles apart for each test
[ROM:pc1403/introm.bin@0A68] [ROM:pc1403/introm.bin@0A79].

| Routine | After XOUT drops | Failure |
|---|---|---|
| DEV_SELECT, answer required (FF94 b0 = 1: code 0F) | ACK must rise within 200 polls (about 38 ms) | ERROR 8 |
| DEV_SELECT, no answer (code 20) | pause 15 `TEST 02` ticks (28–30 ms) | ERROR 8 (steps 3–8) |
| DEV_SELCORE (codes 10, 00) | 3A00 b0–b3 low, pause 15 `TEST 02` ticks; no answer awaited | never reported |
| FDD_SELECT (codes 41, 45) | after 2.0 ms ACK must rise within about 5 ms, then fall within about 20 ms; code 45 waits for the fall without limit | ERROR 8; FF94 b6 := 1 when nothing answers |

[ROM:pc1403/extrom09.bin@4B1E] [ROM:pc1403/extrom0a.bin@63AE] [ROM:pc1403/extrom0a.bin@6634]. DEV_SELCORE sets FF12 b0
first, so its ERROR 8 tail is dead code [ROM:pc1403/extrom0a.bin@6377].

**Select codes** sent by the PC-1403 ROM:

| Code | Sent by | Use (as far as the ROM shows) |
|---|---|---|
| 0F | printer init, answer required [ROM:pc1403/extrom09.bin@4A72] | presence test before the printer select; no answer = no printer |
| 20 | printer init and before every print line [ROM:pc1403/extrom09.bin@4A7B] | printer select; CE-126P data bytes follow |
| 10 | before every tape write (leader) and tape read search [ROM:pc1403/extrom0a.bin@6306] [ROM:pc1403/extrom0a.bin@5BF0] [ROM:pc1403/extrom0a.bin@5C17] | cassette remote on: the CE-126P's relay clicks [HW:2026-12-04 CE-126P] |
| 00 | after a tape operation, on BRK [ROM:pc1403/extrom0a.bin@630A] [ROM:pc1403/introm.bin@0A96] [ROM:pc1403/introm.bin@130C] | deselect, remote off: the CE-126P's relay lets go at the end of the operation [HW:2026-12-04 CE-126P] |
| 41 | every CE-140F frame [ROM:pc1403/extrom0a.bin@658E] | CE-140F; a command byte follows (protocol 3) |
| 45 | alone, at the end of the cold start, by MEM_PACK_OFF and on the power-off path [ROM:pc1403/extrom0a.bin@7C5D] [ROM:pc1403/introm.bin@1D6A] | CE-140F, no command or answer frame; meaning unknown |

A working CE-126P/CE-140F replacement tested on a PC-1401 and a PC-1403 answers 0F, 10, 41 and 45, treats 10 as the
cassette and 41 as the disk drive, and reads each select bit as ACK = H, wait for BUSY = H, read DOUT, ACK = L, wait
for BUSY = L [S:GH-SHARPMANAGER] (`Arduino/Arduino.ino` 59-66, `Arduino/Sharp.ino` 47-62). What the CE-126P does with
0F, 10 and 00, and the CE-140F with 45, is not in the ROM; see Open Questions.

### Device select in the PC-1360 ROM

The PC-1360 prints and selects with the same scheme as the PC-1403: XOUT and DOUT high for 21 `TEST 02` ticks (40–42 ms),
ACK must answer, the code goes LSB first with the BUSY/ACK handshake, then XOUT drops [ROM:pc1360/B4-1360.rom@46B7]
[ROM:pc1360/B4-1360.rom@4752]. Codes: 0F (answer required) and 20 for the printer [ROM:pc1360/B4-1360.rom@4687]
[ROM:pc1360/B4-1360.rom@4694], 10 and 00 for the tape [ROM:pc1360/B4-1360.rom@46A2] [ROM:pc1360/B4-1360.rom@46AB], 41 and
45 for the CE-140F [ROM:pc1360/B5-1360.rom@4150]. A routine for code 30 exists but nothing calls it
[ROM:pc1360/B4-1360.rom@4690]. Data bytes follow with XOUT low, LSB first [ROM:pc1360/B4-1360.rom@462C].

### Device select in the PC-1401 ROM

One routine, DEV_SELECT at A875 in the BASIC ROM, with the code in A; the entries load it
[ROM:pc1401/bas-1401.rom@A852] [ROM:pc1401/bas-1401.rom@A875]. BUSY is FO b0, DOUT FO b1, ACK IB b6, DIN IB b7
(pin table above).

| Step | Computer | Wait / time-out |
|---|---|---|
| 1 | BUSY, DOUT, the IA and IB outputs low (CPU ROM 0B38), then 46B8 := code | `WAIT 4`, then 3 × 3 `TEST 02` ticks |
| 2 | XOUT high (5F b4–b6 = 001); **DOUT stays low** | `WAIT 2` |
| 3 | poll ACK for high (CPU ROM 0B6A: two reads) | 6 polls, 3 `TEST 02` ticks apart; none: failure |
| 4 | per bit, LSB first: DOUT := bit | — |
| 5 | wait for ACK high; while DIN is low without limit, with DIN high 6 `TEST 01` ticks | failure |
| 6 | BUSY high; wait for ACK low (CPU ROM 0B7A) | 6 `TEST 01` ticks, else failure |
| 7 | `WAIT 1`, BUSY low; next bit from step 4 | — |
| 8 | after 8 bits: DIN must be low | else failure |
| 9 | XOUT low; return. No answer phase | — |

[ROM:pc1401/bas-1401.rom@A875] [ROM:pc1401/bas-1401.rom@A89F] [ROM:pc1401/bas-1401.rom@A8EB]
[ROM:pc1401/cpu-1401.rom@0B6A] [ROM:pc1401/cpu-1401.rom@0B7A]. A failure with 46D7 b0 set (the remote entries) is
ignored; otherwise the routine unwinds its caller with an error (A829) [ROM:pc1401/bas-1401.rom@A8C0]. Unlike the
PC-1403, DOUT is not raised with XOUT, so a device that answers the PC-1401 starts the select on XOUT alone; a CE-126P
does, emulated, LPRINT, LLIST, CSAVE and CLOAD then work [EMU:c1401-printer].

| Code | Entry | Sent by |
|---|---|---|
| 0F | A852 (vector 804B) | printer init: the presence test, then select 20 and the data byte 0F, then 46BD b2 := 1; a failure means no printer, quietly [ROM:pc1401/bas-1401.rom@A90E] [ROM:pc1401/bas-1401.rom@A91D] |
| 20 | A85A (vector 8045) | before every print line, as on the PC-1403 [ROM:pc1401/bas-1401.rom@A952] |
| 30 | A856 (vector 8048) | no caller in the ROM; the vector only |
| 10 | A863 REMOTE_ON (vector 803F) | before tape writes and reads (A03D, A1D5, A1FD, A451, A73E, A7B8); failures ignored |
| 00 | A867 REMOTE_OFF (vector 8042) | after a tape operation (9D93) and from the CPU ROM's BRK and error paths (0B30, 0B96); failures ignored |

The data bytes (LPRINT_BYTE A7FA) and the print line (A944: select 20, 24 characters, 0D, 0E) follow the PC-1403's
below; the conversion: 30 → F0, 4F → 30, 60 → 20, FA and FD → 00, FB → 19, FC → 18
[ROM:pc1401/bas-1401.rom@A7FA] [ROM:pc1401/bas-1401.rom@A944].

### CE-126P print data (PC-1403 ROM)

One data byte, LPRINT_BYTE [ROM:pc1403/extrom09.bin@4A13]: XOUT low, 8 bits LSB first, per bit:

1. DOUT := bit;
2. wait for ACK low (printer ready). While DIN is low (printer busy) there is no time-out and no BRK test; with DIN
   high (printer error) 6 `TEST 01` ticks, then ERROR 8;
3. BUSY high; wait for ACK high (bit taken), 6 `TEST 01` ticks, else ERROR 8;
4. BUSY low.

After the 8th bit DIN must be low, else ERROR 8. The data handshake has ACK low at rest, the opposite of the select
phase. The CE-126P and Sharp's description agree: device reads DOUT on BUSY high and raises ACK, drops it after BUSY
falls [S:SM-CE126P p.2] [S:SM-CE129P p.2] [S:GH-SHARPMANAGER] (`Arduino/Sharp.ino` 69-88).

**Print line** [ROM:pc1403/extrom09.bin@4C63]: select 20, 3 `TEST 02` ticks, 24 character codes (internal RAM
10–27, converted as below), then **0D** (print the line) and **0E** (meaning not known). **Printer init**
[ROM:pc1403/extrom09.bin@4B43]: select 0F (answer required), 6 ticks, select 20, 3 ticks, data byte **0F** (meaning
not known), then FF57 b2 := 1 (printer ready). Without an answer to 0F, FF57 b2 stays 0 and no error is shown; LLIST,
LPRINT in a direct command and LFILES call the init first.

**Character conversion** [ROM:pc1403/extrom09.bin@4C7E] [ROM:pc1403/extrom09.bin@4B72]: (what the printer prints for each code it receives: [CE-126P.md](CE-126P.md#character-set))

| PC-1403 code | Sent |
|---|---|
| 00–1F, 7F, 80–9F, E0–EF, F9, FD–FF | 20 (blank) |
| 30 (digit 0) | F0 |
| 4F (letter O) | 30 |
| 5C | 0B; 5C in Japanese printer mode (FF16 b7) |
| 7E | 7E; 9F in Japanese printer mode |
| A0–DF, F0–F4 | unchanged in Japanese printer mode, else 20 |
| FA / FB / FC | 00 / 19 / 18 |
| others (20–7D, F5–F8) | unchanged |

**DIN as error line**: the CE-126P and CE-129P drive DIN high on a printer error, low when normal
[S:SM-CE126P p.3] [S:SM-CE129P p.3]. The PC-1350 manual calls the same input "Error" [S:SHARP-1350-MLRM p.72].

Which hosts use protocol 2 with the CE-126P: PC-1401/EL-5500 per Sharp [S:SM-CE126P p.2]; the CE-129P lists EL-5500,
PC-1401/1402, PC-1421, PC-1430 [S:SM-CE129P p.1]; the PC-1403 ROM above. The PC-1350 uses it too: its ROM sends the
code with 5F b4 (XOUT) set [ROM:pc1350/bas-1350.rom@A3E8], without the PC-1403's answer phase. The PC-1460
uses the PC-1403's code [ROM:pc1460/extrom01.bin@4A13]. For the PC-1360/1475 it is still an inference (unverified).

## Protocol 3: CE-140F nibble transfer

After device select 41 the CE-140F moves bytes as two 4-bit nibbles on DIN, DOUT, IO2, IO1, with XOUT low
[S:SM-CE140F p.4]. The disk drive needs a host with IO1/IO2 lines: PC-1360, PC-1403, PC-1425, PC-1460
[S:CE-140F-OPERATION-MANUAL-EN-DE-FR p.5]. Low nibble first:

| Line | Bit (1st / 2nd nibble) | PC-1403 out | PC-1403 in |
|---|---|---|---|
| DIN (pin 8) | 3 / 7 | 3A00 b3 | IB b7 |
| DOUT (pin 5) | 2 / 6 | 3A00 b2 | IB b6 |
| IO2 (pin 10) | 1 / 5 | 3A00 b1 | IB b5 |
| IO1 (pin 11) | 0 / 4 | 3A00 b0 | IB b4 |

[S:SM-CE140F p.4] [ROM:pc1403/extrom0a.bin@6676] [ROM:pc1403/extrom0a.bin@6740]. On the drive side XOUT is PA7,
BUSY PA6, ACK PA5; nibble outputs PB0–PB3 (IO1, IO2, DOUT, DIN), inputs PD1–PD4 [S:SM-CE140F p.5].

**Computer → drive**, FDD_SENDBYTE [ROM:pc1403/extrom0a.bin@6672]:

| Step | Computer | Wait for | Time-out |
|---|---|---|---|
| 1 | low nibble on the lines; ACK must already be low | — | else ERROR 8 at once |
| 2 | BUSY high | ACK high | 20 `TEST 01` ticks (9.7–10.2 s) |
| 3 | BUSY low, high nibble on the lines | ACK low | 6 ticks (2.6–3.1 s) |
| 4 | BUSY high | ACK high | 6 ticks |
| 5 | BUSY low, lines low | ACK low | none; only ON/BRK ends it |

**Drive → computer**, FDD_RECVBYTE [ROM:pc1403/extrom0a.bin@6707]: IB b4–b7 made inputs, BUSY low; per nibble
(low first): wait for ACK high (first nibble 20 `TEST 01` ticks, second 5), read IB b4–b7, BUSY high, wait for ACK
low (5 ticks, about 2.0–2.6 s), BUSY low. ON/BRK is tested once per byte. Both directions follow the service
manual's timing chart (BUSY rises after the computer reads, where the prose says "low"); the computer does not
check the drive's >10 ms ACK-low lead-in [S:SM-CE140F p.4]. A drive emulation that holds ACK low only about 10 µs
works on a PC-1403 [S:GH-SHARPMANAGER] (`Arduino/Sharp.ino` 94-188).

**Status byte** [ROM:pc1403/extrom0a.bin@6717] [ROM:pc1403/extrom0a.bin@67C8]:

| Status | Meaning in the ROM |
|---|---|
| 00 | OK |
| 01–0F | accepted and passed to the caller (EOF: end of file; COPY: ERROR 8) |
| FF | error: ERROR 1 (COPY: "change disk", see below) |
| 10–FE | ERROR 8 |

**Checksum** (8-bit sum, mod 256):
- Computer → drive: a frame after select 41 is the command byte, its parameters and the sum of all of them (the
  select code is not included); the drive answers one status byte [ROM:pc1403/extrom0a.bin@6669]
  [ROM:pc1403/extrom0a.bin@67C8].
- Drive → computer: the status byte starts a new sum; data bytes follow and then a checksum of the status plus the
  data. A wrong sum is ERROR 8 [ROM:pc1403/extrom0a.bin@6797]. A bare answer is the status byte alone.
- Data frames that follow a status without a new select (PRINT#, SAVE, SAVE M, SAVE ,A) are summed starting from
  that status (normally 00). In a multi-block reply (command 0F) the first block's sum includes the status, the
  later ones start at 0.

Frames carry no length field: the drive must know each command's parameters. (The GH-SHARPMANAGER emulation instead
ends a frame after 50 ms of BUSY low.)

### CE-140F frames (command level)

From the PC-1403 ROM, bank 0A. Every frame is select 41, command, parameters, checksum; the drive answers a status
byte, followed by the reply data and its checksum where the "Received" column lists any. **Name** = 14 bytes
`X:NNNNNNNN.EEE`, drive letter X or Y (upper case), name and extension space-padded, `*`/`?` allowed only where
noted [ROM:pc1403/extrom0a.bin@7EA6] [ROM:pc1403/extrom0a.bin@7EE8]. Multi-byte numbers are low byte first.

| Cmd | BASIC use | Sent after the command | Received after the status | ROM (bank 0A) |
|---|---|---|---|---|
| 03 | OPEN | name, mode (01 INPUT, 02 OUTPUT, 03 APPEND), file 02–07 | — | 7B12 |
| 04 | CLOSE #n; CLOSE, RUN, END | n (02–07) or FF (all) | — | 7C35, 7C67 |
| 05 | FILES, LFILES: count | name (wildcards) | count, sum | 77F1 |
| 06 / 07 | next / previous directory entry | — | 15 bytes, sum | 79B4 / 79B0 |
| 08, then 09 | INIT | 08: drive 01 (X) / 02 (Y); 09: nothing (second frame) | — | 7DB1 |
| 0A | KILL | name (no wildcards) | — | 7D7A |
| 0B | NAME | old name, new name | — | 7C8C |
| 0C | SET | name (wildcards), 00 01 (P) or FF FE (blank) | — | 7D15 |
| 0D | COPY | source name, destination name | — (see below) | 7A05 |
| 0E | open for LOAD, MERGE, CHAIN, LOAD M | name | type (20/21), size (3), sum | 6EA4, 7524 |
| 0F | read the rest of a binary file | 00 (LOAD, MERGE) / 01 (CHAIN, LOAD M) | size − 16 bytes in blocks of 256 counted from the start of this reply (file offset 16), each + sum; closing status | 7026, 75D9 |
| 10 | create for SAVE, SAVE M | name, 20 | — | 72EF, 76CF |
| 11 | binary size | 00 (SAVE) / 01 (SAVE M), size (3) = data + 16 | — ; then data frames | 7350, 76E7 |
| 12 | read one text line (LOAD of an ASCII file) | 01 | text to CR or 1A, sum, status; the ROM drops an LF but reads the sum right after CR, so no LF may follow CR in the same reply | 6F41 |
| 13 / 14 | INPUT# string / number | file 02–07 | item text, 00, sum, status | 6DF6 |
| 15 | PRINT# item or line end | file 02–07 | — ; then a data frame | 6897, 69C4, 6AD0 |
| 16 | SAVE ,A: one line | 01 | — ; then a data frame | 7490 |
| 17 | read one byte (first byte, header bytes 1–15) | 01 | byte, sum | 6EF5, 723B |
| 1A | EOF | file | — (status 00 → 0, 01–0F → 1) | 7E05 |
| 1B | LOF | file | size (3), sum | 7E6B |
| 1C | LOC | file | 2 bytes, sum | 7E2F |
| 1D | DSKF | drive 01 / 02 | free bytes (3), sum | 7E63 |
| 1F / 20 | INPUT# string / number array `A(*)` | file | per element: text, 00, sum, status | 6CF2 |

Details [ROM:pc1403/extrom0a.bin@79B4] [ROM:pc1403/extrom0a.bin@7A05] [ROM:pc1403/extrom0a.bin@6E97]
[ROM:pc1403/extrom0a.bin@729B] [ROM:pc1403/extrom0a.bin@7633] [ROM:pc1403/extrom0a.bin@67FA]
[ROM:pc1403/extrom0a.bin@6B78]:
- **Directory entry** (06/07): 2 bytes skipped (the drive, "X:"? unverified), 12 bytes `NNNNNNNN.EEE`, attribute
  (b0 = protected, shown "P"; b1 shown "I", meaning unknown).
- **LOAD**: 0E; then 17 for the first byte: FF = binary (15 more 17 frames for header bytes 1–15, then 0F), else
  ASCII (12 frames until 1A). **Binary header**, 16 bytes: FF, 20, 00, 00, type (21 SAVE, 10 SAVE M), length (3),
  start (2), 00, entry (2), 00, 00, 0F; SAVE fills bytes 5–14 with 00. LOAD accepts header byte 1 in 20–27.
  The PC-1360 writes the same header with byte 1 = 30; its LOAD takes 30–37 and stops 20–27, 38 and 40 with ERROR 9,
  so a binary disk file loads only on the family that wrote it [EMU:Calc-U-1403 PC-1360 v5]. Its `SAVE ,A` and `PRINT#` text files have the
  PC-1403's form (CR LF, `SAVE ,A` ends in 1A) [EMU:Calc-U-1403 PC-1360 v5].
- **SAVE / SAVE M**: 10, 11, then without new selects the header and the data in frames of 256 bytes (the first:
  header + 240), each closed by its sum and answered by a status. **SAVE ,A**: 10, then per line a 16 frame and a
  data frame with the text and CR LF (the last one holds the single byte 1A), sum, status.
- **PRINT#**: per item a 15 frame, then a data frame: the text, 00, sum, status; a line end is a second 15 frame with
  the data 0D 0A 00. An array `A(*)` goes in one data frame, each element followed by CR LF.
- **End of a data file**: the PC sends no 1A for `PRINT#` or CLOSE; the CE-140F ends every file opened FOR OUTPUT
  or APPEND with one 1A when it is closed, an empty file too (the 1A alone); APPEND writes in place of that 1A, so
  the file keeps one. Files a CE-140F wrote with `PRINT #2,"AB"`, `PRINT #2,A(*)` and APPEND end so and are one
  byte longer than the data sent [HW:2007-08-15 CE-140F] [EMU:Calc-U-1403 PC-1403H].
- **INPUT# items**: the drive splits the text, by the rules of the PC-1600's own `INPUT#`. Leading spaces are skipped. A
  string ends at `,`, CR LF, CR or LF and keeps its trailing spaces; a number ends at a space too, and its spaces and
  the `,` or line end behind them are one delimiter. A string that starts with `"` runs to the next `"`; text behind
  that is the next item (`"IJ"KL,MN` gives 3 items); a `"` inside a string is text (`OP"QR`). `,,` gives an empty item.
  A line of 100 characters gives items of 80 and 20. The drive's manual differs on text after a `"` (it is ignored
  there [S:CE-140F-OPERATION-MANUAL-EN-DE-FR p.23]). Read from item counts and lengths of ten probe files, the same for
  files written by a CE-140F and by a CE-1600F [HW:2026-12-18 PC-1403H, CE-140F] [EMU:Calc-U-1403 PC-1403H].
- **EOF and LOF**: LOF counts the closing 1A (1 for an empty file). EOF is 1 after the last item, but 0 after OPEN of
  an empty file: INPUT# then gives one empty item, and EOF is 1. A PC-1600 with a CE-1600F has EOF 1 at once
  [HW:2026-12-18 PC-1403H, CE-140F] [HW:2026-12-18 PC-1600, CE-1600F].
- **INPUT# `A(*)`**: after each element the computer sends FF (another element) or 00 (stop), outside any checksum.
- **COPY**: same drive letter: one status ends it. Different letters (two disks in one drive): status FF asks for
  the other disk; the PC shows "INSERT DISK INTO d:", waits for ENTER or Y, sends the single byte FF (no select, no
  sum) and reads one status: 00 done, FF change again, 01–0F ERROR 8. A BRK at the prompt leaves the drive waiting.
- **Select 45 alone** (cold start, MEM_PACK_OFF, power-off): no command, no status; errors ignored [ROM:pc1403/extrom0a.bin@7C5D].
- Suspected ROM bug: an ASCII file whose first byte is CR or 1A makes LOAD wait for a sum and status that frame 17
  does not send [ROM:pc1403/extrom0a.bin@6F34] (unverified on hardware).

The on-disk format is the CE-1600F's: the PC-1600's 64 KB floppy layout, media ID F2H (boot sector, two FAT copies,
48 directory entries in sectors 3–5, data from sector 6; PC-1600-Ref `Storage/PC-1600-Filesystem.md` §5). The CE-140F's
published figures match it: 16 tracks × 8 sectors × 512 bytes per side, 62 464 bytes in 122 units of 512, 48 files
per side [S:CE-140F-OPERATION-MANUAL-EN-DE-FR p.37] [S:CE-140F-OPERATION-MANUAL-EN-DE-FR p.33]; and a user reported in
December 2026 that disks go both ways: a disk written in a CE-1600F reads in a CE-140F and one written in a CE-140F
reads in a CE-1600F, so the CE-140F writes this layout itself. The sector details are not covered here.

## Remote relay

| Device | Mechanism | Source |
|---|---|---|
| CE-125 | SEL1 = H, SEL2 = L selects output OP1 (remote) of the printer controller | [S:CE-125-SERVICE-MANUAL p.9] |
| CE-126P | its 4-bit CPU sends a "remote ON" pulse (REMO1) and a "remote OFF" pulse (REMO2) — a pulse-driven (latching) relay. Host side: SEL1 = H, SEL2 = L (protocol 1) or a select byte (protocol 2) | [S:SM-CE126P p.2-3] |
| CE-129P | same pulse outputs REM1/REM2 | [S:SM-CE129P p.3] |
| PC-1401 | ROM entry points: relay on `CALL 43007` / off `CALL 43008` (old ROM), `CALL 43107` / `CALL 43108` (new ROM; only these were tested by the author) | [S:EDGAR-PUE-HWCE126P] |
| PC-1403 | select code 10 before every tape write and read search, 00 after the operation and on BRK: `CSAVE` clicks the CE-126P's relay before the leader and it lets go at the end; without a CE-126P the PC-1403 sounds and writes the tape all the same [HW:2026-12-04 CE-126P] | [ROM:pc1403/extrom0a.bin@5BF0] [ROM:pc1403/extrom0a.bin@5C17] [ROM:pc1403/extrom0a.bin@572D] |

## Tape on the same connector

XIN (pin 6) and XOUT (pin 7) carry the cassette signal for CE-125, CE-124 and the CE-126P's tape interface
[S:SM-1260 p.3] [S:SM-1360 p.2]. Recording format and the control-port bits that drive XOUT: see the tape-format page
and [../CPU/SC61860-IO-and-Timers.md](../CPU/SC61860-IO-and-Timers.md). On the PC-1403, XOUT is set by control-port b4
[S:PC14XX-INTERNALS] [ROM:pc1403/extrom09.bin@4A93].

## Factory test (useful for an emulator)

The PC-1360 self-test with the 11-pin jig loops, in this order: XOUT→XIN, IO1→IO2, IO2→IO1, DOUT→DIN, DIN→DOUT,
BUSY→ACK, driving each signal high then low and checking the partner [S:SM-1360 p.9]. The PC-1475 has the same test
[S:SM-1475 p.6-7].
