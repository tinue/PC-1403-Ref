# PC-140x ROM routines callable from machine code

Summary: PC-140x ROM routines callable from machine code, with entry conditions, and PC-1403 far calls between banks.
Scope: PC-1401 (new ROM = the dump; old-ROM addresses only where a book gives them), PC-1402 and EL-5500II (same ROM as the new PC-1401), PC-1403, PC-1403H, EL-5500III. PC-1421 not covered (own ROM). Memory maps: [PC-1401-Memory-Map.md](PC-1401-Memory-Map.md), [PC-1403-Memory-Map.md](PC-1403-Memory-Map.md); system variables: [PC-140x-System-RAM.md](PC-140x-System-RAM.md).
Sources: SCHULZE-1403-SPB, FISCHEL-1401-SH, LAUE-1403-SH, LEHMAYR-1401-ROM, HRAST-1403-NOTES, PC14XX-INTERNALS, FFXX68-INTROM, FFXX68-EXTROM08, FFXX68-EXTROM09, EDGAR-PUE-HWCE126P, OM-1403-EN, ROM:pc1401/cpu-1401.rom, ROM:pc1401/bas-1401.rom, ROM:pc1403/introm.bin, ROM:pc1403/extrom08.bin, ROM:pc1403/extrom09.bin, ROM:pc1403/extrom0a.bin, ROM:pc1403/extrom0b.bin, GH-LITTLEC, GH-SHARPTOOLS
Status: cited; most entries ROM-checked (code starts at the address and touches the named registers/addresses). No entry is emulator-verified yet.

**Evidence column (Ev.)**: **B** = book or notes only; **B+R** = book, and the ROM dump confirms that an
instruction starts there and does what is claimed in outline; **R** = found in the ROM only (by analogy with a
documented routine on the other machine), no book names it. "Dec" is the decimal number for BASIC `CALL`;
where a book prints it the source column cites that book, otherwise it is just the converted hex value.

## Calling conventions (read first)

