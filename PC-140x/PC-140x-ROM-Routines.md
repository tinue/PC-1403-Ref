# PC-140x ROM routines callable from machine code

Summary: PC-140x ROM routines callable from machine code, with entry conditions, and PC-1403 far calls between banks.
Scope: PC-1401 (new ROM = the dump; old-ROM addresses only where a book gives them), PC-1402 and EL-5500II (same ROM as the new PC-1401), PC-1403, PC-1403H, EL-5500III. PC-1421 not covered (own ROM). Memory maps: [PC-1401-Memory-Map.md](PC-1401-Memory-Map.md), [PC-1403-Memory-Map.md](PC-1403-Memory-Map.md); system variables: [PC-140x-System-RAM.md](PC-140x-System-RAM.md).
Sources: SCHULZE-1403-SPB, FISCHEL-1401-SH, LAUE-1403-SH, LEHMAYR-1401-ROM, HRAST-1403-NOTES, PC14XX-INTERNALS, FFXX68-INTROM, FFXX68-EXTROM08, FFXX68-EXTROM09, EDGAR-PUE-HWCE126P, OM-1403-EN, ROM:pc1401/cpu-1401.rom, ROM:pc1401/bas-1401.rom, ROM:pc1403/introm.bin, ROM:pc1403/extrom08.bin, ROM:pc1403/extrom09.bin, ROM:pc1403/extrom0a.bin, ROM:pc1403/extrom0b.bin, GH-LITTLEC, GH-SHARPTOOLS
Status: cited; ROM-verified: the PC-1403 tape, 11-pin, CE-140F, serial and key-wait entries, the helpers at 13xx–15xx, the far call, the power entries, the conversions 15FA–160F, the constants 0796–0825 and the bank-09 LCD routines (read in the commented ROM disassembly); the other entries ROM-checked (code starts at the address and touches the named registers/addresses). No entry is emulator-verified yet.

