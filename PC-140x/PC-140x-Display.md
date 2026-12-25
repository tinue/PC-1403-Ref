# PC-140x display: LCD, display RAM, status symbols, character generator

Summary: PC-140x LCD: RAM-to-dot mapping, status symbols, character generator, display routines.
Scope: PC-1403, PC-1403H (= EL-5500III) and PC-1401 (new ROM, = EL-5500II), PC-1402. The PC-1421 shares the PC-1401 layout but its ROM tables sit at other addresses (not covered); its status bits as far as observed in the emulator. Keyboard: [PC-140x-Keyboard.md](PC-140x-Keyboard.md). Memory maps: [PC-1401-Memory-Map.md](PC-1401-Memory-Map.md), [PC-1403-Memory-Map.md](PC-1403-Memory-Map.md).
Sources: SCHULZE-1403-SPB (incl. the reprinted Sharp service manual p.273–277), LAUE-1403-SH, FISCHEL-1401-SH, PC14XX-INTERNALS, FFXX68-LCD-OUTPUT, FFXX68-EXTROM09, OM-1401-EN, OM-1403-EN, SHARP-1350-MLRM, ROM:pc1403/introm.bin, ROM:pc1403/extrom08.bin, ROM:pc1403/extrom09.bin, ROM:pc1401/cpu-1401.rom, ROM:pc1401/bas-1401.rom
Status: cited; dot addressing, status bits, character generator, the LCD routines and the evaluator stacks in 3040–305F ROM-verified; the general segment/common rule and the PC-1401 wiring are derived.

## Hardware

| Item | PC-1403/1403H | PC-1401/1402 | Source |
|---|---|---|---|
| Panel | 24 characters of 5×7 dots plus status symbols (LCD LF7259E) | 16 characters of 5×7 dots plus status symbols | [S:SCHULZE-1403-SPB p.276] [S:LAUE-1403-SH p.27] [S:FISCHEL-1401-SH p.70] |
| Segment driver | SC43536 ("DISP"): segment lines S1–S62 and its own RAM, chip-selected by gate-array CS4N | SC43536 (part name from a web source) | [S:SCHULZE-1403-SPB p.277] [S:WIKIPEDIA-EN-SHARP-PC-1401] |
| Common (backplate) lines | H1–H14, driven by the CPU itself (pins 32–45; "4-level pulse during displaying", high impedance in standby) | — (no service manual) | [S:SCHULZE-1403-SPB p.277] |
| Display control | CPU pin 11 DIS ("LCD driver control signal") = control-port bit b0; CPU pin 12 HA = LCD driver clock, 2 kHz while displaying | same routines exist (see below) | [S:SCHULZE-1403-SPB p.277] [S:SHARP-1350-MLRM p.124] |
| Display RAM window | 3000–30BF (image at 3100–31BF) | 6000–60BF (images in 6000–7FFF) | [S:SCHULZE-1403-SPB p.212] [S:LAUE-1403-SH p.17] [S:FISCHEL-1401-SH p.22] |

## SC43536 RAM: the general rule

The service manual's segment/common table [S:SCHULZE-1403-SPB p.277] and the column addresses measured by Laue
[S:LAUE-1403-SH p.28] and Saretz [S:FISCHEL-1401-SH p.71-72] fit one rule (derived; every status bit below checks it):

| RAM offset | Drives | Bit k (k = 0–6) | Bit 7 |
|---|---|---|---|
| 00–3B | segment line S(offset + 1) | common H(k + 1), i.e. H1–H7 | no dot |
| 3C | S61 | H(k + 1) | no dot |
| 3D | S62 | H(k + 1) | no dot |
| 40–7B | segment line S(offset − 40 + 1) | common H(k + 8), i.e. H8–H14 | no dot |
| 7C | S61 | H(k + 8) | no dot |
| 3E–3F, 7D–7F, 80–BF | nothing visible (ROM scratch, see the memory maps) | — | — |

Within a character, bit k is dot row k + 1 counted from the top; bit 7 is unused [S:LAUE-1403-SH p.27]
[S:FISCHEL-1401-SH p.70]. Panel wiring: characters 1–12 use H1–H7, characters 13–24 use H8–H14 with their segment lines
in reverse order [S:SCHULZE-1403-SPB p.277]. Hence the "reversed" blocks in RAM.

## Dot addressing: PC-1403 / PC-1403H

Position p = 1…24 from the left, column c = 0 (left) … 4 (right), row r = 0 (top) … 6 (bottom). The dot is on when
bit r of the byte at A(p, c) is 1.