| Rule | Detail | Source |
|---|---|---|
| Internal ROM 0000–1FFF | callable from any code with `CALL nm` (or `CAL` for 0000–1FFF); not readable with PEEK | [S:SCHULZE-1403-SPB p.181] |
| BASIC numeric work registers | "X" = internal RAM 10–17, "Y" = 18–1F, both 8-byte BCD in the fixed-variable format; 20–2F more work space. Results come back in X | [S:FFXX68-EXTROM08] [S:HRAST-1403-NOTES p.10] [S:LEHMAYR-1401-ROM p.1] |
| J = 1 | Lehmayr's and Hrast's lists assume J = 01 on entry (many helpers copy 2 bytes with `MVB`); the arithmetic wrapper leaves J = 01 | [S:LEHMAYR-1401-ROM p.1] [S:HRAST-1403-NOTES p.11] [ROM:pc1403/introm.bin@030E] |
| Errors | a failing routine puts the error number into internal RAM 34 and returns with C = 1 (see [Errors](#errors)) | [S:LEHMAYR-1401-ROM p.3] [ROM:pc1403/introm.bin@0D73] [ROM:pc1401/cpu-1401.rom@12B0] |
| 30–3F | interpreter state: the routines read and write 30–3F (sign flags in 30/31, error code 34, line address 3A/3B …). Save what you need | [ROM:pc1403/introm.bin@02CE] [S:HRAST-1403-NOTES p.11] |
| How BASIC `CALL` enters (PC-1401) | evaluates the address, builds `JP addr` at 46DB–46DD, swaps X with 46B5, calls 46DB, clears C, restores X from 46B5. Leave 46B5 alone | [ROM:pc1401/bas-1401.rom@C0D8] [ROM:pc1401/bas-1401.rom@D01E] [ROM:pc1401/bas-1401.rom@AE8F] |
| How BASIC `CALL` enters (PC-1403) | the handler runs **in bank 0B**: evaluates the address (0B28, 1609), builds `JP addr` at FF60–FF62 (1277), swaps X with FF2A (13D5), calls FF60, clears C, restores X from FF2A (13DA). Your routine starts with bank 0B selected and **must return with bank 0B selected** | [ROM:pc1403/extrom0b.bin@7937] [ROM:pc1403/introm.bin@1277] [ROM:pc1403/introm.bin@13D5] |
| X on entry | Schulze: X holds the interpreter's position in the program (low/high) | [S:SCHULZE-1403-SPB p.258] |

### PC-1403 banked ROM 4000–7FFF

Only one 16 KB bank is visible at 4000–7FFF; the latch is at 3C00 (write 08–0B; the ROM reads it back and masks
bits 0–3, bit 7 = ACK; whether bit 3 is stored is open, see PC-1403-Memory-Map.md) [S:SCHULZE-1403-SPB p.277] [ROM:pc1403/introm.bin@1D9F]. Every bank starts with a table of
3-byte `JP` vectors at 4000, 4003, 4006 … [ROM:pc1403/extrom08.bin@4000]. Hrast numbers the banks "ROM 1–4" = 08–0B
[S:HRAST-1403-NOTES p.11].

Two ways to reach a bank routine:

1. **Switch the bank yourself** (code in RAM or the internal ROM only, never from inside a bank):
   ```
   LIDP 3C00 ; LDD ; PUSH        ; save the current bank
   LIA  09   ; STD               ; select bank 09
   CALL 45AD                     ; routine in bank 09
   POP  ; ANIA 0F ; LIDP 3C00 ; STD   ; restore (the ROM masks with 0F; ANIA changes only Z)
   ```
   The internal ROM does exactly this at 1E5F for bank 09's vector 4072 [ROM:pc1403/introm.bin@1E5F]; the PC14XX notes
   show the same pattern for 4587 [S:PC14XX-INTERNALS]. Works for any address, also those without a vector.
   Remember the bank 0B rule above before you `RTN` to BASIC.
2. **The ROM's far-call trampoline** (works from anywhere, also from inside a bank): put the low byte of the vector
   address (00, 03, 06 … of 40jj) into J and `CALL` the entry for the bank:

| Entry | Dec | Bank | What it does | Source |
|---|---|---|---|---|
| 1D48 | 7496 | 08 | far call to 40jj in bank 08, then return to the caller's bank | [ROM:pc1403/introm.bin@1D48] [S:HRAST-1403-NOTES p.11] |
| 1D5E | 7518 | 09 | same, bank 09 | [ROM:pc1403/introm.bin@1D5E] [S:HRAST-1403-NOTES p.11] |
| 1D6E | 7534 | 0A | same, bank 0A | [ROM:pc1403/introm.bin@1D6E] [S:HRAST-1403-NOTES p.11] |
| 1D7A | 7546 | 0B | same, bank 0B | [ROM:pc1403/introm.bin@1D7A] [S:HRAST-1403-NOTES p.11] |
| 1E05, 1E11 (via 1E1B) | 7685, 7697 | 0A, 0B | far **jump**: selects the bank and jumps to 40jj; no return path, the bank stays switched | [ROM:pc1403/introm.bin@1E1B] |
| 1D36, 1D3A, 1D3E, 1D42, 1D46 | | 08 | preset J = 00, 06, 0C, 1E, 6F, then 1D48 | [ROM:pc1403/introm.bin@1D36] |

How the trampoline works (ROM reading, 1D48–1DEC) [ROM:pc1403/introm.bin@1D4C] [ROM:pc1403/introm.bin@1D84]:

- saves A in 30B9 and P in FF71 (`BANK_SAVE`), writes the bank number to FF8F (`BANK_NEXT`) and builds
  `79 40 jj` (= `JP 40jj`) at FF8C–FF8E (`BANK_JP`);
- pushes the current bank and the caller's return address onto a **bank stack** in RAM whose pointer is FF72/FF73
  (initialised to FF73, so the stack grows up from FF74; 3 bytes per nested call) [ROM:pc1403/extrom0a.bin@4201];
  Y is swapped with FF72 for this and restored, so Y passes through;
- selects the bank (FF8F AND 0F → 3C00), restores P and A, and `CALL`s FF8C;
- on return saves A/P again, pops the old bank and return address with X (X restored afterwards), reselects the old
  bank, restores A and P and returns.
- Passed through unchanged: A, B, I, K–N, P, X, Y, carry. Clobbered: J (= the routine's value), DP, Q, Z flag,
  30B9, FF71, FF72/73, FF8C–FF8F.

Schulze mentions the self-built program and gives 65423 (FF8F) and 65429 (FF95) as its addresses, built by the
internal ROM "from 7561" (1D89) [S:SCHULZE-1403-SPB p.189]; the ROM writes the `JP` to FF8C–FF8E and the bank to
FF8F [ROM:pc1403/introm.bin@1D89] (FF95: open question).

### PC-1403 fixed jump table 1E80–1FCF

The internal ROM ends with 4-byte slots (`JP nm` + filler 4D). The ROM's own code does not call the `JP` slots
1E80–1EAC; it looks like a stable entry table (purpose unverified). Slots 1EB4–1FCC are far-call stubs
(`LIJ jj` + jump back to `JP 1D48/1D5E/1D6E/1D7A`) [ROM:pc1403/introm.bin@1E80] [ROM:pc1403/introm.bin@1EB0].

| Slot | Dec | Goes to | Meaning |
|---|---|---|---|
| 1E80 | 7808 | 10C2 | BCD add Y + X → X |
| 1E84 | 7812 | 10D8 | BCD subtract Y − X → X |
| 1E88 | 7816 | 10E1 | BCD multiply X · Y → X |
| 1E8C | 7820 | 10EA | BCD divide Y / X → X |
| 1E90 | 7824 | far call bank 08, J = C0 | |
| 1E94 | 7828 | 04B8 | display on |
| 1E98 | 7832 | 04B4 | display off |
| 1E9C | 7836 | 0E68 | key scan |
| 1EA0, 1EA4 | 7840, 7844 | 13FB, 1410 | wait for a port-B input bit (see [11-pin](#printer-11-pin-port-tape)) |
| 1EA8 | 7848 | 13F3 | copy FF9D–FF9F (serial settings) to internal RAM 0D–0F |
| 1EAC | 7852 | 04E3 | power off |
| 1EB4–1F0C | | 1D48, J = 7E, 81, … BD, 0F | far calls into bank 08 |
| 1F14–1F1C | | 1D5E, J = 69, 63, 78 | bank 09 |
| 1F24–1F40 | | 1D6E, J = 90, 0F, 93, 0C, 57, 51, 60, 96 | bank 0A (1F28 is used by the ROM itself, [ROM:pc1403/introm.bin@0A96]) |
| 1F48–1FCC | | 1D7A, J = 18, 1B, … 7B | bank 0B |
| 1FD0 | 8144 | ROM-version routine | copies byte 7FFF of banks 09/0B to FC00/FC01 [S:SCHULZE-1403-SPB p.178] [ROM:pc1403/introm.bin@1FD0] |

Bytes 1E72–1E7D (`LIA 0C/0D/0E` + jump into the trampoline at 1D80) would select "banks" 0C–0E, i.e. latch bit 2
(BNK3, "not used" [S:SCHULZE-1403-SPB p.277]) set [ROM:pc1403/introm.bin@1E72] (purpose unknown).

## Power

| Machine | Addr | Dec | Function | In → Out / clobbers | Ev. | Source |
|---|---|---|---|---|---|---|
| both | 0035 | 53 | "power off": fills port latches 5C–5E with FF, outputs IA/IB/FO/control port, waits on `TEST 40`, then jumps to the reset code at 0000. Never returns | — | B+R | [S:FISCHEL-1401-SH p.41] [S:SCHULZE-1403-SPB p.181] [ROM:pc1401/cpu-1401.rom@0035] [ROM:pc1403/introm.bin@0035] |
| PC-1401 | 059A | 1434 | "BYE": power off | | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/cpu-1401.rom@059A] |
| PC-1401 | 05CA | 1482 | read the slide switch: Z = 0 means the switch is at OFF | A, P | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/cpu-1401.rom@05CA] |
| PC-1403 | 04E3 | 1251 | power off; Schulze: switch on again only with BRK, otherwise the program memory is cleared. ROM: fills 20–27 with A5, returns at once if `TEST 08` is set, else far-calls bank 0A (J = 8D), writes 5A to FF1E, resets the ports (130E) and writes 08 (power-off bit) to the control port | — | B+R | [S:SCHULZE-1403-SPB p.181-182] [ROM:pc1403/introm.bin@04E3] |
| PC-1403 | 04DE | 1246 | "computer off": writes 08 to the control port 5F (bit 3) | A, P | B+R | [S:HRAST-1403-NOTES p.8-9] [ROM:pc1403/introm.bin@04DE] |

Fischel gives the BRK warning for `CALL 53` on the PC-1401 [S:FISCHEL-1401-SH p.41]; Schulze gives it for 04E3 and
calls 0035 just "power off (all Sharp PCs)" [S:SCHULZE-1403-SPB p.181-182].

## Display

| Machine | Addr | Dec | Function | In → Out / clobbers | Ev. | Source |
|---|---|---|---|---|---|---|
| PC-1401 | 059E | 1438 | display off: control port := 00 | A, P; whole port byte replaced | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/cpu-1401.rom@059E] |
| PC-1401 | 05A2 | 1442 | display on with the current LCD content: control port := 01 | A, P | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/cpu-1401.rom@05A2] |
| PC-1401 | 05A4 | 1444 | A → control port 5F | A (in), P | B+R | [S:FISCHEL-1401-SH p.71] [ROM:pc1401/cpu-1401.rom@05A4] |
| PC-1403 | 04B4 | 1204 | display off: control port := 00 | A, P | B+R | [S:SCHULZE-1403-SPB p.181] [S:PC14XX-INTERNALS] [ROM:pc1403/introm.bin@04B4] |
| PC-1403 | 04B8 | 1208 | display on: control port := 01 | A, P | B+R | [S:SCHULZE-1403-SPB p.181] [ROM:pc1403/introm.bin@04B8] |
| PC-1403 | 04BA | 1210 | A → control port 5F | A (in), P | B+R | [S:HRAST-1403-NOTES p.4] [ROM:pc1403/introm.bin@04BA] |
| PC-1401 | 8015 | 32789 | PRINT: ASCII characters in 10–1F to the display (vector → CD5F) | P, Q, DP, A, B, X, Y, L, V, W | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/bas-1401.rom@8015] |
| PC-1401 | A1AB | 41387 | display on and set the BUSY mark | A, DP, I | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/bas-1401.rom@A1AB] |
| PC-1401 | C53E | 50494 | show the current display as after PRINT with WAIT | A, B, P, K, L, Q | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/bas-1401.rom@C53E] |
| PC-1401 | 1609 | 5641 | graphics code: X+1 := start of the 5-byte column pattern for character A | A, B, W, X, Q, P | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/cpu-1401.rom@1609] |
| PC-1403 | 45AD, bank 09 (vector 4075) | 17837 | write 24 characters from internal RAM 10–27 to the LCD (character → 5 columns, the LCD's block order is handled) | in: M (0A) is compared with each character's address (cursor handling, unverified): set it outside 10–27, the ROM's own path sets F9; clobbers A, B, K, L, X, Y, P | R | [ROM:pc1403/extrom09.bin@45AD] [S:FFXX68-EXTROM09] |
| PC-1403 | 45B1, bank 09 (vector 406F) | 17841 | same, first character at the internal-RAM address in K; Hrast: "prints text on the screen" | K, M as above | B+R | [S:HRAST-1403-NOTES p.11] [ROM:pc1403/extrom09.bin@45B1] |
| PC-1403 | 4587, bank 09 | 17799 | display a 00-terminated string of up to 24 characters at internal RAM 10 (no length check). ROM: tests flags in FF55 first and may skip to 45AD | | B+R | [S:PC14XX-INTERNALS] [ROM:pc1403/extrom09.bin@4587] |
| PC-1403 | 1D58 | 7512 | show the text in internal RAM 10–27 (24 characters): `LIJ 06`, then the bank-09 far call 1D5E to vector 4006 = `JP 457A` | | B+R | [S:GH-SHARPTOOLS] [ROM:pc1403/introm.bin@1D58] [ROM:pc1403/extrom09.bin@4006] |
| PC-1403 | 60EB, bank 0B | 24811 | like 45B1 but the text starts at internal RAM 18, with a short pause afterwards | | B+R | [S:HRAST-1403-NOTES p.11] [ROM:pc1403/extrom0b.bin@60EB] |
| PC-1403 | 612A, bank 0B | 24874 | as 60EB without the pause | | B+R | [S:HRAST-1403-NOTES p.9] [S:HRAST-1403-NOTES p.11] [ROM:pc1403/extrom0b.bin@612A] |
| PC-1403 | 6111, bank 0B | 24849 | fill 18–2F with spaces (20) | | B+R | [S:HRAST-1403-NOTES p.9] [ROM:pc1403/extrom0b.bin@6111] |
| PC-1403 | 5A09 (Hrast) / 5A04, bank 0B | 23049 / 23044 | clear the display memory: 5A04 = `LIA 00; LIDP 3000; LII 3B; FILD` …; Hrast's 5A09 enters after `LIA 00; LIDP 3000`, so it needs A = 00 and DP = 3000 | | B+R | [S:HRAST-1403-NOTES p.5] [ROM:pc1403/extrom0b.bin@5A04] |
| PC-1403 | 6105, bank 0B | 24837 | set the BUSY mark (starts with `LIDP 303D`) | | B+R | [S:HRAST-1403-NOTES p.5] [ROM:pc1403/extrom0b.bin@6105] |

Status-segment bytes (BUSY, DEF, RUN …) and the LCD column layout: [PC-1403-Memory-Map.md](PC-1403-Memory-Map.md),
[PC-1401-Memory-Map.md](PC-1401-Memory-Map.md).

Graphics tricks for the PC-1401 from Fischel (switch the display on so that `POKE`d columns show): `CALL 44552`
(old) / `44654` (new), `CALL 44562` / `44665`, `CALL 37102` (both; stops the program), `CALL 45253` / `45365`
(graphics stay after BRK) [S:FISCHEL-1401-SH p.41] [S:FISCHEL-1401-SH p.71]. In the new-ROM dump 44654 (AE6E)
and 37102 (90EE) are **inside** instructions, 44665 (AE79) and 45365 (B135) are instruction starts in the middle
of BASIC routines [ROM:pc1401/bas-1401.rom@AE6D] [ROM:pc1401/bas-1401.rom@90ED] [ROM:pc1401/bas-1401.rom@AE79]
[ROM:pc1401/bas-1401.rom@B135]. They work by side effect; prefer 05A2 or Birkicht's own code
`&12,&5F,&61,&01,&DF,&37` (`LIP 5F; ORIM 01; OUTC; RTN`, keeps the other control bits) [S:FISCHEL-1401-SH p.41].

## Keyboard

| Machine | Addr | Dec | Function | In → Out / clobbers | Ev. | Source |
|---|---|---|---|---|---|---|
| PC-1401 | 048F | 1167 | get key, no wait. BASIC mode: A = matrix key code; CAL mode: A = calculator code | A, B, K, L, V, Q, P, DP, ports; Q and X too in CAL mode | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/cpu-1401.rom@048F] |
| PC-1401 | 141F | 5151 | the system's key loop: display on, wait for a key, store the BASIC code of the key in the key buffer. Lehmayr: use only with the RUN flag set | I, J, A, B, X, Y, K, L … | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/cpu-1401.rom@141F] |
| PC-1403 | 0E68 | 3688 | get key, no wait: A = key code, C = 1 key pressed, C = 0 none. Starts like 048F (`LIA 54; TEST 08`) | | B+R | [S:HRAST-1403-NOTES p.4] [S:HRAST-1403-NOTES p.9] [ROM:pc1403/introm.bin@0E68] |
| PC-1403 | 0F2A | 3882 | raw key-matrix strobe (writes 40 to IA, clears the strobe latch 3E00, reads IA) | | R | [ROM:pc1403/introm.bin@0F2A] [S:FFXX68-INTROM] |
| PC-1403 | 149A | 5274 | wait for a key, display on, key code to FF5E (65374) | | B+R | [S:SCHULZE-1403-SPB p.182] [S:SCHULZE-1403-SPB p.214] [S:HRAST-1403-NOTES p.4] [ROM:pc1403/introm.bin@149A] |
| PC-1403 | 1494 | 5268 | wait for a key with the display on: control port := 03 (`LIA 03; CAL 04BA`), then the 149A wait; key code in FF5E. LittleC's `key_wait` and SharpTools' compiler use it (the latter citing Kuhlmann's *PC-1403 Maschinensprache Handbuch*, ch. 8) | | B+R | [S:GH-LITTLEC] [S:GH-SHARPTOOLS] [ROM:pc1403/introm.bin@1494] |
| PC-1403 | 14BF | 5311 | Schulze: same as 149A. ROM: 14BF is a later entry into the same routine (it stores the code to FF5E and calls 1710), not a copy | | B+R | [S:SCHULZE-1403-SPB p.182] [S:SCHULZE-1403-SPB p.214] [ROM:pc1403/introm.bin@14BF] |

Schulze's BASIC idiom: `WAIT 0: PRINT "…": CALL 5311: WAIT: K=PEEK 65374`; reset WAIT afterwards or PRINT stops
showing text [S:SCHULZE-1403-SPB p.214]. Key-code tables: [S:SCHULZE-1403-SPB p.214-216].

## Sound

| Machine | Addr | Dec | Function | In → Out / clobbers | Ev. | Source |
|---|---|---|---|---|---|---|
| PC-1401 | 0AC3 | 2755 | waits for the timer flag (`TEST 02`), then sets control-port bits 4–6: C = 0 → 20 (2 kHz on Xout), C = 1 → 30 (4 kHz). The tone keeps sounding until 5F is rewritten; display bit kept, bits 1–3 cleared. This is also the tape bit writer | in: C; clobbers P | B+R | [S:FISCHEL-1401-SH p.41] [ROM:pc1401/cpu-1401.rom@0AC3] |
| PC-1401 | 0AC2 | 2754 | `SR` (A → C) then 0AC3 | A | R | [ROM:pc1401/cpu-1401.rom@0AC2] |
| PC-1403 | 09D9 | 2521 | same code as PC-1401 0AC3 | in: C | R | [ROM:pc1403/introm.bin@09D9] |
| PC-1403 | 0A17, 0A1B | 2583, 2587 | steady 4 kHz (bits 4–5) for B = 03 / 0F outer loops of F9 timer ticks, BRK aborts; only callers are in bank 0A (tape code), so probably the tape lead-in (unverified) | | R | [ROM:pc1403/introm.bin@0A17] |
| PC-1403 | 5AFE, bank 09 (vector 4009) | 23294 | the BASIC `BEEP` statement body (evaluates the argument at X first with 0B28, so it is not a plain ML call) | | R | [ROM:pc1403/extrom08.bin@40ED] [ROM:pc1403/extrom09.bin@5AFE] |

Birkicht's PC-1401 beep: `POKE x,2,209,234,195,55: CALL x` = `LIA D1; CAL 0AC3; RTN`, short beep, usable in a
FOR loop [S:FISCHEL-1401-SH p.41]. Laue's PC-1403 tone routines drive the control port directly (`LIP 5F; ORIM 20;
OUTC` + delay loop; 20 = 2 kHz, 30 = 4 kHz, 10 = Xout high) [S:LAUE-1403-SH p.33-34]. Hrast's BEEP keyword address
23194 (5A9A, bank 09) is inside a routine in the dump [S:HRAST-1403-NOTES p.7] [ROM:pc1403/extrom09.bin@5A9A].

## BCD arithmetic and conversion

Operands are 8-byte BCD numbers in X (10–17) and Y (18–1F). The wrappers below handle the signs (02CE before,
02F5 after) and save R + 2 in a system byte, so that an overflow can unwind the stack and return to *your* caller
with C = 1 and the error code in 34 [ROM:pc1403/introm.bin@02CE] [ROM:pc1403/introm.bin@0D60]
[ROM:pc1401/cpu-1401.rom@02CA]. They clobber 10–2F, 30, 31, A, B, I, P, Q; J = 01 on return.

| Machine | Addr | Dec | Function | Ev. | Source |
|---|---|---|---|---|---|
| PC-1403 | 10C2 | 4290 | Y + X → X | B+R | [S:HRAST-1403-NOTES p.10] [S:FFXX68-INTROM] [ROM:pc1403/introm.bin@10C2] |
| PC-1403 | 10D8 | 4312 | Y − X → X | B+R | [S:HRAST-1403-NOTES p.10] [S:FFXX68-INTROM] [ROM:pc1403/introm.bin@10D8] |
| PC-1403 | 10E1 | 4321 | X · Y → X | B+R | [S:HRAST-1403-NOTES p.10] [ROM:pc1403/introm.bin@10E1] |
| PC-1403 | 10EA | 4330 | Y / X → X | B+R | [S:HRAST-1403-NOTES p.10] [ROM:pc1403/introm.bin@10EA] |
| PC-1403 | 10BE, 10D3, 10DF, 10E8 | | the BASIC operator entries: first load the BASIC variable named by FF37 into Y (0DDE/1345); `+` jumps to string concatenation, `−` to error 9 when the operand is a string | R | [S:FFXX68-INTROM] [ROM:pc1403/introm.bin@10BE] [ROM:pc1403/introm.bin@0DDE] |
| PC-1401 | 8433 | 33843 | Y + X → X (wrapper around vector 8054 → 0748) | R | [ROM:pc1401/bas-1401.rom@8433] [ROM:pc1401/bas-1401.rom@8054] |
| PC-1401 | 844A | 33866 | Y − X → X (vector 8051 → 0746) | R | [ROM:pc1401/bas-1401.rom@844A] |
| PC-1401 | 8454 | 33876 | X · Y → X (vector 805A → 07AA) | R | [ROM:pc1401/bas-1401.rom@8454] |
| PC-1401 | 845E | 33886 | Y / X → X (vector 8060 → 07E2) | R | [ROM:pc1401/bas-1401.rom@845E] |

The PC-1401 wrappers have exactly the PC-1403 layout (string test, sign routine at 02CA/02F1, operation, sign
fix), so the operand roles are taken over from the PC-1403 (unverified on the PC-1401). Hrast's other page lists
10C0 and 10D5 for + and − [S:HRAST-1403-NOTES p.8]; those are 2–3 bytes earlier (a `JRC` to the string path,
a `JPC` to error 9) and work only with C = 0 on entry [ROM:pc1403/introm.bin@10C0] [ROM:pc1403/introm.bin@10D5].
ffxx68 lists further bank-08 maths entries (4A52, 4A5A, 4A62, 4A69, vectors 40C0, 40B1, 40AE) as unverified
[S:FFXX68-EXTROM08] [ROM:pc1403/extrom08.bin@4A52].

Register helpers (all B+R unless marked):

| Machine | Addr | Dec | Function | Source |
|---|---|---|---|---|
| PC-1403 | 0143 / 014F / 0149 | 323 / 335 / 329 | 0 → Y / X / 20–27 | [S:HRAST-1403-NOTES p.9] [ROM:pc1403/introm.bin@0143] [ROM:pc1403/introm.bin@014F] |
| PC-1403 | 0169 | 361 | 1 → Y | [S:HRAST-1403-NOTES p.9] [ROM:pc1403/introm.bin@0169] |
| PC-1403 | 01E6 / 01CA | 486 / 458 | X → Y / Y → X (ffxx68's comment on 01CA says the opposite; the `LP 10; LIQ 18; MVW` agrees with Hrast) | [S:HRAST-1403-NOTES p.8-9] [ROM:pc1403/introm.bin@01CA] [ROM:pc1403/introm.bin@01E6] |
| PC-1403 | 027F | 639 | X ⇄ Y | [S:HRAST-1403-NOTES p.9] [S:FFXX68-INTROM] [ROM:pc1403/introm.bin@027F] |
| PC-1403 | 0624, 06B0, 078A, 0790 | 1572, 1712, 1930, 1936 | constants into Y: 0.6, 0.9, 180/π, π | [S:HRAST-1403-NOTES p.8] [S:HRAST-1403-NOTES p.10] [ROM:pc1403/introm.bin@0624] |
| PC-1401 | 00F2 / 00FE / 0113 | 242 / 254 / 275 | 0 → Y / 0 → X / 1 → Y (same code as PC-1403 0143/014F/0169) (R) | [ROM:pc1401/cpu-1401.rom@00F2] [ROM:pc1401/cpu-1401.rom@0113] |
| PC-1401 | 019A, 0180, 018C, 01A8, 01B6, 01C2, 01C7, 01DF | | 8-byte moves between 10, 18, 20, 28 (I = 7; P, Q) | [S:LEHMAYR-1401-ROM p.1] [ROM:pc1401/cpu-1401.rom@019A] |
| PC-1401 | 01F3 | 499 | X ⇄ Y (same code as PC-1403 027F) (R) | [ROM:pc1401/cpu-1401.rom@01F3] |
| PC-1401 | 0B19 | 2841 | compare BCD 18 and 20, or strings: C and Z set (P, A, B) | [S:LEHMAYR-1401-ROM p.1] [ROM:pc1401/cpu-1401.rom@0B19] |

Conversions:

| Machine | Addr | Dec | Function | Ev. | Source |
|---|---|---|---|---|---|
| PC-1403 | 1609 | 5641 | BCD X → 16-bit binary in 18 (low) / 19 (high); error 3 (C = 1) when out of range or not an integer; error 9 for a string | B+R | [S:HRAST-1403-NOTES p.8-9] [ROM:pc1403/introm.bin@1609] [ROM:pc1403/introm.bin@1673] |
| PC-1403 | 15FA | 5626 | same with mode 0C (Lehmayr's one-byte variant on the PC-1401) (unverified) | R | [ROM:pc1403/introm.bin@15FA] |
| PC-1403 | 160F | 5647 | Hrast: BCD → signed binary −32768…32767 (entry after the mode byte is set; mode in 32 must be set by the caller) | B+R | [S:HRAST-1403-NOTES p.8] [ROM:pc1403/introm.bin@160F] |
| PC-1403 | 144D | 5197 | signed binary in 18/19 → BCD X | B+R | [S:HRAST-1403-NOTES p.8-9] [S:FFXX68-INTROM] [ROM:pc1403/introm.bin@144D] |
| PC-1403 | 1446 | 5190 | unsigned binary (0–65535) in 18/19 → BCD X; 144D is the signed entry | B+R | [S:FFXX68-INTROM] [S:GH-LITTLEC] [ROM:pc1403/introm.bin@1446] |
| PC-1401 | 1664 | 5732 | BCD at 10 → 2 bytes L/H in 18/19 (same code as PC-1403 1609); also 165D (line numbers only), 1649 | B+R | [S:LEHMAYR-1401-ROM p.3] [ROM:pc1401/cpu-1401.rom@1664] |
| PC-1401 | 1655 | 5717 | BCD at 10 → one byte in 18 | B+R | [S:LEHMAYR-1401-ROM p.3] [ROM:pc1401/cpu-1401.rom@1655] |
| PC-1401 | 13CC | 5068 | signed binary 18/19 → BCD at 10 (same code as PC-1403 144D); Lehmayr's nearby entry 13C5 sets a flag first | R | [ROM:pc1401/cpu-1401.rom@13CC] [S:LEHMAYR-1401-ROM p.3] |
| PC-1401 | C917, C91E | 51479, 51486 | 2-byte H/L number at X+1 → decimal ASCII from Y+1 (A, B, X, Y, K, I, 10–27) | B+R | [S:LEHMAYR-1401-ROM p.3] [ROM:pc1401/bas-1401.rom@C917] |
| PC-1401 | A245 | 41541 | text constant at X+1 (X at the opening `"`) → 10–17 in fixed-variable string format | B+R | [S:LEHMAYR-1401-ROM p.3] [ROM:pc1401/bas-1401.rom@A245] |
| PC-1401 | D329 | 54057 | evaluate a numeric or string BASIC expression from X: number → 10 (BCD), string → (15/16) with length in 17; C = 1 on error | B+R | [S:LEHMAYR-1401-ROM p.3] [ROM:pc1401/bas-1401.rom@D329] |
| PC-1403 | 0B28 | 2856 | the same evaluator (identical first bytes `LIDP WAIT_FLAG; ANID CF; ORID 20`); Hrast: "from address X → 10–17" | B+R | [S:HRAST-1403-NOTES p.4] [ROM:pc1403/introm.bin@0B28] |

A number → decimal-string routine for the PC-1403 is not located yet.

### PC-1403 matrix routines (bank 0B)

Hrast's list; X, Y, M are the matrix variables of the PC-1403 matrix mode, n is a scalar from the BASIC variable X
[S:HRAST-1403-NOTES p.13]. All addresses are instruction starts in bank 0B [ROM:pc1403/extrom0b.bin@65FD].

| Addr | Dec | Operation | Addr | Dec | Operation |
|---|---|---|---|---|---|
| 65FD | 26109 | X + Y → X | 6629 | 26153 | n · X → X |
| 6602 | 26114 | X − Y → X | 662E | 26158 | n · X⁻¹ → X |
| 6607 | 26119 | X · Y → X | 6633 | 26163 | X ⇄ Y |
| 660C | 26124 | X · Y⁻¹ → X | 663B | 26171 | transpose X |
| 6614 | 26132 | X⁻¹ → X | 6640 | 26176 | det X → X (result also at FC40–FC4B) |
| 661C | 26140 | n + X → X | 6645 | 26181 | −X → X |
| 6624 | 26148 | n − X → X | 664A | 26186 | X² → X |
| 664F | 26191 | X → M | 6657 | 26199 | M → X |
| 665C | 26204 | X + M → X | | | |

## Printer, 11-pin port, tape

| Machine | Addr | Dec | Function | In → Out / clobbers | Ev. | Source |
|---|---|---|---|---|---|---|
| PC-1401 | A7FA | 43002 | send the byte in A to the printer (CE-126P protocol on the 11-pin port) | IB, FO, A, B, P, DP, Q | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/bas-1401.rom@A7FA] |
| PC-1401 | 804E | 32846 | LPRINT: ASCII characters 10–27 to the printer, with 0D (vector → A944) | A, B, K, L, Q, P | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/bas-1401.rom@804E] |
| PC-1401 | A984 (old ROM A920) | 43396 | Pühringer: "prints a line". ROM: sends 0D and 0E through A7FA and returns | | B+R | [S:EDGAR-PUE-HWCE126P] [ROM:pc1401/bas-1401.rom@A984] |
| PC-1403 | 4A13, bank 09 | 18963 | send A to the printer: same structure as PC-1401 A7FA (`LIDP FF52; STD; …; LIP 5F; ANIM 01; OUTC`); no bank vector | | R | [ROM:pc1403/extrom09.bin@4A13] |
| PC-1403 | 1D5E with J = 78 | 7518 | far call to bank-09 vector 4078 = `JP 4C63`: print the 24 characters of internal RAM 10–27 on the CE-126P (used so by SharpTools' compiler) | | B+R | [S:GH-SHARPTOOLS] [ROM:pc1403/extrom09.bin@4078] |
| PC-1401 | 803F | 32831 | tape (remote) on; C = 1 on error (vector → A863) | A, B, DP, P | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/bas-1401.rom@803F] |
| PC-1401 | 8042 | 32834 | tape (remote) off (vector → A867) | A, B, DP, P | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/bas-1401.rom@8042] |
| PC-1401 | A863 / A864 (old ROM 43007 / 43008) | 43107 / 43108 | CE-126P remote relay on / off. A863 = target of 803F. A864 is the operand byte of `LIA 10`: it executes as a 3-byte `LIDP` and falls into A867 (relay off), a 1-byte-skip trick | | B+R | [S:EDGAR-PUE-HWCE126P] [ROM:pc1401/bas-1401.rom@A863] [ROM:pc1401/bas-1401.rom@A867] |
| PC-1401 | 0AD8 / D3B2 | 2776 / 54194 | write the byte in A to tape (D3B2 adds a 2 ms pause) | A, B, P, Q | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/cpu-1401.rom@0AD8] [ROM:pc1401/bas-1401.rom@D3B2] |
| PC-1401 | 0AD5 / D3AF | 2773 / 54191 | write the check byte (from 0B) | | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/cpu-1401.rom@0AD5] |
| PC-1401 | 0AEC | 2796 | add A to the checksum in 0B | P, C | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/cpu-1401.rom@0AEC] |
| PC-1401 | A1D5 | 41429 | tape on, lead tone, send name and check byte (name in 20–27) | A, B, K, V, W, P, DP | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/bas-1401.rom@A1D5] |
| PC-1401 | A0E6 | 41190 | read one byte from tape; Lehmayr: 46B7 must hold R − 2, 46E3 the BASIC end and 46B9 the interpreter pointer, because the error exit uses them | I, J, A, B, 10–13, P, Q, DP | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/bas-1401.rom@A0E6] |
| PC-1401 | A1FD | 41469 | read a name (expected name in 18–1F) | | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/bas-1401.rom@A1FD] |
| PC-1403 | 09EE / 09EB | 2542 / 2539 | write A / the check byte (0B) to tape: same code as PC-1401 0AD8 / 0AD5 | | R | [ROM:pc1403/introm.bin@09EE] |
| PC-1403 | 13FB, 1410 | 5115, 5136 | poll port B (bit 2, resp. bit 0) until it changes; BRK (`TEST 08`) aborts with C = 1 and bit 5 of 35 set. Part of the jump table; probably the printer/serial handshake (unverified) | A ⇄ B on entry | R | [ROM:pc1403/introm.bin@13FB] [ROM:pc1403/introm.bin@141F] |

