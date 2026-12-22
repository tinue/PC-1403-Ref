# The 15-pin serial interface

Summary: The 15-pin serial interface of the PC-1350/1360/1460/1475 and the CE-130T.
Scope: the 15-pin serial I/O ("SIO") connector of PC-1350, PC-2500, PC-1360/1475 and PC-1460 (PC-1403 only as a retrofit), its signals, how the CPU drives it, and the BASIC commands that use it. Not the 11-pin port: see [11-Pin-Port.md](11-Pin-Port.md). Level converter and cables: [Peripherals.md](Peripherals.md).
Sources: SHARP-1350-MLRM, SM-1350, SM-1360, SM-1475, SM-2500, SM-CE130T, PC-1350-INSTRUCTION-MANUAL-EN, PC-1360-OPERATION-MANUAL-EN, PC-1460-OPERATION-MANUAL-EN, SCHULZE-1403-SPB, LEHMAYR-PC-1360-E-INTERFACES, LEHMAYR-PC-1360-E-CONNECT, ROM:pc1403/introm.bin, ROM:pc1403/extrom09.bin, ROM:pc1403/extrom0a.bin
Status: cited; ROM-verified: the PC-1460/PC-1403 port assignment and the PC-1403 serial code. The SD polarity wording in the MLRM is ambiguous; PAK/PRQ on the PC-1403 are unverified.

Bit numbers are 0-based; Sharp's `IB1`…`IB8` = IB b0…b7, `FO1`…`FO5` = FO b0…b4.

## Specification

| Item | Value | Source |
|---|---|---|
| Mode | asynchronous start/stop, half duplex only | [S:SHARP-1350-MLRM p.65] [S:SM-1475 p.1] |
| Baud rate | 300, 600, 1200 (software) | [S:SHARP-1350-MLRM p.65] [S:SM-1475 p.1] [S:SM-2500 p.2] |
| Data bits | 7 or 8 | same |
| Parity | odd, even, none | same |
| Stop bits | 1 or 2 | same |
| Level | CMOS, 4–6 V ("C-MOS level") | [S:SHARP-1350-MLRM p.65] [S:SM-1475 p.1] |
| Polarity | a line that is "on" sits at VC, "off" at SG | [S:SHARP-1350-MLRM p.66] |
| Signals PC-1350/2500 | in: RD, CS, CD; out: SD, RS, RR, ER | [S:SHARP-1350-MLRM p.65] [S:SM-2500 p.2] |
| Signals PC-1360/1460/1475 | in: RD, CS, CD, PAK; out: SD, RS, RR, ER, PRQ | [S:SM-1475 p.1] [S:PC-1460-OPERATION-MANUAL-EN p.275] |

Data polarity: the send timing chart shows SD idle **low** with the start bit going **high** [S:SHARP-1350-MLRM p.70],
and the CE-130T maps CMOS high (+4.5…6.5 V) to RS-232 positive (+5…+10 V = SPACE) without inversion
[S:SM-CE130T p.1]. So the 15-pin data lines are RS-232 polarity at CMOS levels — the inverse of a TTL UART (idle high).
The MLRM text says writing a 1 to the SD bit gives a low level [S:SHARP-1350-MLRM p.71], but labels the same code
"Setting SD high"; the timing chart and CE-130T agree with "bit 1 = line low = mark".

Sharp: apart from the levels, the serial port follows RS-232C [S:SM-CE130T p.1]. A direct connection to a device other
than another PC-1350 needs a level shifter, or the computer may be damaged [S:SHARP-1350-MLRM p.67]. Schulze notes that
some peripherals accept 0 V as the negative level, otherwise a converter is needed [S:SCHULZE-1403-SPB p.218].

## Pinout

The connector is on the right side panel; Sharp's Fig. 8 marks pin 1 and pin 15 at the two ends of the row
[S:SHARP-1350-MLRM p.65]. On the PC-1360 the pins are counted from the contrast wheel [S:LEHMAYR-PC-1360-E-CONNECT].