| Positions | Segment lines (from left) | Commons | A(p, c) | Direction |
|---|---|---|---|---|
| 1–6 | S1–S30 | H1–H7 | 3000 + 5(p − 1) + c | ascending |
| 7–9 | S46–S60 | H1–H7 | 302D + 5(p − 7) + c | ascending |
| 10–12 | S31–S45 | H1–H7 | 301E + 5(p − 10) + c | ascending |
| 13–15 | S45…S31 | H8–H14 | 306C − 5(p − 13) − c | descending |
| 16–18 | S60…S46 | H8–H14 | 307B − 5(p − 16) − c | descending |
| 19–24 | S30…S1 | H8–H14 | 305D − 5(p − 19) − c | descending |

[S:SCHULZE-1403-SPB p.277] [S:LAUE-1403-SH p.28] [S:PC14XX-INTERNALS]. The ROM's string writer fills the RAM in exactly
these six blocks (6 + 3 + 3 + 3 + 3 + 6 characters, the last three with a decrementing pointer)
[ROM:pc1403/extrom09.bin@45B1] [S:FFXX68-LCD-OUTPUT].

| Pos | Left col | Right col | Pos | Left col | Right col |
|---|---|---|---|---|---|
| 1 | 3000 | 3004 | 13 | 306C | 3068 |
| 2 | 3005 | 3009 | 14 | 3067 | 3063 |
| 3 | 300A | 300E | 15 | 3062 | 305E |
| 4 | 300F | 3013 | 16 | 307B | 3077 |
| 5 | 3014 | 3018 | 17 | 3076 | 3072 |
| 6 | 3019 | 301D | 18 | 3071 | 306D |
| 7 | 302D | 3031 | 19 | 305D | 3059 |
| 8 | 3032 | 3036 | 20 | 3058 | 3054 |
| 9 | 3037 | 303B | 21 | 3053 | 304F |
| 10 | 301E | 3022 | 22 | 304E | 304A |
| 11 | 3023 | 3027 | 23 | 3049 | 3045 |
| 12 | 3028 | 302C | 24 | 3044 | 3040 |

[S:LAUE-1403-SH p.28]. Laue observes that calculations disturb the 24th character (3040–3044), so programs that
draw there see stray dots [S:LAUE-1403-SH p.31]. The writer is the expression evaluator: before each evaluation
0B28/0B31 set its operator stack empty at 3040 (pointer FF38 := 40) and a second byte stack at 3050 (pointer
FF3C := 50) [ROM:pc1403/introm.bin@0B28]. Both grow upwards, so a short calculation touches only character 24, a
nested one also characters 23–21 (3045–3053), and the byte stack characters 21–19 (3050–305D). Their maximum depth is
set in the bank-08 evaluator (not traced); keep drawings out of characters 19–24 while a program calculates.

## Dot addressing: PC-1401 / PC-1402

| Positions | A(p, c) | Direction | Source |
|---|---|---|---|
| 1–8 | 6000 + 5(p − 1) + c | ascending | [S:FISCHEL-1401-SH p.71] [ROM:pc1401/bas-1401.rom@89BC] |
| 9–16 | 6067 − 5(p − 9) − c | descending (position 9 left column 6067, position 16 right column 6040) | [S:FISCHEL-1401-SH p.72] [ROM:pc1401/bas-1401.rom@899E] |

Bit r = row r from the top, as on the PC-1403 [S:FISCHEL-1401-SH p.70]. The ROM writer fills 6040 upward from the
right column of position 16, then 6027 downward from the right column of position 8 [ROM:pc1401/bas-1401.rom@899E].
This is the PC-1403 rule restricted to S1–S40: 6028–603B and 6068–607B carry no dots, and the ROM keeps the GOSUB
stack at 6068–607B (see [PC-140x-System-RAM.md](PC-140x-System-RAM.md)). Laue: on the PC-1401 calculations disturb
the whole left half of the display [S:LAUE-1403-SH p.31].

## Status symbols

Same offsets on both generations: PC-1403 303C/303D/307C, PC-1401 603C/603D/607C. Bits not listed show nothing.