The 11-pin protocol itself: [../Shared/11-Pin-Port.md](../Shared/11-Pin-Port.md); tape format:
[../Shared/Tape-Format.md](../Shared/Tape-Format.md). PC-1403 tape-read and remote routines are not located yet.

## Errors

| Machine | Addr | Dec | Error | Ev. | Source |
|---|---|---|---|---|---|
| PC-1401 | 12B4 | 4788 | 1 | B+R | [S:LEHMAYR-1401-ROM p.3] [ROM:pc1401/cpu-1401.rom@12B4] |
| PC-1401 | 12AE | 4782 | 2 (12A2 = 2 after resetting R from 46BC) | B+R | [S:LEHMAYR-1401-ROM p.3] [ROM:pc1401/cpu-1401.rom@12A2] |
| PC-1401 | 12B8, 12BC, 12C0, 12C4, 12C8, 12CC, 12D0 | 4792 … 4816 (+4 each) | 3 … 9 | B+R | [S:LEHMAYR-1401-ROM p.3] [ROM:pc1401/cpu-1401.rom@12D0] |
| PC-1403 | 0D77 | 3447 | 1 | R | [ROM:pc1403/introm.bin@0D77] |
| PC-1403 | 0D71 / 0D60 | 3441 / 3424 | 2 (0D60 first resets R from FF46, the level saved by the arithmetic wrapper) | R | [ROM:pc1403/introm.bin@0D60] |
| PC-1403 | 0D7B, 0D7F, 0D83, 0D87, 0D8B, 0D8F, 0D93 | 3451 … 3475 (+4 each) | 3 … 9 | R | [ROM:pc1403/introm.bin@0D7B] [ROM:pc1403/introm.bin@0D93] |