**Evidence column (Ev.)**: **B** = book or notes only; **B+R** = book, and the ROM dump confirms that an
instruction starts there and does what is claimed in outline; **R** = found in the ROM only (by analogy with a
documented routine on the other machine, or from the commented disassembly), no book names it. "Dec" is the decimal number for BASIC `CALL`;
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
| How BASIC `CALL` enters (PC-1403) | the handler runs **in bank 0B**: evaluates the address (0B28, 1609), builds `JP addr` at FF60–FF62 (1277), stores X in FF2A (13D5), calls FF60, clears C, reloads X from FF2A (13DA). Your routine starts with bank 0B selected and **must return with bank 0B selected** | [ROM:pc1403/extrom0b.bin@7937] [ROM:pc1403/introm.bin@1277] [ROM:pc1403/introm.bin@13D5] |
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
| 1DED, 1DF9 | 7661, 7673 | 08, 09 | the same far jump for banks 08 and 09 (`FARJUMP_08/09`); nothing in the ROM uses them | [ROM:pc1403/introm.bin@1DED] [ROM:pc1403/introm.bin@1DF9] |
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
- Passed through unchanged: A, B, I, K–N, P, X, Y, carry. Clobbered: J (= the routine's value), DP, Q, 30B9, FF71,
  FF72/73, FF8C–FF8F. Z is always NZ on return (the last flag-setting step masks the saved, non-zero bank value).
- The target must return with **J = 1**: the unwinding `EXBD`s move J + 1 bytes with the J the target left
  [ROM:pc1403/introm.bin@1DCC].
- Each nested call takes a 3-byte frame (old 3C00 value, return address) from FF74 up; only 7 frames fit before
  the 8th reaches the flag byte FF8B and a 9th the jump at FF8C, and nothing checks the depth
  [ROM:pc1403/introm.bin@1D84].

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
| 1EA0, 1EA4 | 7840, 7844 | 13FB, 1410 | wait for serial CS / CD high (see [serial port](#pc-1403-serial-port)) |
| 1EA8 | 7848 | 13F3 | copy FF9D–FF9F (serial settings) to internal RAM 0D–0F |
| 1EAC | 7852 | 04E3 | power off |
| 1EB4–1F0C | | 1D48, J = 7E, 81, … BD, 0F | far calls into bank 08 |
| 1F14–1F1C | | 1D5E, J = 69, 63, 78 | bank 09: 587E print buffer to the serial port, 4B43 printer init, 4C63 print 10–27 [ROM:pc1403/extrom09.bin@4063] |
| 1F24–1F40 | | 1D6E, J = 90, 0F, 93, 0C, 57, 51, 60, 96 | bank 0A: 6306 11-pin code 10, 630A LCD off + code 00 (1F28, used by the ROM itself [ROM:pc1403/introm.bin@0A96]), 50D0 / 50EE serial open / close, 4A19 / 4919 serial send / receive, 4875 line end, 4833 number → text [ROM:pc1403/extrom0a.bin@4000] |
| 1F48–1FCC | | 1D7A, J = 18, 1B, … 7B | bank 0B |
| 1FD0 | 8144 | ROM-version routine | copies byte 7FFF of banks 09/0B to FC00/FC01 [S:SCHULZE-1403-SPB p.178] [ROM:pc1403/introm.bin@1FD0] |

Bytes 1E72–1E7D (`LIA 0C/0D/0E` + jump into the trampoline at 1D80) would select "banks" 0C–0E, i.e. latch bit 2
(BNK3, "not used" [S:SCHULZE-1403-SPB p.277]) set [ROM:pc1403/introm.bin@1E72] (purpose unknown).

## Power

| Machine | Addr | Dec | Function | In → Out / clobbers | Ev. | Source |
|---|---|---|---|---|---|---|
| both | 0035 | 53 | books: "power off". ROM: **not** a power-off. Fills I+1 port latches from 5C with FF (I is not loaded here), outputs IA, IB, FO and the control port, the latter from (5F) unchanged (no OFF bit), waits until `TEST 40` reads 0 and restarts through the reset code at 0000. On the PC-1403 no code calls it; only the `TEST 40` test branch of the reset code falls into it with I = 02 (disassembly name `PORTS_HI_RESET`). The code is the same in both ROMs. Never returns | I (in) | B+R | [S:FISCHEL-1401-SH p.41] [S:SCHULZE-1403-SPB p.181] [ROM:pc1401/cpu-1401.rom@0035] [ROM:pc1403/introm.bin@0035] |
| PC-1401 | 059A | 1434 | "BYE": power off | | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/cpu-1401.rom@059A] |
| PC-1401 | 05CA | 1482 | read the slide switch: Z = 0 means the switch is at OFF | A, P | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/cpu-1401.rom@05CA] |
| PC-1403 | 04E3 | 1251 | power off; Schulze: switch on again only with BRK, otherwise the program memory is cleared. ROM: fills 20–27 with A5, returns at once if `TEST 08` is set, else far-calls bank 0A through 1D6A (J = 8D → 7C5D: serial port off, 11-pin code 45 for the CE-140F), writes 5A to FF1E, copies FF00–FF1F to the system copy at RAM base + 06 (11E0, `SYSRAM_SAVE`), resets the ports (130E) and writes 08 (power-off bit) to the control port | — | B+R | [S:SCHULZE-1403-SPB p.181-182] [ROM:pc1403/introm.bin@04E3] [ROM:pc1403/introm.bin@11E0] [ROM:pc1403/extrom0a.bin@7C5D] |
| PC-1403 | 04DE | 1246 | "computer off": writes 08 to the control port 5F (bit 3) | A, P | B+R | [S:HRAST-1403-NOTES p.8-9] [ROM:pc1403/introm.bin@04DE] |

Fischel gives the BRK warning for `CALL 53` on the PC-1401 [S:FISCHEL-1401-SH p.41]; Schulze gives it for 04E3 and
calls 0035 just "power off (all Sharp PCs)" [S:SCHULZE-1403-SPB p.181-182]. The ROM code of 0035 never sets the OFF
bit; it restarts the machine through the reset code [ROM:pc1403/introm.bin@0035].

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
| PC-1403 | 45AD, bank 09 (vector 4075) | 17837 | write 24 characters from internal RAM 10–27 to the LCD (character → 5 columns, the LCD's block order is handled) | in: M (0A) = internal-RAM address of the cursor character: when the renderer reaches it, it stores that character's display position in FF3E (for the cursor blink). That is the only effect, so any M is safe; clobbers A, B, K, L, X, Y, N, P, Q, DP | R | [ROM:pc1403/extrom09.bin@45AD] [S:FFXX68-EXTROM09] |
| PC-1403 | 45B1, bank 09 (vector 406F) | 17841 | same, first character at the internal-RAM address in K; Hrast: "prints text on the screen" | K, M as above | B+R | [S:HRAST-1403-NOTES p.11] [ROM:pc1403/extrom09.bin@45B1] |
| PC-1403 | 4587, bank 09 | 17799 | show internal RAM 10–27 with the cursor. ROM: always draws all 24 codes, no terminator (PC14XX-INTERNALS: a 00-terminated string). With FF55 b0 clear and b5 set, the code at the internal-RAM address in FF3E becomes `_` (5F) if it is 00, else the block F9 (the code is saved in FF3D and FF54 b2 set, so the key wait blinks it); then 45AD | FF3E (in) | B+R | [S:PC14XX-INTERNALS] [ROM:pc1403/extrom09.bin@4587] |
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
| PC-1403 | 0F2A | 3882 | power-switch test: IA latch := 40 (IA7 driven), 3E00 := 00, `INA`, `TSIA 80`: Z = 0 when IA8 reads high, i.e. the switch is at OFF. Used by the cold start and the key wait | A = IA, P, DP; IA7 left driven | R | [ROM:pc1403/introm.bin@0F2A] [ROM:pc1403/extrom0a.bin@4166] |
| PC-1403 | 149A | 5274 | wait for a key, display on, key code to FF5E (65374); debounced, auto-repeat only with FF54 b1 (first repeat on the 51st pass, then every 3rd), auto power off after about 11 min idle ([details](PC-140x-Keyboard.md#key-wait-debounce-and-repeat)) | A = key, C = 0; B, I, K–N, X, Y, DP, (5C), (5F), 303E–303F, 307D–307E, 30BC–30BD | B+R | [S:SCHULZE-1403-SPB p.182] [S:SCHULZE-1403-SPB p.214] [S:HRAST-1403-NOTES p.4] [ROM:pc1403/introm.bin@149A] |
| PC-1403 | 1494 | 5268 | wait for a key with the display on: control port := 03 (`LIA 03; CAL 04BA`), then the 149A wait; key code in FF5E. No ROM code calls it; LittleC's `key_wait` and SharpTools' compiler use it (the latter citing Kuhlmann's *PC-1403 Maschinensprache Handbuch*, ch. 8) | | B+R | [S:GH-LITTLEC] [S:GH-SHARPTOOLS] [ROM:pc1403/introm.bin@1494] |
| PC-1403 | 14BF | 5311 | Schulze: same as 149A. ROM: the entry of 149A after the debounce, taking A as the key: with FF54 b0 clear it stores A in FF5E and returns at once, without waiting; with b0 set (a key still held) it continues in the 149A loop | | B+R | [S:SCHULZE-1403-SPB p.182] [S:SCHULZE-1403-SPB p.214] [ROM:pc1403/introm.bin@14BF] |

Schulze's BASIC idiom: `WAIT 0: PRINT "…": CALL 5311: WAIT: K=PEEK 65374`; reset WAIT afterwards or PRINT stops
showing text [S:SCHULZE-1403-SPB p.214]. Key-code tables: [S:SCHULZE-1403-SPB p.214-216].

## Sound

| Machine | Addr | Dec | Function | In → Out / clobbers | Ev. | Source |
|---|---|---|---|---|---|---|
| PC-1401 | 0AC3 | 2755 | waits for the timer flag (`TEST 02`), then sets control-port bits 4–6: C = 0 → 20 (2 kHz on Xout), C = 1 → 30 (4 kHz). The tone keeps sounding until 5F is rewritten; display bit kept, bits 1–3 cleared. This is also the tape bit writer | in: C; clobbers P | B+R | [S:FISCHEL-1401-SH p.41] [ROM:pc1401/cpu-1401.rom@0AC3] |
| PC-1401 | 0AC2 | 2754 | `SR` (A → C) then 0AC3 | A | R | [ROM:pc1401/cpu-1401.rom@0AC2] |
| PC-1403 | 09D9 | 2521 | same code as PC-1401 0AC3 | in: C | R | [ROM:pc1403/introm.bin@09D9] |
| PC-1403 | 5AFE, bank 09 (vector 4009) | 23294 | the BASIC `BEEP` statement body (evaluates the argument at X first with 0B28, so it is not a plain ML call) | | R | [ROM:pc1403/extrom08.bin@40ED] [ROM:pc1403/extrom09.bin@5AFE] |

Birkicht's PC-1401 beep: `POKE x,2,209,234,195,55: CALL x` = `LIA D1; CAL 0AC3; RTN`, short beep, usable in a
FOR loop [S:FISCHEL-1401-SH p.41]. Laue's PC-1403 tone routines drive the control port directly (`LIP 5F; ORIM 20;
OUTC` + delay loop; 20 = 2 kHz, 30 = 4 kHz, 10 = Xout high) [S:LAUE-1403-SH p.33-34]. Hrast's BEEP keyword address
23194 (5A9A, bank 09) is inside a routine in the dump [S:HRAST-1403-NOTES p.7] [ROM:pc1403/extrom09.bin@5A9A].
BRK during `BEEP n` ends the tone at once (control port back to silence) and the PC-1403 takes keys again;
no tone is left on [EMU:c1403-beep-brk].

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
[S:FFXX68-EXTROM08] [ROM:pc1403/extrom08.bin@4A52]. The reviewed disassembly confirms them: 4A5A … 4B07 are the BASIC
one-operand functions with their own frame (02DD puts the floatX sign into (31) b0 and sets FF46, the core runs, 0300
restores the sign; error 2 returns C from the frame); V08_2A–V08_3F (407E–40BD, also AND, OR, NOT and the string functions) and V08_40 (40C0, the power
operator 4A52) point at these wrappers, but nothing in the ROM calls those vectors [ROM:pc1403/extrom08.bin@4A5A]
[ROM:pc1403/extrom08.bin@4000].

### PC-1403 function cores (bank 08)

The bare cores behind the vectors V08_05, V08_07 and V08_0D–V08_1F; bank 0B's CAL mode calls them through the far call
(B0B 4090–40DC) [ROM:pc1403/extrom08.bin@4000]. In: floatX = x (10–17) with its sign already in (31) b0; out: floatX,
sign in (31) b0, NC. They have no frame of their own: call them inside the 02DD/0300 frame (or use the 4A5A … wrappers),
since an error 2 exits through FF46 [ROM:pc1403/extrom08.bin@4A5A] [ROM:pc1403/extrom08.bin@5768]. Far call: J = the
vector's low byte, `CALL 1D48`.

| Vector (J) | Core | Function | Vector (J) | Core | Function |
|---|---|---|---|---|---|
| V08_05 (0F) | 5154 | INT | V08_15 (3F) | 5634 | SIN |
| V08_07 (15) | 5330 | FACT | V08_16 (42) | 563A | COS |
| V08_0D (27) | 5227 | DECI | V08_17 (45) | 5630 | TAN |
| V08_0E (2A) | 5764 | LN | V08_18 (48) | 57E6 | ASN |
| V08_0F (2D) | 5768 | LOG | V08_19 (4B) | 57E2 | ACS |
| V08_10 (30) | 517C | SQR | V08_1A (4E) | 57DE | ATN |
| V08_11 (33) | 5715 | EXP | V08_1B (51) | 560E | DEG (d.mmss → decimal) |
| V08_12 (36) | 5719 | TEN | V08_1C (54) | 55EC | DMS |
| V08_13 (39) | 54E4 | CUR | V08_1D (57) | 543B | REC |
| V08_14 (3C) | 539D | POL (floatY = x, floatX = y, signs in (31) b1/b0) | V08_1E (5A) | 52AD | HEX |
| V08_00 (00) | 5466 | floatY ^ floatX (307F b0 set: ROT) | V08_1F (5D) | 5515 | HSN … AHT (A = token 8A–8F) |

Trig and EXP/TEN/LN/LOG/ATN reduce in BCD and run 13 pseudo-division steps on the 0796 constants (about 12 digits
before the final 10-digit rounding) [ROM:pc1403/extrom08.bin@586A] [ROM:pc1403/extrom08.bin@5995].

Evaluator stacks, operator codes and binding classes: [PC-140x-System-RAM.md](PC-140x-System-RAM.md) (FF37, FF38).

Register helpers (all B+R unless marked):

| Machine | Addr | Dec | Function | Source |
|---|---|---|---|---|
| PC-1403 | 0143 / 014F / 0149 | 323 / 335 / 329 | 0 → Y / X / 20–27 | [S:HRAST-1403-NOTES p.9] [ROM:pc1403/introm.bin@0143] [ROM:pc1403/introm.bin@014F] |
| PC-1403 | 0169 | 361 | 1 → Y | [S:HRAST-1403-NOTES p.9] [ROM:pc1403/introm.bin@0169] |
| PC-1403 | 01E6 / 01CA | 486 / 458 | X → Y / Y → X (ffxx68's comment on 01CA says the opposite; the `LP 10; LIQ 18; MVW` agrees with Hrast) | [S:HRAST-1403-NOTES p.8-9] [ROM:pc1403/introm.bin@01CA] [ROM:pc1403/introm.bin@01E6] |
| PC-1403 | 027F | 639 | X ⇄ Y | [S:HRAST-1403-NOTES p.9] [S:FFXX68-INTROM] [ROM:pc1403/introm.bin@027F] |
| PC-1403 | 0624, 077E, 078A, 0790 | 1572, 1918, 1930, 1936 | constants into Y: 0.6, log10 e (0.434294481903), 180/π, π. Hrast also lists 06B0 (1712) for 0.9; that is not an entry: it is the GRAD branch of 069D (angle factor), which ORs the digits of 0.9 into Y and gives 0.9 only because 069D has just cleared Y | [S:HRAST-1403-NOTES p.8] [S:HRAST-1403-NOTES p.10] [ROM:pc1403/introm.bin@0624] [ROM:pc1403/introm.bin@077E] [ROM:pc1403/introm.bin@06B0] |
| PC-1403 | 0796–0825 | 1942–2085 | constant table, read with `DATA` (DP cannot reach the internal ROM): 20 mantissas of 6 bytes (12 digits, no exponent), 0796 + 6k = log10(1 + 10^−k) for k = 0–12 and 07E4 + 6k = atn(10^−k) in degrees for k = 0–6; then three 8-byte numbers: 080E log10 e, 0816 180/π, 081E π | [ROM:pc1403/introm.bin@0796] |
| PC-1401 | 00F2 / 00FE / 0113 | 242 / 254 / 275 | 0 → Y / 0 → X / 1 → Y (same code as PC-1403 0143/014F/0169) (R) | [ROM:pc1401/cpu-1401.rom@00F2] [ROM:pc1401/cpu-1401.rom@0113] |
| PC-1401 | 019A, 0180, 018C, 01A8, 01B6, 01C2, 01C7, 01DF | | 8-byte moves between 10, 18, 20, 28 (I = 7; P, Q) | [S:LEHMAYR-1401-ROM p.1] [ROM:pc1401/cpu-1401.rom@019A] |
| PC-1401 | 01F3 | 499 | X ⇄ Y (same code as PC-1403 027F) (R) | [ROM:pc1401/cpu-1401.rom@01F3] |
| PC-1401 | 0B19 | 2841 | compare BCD 18 and 20, or strings: C and Z set (P, A, B) | [S:LEHMAYR-1401-ROM p.1] [ROM:pc1401/cpu-1401.rom@0B19] |

Conversions:

| Machine | Addr | Dec | Function | Ev. | Source |
|---|---|---|---|---|---|
| PC-1403 | 1609 | 5641 | BCD X → 16-bit binary in 18 (low) / 19 (high), mode 08 (0–65535). The integer part is taken: a fraction is cut without an error (\|x\| < 1 gives 0). Error 3 (C = 1) when out of range or more than 5 integer digits; error 9 for a string | B+R | [S:HRAST-1403-NOTES p.8-9] [ROM:pc1403/introm.bin@1609] [ROM:pc1403/introm.bin@1673] |
| PC-1403 | 15FA | 5626 | same with mode 0C (0–255; Lehmayr's one-byte variant on the PC-1401) | R | [ROM:pc1403/introm.bin@15FA] |
| PC-1403 | 160F | 5647 | the same conversion with the mode already in (32) b0–b3. Modes: 01 1–65279 (line numbers), 04 1–255, 06 1–80, 08 0–65535, 0A −32768…32767 (two's complement, the only mode that takes a negative number), 0C 0–255, 0E 0–80. Hrast calls 160F the signed conversion; it is signed only with mode 0A in (32) | B+R | [S:HRAST-1403-NOTES p.8] [ROM:pc1403/introm.bin@160F] [ROM:pc1403/introm.bin@1609] |
| PC-1403 | 144D | 5197 | signed binary in 18/19 → BCD X | B+R | [S:HRAST-1403-NOTES p.8-9] [S:FFXX68-INTROM] [ROM:pc1403/introm.bin@144D] |
| PC-1403 | 0E35 | 3637 | binary → BCD step: for K + 1 bits of (0E), LSB first, adds the BCD weight in 1A–1C to the BCD sum in 12–14 when the bit is 1, doubling the weight each bit; then copies 1A–1C to 22–24. 144D calls it for the low byte (K = 07, weight 1 = (1C) := 10, units digit in the high nibble of 14) and again for the high byte | R | [ROM:pc1403/introm.bin@0E35] [ROM:pc1403/introm.bin@1464] |
| PC-1403 | 1446 | 5190 | unsigned binary (0–65535) in 18/19 → BCD X; 144D is the signed entry | B+R | [S:FFXX68-INTROM] [S:GH-LITTLEC] [ROM:pc1403/introm.bin@1446] |
| PC-1401 | 1664 | 5732 | BCD at 10 → 2 bytes L/H in 18/19 (same code as PC-1403 1609); also 165D (line numbers only), 1649 | B+R | [S:LEHMAYR-1401-ROM p.3] [ROM:pc1401/cpu-1401.rom@1664] |
| PC-1401 | 1655 | 5717 | BCD at 10 → one byte in 18 | B+R | [S:LEHMAYR-1401-ROM p.3] [ROM:pc1401/cpu-1401.rom@1655] |
| PC-1401 | 13CC | 5068 | signed binary 18/19 → BCD at 10 (same code as PC-1403 144D); Lehmayr's nearby entry 13C5 sets a flag first | R | [ROM:pc1401/cpu-1401.rom@13CC] [S:LEHMAYR-1401-ROM p.3] |
| PC-1401 | C917, C91E | 51479, 51486 | 2-byte H/L number at X+1 → decimal ASCII from Y+1 (A, B, X, Y, K, I, 10–27) | B+R | [S:LEHMAYR-1401-ROM p.3] [ROM:pc1401/bas-1401.rom@C917] |
| PC-1401 | A245 | 41541 | text constant at X+1 (X at the opening `"`) → 10–17 in fixed-variable string format | B+R | [S:LEHMAYR-1401-ROM p.3] [ROM:pc1401/bas-1401.rom@A245] |
| PC-1401 | D329 | 54057 | evaluate a numeric or string BASIC expression from X: number → 10 (BCD), string → (15/16) with length in 17; C = 1 on error | B+R | [S:LEHMAYR-1401-ROM p.3] [ROM:pc1401/bas-1401.rom@D329] |
| PC-1403 | 0B28 | 2856 | the same evaluator (identical first bytes `LIDP WAIT_FLAG; ANID CF; ORID 20`); Hrast: "from address X → 10–17" | B+R | [S:HRAST-1403-NOTES p.4] [ROM:pc1403/introm.bin@0B28] |

Number → text, PC-1403: 4833 in bank 0A (`CALL 1F40`, far call J = 96) writes `[-]d.dddddddddE[-]dd` and 0D from Y+1; the
number appears to be taken from 18–1F (entry unverified) [ROM:pc1403/extrom0a.bin@4833] [ROM:pc1403/introm.bin@1F40].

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
| 665C | 26204 | M + X → M | | | |

665C: Hrast lists X + M → X [S:HRAST-1403-NOTES p.13]; the ROM's operation 10 adds X to M and leaves the result in M,
creating M with the dimensions of X when M does not exist [ROM:pc1403/extrom0b.bin@665C] [ROM:pc1403/extrom0b.bin@5C1D]
[ROM:pc1403/extrom0b.bin@5DC3].

## Printer, 11-pin port, tape

| Machine | Addr | Dec | Function | In → Out / clobbers | Ev. | Source |
|---|---|---|---|---|---|---|
| PC-1401 | A7FA | 43002 | send the byte in A to the printer (CE-126P protocol on the 11-pin port) | IB, FO, A, B, P, DP, Q | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/bas-1401.rom@A7FA] |
| PC-1401 | 804E | 32846 | LPRINT: ASCII characters 10–27 to the printer, with 0D (vector → A944) | A, B, K, L, Q, P | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/bas-1401.rom@804E] |
| PC-1401 | A984 (old ROM A920) | 43396 | Pühringer: "prints a line". ROM: sends 0D and 0E through A7FA and returns | | B+R | [S:EDGAR-PUE-HWCE126P] [ROM:pc1401/bas-1401.rom@A984] |
| PC-1401 | 803F | 32831 | tape (remote) on; C = 1 on error (vector → A863) | A, B, DP, P | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/bas-1401.rom@803F] |
| PC-1401 | 8042 | 32834 | tape (remote) off (vector → A867) | A, B, DP, P | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/bas-1401.rom@8042] |
| PC-1401 | A863 / A864 (old ROM 43007 / 43008) | 43107 / 43108 | CE-126P remote relay on / off. A863 = target of 803F. A864 is the operand byte of `LIA 10`: it executes as a 3-byte `LIDP` and falls into A867 (relay off), a 1-byte-skip trick | | B+R | [S:EDGAR-PUE-HWCE126P] [ROM:pc1401/bas-1401.rom@A863] [ROM:pc1401/bas-1401.rom@A867] |
| PC-1401 | 0AD8 / D3B2 | 2776 / 54194 | write the byte in A to tape (D3B2 adds a 2 ms pause) | A, B, P, Q | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/cpu-1401.rom@0AD8] [ROM:pc1401/bas-1401.rom@D3B2] |
| PC-1401 | 0AD5 / D3AF | 2773 / 54191 | write the check byte (from 0B) | | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/cpu-1401.rom@0AD5] |
| PC-1401 | 0AEC | 2796 | add A to the checksum in 0B | P, C | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/cpu-1401.rom@0AEC] |
| PC-1401 | A1D5 | 41429 | tape on, lead tone, send name and check byte (name in 20–27) | A, B, K, V, W, P, DP | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/bas-1401.rom@A1D5] |
| PC-1401 | A0E6 | 41190 | read one byte from tape; Lehmayr: 46B7 must hold R − 2, 46E3 the BASIC end and 46B9 the interpreter pointer, because the error exit uses them | I, J, A, B, 10–13, P, Q, DP | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/bas-1401.rom@A0E6] |
| PC-1401 | A1FD | 41469 | read a name (expected name in 18–1F) | | B+R | [S:LEHMAYR-1401-ROM p.2] [ROM:pc1401/bas-1401.rom@A1FD] |
| PC-1403 | 0AC9 | 2761 | prepare the BRK exit of the tape and 11-pin routines: FF49/FF4A := X, FF51 := the caller's stack level. On BRK, 0A96 sends 11-pin code 00 (LCD off), sets R := (FF51), writes FF at the BASIC end, sets (35) b5, X := (FF49/FF4A), C = 0: the routine that called 0AC9 returns to *its* caller. 0AD3 saves only X | A, P, DP | R | [ROM:pc1403/introm.bin@0AC9] [ROM:pc1403/introm.bin@0A96] [ROM:pc1403/introm.bin@0AD3] |
| PC-1403 | 09EE / 09EB | 2542 / 2539 | write A to tape, low nibble first / write the checksum N (0B), high nibble first. Nibble = start bit 0, 4 bits LSB first, stop bit 1; one cell per 2 ms tick, 0 = 2 kHz, 1 = 4 kHz on Xout. Same code as PC-1401 0AD8 / 0AD5. 0A05 / 0A02 (2565 / 2562) add a second stop bit | in: A; A, B = FF, P; C = 1 | R | [ROM:pc1403/introm.bin@09EE] [ROM:pc1403/introm.bin@09EB] [ROM:pc1403/introm.bin@0A05] |
| PC-1403 | 0A0A | 2570 | add A to the tape checksum N (0B): N += low nibble, then N += high nibble + carry | A kept; P, C | R | [ROM:pc1403/introm.bin@0A0A] |
| PC-1403 | 0A1B / 0A17 | 2587 / 2583 | 4 kHz (1-bits) on Xout for 8 s (leader before the ID byte) / 2 s (gap between PRINT# blocks); BRK is tested after each 500 ms round and goes to 0A96 (call 0AC9 first) | A, B = FF, P | R | [ROM:pc1403/introm.bin@0A17] [ROM:pc1403/introm.bin@0A1B] |
| PC-1403 | 0AB1 / 0AB5 | 2737 / 2741 | wait for 3 / 2 ticks of the 2 ms timer (`TEST 02`): 4–6 / 2–4 ms. After a tape byte each tick is one more stop bit; also the bit clock of the 11-pin code | none | R | [ROM:pc1403/introm.bin@0AB1] |
| PC-1403 | 1F24 (→ 6306, bank 0A) | 7972 | send 11-pin device code 10 (cassette remote on? unverified); no answer awaited, failures not reported | A, B, P, DP, FF52, FF12 b0 := 1, ports | R | [ROM:pc1403/introm.bin@1F24] [ROM:pc1403/extrom0a.bin@6306] |
| PC-1403 | 1F28 (→ 630A, bank 0A) | 7976 | LCD off (BUSY mark cleared, 5F := 00), then device code 00 (deselect; remote off? unverified) | as 1F24 | R | [ROM:pc1403/extrom0a.bin@630A] |
| PC-1403 | 130E / 130C | 4878 / 4876 | put the ports at rest: 5F &= 01 (XOUT low, tone off), BUSY (FO b2) low, IB b7 input, 3A00 := 00, IA := 00, 3E00 := 00, 55 µs settle; FO b0, b1, b3, b4 and IB b0–b6 kept. 130C calls 1F28 first; 1313 skips the control port, 1321 does only IA and 3E00 | P, DP, (5C–5F) | R | [ROM:pc1403/introm.bin@130E] [ROM:pc1403/introm.bin@130C] |
| PC-1403 | 4A82, bank 09 | 19074 | 11-pin device select: A = code (0F answer required, 20 printer, 41/45 CE-140F, 10, 00). XOUT and DOUT high 7 × 0AB1, ACK must rise, then 8 bits LSB first on DOUT with the ACK/BUSY handshake, XOUT low. FF94 b0 = 1: the device must raise ACK afterwards (presence test). 4A72 = code 0F with answer, 4A7B = code 20 without | C = 0 selected; A, B, P, DP, FF52, FF12 b0 := 0, ports | R | [ROM:pc1403/extrom09.bin@4A82] [ROM:pc1403/extrom09.bin@4A72] |
| PC-1403 | 4A13, bank 09 | 18963 | send A to the CE-126P (after select 20): XOUT low, 8 bits LSB first; per bit DOUT := bit, wait ACK low, BUSY high, wait ACK high, BUSY low. ACK high with DIN low (printer busy) is waited out without limit and without BRK; with DIN high, or in the second wait, 6 ticks of the 512 ms timer give ERROR 8; DIN must be low after the byte. Same structure as PC-1401 A7FA | C = 0; A, B, P, DP, FF52, ports | R | [ROM:pc1403/extrom09.bin@4A13] |
| PC-1403 | 1F18 (→ 4B43, bank 09) | 7960 | printer init: select 0F (answer required) and 20, send data byte 0F, FF57 b2 := 1 (printer ready). No printer: C = 1, (34) = 8 | A, B, P, DP, FF52, FF57, (34); X kept; ports reset | R | [ROM:pc1403/introm.bin@1F18] [ROM:pc1403/extrom09.bin@4B43] |
| PC-1403 | 1F1C (→ 4C63, bank 09) | 7964 | print internal RAM 10–27 as one line: select 20, the 24 characters through 4A13 after the code conversion (digit 0 → F0, letter O → 30 …), then 0D and 0E. Same as 1D5E with J = 78, which SharpTools' compiler uses. ERROR 8 as 4A13 | C = 0; A, B, K, L, P, DP, FF52; X kept | B+R | [S:GH-SHARPTOOLS] [ROM:pc1403/introm.bin@1F1C] [ROM:pc1403/extrom09.bin@4C63] |

4A82 and 4A13 have no bank vector: select bank 09 yourself (method 1 above). On an error they drop their own
return address and return from **your** routine to its caller with C = 1, (34) = 8, the ports reset and X :=
(FF49/FF4A), so call 0AD3 (or 0AC9) first [ROM:pc1403/extrom09.bin@4A46] [ROM:pc1403/introm.bin@0AA3]. The
time-outs in seconds assume that the `TEST 01` (512 ms) and `TEST 02` (2 ms) flags fire once per period.

Tape reader, bank 0A (no vector: select bank 0A yourself). The routines have no time-out; without a signal they
wait until BRK, which goes to 0A96, so call 0AC9 first:

| Addr | Dec | Function | Out / clobbers | Source |
|---|---|---|---|---|
| 5CCC | 23756 | Xin on (5F b4–b6 := 111: the buzzer plays the tape), wait for a leader (128 Xin periods in a row at 3.1–5.4 kHz, about 32 ms), then read the next nibble | A = nibble; B, I, P, (0C), 10–13 | [ROM:pc1403/extrom0a.bin@5CCC] |
| 5B03 | 23299 | read one byte: two nibbles, each a start bit and 4 bits LSB first; the first nibble lands in A b0–3, so A is the byte as 09EE was given it. A bit is 1 when its 2 ms window sees 6 or more rising Xin edges | A; (0C), 10–13, I, P | [ROM:pc1403/extrom0a.bin@5B03] [ROM:pc1403/extrom0a.bin@5B8F] |
| 5CF7 | 23799 | read one nibble | A b0–3; (0C) := 0, 10–13, I, P | [ROM:pc1403/extrom0a.bin@5CF7] |
| 5D0E | 23822 | read an 8-byte block (sent last byte first) into 27…20, summing into N; the checksum byte is left to the caller | C = 8 bytes read; A, K, P, (0E), (30) b6 b7 := 0 | [ROM:pc1403/extrom0a.bin@5D0E] |

The 11-pin protocol itself: [../Shared/11-Pin-Port.md](../Shared/11-Pin-Port.md); tape format:
[../Shared/Tape-Format.md](../Shared/Tape-Format.md).

### PC-1403 CE-140F byte layer (bank 0A)

No bank vector leads here: select bank 0A yourself (method 1 above, code in RAM). (2F) holds the 8-bit frame
checksum; errors return C = 1 with 8 (ERROR 8) in (34), the ports reset; ON/BRK returns C = 1, (35) b5 := 1 and no
error code. Frame layout and command table: [../Shared/11-Pin-Port.md](../Shared/11-Pin-Port.md#ce-140f-frames-command-level).

| Addr | Dec | Function | Out / clobbers | Source |
|---|---|---|---|---|
| 658E | 25998 | select the CE-140F (device code 41) and send the command byte A; (2F) := 0, then the command is summed in. A = 01: code 45 alone, no command. Errors: A = 0 no drive (no ACK), A = 1 time-out or DIN high, A = 2 ON/BRK | P, DP, FF52, FF94 b6 | [ROM:pc1403/extrom0a.bin@658E] |
| 6672 | 26226 | send A as two nibbles, low first, on 3A00 b0–b3 with the ACK/BUSY handshake; (2F) += A. Time-out about 10 s for the first ACK, 3 s for the next | A = 00 (C: 1 time-out, 2 ON/BRK); P, DP, FF52 | [ROM:pc1403/extrom0a.bin@6672] |
| 6707 | 26375 | receive a byte (nibbles on IB b4–b7, low first); (2F) += A | A = byte, (1F) = byte | [ROM:pc1403/extrom0a.bin@6707] |
| 670E | 26382 | receive the checksum byte and compare it with (2F); a mismatch is ERROR 8; (2F) := 0 | A = checksum | [ROM:pc1403/extrom0a.bin@670E] |
| 6717 | 26391 | receive the status byte and start (2F) with it: 00 OK, 01–0F and FF returned, 10–FE ERROR 8 | A = status | [ROM:pc1403/extrom0a.bin@6717] |
| 67C8 | 26568 | end a frame: send (2F) as the checksum, receive the status; FF becomes ERROR 1 (C = 1, A = FF, (34) = 1) | A = status, (2F) = status | [ROM:pc1403/extrom0a.bin@67C8] |
| 67E0 | 26592 | as 67C8, but FF is returned with C = 0 | A = status | [ROM:pc1403/extrom0a.bin@67E0] |

### PC-1403 serial port

The ROM drives a serial port on the PC-1460 lines (SD FO b3, RR FO b1, ER FO b0 out; RD IB b3, CS IB b2, CD IB b0 in,
RS IB b1 out): [../Shared/15-Pin-Serial.md](../Shared/15-Pin-Serial.md). The far-call stubs work from anywhere.

| Addr | Dec | Function | Out / clobbers | Ev. | Source |
|---|---|---|---|---|---|
| 13F3 (1EA8) / 13EC | 5107 / 5100 | load the settings FF9D–FF9F (end code, baud, format) into 0D–0F / store 0D–0F there | I = 02, P, DP | R | [ROM:pc1403/introm.bin@13F3] [ROM:pc1403/introm.bin@13EC] |
| 1424 / 142A / 1430 | 5156 / 5162 / 5168 | RS (IB b1) on / RS off / RR (FO b1) off | P | R | [ROM:pc1403/introm.bin@1424] |
| 13FB (1EA0) | 5115 | wait for CS (IB b2) high, no time limit; BRK (still pressed after 82 µs) gives C = 1 and (35) b5 := 1. A kept, B = IB value | P | R | [ROM:pc1403/introm.bin@13FB] |
| 1410 (1EA4) | 5136 | the same for CD (IB b0); returns A = the IB value | A, P | R | [ROM:pc1403/introm.bin@1410] |
| 1F34 (→ 4A19, bank 0A) | 7988 | send A: start bit, 7 or 8 data bits LSB first, optional parity, 1 or 2 stop bits; SD high = space. 300/600/1200 baud from (0E)/(0F) (load with 13F3). It does not look at CS: raise RS (1424) and wait with 13FB before each byte | A, B, I, N, P; C = 0 | R | [ROM:pc1403/introm.bin@1F34] [ROM:pc1403/extrom0a.bin@4A19] |
| 1F38 (→ 4919, bank 0A) | 7992 | receive one character: RR on, wait for the start bit on RD without time-out, check the parity. (0E) b5 CR seen, b6 line end, b7 text end. C = 1 on a parity or stop-bit error or BRK ((35) b5) | A = character; B, I, K, L, N, P | R | [ROM:pc1403/introm.bin@1F38] [ROM:pc1403/extrom0a.bin@4919] |
| 1F3C (→ 4875, bank 0A) | 7996 | send the line end (0F b2: CR, b0: LF, else CR LF), RS on, 13FB before each byte | A, B, I, P | R | [ROM:pc1403/extrom0a.bin@4875] |
| 1F2C / 1F30 (→ 50D0 / 50EE, bank 0A) | 7980 / 7984 | open the port (FF9C := 80, device probe B09 4BA8, RS and RR off, ER on, about 106 ms) / close it (FF9C := 00, RS, ER, RR, SD low) | A, P, DP, FF57, FD00 | R | [ROM:pc1403/extrom0a.bin@50D0] [ROM:pc1403/extrom0a.bin@50EE] |
| 1F14 (→ 587E, bank 09) | 7956 | send the print buffer FD00 up to CR, with the OPEN settings or the defaults (1200 baud, 8 bits, no parity) | (0D–0F), X, A, B; C = BRK | R | [ROM:pc1403/extrom09.bin@587E] |

## Errors

| Machine | Addr | Dec | Error | Ev. | Source |
|---|---|---|---|---|---|
| PC-1401 | 12B4 | 4788 | 1 | B+R | [S:LEHMAYR-1401-ROM p.3] [ROM:pc1401/cpu-1401.rom@12B4] |
| PC-1401 | 12AE | 4782 | 2 (12A2 = 2 after resetting R from 46BC) | B+R | [S:LEHMAYR-1401-ROM p.3] [ROM:pc1401/cpu-1401.rom@12A2] |
| PC-1401 | 12B8, 12BC, 12C0, 12C4, 12C8, 12CC, 12D0 | 4792 … 4816 (+4 each) | 3 … 9 | B+R | [S:LEHMAYR-1401-ROM p.3] [ROM:pc1401/cpu-1401.rom@12D0] |
| PC-1403 | 0D77 | 3447 | 1 (also the statement handler of TO, STEP, THEN, OUTPUT, APPEND, AS) | R | [ROM:pc1403/introm.bin@0D77] |
| PC-1403 | 0D71 / 0D60 | 3441 / 3424 | 2 (0D60 first resets R from FF46, the level saved by the arithmetic wrapper) | R | [ROM:pc1403/introm.bin@0D60] |
| PC-1403 | 0D7B, 0D7F, 0D83, 0D87, 0D8B, 0D8F, 0D93 | 3451 … 3475 (+4 each) | 3 … 9 | R | [ROM:pc1403/introm.bin@0D7B] [ROM:pc1403/introm.bin@0D93] |

Each entry does `LIA n` and jumps to the common tail `LP 34; EXAM; SC; RTN` (PC-1403 0D73, PC-1401 12B0): the
code goes to internal RAM 34, C = 1, and control returns to the caller, which passes C up to the interpreter. 0D60/12A2 also check a mode flag first and in that case continue in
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
| PC-1403 | 6FB6, bank 08 (vector 4066, V08_22) | 28598 | FIND_LINE: line address for the line number in X (10–17) → 3A/3B (3C/3D its number); a string in X goes to the label search 7014. A direct command ((36) b1) searches from the block start, a running program from the current line on; C and 34 = 4 when missing | | B+R | [S:HRAST-1403-NOTES p.11] [ROM:pc1403/extrom08.bin@6FB6] [ROM:pc1403/extrom08.bin@4066] |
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
| PC-1403 | 5BF3, bank 08 (vector 4006, V08_02) | 23539 | Schulze: "the BASIC interpreter loop"; it is the **expression evaluator** EVAL_LOOP (the expression at X+1 → floatX, number or string descriptor (14) = D0). Enter through 0B28/0B31, which set up its stacks (FF37 := C0, FF38 := 40, FF3A := 01, (37) := 01); C and 34 = error | X → X at the last byte | B+R | [S:SCHULZE-1403-SPB p.189] [ROM:pc1403/extrom08.bin@4006] [ROM:pc1403/extrom08.bin@5BF3] |
| PC-1403 | 6658, bank 08 | 26200 | the statement loop EXEC_STMT: runs the statements from X+1 (a leading label skipped); permission bits, BRK and the power switch tested before every statement; reached from the key loop, RUN/CONT, DEF keys, no vector | X | R | [ROM:pc1403/extrom08.bin@6658] |
| PC-1403 | 6E1D, bank 08 (vector 4075, V08_27) | 28189 | tokenize the text at X+1 into Y+1 up to the CR (in place with Y = X); 6E0E is the line-entry form (FF57 b6 := 0, (33) b0/b1 := 0, FF34 := start) | X, Y → on the CR | R | [ROM:pc1403/extrom08.bin@6E1D] [ROM:pc1403/extrom08.bin@6E0E] |
| PC-1403 | 6AF6 / 6AFA / 6AF0, bank 08 (vectors 4012 V08_06, 4018 V08_08, 401B V08_09) | 27382 / 27386 / 27376 | expand tokenized text at X+1 into internal RAM from K (up to 27): to the CR / the next items (FF6B as it is) / to DISP_END (FF6C); tokens as keyword names with blanks | X, K | R | [ROM:pc1403/extrom08.bin@6AF0] [ROM:pc1403/extrom08.bin@6AF6] [ROM:pc1403/extrom08.bin@6AFA] |
| PC-1403 | 6FC3, bank 08 (vector 4060, V08_20) | 28611 | search the current program block (FF98) from its start for the line number in 18/19 (low first) → 3A/3B, 3C/3D | | R | [ROM:pc1403/extrom08.bin@6FC3] |
| PC-1403 | 7014, bank 08 (vector 4063, V08_21) | 28692 | find the line that starts with the label string in floatX: current block first, then all blocks; C and 34 = 4 when missing | floatX → 3A/3B | R | [ROM:pc1403/extrom08.bin@7014] |

Pointer helpers, PC-1403 (B+R unless marked R): 0398 = BA → Y, 039D = BA → X, 03AE = BA − 1 → Y, 03A6 = BA − 1 → X
(A = low, B = high), 03A2 = FEAF → X (input buffer − 1), 03AA = FEAF → Y, 0D4A = X ⇄ 38/39, 1589 = X → Y,
158E = Y → X, 13D5 = X → FF2A (X kept: the swap there is undone by falling into 13DA), 13DA = FF2A → X,
1585 = Z set when floatX holds a string (14 = D0) [S:HRAST-1403-NOTES p.4] [S:HRAST-1403-NOTES p.9]
[S:HRAST-1403-NOTES p.11] [ROM:pc1403/introm.bin@0398] [ROM:pc1403/introm.bin@0D4A] [ROM:pc1403/introm.bin@13D5]
[ROM:pc1403/introm.bin@1585]. R: 03C4 = BA − 1 → X and 03CE = BA − 1 → Y (the same as 03A6 / 03AE; the entries
03C0 / 03CA load BA = FC00 first, 03B2 / 03B9 load FD00 and use 03A6 / 03AE) [ROM:pc1403/introm.bin@03C4]
[ROM:pc1403/introm.bin@03CE]; 159E = X ⇄ 0C/0D, 1379 = X → 0C/0D, 137E = Y → 0C/0D, 1580 = 38/39 → X, 157B = FF65/66 →
38/39 and X [ROM:pc1403/introm.bin@159E] [ROM:pc1403/introm.bin@1379] [ROM:pc1403/introm.bin@1580]. 1593 is
X → 38/39 (`LP 38; LIQ 04; MVB`), the same as the PC-1401's "LD R38,X" at 15F8 [ROM:pc1403/introm.bin@1593]
[S:LEHMAYR-1401-ROM p.1] (Hrast p.8 and p.11 say 38/39 → X [S:HRAST-1403-NOTES p.8]).
PC-1401 equivalents (Lehmayr; P and Q changed): 15F3 = Y → X, 15EE = X → Y, 0267 = BA → X, 0264 = BA → Y,
026C = input buffer → X+1, 0274 = input buffer → Y+1, 15F8 = X → 38/39, 123E = X ⇄ 38/39, 1321 / 132C = push / pop X
[S:LEHMAYR-1401-ROM p.1-2] [ROM:pc1401/cpu-1401.rom@15F3] [ROM:pc1401/cpu-1401.rom@0267]
[ROM:pc1401/cpu-1401.rom@123E].