| Byte (offset: PC-1403 30xx, PC-1401 60xx) | Bit | Segment, common | Symbol | `pc1403h-layout.json` name | Meaning when set | Source |
|---|---|---|---|---|---|---|
| 3C | 0 | S61 H1 | カナ (katakana) | KANA | Japanese character mode | [S:LAUE-1403-SH p.32] [S:PC14XX-INTERNALS] |
| 3C | 1 | S61 H2 | 小 ("small") | SMALL | — | [S:LAUE-1403-SH p.32] [S:PC14XX-INTERNALS] |
| 3C | 2 | S61 H3 | SML | SML | lower-case mode (PC-1403 only) | [S:SCHULZE-1403-SPB p.277] [ROM:pc1403/extrom08.bin@4F5E] |
| 3C | 3 | S61 H4 | bar over STAT | STAT | statistics mode | [S:SCHULZE-1403-SPB p.277] [ROM:pc1401/bas-1401.rom@89D5] |
| 3C | 4 | S61 H5 | bar over MATRIX | MATRIX | matrix mode (PC-1403 only) | [S:SCHULZE-1403-SPB p.277] [S:LAUE-1403-SH p.32] |
| 3C | 5 | S61 H6 | unlabelled bar right of PRO | BAR5 | — | [S:PC14XX-INTERNALS] [S:LAUE-1403-SH p.32] |
| 3C | 6 | S61 H7 | unlabelled bar left of CAL | BAR1 | — | [S:PC14XX-INTERNALS] [S:LAUE-1403-SH p.32] |
| 3D | 0 | S62 H1 | BUSY | BUSY | program running | [S:SCHULZE-1403-SPB p.277] [ROM:pc1403/extrom0b.bin@6105] |
| 3D | 1 | S62 H2 | DEF | DEF | DEF key active | [S:SCHULZE-1403-SPB p.277] [S:FISCHEL-1401-SH p.49] |
| 3D | 2 | S62 H3 | SHIFT | SHIFT | shift state; the key routines test this bit | [S:SCHULZE-1403-SPB p.277] [ROM:pc1403/extrom08.bin@4F58] [ROM:pc1401/cpu-1401.rom@144C] |
| 3D | 3 | S62 H4 | HYP | HYP | hyperbolic prefix | [S:SCHULZE-1403-SPB p.277] [ROM:pc1401/bas-1401.rom@8A0C] |
| 3D | 4 | S62 H5 | bar over PRO | PRO | PRO mode | [S:SCHULZE-1403-SPB p.277] [S:LAUE-1403-SH p.32] |
| 3D | 5 | S62 H6 | bar over RUN | RUN | RUN mode | [S:SCHULZE-1403-SPB p.277] [S:LAUE-1403-SH p.32] |
| 3D | 6 | S62 H7 | bar over CAL | CAL | CAL mode; cold start writes 40 | [S:SCHULZE-1403-SPB p.277] [ROM:pc1401/bas-1401.rom@8A99] |
| 7C | 0 | S61 H8 | E | E | error | [S:SCHULZE-1403-SPB p.277] [ROM:pc1403/extrom0b.bin@6147] |
| 7C | 1 | S61 H9 | M | M | memory M not zero | [S:SCHULZE-1403-SPB p.277] [ROM:pc1401/bas-1401.rom@89ED] |
| 7C | 2 | S61 H10 | ( ) | `(` and `)` | open parentheses in CAL mode | [S:SCHULZE-1403-SPB p.277] [ROM:pc1401/bas-1401.rom@89FE] |
| 7C | 3 | S61 H11 | RAD | RAD | angle unit, see below | [S:SCHULZE-1403-SPB p.277] |
| 7C | 4 | S61 H12 | G | G | angle unit | [S:SCHULZE-1403-SPB p.277] |
| 7C | 5 | S61 H13 | DE | DE | angle unit | [S:SCHULZE-1403-SPB p.277] |
| 7C | 6 | S61 H14 | bar over PRINT | PRINT | PRINT = LPRINT | [S:SCHULZE-1403-SPB p.277] [S:FISCHEL-1401-SH p.48] |

- The bits are the machine state, not just a picture: setting SML, SHIFT, HYP, PRO, RUN, PRINT, RAD or katakana by
  `POKE` also switches the mode [S:LAUE-1403-SH p.32]. Saretz warns that poking the RUN/PRO/CAL bits can crash the
  machine [S:FISCHEL-1401-SH p.48].
- Angle unit = bits 3–5 of 7C: DEG = 30 (DE + G), RAD = 08, GRAD = 18 (G + RAD). `DEGREE`, `RADIAN` and `GRAD` write
  exactly these values [ROM:pc1401/bas-1401.rom@C293] [ROM:pc1403/extrom08.bin@747F]; the DRG key cycles
  DEG → RAD → GRAD [ROM:pc1403/extrom08.bin@4FDF] [ROM:pc1401/cpu-1401.rom@149D]. Laue tested the odd combinations
  (DE + RAD acts as RAD) [S:LAUE-1403-SH p.32]. An emulator must draw DE, G and RAD as three separate segments.
