# PC-140x keyboard: key matrix, scan routines, key codes

Summary: PC-140x keyboard: key matrix, scan routines, key codes, power switch.
Scope: PC-1403, PC-1403H (= EL-5500III) and PC-1401 (new ROM, = EL-5500II), PC-1402. The PC-1421 has the PC-1401 scan structure; its matrix and BASIC key tables are covered (below). Port basics: [../CPU/SC61860-IO-and-Timers.md](../CPU/SC61860-IO-and-Timers.md). Display: [PC-140x-Display.md](PC-140x-Display.md).
Sources: SCHULZE-1403-SPB (incl. the reprinted Sharp service manual p.273–277), LAUE-1403-SH, FISCHEL-1401-SH, OM-1401-EN, OM-1403-EN, SHARP-1350-MLRM, ROM:pc1403/introm.bin, ROM:pc1403/extrom08.bin, ROM:pc1403/extrom0b.bin, ROM:pc1401/cpu-1401.rom, ROM:pc1401/bas-1401.rom, ROM:pc1421/cpu-1421.rom, ROM:pc1421/bas-1421.rom
Status: cited; PC-1403 matrix from the service manual and ROM-verified; PC-1403 key-wait loop ROM-verified (commented disassembly); PC-1401 and PC-1421 matrices derived from the ROM scan routine and key tables only (no schematic in the catalog).

## Lines

| Function | PC-1403/1403H | PC-1401/1402 | Source |
|---|---|---|---|
| Strobes, phase 1 | IA1–IA7 driven one at a time by the CPU (`OUTA`) | same | [ROM:pc1403/introm.bin@0E7A] [ROM:pc1401/cpu-1401.rom@04A1] |
| Strobes, phase 2 | KO1–KO7 = gate-array latch 3E00, data bits 0–6 (P-channel open drain) | IB1–IB6 = CPU port IB bits 0–5 (`OUTB`; IB7/IB8 kept) | [S:SCHULZE-1403-SPB p.277] [ROM:pc1403/introm.bin@0EAB] [ROM:pc1401/cpu-1401.rom@04D1] |
| Sense | IA1–IA8 (`INA`), high = key closed | same | [S:SCHULZE-1403-SPB p.275] [S:SCHULZE-1403-SPB p.277] |
| ON/BRK | CPU pin KON → `TEST 08` (Z = 0 while pressed); not in the matrix | same | [S:SCHULZE-1403-SPB p.275] [S:SHARP-1350-MLRM p.127] [ROM:pc1401/cpu-1401.rom@0491] |
| Power switch | OFF connects IA7 to IA8: the ROM drives IA7 and reads IA8 | the ROM reads IB1 with all strobes off; high = OFF | [S:SCHULZE-1403-SPB p.275] [ROM:pc1403/introm.bin@0F2A] [ROM:pc1401/cpu-1401.rom@05CA] |
| Keys | 77 (76 in the matrix + BRK) | 76 (75 + BRK) | [S:OM-1403-EN p.12] [S:OM-1401-EN p.12] |

Bit numbering: IA1 = bit 0 … IA8 = bit 7 of port IA; KO1 = bit 0 of 3E00; IB1 = bit 0 of port IB.

## The scan routine (both machines)

PC-1403: 0E68 in the CPU ROM; PC-1401: 048F. The two are the same code apart from the phase-2 port and the end codes
[ROM:pc1403/introm.bin@0E68] [ROM:pc1401/cpu-1401.rom@048F].

1. If `TEST 08` (BRK) is set: return A = BRK code, C = 1.
2. Phase 1, IA × IA: all phase-2 strobes off; for s = IA1…IA7, drive IA s high (latch 5C = only that bit), wait,
   read IA, keep only the bits **above** s. A key between IA s and IA m (m > s) is found here; the lower-line pass
   catches it, so each pair is scanned once.
3. Phase 2: IA all inputs; for each strobe line n (KO1–KO7 or IB1–IB6), drive it, wait, read all eight IA bits.
4. Code of the first key found: phase 1 `base(s) + (8 − m)` with base = 0, 7, 13, 18, 22, 25, 27 for s = 1…7
   (codes 00–1B); phase 2 `1C + 8·(n − 1) + (8 − m)` (m = IA line number 1–8). Within one strobe the highest IA line
   wins; keys on two different strobes give the "several keys" code.
5. Return: C = 1 and A = code if a key (or several) was found; C = 0 and A = FF if none (the routine compares with
   56 / 4E).

| Result | PC-1403 | PC-1401 |
|---|---|---|
| matrix codes | 00–53 | 00–4B |
| BRK | 54 | 4C |
| several keys | 55 | 4D |
| no key (C = 0) | FF | FF |

PC-1401 only: when control input `TEST 40` is low and the CAL bit (603D bit 6) is set, 048F translates the code
through the CAL table at 81C4 before returning [ROM:pc1401/cpu-1401.rom@04EF]. Settle delays: `WAIT 25` per strobe on
the PC-1403, `WAIT 17` on the PC-1401 [ROM:pc1403/introm.bin@0E85] [ROM:pc1401/cpu-1401.rom@04AC].