| Pin | Name | Dir (computer) | Function | Source |
|---|---|---|---|---|
| 1 | FG | — | frame (protective) ground | [S:SHARP-1350-MLRM p.66] |
| 2 | SD | out | transmit data | same |
| 3 | RD | in | receive data | same |
| 4 | RS | out | request to send: on while sending | same |
| 5 | CS | in | clear to send: 1 = computer may send | same |
| 6 | (DR) | — | not connected in the PC-1350/1360; the CE-516L cable carries DSR here | [S:SHARP-1350-MLRM p.66, p.194] [S:SM-1360 p.9] |
| 7 | SG | — | signal ground, reference for all signals | [S:SHARP-1350-MLRM p.66] |
| 8 | CD | in | carrier detect: 1 = reception enabled | same |
| 9 | — | — | not connected | [S:SM-1360 p.9] |
| 10 | VC | — | supply (CE-516L: "external gate power") | [S:SHARP-1350-MLRM p.66, p.194] |
| 11 | RR | out | receive ready | [S:SHARP-1350-MLRM p.66] |
| 12 | PAK | in | peripheral acknowledge (Sharp serial printers); PC-1360/1460/1475 only | [S:SM-1360 p.5, p.9] [S:SCHULZE-1403-SPB p.221] |
| 13 | VC | — | supply | [S:SHARP-1350-MLRM p.66] |
| 14 | ER | out | equipment ready: on after `OPEN`, off after `CLOSE` | [S:SHARP-1350-MLRM p.66, p.68] |
| 15 | PRQ | out | peripheral request (Sharp serial printers); PC-1360/1460/1475 only | [S:SM-1360 p.6, p.9] [S:SCHULZE-1403-SPB p.221] |

The PC-1350 uses 8 of the 15 pins; the rest are not connected inside [S:SHARP-1350-MLRM p.66].

## CPU wiring

| Signal | PC-1350, PC-2500 | PC-1460 (PC-1403 hardware) | PC-1360, PC-1475 |
|---|---|---|---|
| SD | FO b3 (`FO4`), buffered by the gate array | FO b3 (`FO4`) | FO b1 (`FO2`) |
| ER | IB b0 out | FO b0 (`FO1`) via gate array | gate array PO6 = 3800 b1 |
| RS | IB b1 out | IB b1 out | PO8 = 3800 b3 |
| RR | IB b2 out | FO b1 (`FO2`) via gate array | PO7 = 3800 b2 |
| RD | IB b3 in | IB b3 in | IB b5 in |
| CS | IB b4 in | IB b2 in | IB b6 in |
| CD | IB b5 in | IB b0 in | IB b7 in |
| PAK | — | (unknown) | IA b7 (`IA8`), shared with the keyboard |
| PRQ | — | (unknown) | gate array PO3 = 3A00 b2, shared with 11-pin DOUT (PC-1360 [ROM:pc1360/B7-1360.rom@7DA0]; the pin list is ambiguous, PO3 or PO4) |

Sources: PC-1350 [S:SM-1350 p.7-8] [S:SHARP-1350-MLRM p.71]; PC-2500 [S:SM-2500 p.4]; PC-1460 [S:SCHULZE-1403-SPB p.279]
(low-resolution reproduction of the PC-1460 service manual), confirmed for SD, ER, RS, RR, RD, CS and CD by the PC-1403
ROM [ROM:pc1403/extrom0a.bin@4919] [ROM:pc1403/extrom0a.bin@4A19] [ROM:pc1403/introm.bin@13FB]
[ROM:pc1403/introm.bin@1410] [ROM:pc1403/introm.bin@1436]; PC-1360/1475 [S:SM-1360 p.5-6]
[S:SM-1475 p.2, p.4-5]. Lehmayr gives 3800 b0 as "15-pin pin 4 and 11-pin pin 4" and F b1 = pin 2 for the PC-1360
[S:LEHMAYR-PC-1360-E-INTERFACES]; Sharp's map puts BUSY (11-pin) on 3800 b0 and RS on b3 [S:SM-1475 p.2].

The PC-1350 MLRM shows the port B bits as: b0 ER, b1 RS, b2 RR (outputs), b3 RD, b4 CS, b5 CD (inputs), and SD on
port F b3; its example sets SD with `LIP 5E / ORIM 08 / OUTF` and clears it with `ANIM F7` [S:SHARP-1350-MLRM p.71].