Each entry does `LIA n; LP 34; EXAM; SC; RTN`: the code goes to internal RAM 34, C = 1, and control returns to the
caller, which passes C up to the interpreter. 0D60/12A2 also check a mode flag first and in that case continue in
an error display routine (PC-1403: bank 0B, 4000; PC-1401: vector 8063) [ROM:pc1403/introm.bin@0D97]
[ROM:pc1401/cpu-1401.rom@12A6]. Meaning of the codes (1 syntax, 2 calculation, 3 dimension/argument, 4 line
number, 5 nesting, 6 memory overflow, 7 PRINT USING, 8 I/O device, 9 other) [S:OM-1403-EN p.199-200]; full table in
[PC-140x-BASIC.md](PC-140x-BASIC.md). PC-1403 message texts: 6131 (bank 0B) prints the text for the code in A
(1 IMPOSSIBLE CALC., 2 MEMORY OVER, 3 DIV. BY ZERO, 4 OVERFLOW, 0 or above 5: ERROR) [S:HRAST-1403-NOTES p.11]
[ROM:pc1403/extrom0b.bin@6131].

## BASIC program and variables

| Machine | Addr | Dec | Function | In → Out | Ev. | Source |
|---|---|---|---|---|---|---|
| PC-1401 | BAEC | 47852 | find a BASIC line: line number already evaluated → start address in 3A/3B (3C/3D line number); save X first with 123E | X | B+R | [S:LEHMAYR-1401-ROM p.3] [ROM:pc1401/bas-1401.rom@BAEC] |
| PC-1403 | 6FB6, bank 08 (vector 4066) | 28598 | line address for the line number in X (10–17) → 3A/3B | | B+R | [S:HRAST-1403-NOTES p.11] [ROM:pc1403/extrom08.bin@6FB6] [ROM:pc1403/extrom08.bin@4066] |
| PC-1403 | 75CF, bank 08 (vector 4078) | 30159 | same, +2 → 3A/3B, keeps X (swaps X with 38/39 via 0D4A) | | B+R | [S:HRAST-1403-NOTES p.11] [ROM:pc1403/extrom08.bin@75CF] |
| PC-1401 | 1643 | 5699 | BASIC start pointer (46E1) → X | A, B, P, Q, DP | B+R | [S:LEHMAYR-1401-ROM p.3] [ROM:pc1401/cpu-1401.rom@1643] |
| PC-1403 | 15A5 | 5541 | FF98 (start of the current program block) → X; Hrast: "begin of program → X" | | B+R | [S:HRAST-1403-NOTES p.11] [ROM:pc1403/introm.bin@15A5] |
| PC-1403 | 15AB | 5547 | FF01 (BASIC start pointer) → X | | R | [ROM:pc1403/introm.bin@15AB] |
| PC-1401 | 0A6D | 2669 | end of statement? X to the next byte; at `:` or 0D: C = 0, else A = (X+1), C = 1 | | B+R | [S:LEHMAYR-1401-ROM p.3] [ROM:pc1401/cpu-1401.rom@0A6D] |
| PC-1401 | 19C1, 1A60, 178B | | variable name at X → type bits in 33 / storage for a variable / search an array or two-letter variable | | B+R | [S:LEHMAYR-1401-ROM p.3] [ROM:pc1401/cpu-1401.rom@19C1] |
| PC-1403 | 19DE | 6622 | address − 1 of the variable whose name starts at X → Y | | B+R | [S:HRAST-1403-NOTES p.4] [ROM:pc1403/introm.bin@19DE] |
| PC-1403 | 64C2 / 64C7, bank 08 | 25794 / 25799 | store X (10–17) to the last used variable (FF2E) / to Y+1…Y+8 (LET) | | B+R | [S:HRAST-1403-NOTES p.11] [ROM:pc1403/extrom08.bin@64C2] |
| PC-1401 | C1B9, D031, C373 | 49593, 53297, 50035 | RESTORE / clear RETURN and NEXT stacks / CLEAR arrays | | B+R | [S:LEHMAYR-1401-ROM p.3] [ROM:pc1401/bas-1401.rom@C1B9] |
| PC-1401 | AEAC | 44716 | clear the input buffer | A, DP, I | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/bas-1401.rom@AEAC] |
| PC-1403 | 5BF3, bank 08 (vector 4006) | 23539 | the BASIC interpreter loop (Schulze) | | B+R | [S:SCHULZE-1403-SPB p.189] [ROM:pc1403/extrom08.bin@4006] |