## PC-1403 / PC-1403H matrix

From the service-manual schematic [S:SCHULZE-1403-SPB p.275], the same grid in Laue [S:LAUE-1403-SH p.107], codes from
the scan formula [ROM:pc1403/introm.bin@0E68]. Schulze measured the decimal values by `CALL &14BF` + `PEEK &FF5E`; every
value he lists agrees [S:SCHULZE-1403-SPB p.215-216].

| Strobe \ sense | IA1 | IA2 | IA3 | IA4 | IA5 | IA6 | IA7 | IA8 |
|---|---|---|---|---|---|---|---|---|
| KO1 | 7 | 8 | 9 | ÷ | x→M | — | — | — |
| KO2 | 4 | 5 | 6 | × | RM | SHIFT | DEF | SML |
| KO3 | 1 | 2 | 3 | − | M+ | Q | A | Z |
| KO4 | 0 | +/− | · | + | = | W | S | X |
| KO5 | hyp | sin | cos | tan | — | E | D | C |
| KO6 | →HEX | →DEG | ln | log | — | R | F | V |
| KO7 | EXP | y^x | √ | x² | — | T | G | B |
| IA1 | (strobe) | C·CE | ↕ | F↔E | ↓ | Y | H | N |
| IA2 | | (strobe) | ) | 1/x | ↑ | U | J | M |
| IA3 | | | (strobe) | ( | ◀ | I | K | SPC |
| IA4 | | | | (strobe) | ▶ | O | L | ENTER |
| IA5 | | | | | (strobe) | P | , | BASIC |
| IA6 | | | | | | (strobe) | — | CAL |
| IA7 | | | | | | | (strobe) | power switch OFF |

The schematic draws the `,` key as a dot; Laue writes `,` [S:LAUE-1403-SH p.107]. The `↕` key is the one Schulze calls
`STAT` [S:SCHULZE-1403-SPB p.215]. The schematic shows a transistor (C2812) in the IA7 line
[S:SCHULZE-1403-SPB p.275].

### PC-1403 codes

Hex code = what 0E68 returns and 149A stores at FF5E; Dec = Schulze's `PEEK` value; Layout = key name in
`pc1403h-layout.json` (Calc-U `products/calc-u-1403/faceplate/build_svg.py`); Char = unshifted code from the table at 4240 (bank 08)
[ROM:pc1403/extrom08.bin@4240]; CAL = value from the CAL-mode table at 4508 (bank 0B) [ROM:pc1403/extrom0b.bin@4508].

| Code | Dec | Strobe | Sense | Key | Layout | Char | CAL |
|---|---|---|---|---|---|---|---|
| 00 | 0 | IA1 | IA8 | N | n | 4E | 55 |
| 01 | 1 | IA1 | IA7 | H | h | 48 | 55 |
| 02 | 2 | IA1 | IA6 | Y | y | 59 | 55 |
| 03 | 3 | IA1 | IA5 | ↓ | down | 05 | 33 |
| 04 | 4 | IA1 | IA4 | F↔E | fse | 01 | 20 |
| 05 | 5 | IA1 | IA3 | ↕ (STAT) | stat | 01 | 18 |
| 06 | 6 | IA1 | IA2 | C·CE | cce | 02 | 21 |
| 07 | 7 | IA2 | IA8 | M | m | 4D | 55 |
| 08 | 8 | IA2 | IA7 | J | j | 4A | 55 |
| 09 | 9 | IA2 | IA6 | U | u | 55 | 55 |
| 0A | 10 | IA2 | IA5 | ↑ | up | 04 | 32 |
| 0B | 11 | IA2 | IA4 | 1/x | recip | 87 | 17 |
| 0C | 12 | IA2 | IA3 | ) | rpar | 29 | 11 |
| 0D | 13 | IA3 | IA8 | SPC | spc | 20 | 55 |
| 0E | 14 | IA3 | IA7 | K | k | 4B | 55 |
| 0F | 15 | IA3 | IA6 | I | i | 49 | 55 |
| 10 | 16 | IA3 | IA5 | ◀ | left | 0F | 30 |
| 11 | 17 | IA3 | IA4 | ( | lpar | 28 | 10 |
| 12 | 18 | IA4 | IA8 | ENTER | enter | 0D | 40 |
| 13 | 19 | IA4 | IA7 | L | l | 4C | 55 |
| 14 | 20 | IA4 | IA6 | O | o | 4F | 55 |
| 15 | 21 | IA4 | IA5 | ▶ | right | 0E | 31 |
| 16 | 22 | IA5 | IA8 | BASIC | basic | 08 | 24 |
| 17 | 23 | IA5 | IA7 | , | comma | 2C | 55 |
| 18 | 24 | IA5 | IA6 | P | p | 50 | 55 |
| 19 | 25 | IA6 | IA8 | CAL | cal | 09 | 22 |
| 1A | 26 | IA6 | IA7 | (no key) | — | 16 | 2B |
| 1B | 27 | IA7 | IA8 | (power switch OFF) | — | 01 | 55 |
| 1C–1E | 28–30 | KO1 | IA8–IA6 | (no key) | — | 01 | 55 |
| 1F | 31 | KO1 | IA5 | x→M | xm | 1B | 0C |
| 20 | 32 | KO1 | IA4 | ÷ | div | 2F | 3A |
| 21 | 33 | KO1 | IA3 | 9 | 9 | 39 | 09 |
| 22 | 34 | KO1 | IA2 | 8 | 8 | 38 | 08 |
| 23 | 35 | KO1 | IA1 | 7 | 7 | 37 | 07 |
| 24 | 36 | KO2 | IA8 | SML | sml | 15 | 55 |
| 25 | 37 | KO2 | IA7 | DEF | def | 12 | 55 |
| 26 | 38 | KO2 | IA6 | SHIFT | shift | 10 | 1B |
| 27 | 39 | KO2 | IA5 | RM | rm | 1C | 19 |
| 28 | 40 | KO2 | IA4 | × | mul | 2A | 2A |
| 29 | 41 | KO2 | IA3 | 6 | 6 | 36 | 06 |
| 2A | 42 | KO2 | IA2 | 5 | 5 | 35 | 05 |
| 2B | 43 | KO2 | IA1 | 4 | 4 | 34 | 04 |
| 2C | 44 | KO3 | IA8 | Z | z | 5A | 55 |
| 2D | 45 | KO3 | IA7 | A | a | 41 | 55 |
| 2E | 46 | KO3 | IA6 | Q | q | 51 | 55 |
| 2F | 47 | KO3 | IA5 | M+ | mplus | 1D | 12 |
| 30 | 48 | KO3 | IA4 | − | minus | 2D | 1A |
| 31 | 49 | KO3 | IA3 | 3 | 3 | 33 | 03 |
| 32 | 50 | KO3 | IA2 | 2 | 2 | 32 | 02 |
| 33 | 51 | KO3 | IA1 | 1 | 1 | 31 | 01 |
| 34 | 52 | KO4 | IA8 | X | x | 58 | 55 |
| 35 | 53 | KO4 | IA7 | S | s | 53 | 55 |
| 36 | 54 | KO4 | IA6 | W | w | 57 | 55 |
| 37 | 55 | KO4 | IA5 | = | eq | 3D | 0B |
| 38 | 56 | KO4 | IA4 | + | plus | 2B | 0A |
| 39 | 57 | KO4 | IA3 | · | dot | 2E | A0 |
| 3A | 58 | KO4 | IA2 | +/− | sign | 1A | 23 |
| 3B | 59 | KO4 | IA1 | 0 | 0 | 30 | 00 |
| 3C | 60 | KO5 | IA8 | C | c | 43 | 55 |
| 3D | 61 | KO5 | IA7 | D | d | 44 | 44 |
| 3E | 62 | KO5 | IA6 | E | e | 45 | 55 |
| 3F | 63 | KO5 | IA5 | (no key) | — | 14 | 55 |
| 40 | 64 | KO5 | IA4 | tan | tan | 97 | 1F |
| 41 | 65 | KO5 | IA3 | cos | cos | 96 | 1E |
| 42 | 66 | KO5 | IA2 | sin | sin | 95 | 1D |
| 43 | 67 | KO5 | IA1 | hyp | hyp | 11 | 1C |
| 44 | 68 | KO6 | IA8 | V | v | 56 | 55 |
| 45 | 69 | KO6 | IA7 | F | f | 46 | 55 |
| 46 | 70 | KO6 | IA6 | R | r | 52 | 55 |
| 47 | 71 | KO6 | IA5 | (no key) | — | 18 | 55 |
| 48 | 72 | KO6 | IA4 | log | log | 92 | 16 |
| 49 | 73 | KO6 | IA3 | ln | ln | 91 | 15 |
| 4A | 74 | KO6 | IA2 | →DEG | deg | 9B | 14 |
| 4B | 75 | KO6 | IA1 | →HEX | hex | 85 | 13 |
| 4C | 76 | KO7 | IA8 | B | b | 42 | 55 |
| 4D | 77 | KO7 | IA7 | G | g | 47 | 55 |
| 4E | 78 | KO7 | IA6 | T | t | 54 | 54 |
| 4F | 79 | KO7 | IA5 | (no key) | — | 19 | 55 |
| 50 | 80 | KO7 | IA4 | x² | sq | 88 | 0F |
| 51 | 81 | KO7 | IA3 | √ | sqrt | FC | 0E |
| 52 | 82 | KO7 | IA2 | y^x | pow | 5E | 4A |
| 53 | 83 | KO7 | IA1 | EXP | exp | 1F | 0D |
| 54 | 84 | — | — | BRK (`TEST 08`) | brk | 07 | 55 |
| 55 | 85 | — | — | several keys | — | 01 | — |

The positions without a key still have table entries (16, 14, 18, 19), so the ROM was laid out for keys this panel
lacks (unverified). The layout file lists 76 keys plus `brk`, matching the matrix.

The PC-1460 has this matrix and one of those keys: LOCK, in front of Q, at matrix code 1A (IA6 × IA7), table entry 16. It switches
FF8B b0 and SHIFT together [ROM:pc1460/extrom00.bin@50E8]: SHIFT stays lit for every key until LOCK is pressed again, while the SHIFT
key's goes off with the next key [EMU:c1460-lock]. That this place in the matrix is the LOCK key follows from the entry and the
ROM, not from a measurement.

## PC-1401 / PC-1402 matrix

No schematic is in the catalog. The matrix below is reconstructed from the scan routine (strobe and sense of each code)
[ROM:pc1401/cpu-1401.rom@048F] and from the unshifted key table at 8220 [ROM:pc1401/bas-1401.rom@8220]. The four
calculator keys that the BASIC tables map to 01 (no function) are identified through the CAL-mode table at 81C4
[ROM:pc1401/bas-1401.rom@81C4], whose values match the PC-1403's CAL table for x→M (0C), RM (19), M+ (12), +/− (23),
STAT (18) and F↔E (20) [ROM:pc1403/extrom0b.bin@4508]. Derived; check it on a real machine.

| Strobe \ sense | IA1 | IA2 | IA3 | IA4 | IA5 | IA6 | IA7 | IA8 |
|---|---|---|---|---|---|---|---|---|
| IB1 | +/− | 8 | 2 | 5 | CAL | Q | A | Z |
| IB2 | · | 9 | 3 | 6 | BASIC | W | S | X |
| IB3 | + | ÷ | − | × | DEF | E | D | C |
| IB4 | ) | ( | x² | √ | y^x | EXP | x→M | = |
| IB5 | ↕ (STAT) | 1/x | log | ln | →DEG | →HEX | — | M+ |
| IB6 | C·CE | F↔E | tan | cos | sin | hyp | SHIFT | RM |
| IA1 | (strobe) | 7 | 1 | 4 | ↓ | R | F | V |
| IA2 | | (strobe) | , | P | ↑ | T | G | B |
| IA3 | | | (strobe) | O | ◀ | Y | H | N |
| IA4 | | | | (strobe) | ▶ | U | J | M |
| IA5 | | | | | (strobe) | I | K | SPC |
| IA6 | | | | | | (strobe) | L | ENTER |
| IA7 | | | | | | | (strobe) | 0 |

### PC-1401 codes

Code = what 048F returns outside CAL mode; Char = unshifted table 8220; CAL = table 81C4 (4D = ignored).

| Code | Strobe | Sense | Key | Layout | Char | CAL |
|---|---|---|---|---|---|---|
| 00 | IA1 | IA8 | V | v | 56 | 4D |
| 01 | IA1 | IA7 | F | f | 46 | 4D |
| 02 | IA1 | IA6 | R | r | 52 | 4D |
| 03 | IA1 | IA5 | ↓ | down | 05 | 4D |
| 04 | IA1 | IA4 | 4 | 4 | 34 | 04 |
| 05 | IA1 | IA3 | 1 | 1 | 31 | 01 |
| 06 | IA1 | IA2 | 7 | 7 | 37 | 07 |
| 07 | IA2 | IA8 | B | b | 42 | 4D |
| 08 | IA2 | IA7 | G | g | 47 | 4D |
| 09 | IA2 | IA6 | T | t | 54 | 4D |
| 0A | IA2 | IA5 | ↑ | up | 04 | 4D |
| 0B | IA2 | IA4 | P | p | 50 | 4D |
| 0C | IA2 | IA3 | , | comma | 2C | 4D |
| 0D | IA3 | IA8 | N | n | 4E | 4D |
| 0E | IA3 | IA7 | H | h | 48 | 4D |
| 0F | IA3 | IA6 | Y | y | 59 | 4D |
| 10 | IA3 | IA5 | ◀ | left | 0F | 4D |
| 11 | IA3 | IA4 | O | o | 4F | 4D |
| 12 | IA4 | IA8 | M | m | 4D | 4D |
| 13 | IA4 | IA7 | J | j | 4A | 4D |
| 14 | IA4 | IA6 | U | u | 55 | 4D |
| 15 | IA4 | IA5 | ▶ | right | 0E | 4D |
| 16 | IA5 | IA8 | SPC | spc | 20 | 4D |
| 17 | IA5 | IA7 | K | k | 4B | 4D |
| 18 | IA5 | IA6 | I | i | 49 | 4D |
| 19 | IA6 | IA8 | ENTER | enter | 0D | 0B |
| 1A | IA6 | IA7 | L | l | 4C | 4D |
| 1B | IA7 | IA8 | 0 | 0 | 30 | 00 |
| 1C | IB1 | IA8 | Z | z | 5A | 4D |
| 1D | IB1 | IA7 | A | a | 41 | 4D |
| 1E | IB1 | IA6 | Q | q | 51 | 4D |
| 1F | IB1 | IA5 | CAL | cal | 09 | 22 |
| 20 | IB1 | IA4 | 5 | 5 | 35 | 05 |
| 21 | IB1 | IA3 | 2 | 2 | 32 | 02 |
| 22 | IB1 | IA2 | 8 | 8 | 38 | 08 |
| 23 | IB1 | IA1 | +/− | sign | 01 | 23 |
| 24 | IB2 | IA8 | X | x | 58 | 4D |
| 25 | IB2 | IA7 | S | s | 53 | 4D |
| 26 | IB2 | IA6 | W | w | 57 | 4D |
| 27 | IB2 | IA5 | BASIC | basic | 08 | 24 |
| 28 | IB2 | IA4 | 6 | 6 | 36 | 06 |
| 29 | IB2 | IA3 | 3 | 3 | 33 | 03 |
| 2A | IB2 | IA2 | 9 | 9 | 39 | 09 |
| 2B | IB2 | IA1 | · | dot | 2E | A0 |
| 2C | IB3 | IA8 | C | c | 43 | 4D |
| 2D | IB3 | IA7 | D | d | 44 | 4D |
| 2E | IB3 | IA6 | E | e | 45 | 4D |
| 2F | IB3 | IA5 | DEF | def | 12 | 4D |
| 30 | IB3 | IA4 | × | mul | 2A | 2A |
| 31 | IB3 | IA3 | − | minus | 2D | 1A |
| 32 | IB3 | IA2 | ÷ | div | 2F | 3A |
| 33 | IB3 | IA1 | + | plus | 2B | 0A |
| 34 | IB4 | IA8 | = | eq | 3D | 0B |
| 35 | IB4 | IA7 | x→M | xm | 01 | 0C |
| 36 | IB4 | IA6 | EXP | exp | 45 | 0D |
| 37 | IB4 | IA5 | y^x | pow | 5E | 4A |
| 38 | IB4 | IA4 | √ | sqrt | FC | 0E |
| 39 | IB4 | IA3 | x² | sq | 88 | 0F |
| 3A | IB4 | IA2 | ( | lpar | 28 | 10 |
| 3B | IB4 | IA1 | ) | rpar | 29 | 11 |
| 3C | IB5 | IA8 | M+ | mplus | 01 | 12 |
| 3D | IB5 | IA7 | (no key) | — | 01 | 4D |
| 3E | IB5 | IA6 | →HEX | hex | 85 | 13 |
| 3F | IB5 | IA5 | →DEG | deg | 9B | 14 |
| 40 | IB5 | IA4 | ln | ln | 91 | 15 |
| 41 | IB5 | IA3 | log | log | 92 | 16 |
| 42 | IB5 | IA2 | 1/x | recip | 87 | 17 |
| 43 | IB5 | IA1 | ↕ (STAT) | stat | 01 | 18 |
| 44 | IB6 | IA8 | RM | rm | 01 | 19 |
| 45 | IB6 | IA7 | SHIFT | shift | 10 | 1B |
| 46 | IB6 | IA6 | hyp | hyp | 11 | 1C |
| 47 | IB6 | IA5 | sin | sin | 95 | 1D |
| 48 | IB6 | IA4 | cos | cos | 96 | 1E |
| 49 | IB6 | IA3 | tan | tan | 97 | 1F |
| 4A | IB6 | IA2 | F↔E | fse | 01 | 20 |
| 4B | IB6 | IA1 | C·CE | cce | 02 | 21 |
| 4C | — | — | BRK (`TEST 08`) | brk | 07 | — |
| 4D | — | — | several keys | — | 01 | — |

The EXP key yields `E` (45) in BASIC on the PC-1401 and code 1F on the PC-1403 (tables above). The PC-1401/1402 panel
has no `SML` key [S:OM-1401-EN p.12]; `pc1401-layout.json` and `pc1402-layout.json` list the 75 keys plus `brk`.

## PC-1421 matrix

The PC-1421 scans as the PC-1401: the same routine at 048F, its only RTN at 050B [ROM:pc1421/cpu-1421.rom@048F]
[ROM:pc1421/cpu-1421.rom@050B], so the same strobe and sense give the same code. Its key tables (unshifted 8246,
shifted 8294) differ from the PC-1401's from code 36 on, where its panel has the financial keys
[ROM:pc1421/bas-1421.rom@8246] [ROM:pc1421/bas-1421.rom@8294]. Read with the faceplate, IB4–IB6 hold them; every
other key is where the PC-1401 has it. Derived; check it on a real machine.

| Strobe \ sense | IA1 | IA2 | IA3 | IA4 | IA5 | IA6 | IA7 | IA8 |
|---|---|---|---|---|---|---|---|---|
| IB4 | √ (3B: FC) | 1/x (3A: 87) | y^x (39: 5E) | MAR (38: EC) | SEL (37: EB) | CST (36: EA) | x→M | = |
| IB5 | % (43: 25) | PMT (42: F0) | FV (41: EF) | PV (40: EE) | i (3F: 69) | n (3E: 6E) | — | M+) (3C: 29) |
| IB6 | C·CE | CFi (4A: F9) | ACC (49: B8) | P1/P2 (48: 01) | AMRT (47: B9) | COMP (46: BA) | SHIFT | RM( (44: 28) |

Code and unshifted value in brackets. `(` and `)` are the RM and M+ keys in BASIC (28 and 29 in both tables). The
panel has no π: shifted code 36 is 14 there, not FB. In the emulator, keys pressed by these positions type what the
tables say, and the keywords of the PC-1401 typed key by key store the bytes the PC-1401 stores (`keywords.bas` of
sde's PC-1401 fixtures) [EMU:c1421-headless].

## Key codes in the BASIC tables

The matrix code indexes a 1-byte-per-key table; the interpreter acts on the result.

| Table | PC-1403 (bank 08) | PC-1401 | PC-1421 | Selected when | Source |
|---|---|---|---|---|---|
| unshifted | 4240 | 8220 | 8246 | default | [ROM:pc1403/extrom08.bin@4F64] [ROM:pc1401/cpu-1401.rom@147F] |
| lower case | 4296 | — | — | SML bit (303C bit 2) | [ROM:pc1403/extrom08.bin@4F8F] |
| shifted | 42EC | 826E | 8294 | SHIFT bit (303D / 603D bit 2) | [ROM:pc1403/extrom08.bin@4F95] [ROM:pc1401/cpu-1401.rom@1452] |
| CAL mode | 4508 (bank 0B) | 81C4 | not located | CAL mode | [ROM:pc1403/extrom0b.bin@480F] [ROM:pc1401/cpu-1401.rom@04FA] |

The PC-1421's two tables equal the PC-1401's for codes 00–35 except shifted 1B, 23 and 2B; they differ from 36 on,
where its panel has the financial keys. `(` is code 44 and `)` code 3C in both of its tables, the positions of the
PC-1401's RM and M+ (IB6/IA8, IB5/IA8) [ROM:pc1421/bas-1421.rom@8246] [ROM:pc1421/bas-1421.rom@8294]; typing
them there gives a program identical to sde's tokenized image (MAME's PC-1401 with the PC-1421 ROMs, 2026-12-05).

Values below 20 in the PC-1403 tables are control functions (ROM tables above; the handlers in bank 08
[ROM:pc1403/extrom08.bin@4F56] [ROM:pc1403/extrom08.bin@6043]):

| Value | Key | Value | Key |
|---|---|---|---|
| 01 | no function | 10 | SHIFT |
| 02 | C·CE (clear the line) | 11 | hyp |
| 03 | CA (resets the BASIC work state, ROM 0984) | 12 | DEF |
| 04 | ↑ | 13 | DRG (cycle DEG/RAD/GRAD) |
| 05 | ↓ | 14 | KANA (Japanese units: katakana mark) |
| 06 | SHIFT+ENTER, P↔NP: toggles the PRINT mark; it comes on only when a printer or serial device answers | 15 | SML |
| 07 | BRK | 16 | SHIFT lock on/off (FF8B b0; matrix code 1A, a key this panel lacks) |
| 08 | BASIC (RUN ↔ PRO) | 1A | +/− |
| 09 | CAL | 1B | x→M |
| 0B | INS | 1C | RM |
| 0C | DEL | 1D | M+ |
| 0D | ENTER | 1F | EXP |
| 0E | ▶ | | |
| 0F | ◀ | | |

Codes 05–0D and 14–16 are ignored while an error is shown (FF55 b1) [ROM:pc1403/extrom08.bin@60D5]; the P↔NP handler is
at 5A32 [ROM:pc1403/extrom08.bin@5A32].

Values 80 and up are BASIC function tokens (e.g. 95 `SIN`, FC `√`) [S:LAUE-1403-SH p.106]. `INKEY$` scans once and
looks the code up in the unshifted table [ROM:pc1403/extrom08.bin@6007] [ROM:pc1401/cpu-1401.rom@0D3B]; on the
PC-1401 it returns an empty string unless the value is 20–5F [ROM:pc1401/cpu-1401.rom@0D55]. The PC-1403 does the same:
one scan of the keys held at that moment (no wait, no debounce), the unshifted table whatever SHIFT or SML say, and a
character only for a value 20–5F; no key, control keys and function tokens give `""` [ROM:pc1403/extrom08.bin@5FFF].

### PC-1403 shifted characters

The printable characters (20–7E) of the shifted table, by key [ROM:pc1403/extrom08.bin@42EC]. `^` is also the
unshifted y^x key (5E in the unshifted table) [ROM:pc1403/extrom08.bin@4240].

| Key | Q | W | E | R | T | Y | U | I | O | P | × | − | + |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Code | 2E | 36 | 3E | 46 | 4E | 02 | 09 | 0F | 14 | 18 | 28 | 30 | 38 |
| SHIFT + key | `!` 21 | `"` 22 | `#` 23 | `$` 24 | `%` 25 | `&` 26 | `?` 3F | `@` 40 | `:` 3A | `;` 3B | `<` 3C | `>` 3E | `^` 5E |

Position 4F (no key) holds `\` 5C. The other shifted entries are control values and tokens (for example √ → 89,
`)` → 90).

## Key wait, debounce and repeat

| Item | PC-1403 | PC-1401 | Source |
|---|---|---|---|
| Wait for a key | 149A (1494: control port := 03 first; no ROM caller) | 1425 | [ROM:pc1403/introm.bin@149A] [ROM:pc1403/introm.bin@1494] [ROM:pc1401/cpu-1401.rom@1425] |
| Power switch checked in the loop (OFF → power down) | 0F2A → 04C6 | 05CA → 0596 | [ROM:pc1403/introm.bin@14A8] [ROM:pc1401/cpu-1401.rom@052D] |
| Debounce | scan twice (0E68, 0E68), accept only if both codes are equal | same (048F twice) | [ROM:pc1403/introm.bin@14B0] [ROM:pc1401/cpu-1401.rom@143A] |
| Result stored | raw matrix code at FF5E | translated code at 603A | [ROM:pc1403/introm.bin@14C9] [ROM:pc1401/cpu-1401.rom@1464] |
| Key flags | FF54: b0 key held, b1 repeat allowed (cleared when a new key is taken; set by the caller, unverified), b2 blink the cursor, b3 no repeat (a held key only blinks the cursor) and report the release (FF34 := B0, far call to bank 08 vector 406F, then b1–b4 cleared) | 6039 | [ROM:pc1403/introm.bin@14BF] [ROM:pc1403/introm.bin@1551] [ROM:pc1401/cpu-1401.rom@145C] |
| Auto-repeat counter (16 bit, low byte first, counts up to 0000) | 303E–303F: FFCE after a new key, FFFE between repeats | 603E–603F | [ROM:pc1403/introm.bin@1710] [ROM:pc1403/introm.bin@14E4] [ROM:pc1401/cpu-1401.rom@1558] |
| Release | a held key counts as released after 4 passes without it | | [ROM:pc1403/introm.bin@154C] |
| Auto power off counter | 307D–307E (low byte first), FB01 at each entry of 149A | | [ROM:pc1403/introm.bin@149A] [ROM:pc1403/introm.bin@1523] |

PC-1403 loop, read off the code [ROM:pc1403/introm.bin@149A] [ROM:pc1403/introm.bin@14D2] [ROM:pc1403/introm.bin@151F]:

- A new key (FF54 b0 clear) is stored in FF5E and returned at once (A = code, C = 0).
- A held key comes back only as an auto-repeat and only when FF54 b1 is set and the code equals FF5E. Each pass
  with the key held adds 1 to 303E–303F; the pass that finds 0000 returns the key and reloads FFFE. From FFCE the
  first repeat comes on the 51st pass, then every 3rd pass. A pass is two scans of 0E68 and restarts at 149A; it
  is not timed.
- While no key is held the CPU halts between passes (04A7: 3E00 := 7F, control port := 05) until a key or the
  512 ms timer. On each 512 ms tick (`TEST 01`) 307D–307E is counted up; with FF54 b2 the cursor is drawn (bank 09,
  4000); every 16th tick the LCD is switched off for about 0.9 ms. After 1279 ticks (655 s, about 11 min) 04E3
  powers off unless BRK is held. A pass that re-enters 149A (held key with FF54 b1 or b3 set) restarts the count
  at FB01. The times assume that the `TEST 01` flag fires once per 512 ms.
- The power switch at OFF (0F2A) powers down at once (04C6); the wait restarts after power on.

## Reading the keyboard from machine code and BASIC

- PC-1403, BASIC: `WAIT 0: PRINT "...": CALL &14BF: WAIT: K=PEEK &FF5E` returns the decimal code of the table above;
  `CALL &149A` works the same [S:SCHULZE-1403-SPB p.214]. The routine also turns the display on
  [S:SCHULZE-1403-SPB p.182]. After the call the code is also in A [S:SCHULZE-1403-SPB p.216]. 14BF is the entry of 149A after
  the debounce and takes A as the key: with FF54 b0 clear it stores A in FF5E and returns at once, without
  waiting; with b0 set (a key still held) it continues in the loop, and without FF54 b1 it waits for the release
  and then for a new key [ROM:pc1403/introm.bin@14BF].
- PC-1403, machine code: `CAL 0E68` (in the CPU ROM, no bank switch) returns C = 1 and A = code, or C = 0. It leaves
  3E00 = 00 and IA as inputs [ROM:pc1403/introm.bin@0E68]. `CAL 149A` waits and debounces.
- PC-1401: `CAL 048F` (C = 1, A = code; in CAL mode the CAL table value) [ROM:pc1401/cpu-1401.rom@048F]. Schulze notes that
  on the PC-1401/1402 a key routine can also return the shifted functions [S:SCHULZE-1403-SPB p.216]; the address is not
  given there.
- Single key by hand (PC-1403): write the KO bit to 3E00, `LIP 5C / ANIM 00 / OUTA`, short `WAIT`, `INA`, test the IA
  bit; for an IA × IA key put the lower line's bit in 5C and `OUTA` instead [ROM:pc1403/introm.bin@0E68]. Clear 3E00
  afterwards.
- Sleep until a key: PC-1403 writes 7F to 3E00 (all KO high) and 05 (DIS + HLT) to the control port
  [ROM:pc1403/introm.bin@04A7]; PC-1401 sets IB1–IB6 and writes 05 [ROM:pc1401/cpu-1401.rom@0589]. Only keys on the
  phase-2 strobes are driven during the halt.
- Power off that only BRK can undo: `CALL &04E3` on the PC-1403 (other keys while off lose the program)
  [S:SCHULZE-1403-SPB p.181-182] [ROM:pc1403/introm.bin@04E3].

## Other inputs on the key lines

| Signal | Effect | Source |
|---|---|---|
| OUT5 (gate array, 3E00 bit 7) "Japan/Export version selection" | the ROM writes 80 to 3E00, reads IA8, and clears FF16 bit 7 (Japanese mode) when IA8 is high, sets it when IA8 stays low: a missing link from OUT5 to IA8 selects the Japanese mode. An export PC-1403H has the link: FF16 reads 00 after power-on | [S:SCHULZE-1403-SPB p.277] [ROM:pc1403/introm.bin@0F3B] [HW:2026-12-01 PC-1403H] |
| Reset button | CPU pin RES; with a key held keeps the program, alone leads to `MEMORY ALL CLEAR O.K.?` | [S:SCHULZE-1403-SPB p.275] [S:LAUE-1403-SH p.108] |

## Katakana input (PC-1403 / PC-1403H)

The ROM of the export PC-1403H holds the complete Japanese mode: katakana on the display and the printer, and romaji
input. Two bits switch it on, without a change to the hardware (other models:
[Japanese-Mode.md](../Shared/Japanese-Mode.md)):

| Step | Effect | Source |
|---|---|---|
| `POKE &FF16,128` | Japanese mode, in place of the missing link above; the next power-on clears it again | [HW:2026-12-24 PC-1403H] [ROM:pc1403/introm.bin@0F3B]; the clearing: [EMU:c1403h-kana] |
| `POKE &303C,1` | katakana input, the カナ mark lights; in place of the KANA key, which the export panel lacks | [HW:2026-12-24 PC-1403H] [ROM:pc1403/extrom08.bin@5BB7] |

Example, in RUN mode after the two POKEs: `SHIFT W`, `H A R O − W A − R U D O`, `SHIFT W`, `ENTER` shows ﾊﾛ-ﾜ-ﾙﾄﾞ
(the minus sign stands in for the long vowel mark) [HW:2026-12-24 PC-1403H].

- A letter shows as itself until a vowel completes the syllable, then the kana replaces it
  [ROM:pc1403/extrom0b.bin@5761]. SHIFT + key gives its usual character, so `SHIFT W` is the quote mark.
- Commands cannot be typed while カナ is lit, their letters become kana: `POKE &303C,0` gives ERROR 1. Switching off
  and on ends the mode [EMU:c1403h-kana].
- SML toggles the small kana (303C b1) for the next syllable: SML, T, U gives ｯ [ROM:pc1403/extrom08.bin@5BCD]
  [EMU:c1403h-no-link].
- Without 303C b0, `CHR$` shows the kana as soon as FF16 b7 is set: `CHR$ 177` is ｱ [EMU:c1403h-kana].
- With the link open the ROM sets FF16 b7 itself at every start; kana strings then work in program lines, `LIST`,
  `LEN` (one per kana), and on the CE-126P with `LLIST` and `LPRINT` [EMU:c1403h-no-link].

Keys with a kana function. The first three positions have no key on the export panel
[ROM:pc1403/extrom08.bin@4240] [ROM:pc1403/extrom0b.bin@55B5]:

| Key | Code | Gives |
|---|---|---|
| KO5 × IA5 | 3F | KANA: katakana input on/off, only with FF16 b7 set |
| KO6 × IA5 | 47 | the voicing marks ﾞ and ﾟ in turn; after a lone N or M the kana ﾝ; with SHIFT the middle dot ･ |
| KO7 × IA5 | 4F | the long vowel mark ｰ; with SHIFT `\` (¥ in Japanese mode) |
| +/−, x→M, RM, M+ | 3A, 1F, 27, 2F | ｡ ｢ ｣ ､ while カナ is lit |

## Emulator model

Per `INA`: start from the IA output latch (5C) bits that are outputs; add IA m for every pressed key whose strobe line
is driven high (KO n from the last value written to 3E00 / IB n from the IB latch 5D), and for an IA × IA key add the
other line when one of its two IA lines is driven. On the PC-1403 the power switch in OFF is an IA7–IA8 key; on the
PC-1401 OFF makes IB1 read high. BRK is `TEST 08`, independent of the matrix.