The PC-1403 has the same SIO lines as the PC-1460 but no factory connector. Its ROM carries the PC-1460 serial code
(see [PC-1403 ROM](#pc-1403-rom-the-pc-1460-serial-code)); only `LPRINT` and `LLIST` can reach it.

## Handshake (ROM monitor behaviour, PC-1350)

| Step | Send | Receive |
|---|---|---|
| `OPEN` | ER on | ER on |
| start | RS on; wait for CS on | RR on; wait for CD on |
| per byte | check CS before each byte; CS off stops sending (at most one more byte goes out) | check CD before each byte |
| end | RS off | RR off after the text end code, or on parity/framing error |
| `CLOSE` | ER off | ER off |

[S:SHARP-1350-MLRM p.68-70]. There is no timeout: a stalled transfer waits until BREAK [S:SHARP-1350-MLRM p.68].
The send chart shows CS rising before the start bit, with a minimum of 1.9 µs between CS and the first edge
[S:SHARP-1350-MLRM p.70]. Lehmayr notes that in practice CS high is enough to make the PC-1360 send, and RR is the only
handshake output it uses when receiving [S:LEHMAYR-PC-1360-E-INTERFACES].

Wiring two PC-1350s: SD↔RD crossed, RS↔CS, RR↔CD, SG–SG (PC-1350 MLRM drawing; see also the CE-130T test cable:
2↔3, 4↔5, 6↔20, 8↔11, 7–7) [S:SHARP-1350-MLRM p.67] [S:SM-CE130T p.2].

## PC-1403 ROM (the PC-1460 serial code)

Bit-banged by the CPU: receive [ROM:pc1403/extrom0a.bin@4919] (a second copy for the printer probe
[ROM:pc1403/extrom09.bin@5B7C]), send [ROM:pc1403/extrom0a.bin@4A19], line handling in the internal ROM
[ROM:pc1403/introm.bin@13FB] [ROM:pc1403/introm.bin@1410] [ROM:pc1403/introm.bin@1424] [ROM:pc1403/introm.bin@1436].

On the PC-1460 the same code is at the same place or a few bytes away and all of it is reached: `OPEN`, `CLOSE`, `LOAD`, `SAVE` without a
file name, `INPUT #1`, `PRINT #1`, `CONSOLE`, `OPEN$` [ROM:pc1460/extrom02.bin@4CD4] [ROM:pc1460/extrom02.bin@5132]; its bugs are in
[../PC-14x5-1475/PC-1460-ROM.md](../PC-14x5-1475/PC-1460-ROM.md#defects). The framing and settings below apply to both.

### What reaches it on the PC-1403

| Path | State on the PC-1403 | Source |
|---|---|---|
| `OPEN`, `CLOSE`, `LOAD`, `SAVE` | the keywords go to the CE-140F handlers; the serial `OPEN` is two unreferenced byte sequences inside the CE-140F `OPEN` | [ROM:pc1403/extrom0a.bin@4000] [ROM:pc1403/extrom0a.bin@7B12] |
| serial `LOAD` / `SAVE` | present, not referenced | [ROM:pc1403/extrom0a.bin@4CD4] [ROM:pc1403/extrom0a.bin@4CDA] |
| `PRINT #1` / `INPUT #1` | present, not referenced: the PC-1403 `PRINT#`/`INPUT#` lack the PC-1425's test for `#1` | [ROM:pc1403/extrom0a.bin@5137] [ROM:pc1403/extrom0a.bin@5142] |
| `CONSOLE`, `OPEN$` | handlers present, no PC-1403 keyword | [ROM:pc1403/extrom0a.bin@5100] [ROM:pc1403/extrom0a.bin@4F36] |
| `LPRINT`, `LLIST` | live: with no CE-126P ready they probe for a serial device and, if it answers, print through the serial code | [ROM:pc1403/extrom09.bin@4BA8] [ROM:pc1403/extrom09.bin@58A1] [ROM:pc1403/extrom09.bin@5965] |
| port open flag | FF9C b7, set only by the unreachable serial `OPEN`; cold start: closed | [ROM:pc1403/extrom0a.bin@50D0] [ROM:pc1403/extrom0a.bin@45C2] |

Schulze's "blocked with errors" [S:SCHULZE-1403-SPB p.218] is what a user sees when no CE-140F answers: the keywords
reach the disk code, not the serial code.

The probe [ROM:pc1403/extrom09.bin@4BA8] raises DOUT (3A00 b2, 11-pin) and needs IA b7 high 100 µs and 200 µs later
(PRQ/PAK as on the PC-1360? unverified), then receives bytes on RD at 1200 baud, 8 bits, until one has b6 set. A
reply `!{` is answered on SD with `b` (port open) or `a` (FF57 b3 := 1: LLIST/LPRINT go serial); any other `!x` gets
`a` and ERROR 8. Serial `LPRINT` sends with the settings below when the port is open, else with the defaults;
with 7-bit words it wraps 80–FF in SO (0E) / SI (0F) [ROM:pc1403/extrom09.bin@5965] [ROM:pc1403/extrom09.bin@587E].
Every line starts with ESC `a` (1B 61); the code also has ESC `f`, ESC `0`, but the flag for it (FFA2 b4) is never set
[ROM:pc1403/extrom09.bin@547B] [ROM:pc1403/extrom09.bin@5470].

### Framing and timing

| Item | Value | Source |
|---|---|---|
| Start bit | SD (FO b3) := 1; receive: RD (IB b3) = 1 | [ROM:pc1403/extrom0a.bin@4A19] [ROM:pc1403/extrom0a.bin@4919] |
| Data | 7 or 8 bits, LSB first; a 1 is SD = 0 / RD = 0 (mark) | same |
| Parity | optional, even or odd, after the data | same |
| Stop | 1 or 2 bits, SD = 0, the idle level | [ROM:pc1403/extrom0a.bin@4A19] |
| Bit time | 854 / 426 / 212 cycles sent, 853 / 425 / 211 received at 300 / 600 / 1200 baud (256 000 cycles/s); 1200 runs at about 1210 baud | [ROM:pc1403/extrom0a.bin@4762] |
| Receive sampling | start bit seen twice, then half a bit to its middle, one sample per bit; afterwards RD must return to mark within about 3.5 bit times, else stop-bit error | [ROM:pc1403/extrom0a.bin@4919] |
| Errors | parity or stop bit: C, the caller raises ERROR 8; no time-out, only BREAK | same |

### Settings (FF9D–FF9F)

Copied to internal RAM 0D–0F for every transfer [ROM:pc1403/introm.bin@13F3]. Cold-start defaults 1A / 04 / 84 =
`OPEN "1200,N,8,1,A,C,&1A"` [ROM:pc1403/extrom0a.bin@45C2].

| Byte | Bits | Source |
|---|---|---|
| FF9D | text end code | [ROM:pc1403/extrom0a.bin@4919] |
| FF9E | b0 300, b1 600, b2 1200 baud (b3–b7 of the copy in 0E are receive flags: b5 CR seen, b6 line end, b7 text or block end) | [ROM:pc1403/extrom0a.bin@4762] [ROM:pc1403/extrom0a.bin@4919] |
| FF9F | b7 8 data bits; b6 parity on; b5 even (with b6); b4 2 stop bits; b3 code B (binary); b2 end code CR, b1 CR+LF, b0 LF | [ROM:pc1403/extrom0a.bin@4A19] [ROM:pc1403/extrom0a.bin@4FD5] |

### Handshake

| Step | Send | Receive |
|---|---|---|
| open | ER (FO b0) on, RS and RR off, about 106 ms pause | same |
| per byte | RS (IB b1) on, wait for CS (IB b2) high before each byte, no time-out | the byte receiver raises RR (FO b1) and waits for the start bit; it does not look at CD. The callers in serial `LOAD` and `INPUT #1` wait for CD (IB b0) high before each byte; the printer probe does not |
| end | RS off | RR off after the line end code, the text end code or the last byte of a code-B block; it stays on after an error |
| close | ER, RR, SD off | same |

[ROM:pc1403/extrom0a.bin@50D0] [ROM:pc1403/introm.bin@13FB] [ROM:pc1403/introm.bin@1410]
[ROM:pc1403/extrom0a.bin@4919] [ROM:pc1403/extrom0a.bin@4CD4] [ROM:pc1403/extrom0a.bin@50EE]. Code-B `SAVE` sends FF,
the length − 1 (high byte first) and the program bytes; the receiver skips bytes up to the FF
[ROM:pc1403/extrom0a.bin@4CD4] [ROM:pc1403/extrom0a.bin@4CDA].

## BASIC

`OPEN "baud,parity,length,stop,code,end,textend"`, e.g. the reset default `OPEN "1200,N,8,1,A,C,&1A"`
[S:PC-1350-INSTRUCTION-MANUAL-EN p.96] [S:PC-1360-OPERATION-MANUAL-EN p.102].

| Field | Values | Source |
|---|---|---|
| baud | 300, 600, 1200 | [S:PC-1350-INSTRUCTION-MANUAL-EN p.96] |
| parity | N, E, O | same |
| word length | 7, 8 | same |
| stop bits | 1, 2 | same |
| code | A (ASCII) only on PC-1350/1360; PC-1460 adds B (intermediate code, 8 bits only) | [S:PC-1350-INSTRUCTION-MANUAL-EN p.96] [S:PC-1360-OPERATION-MANUAL-EN p.232] [S:PC-1460-OPERATION-MANUAL-EN p.239] |
| end code | C = CR, F = LF, L = CR+LF | [S:PC-1350-INSTRUCTION-MANUAL-EN p.96] |
| text end code | &00–&FF (end of a `SAVE`/`LOAD` stream) | same |

Omitted fields keep their value; `OPEN` with no string reuses them; `OPEN` while open gives ERROR 8; the port closes on
`CLOSE`, `RUN`, program end and power off [S:PC-1350-INSTRUCTION-MANUAL-EN p.96]. `OPEN$` returns the current setting
[S:PC-1350-INSTRUCTION-MANUAL-EN p.97].

While open, `LPRINT`, `LLIST` go to the serial port instead of the printer; `PRINT #1` / `INPUT #1` send and receive
variables with the end code after each item; `LOAD` reads an ASCII program (max. 256 bytes per line read, 80 bytes per
line) until the text end code; `CONSOLE n` sets the line length for `LPRINT`/`LLIST` (default 40)
[S:PC-1350-INSTRUCTION-MANUAL-EN p.91-95, p.97].

Faster rates need machine code: Lehmayr's PC-1360 driver runs at 4800 baud on the same pins
[S:LEHMAYR-PC-1360-E-CONNECT].