- Katakana: with FF16 bit 7 set, codes A0–DF show katakana [ROM:pc1403/extrom09.bin@44C7]. Schulze also asks for 303C
  bit 0 [S:SCHULZE-1403-SPB p.208], but that bit only switches the input to katakana [EMU:c1403h-kana]. Laue says the
  Japanese characters are not displayed on his machine, only printed [S:LAUE-1403-SH p.32]; an export PC-1403H does
  display them, and its glass has the カナ mark [HW:2026-12-24 PC-1403H]. How to switch it on and type:
  [PC-140x-Keyboard.md](PC-140x-Keyboard.md#katakana-input-pc-1403--pc-1403h).
- PC-1401: the ROM writes 603C (STAT, b3), 603D (CAL/HYP/SHIFT) and 607C (E, M, ( ), angle) when it redraws the CAL
  display [ROM:pc1401/bas-1401.rom@89D5] [ROM:pc1401/bas-1401.rom@8A12]; BUSY is bit 0 of 603D
  [ROM:pc1401/bas-1401.rom@A1C7]. The manuals list the symbols per model [S:OM-1401-EN p.27] [S:OM-1403-EN p.27-28].
- PC-1401 and PC-1402 glass: the top row holds BUSY, DEF, SHIFT, HYP, then after a gap DE, G, RAD, `(`, `)`, M
  (inverted) and E; below the characters are bars over the printed CAL, RUN, PRO and over STAT and PRINT; BASIC is
  printed inverted and has no segment. With the contrast fully up, so that unlit segments show, there is no segment
  for KANA, SMALL, SML, MATRIX, BAR1 or BAR5: of 603C only b3 (STAT) shows anything [HW:2026-12-05 PC-1401]
  [HW:2026-12-05 PC-1402]. DE, G and RAD are three separate words on the glass; the PC-1402's glass is the PC-1401's.
- Cold start writes 603D = 40 (CAL) and 607C = 30 (DEG) on the PC-1401 [ROM:pc1401/bas-1401.rom@8A99].
- PC-1421: RUN mode sets 603C bit 3 and PRO mode 607C bit 6 (the PC-1401's STAT and PRINT bits), CAL mode neither;
  BUSY (603D b0, while a program runs), DEF (b1), SHIFT (b2), E (607C b0, after 1/0) and M (b1, after M+) are the
  PC-1401's bits [EMU:c1421-headless]. The ROM uses the other bits as: 603C b0 RAD, b1 G, b2 DE (`DEGREE` 06, `RADIAN`
  01, `GRAD` 03) [ROM:pc1421/bas-1421.rom@DAE4]; 603D b3 BGN (also the mode itself), b4 STAT, b5 FIN
  [ROM:pc1421/bas-1421.rom@8A25], b6 PRINT [ROM:pc1421/bas-1421.rom@CA67]; 607C b2 BAL, b3 INT, b4 PRN, b5 the sum
  sign before INT or PRN [ROM:pc1421/bas-1421.rom@8A25]. A loan worked out in FIN mode sets them one after the other as the
  manual describes the signs [EMU:c1421-loan].
- PC-1421 glass: the top row holds BUSY, DEF, SHIFT, BGN, then after a gap Σ, PRN, INT, BAL, M (inverted) and E; below the
  characters are bars over the printed PRINT, over FIN and STAT (both of CAL) and over RUN and PRO (both of BASIC); CAL and
  BASIC are printed inverted and have no segment, nor has the angle unit (603C b0-b2)
  [S:EL-5510-PC-1421-INSTRUCTION-MANUAL-EN p.22]. BUSY, DEF, SHIFT, M and E lie where the PC-1401's do. That each named bit
  lights the sign of its name is taken from the ROM and the manual, not seen on a machine.

### Wiring an emulator to the faceplate layouts (`<model>-layout.json`)

The layout files written by the Calc-U-1403 faceplate generator (Calc-U `products/calc-u-1403/faceplate/`;
geometry measured from photos, not addresses) name these status segments: PC-1403H and PC-1403 `BUSY DEF SHIFT
HYP KANA SMALL SML DE G RAD ( ) M E BAR1 CAL RUN PRO BAR5 MATRIX STAT PRINT` with `"chars": 24`; PC-1401 and PC-1402
`BUSY DEF SHIFT HYP DE G RAD ( ) M E CAL RUN PRO STAT PRINT` with `"chars": 16`. Map them with the table above. The
boxes of DE, G and RAD are measured on both glasses; lit together they read as one word (DEG, GRAD, DEGRAD). `(`
and `)` are two boxes of one bit.

### PC-1403/1403H glass geometry

Measured on close-up photos of a PC-1403H's glass, each tied to the dot grid seen in it [HW:2026-12-06 PC-1403H].
Even at the highest contrast the unlit dots and indicators are barely visible, so the unlit indicators were measured
on photos taken at an angle; the printed layer lies above the liquid crystal and, seen through the camera, is
magnified about 4 % about the camera axis, taken out of the figures below. Unit and origin as for the PC-1401 (next
section). The PC-1403's glass is the PC-1403H's.

| Item | Geometry |
|---|---|
| Dot grid | 24 cells of 5 × 7 dots; a cell every 5.78 p; vertical pitch 1.67 p |
| Dot | a rectangle 0.90 p wide and 0.92 of the vertical pitch tall; every dot the same size, no shadow |
| Colours | lit dots and indicators blue-black; unlit dots and indicators not seen at normal contrast, barely at high contrast |
| Top-row indicators | letters in a bold grotesque (Helvetica Bold-like), caps from y −6.71 to −3.55 p, the letters of a word about 0.68 p apart; x: BUSY 1.85–11.86, DEF 13.43–20.08, SHIFT 30.38–41.45, HYP 42.80–49.89, カナ 67.82–73.22, 小 74.57–79.14, SML 80.60–89.20, DE 90.51–94.94, G 95.63–97.81, RAD 98.49–105.98, ( 121.25–122.49, ) 125.92–127.17, M 128.90–132.65, E 134.32–136.16. DE, G and RAD are set as one word: GRAD lit reads as one word |
| Parentheses | thin arcs (stroke about 0.45 p), not the letters of a font |
| 小 | a vertical stem with two short slanted strokes beside it, as tall as the caps |
| M | a filled box (the extent above, as tall as the caps) with the letter M left clear, inset about 0.54 p across and 0.47 p down |
| Mode bars | rectangles 3.32 × 1.85 p, top 3.25 p below the dots' bottom edge; centres BAR1 6.21, CAL 15.88, RUN 25.88, PRO 35.99, BAR5 45.75, MATRIX 112.03, STAT 121.80, PRINT 132.18 |
| Window edge | the lower edge of the viewing area 8.20 p below the dots' bottom edge; the left edge 1.7 p left of the first dot (from an angled photo) |
| Ticks | blocks 0.77 p wide, from the window edge down 1.90 p, to the bracket's foot; centres CAL 16.33, RUN 26.48, PRO 36.46, MATRIX 112.46, STAT 122.54, PRINT 132.70: each a little (0.4–0.7 p) right of its bar's centre |
| Captions | regular grotesque, caps 3.00 p tall, top 2.32 p below the window edge; extent from the tick's centre: CAL −3.84…+3.80, RUN −4.01…+3.91, PRO −3.94…+4.05, MATRIX −11.42…+2.82, STAT −4.59…+4.56, PRINT −3.26…+8.08 |
| RUN/PRO bracket | a line 0.52 p thick, top 1.35 p below the window edge, from the left edge of RUN's tick to the BASIC box, flush with its top edge; PRO's tick hangs on it |
| BASIC | a filled box 13.09 × 4.87 p, left edge 6.15 p right of PRO's tick, top flush with the bracket; the word left clear, inset 1.04 p left and 0.78 p right, its caps from 2.50 to 5.22 p below the window edge |

### PC-1401/1402 glass geometry

Measured on close-up photos of the glass, each tied to the dot grid seen in it, and on full photos of both machines
[HW:2026-12-06 PC-1401] [HW:2026-12-05 PC-1401] [HW:2026-12-05 PC-1402]. Unit: p, the horizontal dot pitch. x from the
left edge of the first cell's first dot, y down from the top edge of the dots' top row. The PC-1402's glass is the
PC-1401's. The PC-1421 has the same dot grid; its indicators and captions differ (status symbols, above).

| Item | Geometry |
|---|---|
| Dot grid | 16 cells of 5 × 7 dots; a cell every 6.35 p (the gap between cells is wider than one dot pitch, not one blank column); vertical pitch 1.34 p |
| Dot | a rectangle 0.88 p wide and 0.915 of the vertical pitch tall: the gaps are thin lines of about 0.12 p, the same across and down; every dot the same size |
| Colours | lit dots and segments blue-black (dark navy under white light); unlit dots and segments only a faint hint at normal contrast, clearly blue at high contrast |
| Top-row indicators | letters in a bold grotesque (Helvetica Bold-like), caps from y −5.26 to −2.60 p; x: BUSY 0.19–8.92, DEF 10.20–16.32, SHIFT 23.70–33.76, HYP 35.57–42.62, DE 66.58–70.82, G 71.20–73.40, RAD 73.82–80.88, ( 87.95–89.01, ) 91.49–92.48, M 94.39–97.31, E 98.38–100.26. DE, G and RAD read as one word DEGRAD |
| M | a filled box (the extent above, as tall as the caps) with the letter M left clear, inset about 0.3 p |
| Mode bars | rectangles 2.87 × 1.41 p, top 1.88 p below the dots' bottom edge; centres CAL 5.53, RUN 13.21, PRO 20.88, STAT 80.47, PRINT 88.21 |
| Window edge | the lower edge of the viewing area 5.32 p below the dots' bottom edge; the captions are printed below it |
| Ticks | blocks 0.52 p wide, hanging 0.57 p from the window edge, centred on the bars (on the glass they appear a few percent further apart than the bars: the print lies above the liquid-crystal layer) |
| Captions | regular grotesque, caps 2.22 p tall, top 0.99 p below the window edge. Each tick stands over one letter, not over the word's centre; extent from the tick's centre: CAL −2.96…+2.59, RUN −2.88…+2.96, PRO −2.85…+3.14, STAT −4.05…+2.86, PRINT −2.83…+6.04 (CAL from a full photo, the others from close-ups) |
| RUN/PRO bracket | a line 0.25 p thick, top 0.32 p below the window edge, from the left edge of RUN's tick to the BASIC box, running into the box flush with its top edge; PRO's tick hangs on it |
| BASIC | a filled box 10.27 × 3.64 p, left edge 4.89 p right of PRO's tick, top flush with the bracket; the word left clear, inset 0.68 p left and 0.40 p right, as tall as the captions |

## Turning the display on and off

Control-port bit b0 (DIS) switches the LCD; the RAM keeps its contents [S:SHARP-1350-MLRM p.124] [S:LAUE-1403-SH p.29].

| Routine | PC-1403 | PC-1401 | Effect | Source |
|---|---|---|---|---|
| LCD off | 04B4 | 059E | A = 00 → control port (clears **all** control bits, not only b0) | [ROM:pc1403/introm.bin@04B4] [ROM:pc1401/cpu-1401.rom@059E] [S:SCHULZE-1403-SPB p.181] |
| LCD on | 04B8 | 05A2 | A = 01 → control port | [ROM:pc1403/introm.bin@04B8] [ROM:pc1401/cpu-1401.rom@05A2] [S:SCHULZE-1403-SPB p.181] |
| write control port | 04BA | 05A4 | `LIP 5F / EXAM / OUTC / RTN`: A → (5F) and port, old value returned in A | [ROM:pc1403/introm.bin@04BA] [ROM:pc1401/cpu-1401.rom@05A4] |

- Keeping the other bits: `LIP 5F / ORIM 01 / OUTC / RTN` (on) and `LIP 5F / ANIM FE / OUTC / RTN` (off), i.e.
  `POKE &FB00,18,95,97,1,223,55` and `POKE &FB06,18,95,96,254,223,55` on the PC-1403 [S:LAUE-1403-SH p.29].
- PC-1401: `POKE 21000,2,1,229,164,55: CALL 21000` (= `LIA 01 / CAL 05A4 / RTN`) or `POKE 21000,2,1,18,95,219,223,55`
  turns the display on after `POKE`s [S:FISCHEL-1401-SH p.71] [ROM:pc1401/cpu-1401.rom@05A4].
- Saretz also lists BASIC-ROM entry points that switch to "graphics" (display on without redraw): old ROM 44552,
  44562, 45253; new ROM 44654, 44665, 45365; both 37102 [S:FISCHEL-1401-SH p.71]. In the dump (new ROM) 44654 = AE6E
  and 37102 = 90EE fall inside instructions [ROM:pc1401/bas-1401.rom@AE6E] [ROM:pc1401/bas-1401.rom@90ED]; these are
  unverified.
- Waiting for a key with the clock stopped writes 05 (DIS + HLT) to the control port, so the display stays on
  [ROM:pc1403/introm.bin@04A7] [ROM:pc1401/cpu-1401.rom@0590]. Power-off writes 08 (OFF) and so blanks it
  [ROM:pc1403/introm.bin@04D8] [ROM:pc1401/cpu-1401.rom@05B6].
- A running BASIC program keeps DIS low most of the time. In `5 WAIT 0 / 10 FOR I=1 TO 100 / 20 PRINT I /
  30 NEXT I` the ROM sets BUSY (303D bit 0, ORIM at 4DD1), turns the LCD on (04B8), clears BUSY again (ANIM at 4DE3)
  and turns the LCD off (04B4) once per pass: DIS is high for about 89 of about 22 800 cycles (0.4 %), and BUSY and
  the printed number are both in the RAM during that window [EMU:wait0-print-loop].
- On the real machine that loop shows BUSY clearly and steadily, while the number counting up is only very faintly
  visible, with the contrast fully up and the display tilted; the same with `WAIT 1` [HW:2026-11-29 PC-1403H]. So the
  panel is not blank while DIS is low, and a number driven only in those windows is barely visible.
- With DIS low and kept low (`10 POKE &FB06,18,95,96,254,223,55 / 20 CALL &FB06 / 30 GOTO 30`, the routine of
  [S:LAUE-1403-SH p.29]), the panel is blank except BUSY, which stays visible [HW:2026-11-29 PC-1403H], although the
  BUSY bit (303D bit 0) stays clear in that loop [EMU:display-off-goto]. So BUSY shows while DIS is low, whatever its
  RAM bit; this is why the ROM sets the bit just before it turns the LCD on briefly (4DD1), so BUSY does not drop out.
  BUSY then looks fainter than the other symbols do when lit; whether it is that faint in normal operation is not
  known [HW:2026-11-29 PC-1403H]. Power-off (control port 08) blanks the whole panel.
- Response time of the glass, filmed in slow motion (iPhone set to 240 fps, in low light capturing about 176 fps on
  average; exported at 30 fps with about 120 frames per real second in the slow part, the time base taken from the
  program's own phases, 115–123 frames each) while a program switches DIS every second (`10 POKE &FB00,18,95,97,1,223,55,18,95,96,254,
  223,55 / 20 WAIT 0:PRINT "888888888888888888888888" / 30 CALL &FB06:FOR I=1 TO 150:NEXT I / 40 CALL &FB00:FOR I=1
  TO 150:NEXT I / 50 GOTO 30`, about 1 s off and 1 s on): the 8s darken from 10 % to 90 % in about 230–350 ms and
  clear from 90 % to 10 % in about 130–210 ms; clearing starts fast (about half in 35 ms) and then fades slowly.
  Read from the darkness of the dots against the glass around them, in two cycles; good to about ±30 %. BUSY is lit
  while DIS is low and dark while DIS is high [HW:2026-11-30 PC-1403H].
- The `WAIT 0` print loop above films as a blank display: the number counting up is seen only by eye at a very steep
  angle [HW:2026-11-30 PC-1403H].
- At `MEMORY ALL CLEAR O.K.?` BUSY is lit. ENTER first clears the message; then BUSY goes and `0.` appears
  [HW:2026-11-30 PC-1403H].

## Character generator

| Item | PC-1403 (bank 09) | PC-1401 (BASIC ROM) | Source |
|---|---|---|---|
| Glyph of code c | 5 bytes at 4100 + 5·(c − 20) | 5 bytes at 807F + 5·(c − 20) (= 8066 + 5·(c − 1B)) | [ROM:pc1403/extrom09.bin@4489] [ROM:pc1401/cpu-1401.rom@05F2] |
| Byte order | byte 0 = **rightmost** column … byte 4 = leftmost | same | [ROM:pc1403/extrom09.bin@45BB] [ROM:pc1401/bas-1401.rom@89A6] |
| Bit order | bit 0 = top row … bit 6 = bottom row, bit 7 = 0 | same | [S:LAUE-1403-SH p.27] |
| Example | `A` (41) at 41A5: 7C 12 11 12 7C | `A` at 8124, identical | [ROM:pc1403/extrom09.bin@41A5] [ROM:pc1401/bas-1401.rom@8124] [S:SCHULZE-1403-SPB p.198-199] |

The writers read a glyph backwards (`DXL` from the end on the PC-1403; `IXL` into a descending column order on the
PC-1401), so the leftmost column is written first; copying glyph bytes in ROM order into ascending RAM mirrors the
character. Schulze locates the table by searching for `!` = 0, 0, 95, 0, 0 at 4105 and gives 4105–4460 plus matrix
symbols 4461–4488 [S:SCHULZE-1403-SPB p.198-199]. The codes 20–5F are byte-identical in both ROMs (comparison of the
dumps).

### Which codes have glyphs (PC-1403)

The mapping routine at 4489 [ROM:pc1403/extrom09.bin@4489]; "Japanese mode" = FF16 bit 7 (see the keyboard page for
how it is set):

| Code | Shown as | Glyph address | Source |
|---|---|---|---|
| 00–1F | blank | 4100 | [ROM:pc1403/extrom09.bin@4493] |
| 20–7F | ASCII incl. lower case; 7F blank | 4100–42DF | [ROM:pc1403/extrom09.bin@44B5] |
| 5C, 7E outside Japanese mode | backslash (glyph at 4484) and tilde (447F) instead of ¥ (422C) and overline (42D6) | [ROM:pc1403/extrom09.bin@44D7] |
| 80–87, CAL mode only (303D bit 6) | matrix-mode symbols at 4461: 80 M, 81 X, 82 Y, 83 Z, 84 ←, 85 →, 86 ~, 87 \ ; blank outside CAL mode; 88–9F would read past the table | [ROM:pc1403/extrom09.bin@44F3] [S:SCHULZE-1403-SPB p.198] |
| A0–DF, Japanese mode only | katakana (42E0–441F); blank otherwise | [ROM:pc1403/extrom09.bin@44C7] |
| E0–EF | blank | [ROM:pc1403/extrom09.bin@44A5] |
| F0–F4, Japanese mode only | Ø, 年, 月, 日, 円 (4420–4438) | [ROM:pc1403/extrom09.bin@44AB] |
| F5–FC | ♠ ♥ ♦ ♣ ■ □ π √ (4439–445C; read from the bitmaps) | [ROM:pc1403/extrom09.bin@44AF] |
| FD–FF | blank | [ROM:pc1403/extrom09.bin@44B3] |

Laue's code chart of the PC-1403 [S:LAUE-1403-SH p.106] lists the same printable set; 80–FE there are the BASIC tokens.

### PC-1401

Only codes 1B–5F have glyphs (8066–81BE); the next bytes are the key tables, so codes 60 and up show garbage
[ROM:pc1401/bas-1401.rom@81C4]. 1B–1F are special glyphs: 1C π, 1D √, 1E a hollow frame, 1F a full block, 1B a
wavy mark (shapes read from the dump; their use is not traced). The PC-1401 has no lower case and no `SML` key
[S:OM-1401-EN p.12].

## ROM routines that write text

PC-1403 (bank 09 must be selected; see [PC-1403-Memory-Map.md](PC-1403-Memory-Map.md#rom-banks-4000-7fff)):

| Address | Does | Source |
|---|---|---|
| FD60–FD77 | display buffer: the 24 character codes that `PRINT` builds; FF6C points to the end of the string | [S:SCHULZE-1403-SPB p.205] [S:FFXX68-LCD-OUTPUT] [ROM:pc1403/extrom09.bin@4CED] |
| 4CED | pads the buffer with spaces after (FF6C), then copies FD60–FD77 to internal RAM 10–27 | [ROM:pc1403/extrom09.bin@4CED] |
| 4587 | renders the 24 codes in internal RAM 10–27 into 3000–307B with the cursor: with FF55 b0 clear and b5 set, the code at the internal-RAM address in FF3E becomes `_` (5F) if it is 00, else `■` (F9); the code under the block is saved in FF3D and FF54 b2 set (blink wanted), FF54 b4 := 1 (block shown). The renderer then replaces FF3E with the display-RAM low byte of that position. Otherwise FF54 b2 := 0 and the codes are drawn as they are | [ROM:pc1403/extrom09.bin@4587] [ROM:pc1403/extrom09.bin@44FD] [S:PC14XX-INTERNALS] |
| 45B1 | the bare renderer: K = first internal-RAM address, writes 6 + 3 + 3 + 3 + 3 + 6 characters; jump vector 406F | [ROM:pc1403/extrom09.bin@45B1] [ROM:pc1403/extrom09.bin@406F] |
| 4489 | X = end + 1 of the glyph of the code in A | [ROM:pc1403/extrom09.bin@4489] |
| 453F | writes 24 codes from internal RAM 10 in RAM order (3000–303B ascending, 307B–3040 descending), not in display order, no cursor test; vector 4072, reached from bank 0A 4688 through 1E5F | [ROM:pc1403/extrom09.bin@453F] |
| 450E | the cursor blink, vector 4000: called from the key wait (14FF, 1577) on the 512 ms tick while FF54 b2 is set. FF54 b4 toggles: set → clear it and draw the saved code (FF3D); clear → set it and draw the block F9. The 5 columns go from 30(FF3E)+1 upwards when the position is in 3000–303B, from 30(FF3E)−1 downwards in 3040–307B | [ROM:pc1403/extrom09.bin@450E] [ROM:pc1403/introm.bin@14FF] [ROM:pc1403/introm.bin@1577] |

`4587` always draws all 24 codes and needs no terminator; codes below 20 come out blank [ROM:pc1403/extrom09.bin@4587]
[ROM:pc1403/extrom09.bin@45B1] [ROM:pc1403/extrom09.bin@4493]. PC14XX-INTERNALS describes the input as a
0-terminated string whose missing terminator could crash the machine [S:PC14XX-INTERNALS]; the ROM code has no such
test (a 00 shows as a blank).

PC-1401:

| Address | Does | Source |
|---|---|---|
| 899E (vector 8030) | renders the 16 codes in internal RAM 20–2F (position p = 1F + p) into 6000–6067, turns the LCD on, then rewrites 603C, 607C, 603D for the CAL display | [ROM:pc1401/bas-1401.rom@899E] [ROM:pc1401/bas-1401.rom@8030] |
| 05F2 (CPU ROM) | X = glyph address − 1 for the code at internal RAM (A) | [ROM:pc1401/cpu-1401.rom@05F2] |
| 8C2E | clears 6000–603B, 603E–607B and 607D–6097, keeping the status bytes | [ROM:pc1401/bas-1401.rom@8C2E] |

The BASIC `PRINT` path of the PC-1401 is not traced.

## Dot graphics from BASIC

Neither ROM has `GPRINT`, `POINT` or `GCURSOR` (keyword tables [ROM:pc1401/bas-1401.rom@AA91]
[ROM:pc1403/extrom08.bin@446E]). Graphics means `POKE`ing column bytes into the display RAM:

1. `WAIT 0: PRINT ""` to clear the line and let the program continue [S:LAUE-1403-SH p.30].
2. `POKE` the column bytes (bit 0 = top dot) at the addresses above.
3. Turn the display on with one of the control-port routines; the interpreter's next `PRINT` or the end of the program
   redraws the line [S:LAUE-1403-SH p.30] [S:FISCHEL-1401-SH p.71-72].

Example (PC-1403, draws three characters at positions 1–3): `POKE &3000,&79,&14,&12,&14,&79` etc.
[S:LAUE-1403-SH p.30]. Saretz's PC-1401 examples poke 24640… (6040…) and 24576… (6000…) in the same way
[S:FISCHEL-1401-SH p.72].