Pointer helpers, PC-1403 (all B+R): 0398 = BA → Y, 039D = BA → X, 03AE = BA − 1 → Y, 03A6 = BA − 1 → X (A = low,
B = high), 03A2 = FEAF → X (input buffer − 1), 03AA = FEAF → Y, 0D4A = X ⇄ 38/39, 1589 = X → Y, 158E = Y → X,
13D5 = X ⇄ FF2A, 13DA = FF2A → X, 1585 = Z set when X holds a string (14 = D0)
[S:HRAST-1403-NOTES p.4] [S:HRAST-1403-NOTES p.9] [S:HRAST-1403-NOTES p.11] [ROM:pc1403/introm.bin@0398]
[ROM:pc1403/introm.bin@0D4A] [ROM:pc1403/introm.bin@1585]. 1593: Hrast writes "38/39 → X"
[S:HRAST-1403-NOTES p.8] [S:HRAST-1403-NOTES p.11], but the code is `LP 38; LIQ 04; MVB`, i.e. **X → 38/39**, the
same as the PC-1401's "LD R38,X" at 15F8 [ROM:pc1403/introm.bin@1593] [S:LEHMAYR-1401-ROM p.1] (open question).
PC-1401 equivalents (Lehmayr; P and Q changed): 15F3 = Y → X, 15EE = X → Y, 0267 = BA → X, 0264 = BA → Y,
026C = input buffer → X+1, 0274 = input buffer → Y+1, 15F8 = X → 38/39, 123E = X ⇄ 38/39, 1321 / 132C = push / pop X
[S:LEHMAYR-1401-ROM p.1-2] [ROM:pc1401/cpu-1401.rom@15F3] [ROM:pc1401/cpu-1401.rom@0267]
[ROM:pc1401/cpu-1401.rom@123E].
