# PC-1360 ROM defects

Summary: Suspected bugs in the PC-1360 ROM (version 5), and the bugs of version 2 that version 5 fixes: trigger, effect and address.
Scope: PC-1360, PC-1360K (the same ROM); conversion of PC-1350 cards and tapes included
Sources: ROM:pc1360/*, EMU (the relatives, as marked), PC-1360-OPERATION-MANUAL-EN, SHARP-1350-MLRM
Status: ROM-verified; version 5 entries read from the code only; most version 2 entries also emulator-verified ([EMU]); none seen on a PC-1360

No PC-1360 has been at hand for tests, and the version 5 entries were found before Calc-U-1403 ran the PC-1360 (2026-12-15), so they are predictions. "PC-1403: same" means that
the same code was tried in Calc-U-1403. Addresses are `bank:address`. The relatives: [../PC-140x/PC-140x-ROM-Defects.md](../PC-140x/PC-140x-ROM-Defects.md).

## Version 2 only (fixed in version 5)

Version 2 is our own dump (`roms/pc1360v2/` of the ROM work; see [PC-1350-1360-Machine-Overview.md](PC-1350-1360-Machine-Overview.md)). Where its code is the same
as in version 5, the entries above hold for it too. [EMU:Calc-U-1403 PC-1360 v2] = tried in Calc-U-1403 with the version 2
images, with version 5 as the comparison. Addresses are version 2 addresses.

| Trigger | Effect | Address |
|---|---|---|
| `A=("AB"<"ABC")`, `A=(""<"A")` | 0: a string that is the start of the other compares as larger; version 5: 1 [EMU:Calc-U-1403 PC-1360 v2] | B0:6ADE [ROM:pc1360v2/B0-1360.rom@6ADE] |
| `MID$("ABC",1/0,1)`, `SQR (1/0,2)` | ERROR 1 instead of the operator's error (ERROR 2): the evaluator runs on into the string reader [EMU:Calc-U-1403 PC-1360 v2] | B0:651F [ROM:pc1360v2/B0-1360.rom@651F] |
| `DIM F(127,127)`, `DIM H(255,63)`, `DIM A(255,255)` | the machine hangs: the size wraps to 0 and 64 KB are cleared; version 5: ERROR 6 [EMU:Calc-U-1403 PC-1360 v2] | B0:7182 [ROM:pc1360v2/B0-1360.rom@7182], B2:4A3B [ROM:pc1360v2/B2-1360.rom@4A3B] |
| `DIM G(128,63)` | accepted with 519 bytes: G(128,63) is G(0,63), G(127,63) reads memory behind the array [EMU:Calc-U-1403 PC-1360 v2] | B0:7182 [ROM:pc1360v2/B0-1360.rom@7182] |
| `DIM A$(42,126)*12` (data size FFF9-FFFF) | the machine hangs: no carry test after size + 7 [EMU:Calc-U-1403 PC-1360 v2] | B2:4A54 [ROM:pc1360v2/B2-1360.rom@4A54] |
| RENUM of `10 RESTORE :A=1` | ERROR 9 IN 10: only CR ends a RESTORE without a target [EMU:Calc-U-1403 PC-1360 v2] | B2:4787 [ROM:pc1360v2/B2-1360.rom@4787] |
| `OPEN "X:A" FOR INPUT` without `AS #n` | endless loop, BRK does not end it; version 5: ERROR 1 [EMU:Calc-U-1403 PC-1360 v2] | B5:5AB4 [ROM:pc1360v2/B5-1360.rom@5AB4] |
| `CSAVE@` of a program with ERASE, LLINE, RLINE, GLCURSOR, SORGN, CROTATE, CIRCLE or PAINT | the program stays in PC-1350 form, those statements are lost, no error: their PC-1350 codes are not in the reverse table [EMU:Calc-U-1403 PC-1360 v2] | B4:7035 [ROM:pc1360v2/B4-1360.rom@7035] |
| `LLINE …,B`, then LLINE or RLINE without B | a box again: FB20 is not cleared at the start, only when FB00-FBFF is used for something else (plotter error, BRK, BEEP with a tone, serial SAVE) | B3:6BB2 [ROM:pc1360v2/B3-1360.rom@6BB2], B3:6E72 [ROM:pc1360v2/B3-1360.rom@6E72] |
| PC-1360K, kanji text taken over near the end of the input line | the walk can run past FD6F and move the bytes behind it | B7:59BE [ROM:pc1360v2/B7-1360.rom@59BE] |
| LPRINT to the serial printer, a line number that does not fit the line | one digit too many in the line; a number that ends on the last column stops the line breaks | B4:58E8 [ROM:pc1360v2/B4-1360.rom@58E8] |
| LPRINT to the serial printer, CS low for more than about 32 ms | the LPRINT ends as after BRK, the rest of the text is dropped without an error; version 5 waits about 45 s | B4:52B4 [ROM:pc1360v2/B4-1360.rom@52B4] |

## Calculation and strings

| Trigger | Effect | Address |
|---|---|---|
| `"A"+STR$ ("B"="C")` | `AB` instead of `A0`: a comparison of strings leaves its operands in the string buffer. PC-1401, PC-1403H, PC-1421: same | B0:6995 [ROM:pc1360/B0-1360.rom@6995] |
| `10 PRINT "ABC";USING LEFT$ ("###"+STR$ 5,3);1` | `  1`: STR$ in a computed format spoils the column, the ABC is lost. PC-1401, PC-1421, PC-1350: same; PC-1403H and PC-1450 are right | B1:5985 [ROM:pc1360/B1-1360.rom@5985] |
| `STR$ ("A"="B")` as a direct command | shown as `AB0`, printed as `0`: the display starts at FC60 instead of the string. The relatives show 0 | B1:5E15 [ROM:pc1360/B1-1360.rom@5E15], B1:5F03 [ROM:pc1360/B1-1360.rom@5F03] |
| `MDF B(1,2)`, B with two dimensions | ERROR 1: the count of the two subscripts is taken for two arguments of MDF. `X=B(1,2)`, `MDF X` works; PC-1403H: right [EMU] | B0:65E3 [ROM:pc1360/B0-1360.rom@65E3] |
| `DMS 0+2/3` | 6.666666666E-01 instead of ...667E-01: DMS lets the result of the whole expression be cut. PC-1403H: same [EMU] | CPU:0615 [ROM:pc1360/cpu-1360.rom@0615] |
| comparison with 9.9999999995E99 and more | ERROR 2: rounding overflows | B0:6B1B [ROM:pc1360/B0-1360.rom@6B1B] |
| `A(1,2)=5`, A not dimensioned | no error, stores into A(2). PC-1401, PC-1403H: same | B0:6DF4 [ROM:pc1360/B0-1360.rom@6DF4] |
| `DIM A$(3)*B(1)` | the array gets wrong bounds, here A$(1). PC-1401, PC-1403H: same | B2:4A04 [ROM:pc1360/B2-1360.rom@4A04] |

## BASIC statements and the line editor

| Trigger | Effect | Address |
|---|---|---|
| DELETE when the bytes behind the range (end mark included) are a multiple of 256 | 256 bytes too many are moved and the program end is 256 too high. PC-1403H: same | B2:422A [ROM:pc1360/B2-1360.rom@422A], B2:4339 [ROM:pc1360/B2-1360.rom@4339] |
| DELETE with merged programs, after RUN, GOTO or RETURN has left the current block at an earlier one | works on that block: ERROR 4, or later blocks are removed or overwritten | B2:422A [ROM:pc1360/B2-1360.rom@422A] |
| NEXT that overflows | ERROR 2 with the number of the last program line instead of the NEXT line. PC-1401 and PC-1403H are right | B2:59E0 [ROM:pc1360/B2-1360.rom@59E0] |
| `RESTORE "label"` with merged programs, the label in another block | the next GOTO or GOSUB may look for its line in that block; a label not found gives a wrong line number in the message | B2:5E23 [ROM:pc1360/B2-1360.rom@5E23] |
| RENUM of `THEN LOAD M …` or `THEN SET …` | ERROR 9, though the line runs | B2:479C [ROM:pc1360/B2-1360.rom@479C] |
| RENUM of a program with `ON ERROR GOTO 0` | ERROR 9 IN that line, nothing is renumbered; `GOTO 20` there is right [EMU:Calc-U-1403 PC-1360] | B2:4723 [ROM:pc1360/B2-1360.rom@4723] |
| reserve key A = `SIN`; `10 CLS:WAIT 0:PRINT "ABCDEFGHIJKLMNOPQRSTUV":CURSOR 22,0:INPUT A`, then SHIFT A | the machine hangs, BRK included; with a blank in the text it works [EMU:Calc-U-1403 PC-1360] | B0:7821 [ROM:pc1360/B0-1360.rom@7821] |
| RENUM with a DATA item that reads like `GOTO 13` | the bytes of the number are taken for text, the end of the line can be missed | B2:4752 [ROM:pc1360/B2-1360.rom@4752] |
| `CLEAR` as a direct command with protected memory | ERROR 1, but A–Z are cleared | B2:4F42 [ROM:pc1360/B2-1360.rom@4F42] |
| `LINE` with a pattern that is not the same in both bytes | the two halves of the pattern are exchanged against the manual (p. 190) | B2:5108 [ROM:pc1360/B2-1360.rom@5108] |
| CALL of a program that changes X, memory spread over both cards (logical addresses) | BASIC goes on at a wrong address: X is stored again instead of loaded | B0:7B00 [ROM:pc1360/B0-1360.rom@7B00] |
| a program without END whose last LPRINT ends with `;` | the open line is not printed | B0:60FD [ROM:pc1360/B0-1360.rom@60FD] |
| PRINT = LPRINT mode, assignment shown, serial probe failed, 11-pin printer ready | ERROR although the printer is ready: the branch is the wrong way round | B0:600F [ROM:pc1360/B0-1360.rom@600F] |
| numeric INPUT or AREAD with a long entry (over 48 bytes, fewer behind a prompt) | not tokenized, evaluated as typed; keywords in an entry that was not closed with ENTER are read as letters: `10 "A": AREAD X`, `20 PRINT X`, then in RUN mode `SQR4` with 23 times `+0` and DEF A shows 0, with 22 times 2 [EMU] | B1:6E13 [ROM:pc1360/B1-1360.rom@6E13] |
| `PRINT USING "&…"` in a `,` list with a string cut to the column width | too many blanks. PC-1403H: same | B1:5C3F [ROM:pc1360/B1-1360.rom@5C3F] |
| PC-1360K, password of 7 characters | also opens with its first 6 characters and any kanji | B2:5083 [ROM:pc1360/B2-1360.rom@5083] |

## Circles and the plotter statements

| Trigger | Effect | Address |
|---|---|---|
| CIRCLE, pitch that does not divide the arc | drawn beyond the end angle (0 to 90 with pitch 60 ends at 120) | B3:71BF [ROM:pc1360/B3-1360.rom@71BF] |
| CIRCLE, ratio 3.56, 6.12, 8.68 … | a circle: only the low byte of the ratio is tested | B3:6670 [ROM:pc1360/B3-1360.rom@6670], B3:66EC [ROM:pc1360/B3-1360.rom@66EC] |
| CIRCLE, radius near 499, ratio 5 or more, large pitch, more than one turn | the J command can overwrite the text pointer FB98 (calculated) | B3:5B09 [ROM:pc1360/B3-1360.rom@5B09] |
| CIRCLE, radius 499, ratio 6 or more | y too small | B3:6704 [ROM:pc1360/B3-1360.rom@6704] |
| PAINT of a circle with ratio 3.56 … or pitch 257, 513 … | accepted as ratio 1, pitch 1 | B3:7521 [ROM:pc1360/B3-1360.rom@7521] |
| CIRCLE, PAINT: solid line | sends `L` and the byte 1E; LLINE sends `L0`. The printer's reaction is not known | B3:5AF9 [ROM:pc1360/B3-1360.rom@5AF9] |
| `GLCURSOR (.5,)` | no error, goes to (0,0) | B3:6BD3 [ROM:pc1360/B3-1360.rom@6BD3] |
| BRK while the serial printer is looked for | the statement goes on | B3:5993 [ROM:pc1360/B3-1360.rom@5993] |

## Tape

| Trigger | Effect | Address |
|---|---|---|
| `CLOAD M "AB";2^14`, `CSAVE M "AB";2^14,&4010` | the name is spoiled by ^, LOG, SIN …; CSAVE M also loses the start address when the end address uses them. PC-1403: same for CSAVE M | B4:5E20 [ROM:pc1360/B4-1360.rom@5E20], B4:616B [ROM:pc1360/B4-1360.rom@616B] |
| `PRINT #"AB";A(2^1)`, `INPUT #"AB";A(2^1)` | the name is lost in the same way [EMU:Calc-U-1403 PC-1360] | B4:6614, B4:62F1 [ROM:pc1360/B4-1360.rom@6614] |
| CLOAD M, read error in the last block | not noticed: the last checksum is not read | B4:5E20 [ROM:pc1360/B4-1360.rom@5E20] |
| `PRINT# A(I)`, `INPUT# A(I)` without a file name or with one | ERROR 3: only a number is read for the check. PC-1403H: same for `PRINT# "D";A(I)` | B4:6772 [ROM:pc1360/B4-1360.rom@6772] |
| INPUT# of a file variable of another size or type | not refused: the label on the tape is never compared | B4:643F [ROM:pc1360/B4-1360.rom@643F] |
| CLOAD whose end mark falls on the first byte of the variables | the end mark stays in the variable list | B4:6282 [ROM:pc1360/B4-1360.rom@6282] |
| CLOAD of a PC-1350 tape | program end not moved back after the conversion; keywords inside strings become two blanks | B4:6C86 [ROM:pc1360/B4-1360.rom@6C86], B4:6F36 [ROM:pc1360/B4-1360.rom@6F36] |
| `CSAVE@` that ends with an error | the next name with a kana is refused once | B4:699E [ROM:pc1360/B4-1360.rom@699E] |

## Serial port and printer

| Trigger | Effect | Address |
|---|---|---|
| serial LOAD or `INPUT #1` when 4 bytes arrive behind a line end | FF3F is overwritten with FF: no reserve key is found until the area is rewritten | B4:4F10 [ROM:pc1360/B4-1360.rom@4F10], B4:52D8 [ROM:pc1360/B4-1360.rom@52D8] |
| `INPUT #1 A,B,C`, the sender goes on without handshake (`1` CR `3` CR `5` CR): the bytes held from behind a line end contain another one | the last character before that line end is read again: 1, 3, 3. PC-1460 [EMU], PC-1450 and PC-1350 (MAME): same | B4:5534 [ROM:pc1360/B4-1360.rom@5534] |
| serial LOAD, a line end among these bytes | the CR goes into the next line, text up to the next line end is lost | B4:4F10 [ROM:pc1360/B4-1360.rom@4F10] |
| serial or disk LOAD of an ASCII line of 255 or 256 bytes | passes the 80-character test: the sum has 8 bits | B4:5599 [ROM:pc1360/B4-1360.rom@5599] |
| LOAD of an ASCII line that the tokenizer refuses (ERROR 1 or 3) | stored as plain text if it has at most 80 bytes | B4:5694 [ROM:pc1360/B4-1360.rom@5694], B5:4E82 [ROM:pc1360/B5-1360.rom@4E82] |
| 7-bit transfer, a line that ends in kana without SI | runs on into the next line | B4:5694 [ROM:pc1360/B4-1360.rom@5694] |
| serial SAVE of a keyword directly behind π or √ (7 bits) | sent wrongly | B4:5A0F [ROM:pc1360/B4-1360.rom@5A0F] |
| `PRINT #1` or disk PRINT# of a string with CHR$ 31 | taken for a line number; garbage behind the string | B4:5A08 [ROM:pc1360/B4-1360.rom@5A08], B5:61F4 [ROM:pc1360/B5-1360.rom@61F4] |
| CS stays low for about 45 s | a wrong byte is sent after the time-out | B4:52B2 [ROM:pc1360/B4-1360.rom@52B2] |
| direct LPRINT behind a `:` to the serial port, ERROR 1 | a later PRINT goes to the 11-pin printer until CLS or CA | B4:50C3 [ROM:pc1360/B4-1360.rom@50C3] |
| 11-pin printer: `LPRINT` of 20 characters with `;`, then `LPRINT A$(0)` with 80 characters | about ten more lines after the text, whatever stands from FB00 on: only the low byte of the end address is compared [EMU] | B4:6C1C [ROM:pc1360/B4-1360.rom@6C1C] |
| LPRINT of several lines, printer fails in one before the last | ERROR 8 can be lost | B4:6C1C [ROM:pc1360/B4-1360.rom@6C1C] |

## CE-140F disk drive

| Trigger | Effect | Address |
|---|---|---|
| disk CHAIN after the old program has executed READ | the first READ of the new program gives ERROR 1 unless RESTORE came first | B5:4CA2 [ROM:pc1360/B5-1360.rom@4CA2] |
| disk CHAIN with a label, ASCII file with a line over 64 bytes, or variables dropped for room | the label is lost: not found, or a wrong one | B5:4E30 [ROM:pc1360/B5-1360.rom@4E30] |
| disk CHAIN of an ASCII file after a numeric INPUT | long lines are stored damaged: FCB3 is not cleared | B0:5468 [ROM:pc1360/B0-1360.rom@5468] |
| LOAD of an ASCII file that starts with CR or 1A | probably ERROR 8 after a time-out. PC-1403: same code | B5:4AD1 [ROM:pc1360/B5-1360.rom@4AD1] |
| `SAVE "X:…",A` of a line that lists to 256 characters or more | stops with an old error number, the file stays incomplete | B5:6296 [ROM:pc1360/B5-1360.rom@6296] |
| FILES, drive error while entries are skipped | not noticed | B5:5388 [ROM:pc1360/B5-1360.rom@5388] |
| LFILES after `LPRINT "A";` on the serial printer | the first entry comes on the same line | B5:56DB [ROM:pc1360/B5-1360.rom@56DB] |
| file name in a string that ends in half a kanji | ERROR 1 or a wrong name | B5:5ECC [ROM:pc1360/B5-1360.rom@5ECC] |

## Cards of older models

| Trigger | Effect | Address |
|---|---|---|
| PC-1350 card: text like `GOTO 10*A` | becomes `GOTO A` | B3:526A [ROM:pc1360/B3-1360.rom@526A] |
| PC-1350 card whose program grows beyond the room | can end in a wild jump | B3:5299 [ROM:pc1360/B3-1360.rom@5299] |
| PC-1350 card, start of the variables at certain addresses | a good card is called unformatted | B3:4CBF [ROM:pc1360/B3-1360.rom@4CBF] |
| converted lines from 100 up (also TEXT mode) | the number of digits is probably counted 1–3 too low, so a line can be up to 3 characters too long to edit. It depends on what MVBD leaves in DP; see below | B3:54F5 [ROM:pc1360/B3-1360.rom@54F5] |
| two cards over 32 KB together, program below 8000 (logical), BASIC after TEXT | line numbers behind GOTO stay text | B3:5493 [ROM:pc1360/B3-1360.rom@5493] |

## Kanji functions (PC-1360K)

Most of these depend on the contents of the kanji ROM, which is not dumped; `?` marks the ones that may never happen.

| Trigger | Effect | Address |
|---|---|---|
| phrase with an ending that exists in two classes (?) | the same way to write it is offered twice | B6:46CF [ROM:pc1360/B6-1360.rom@46CF], B6:5D66 [ROM:pc1360/B6-1360.rom@5D66] |
| phrase with more than 20 results, the 20th with an ending (?) | the table runs over, up to the ring of recent choices | B6:46CF [ROM:pc1360/B6-1360.rom@46CF], B6:5D66 [ROM:pc1360/B6-1360.rom@5D66] |
| reading with three runs of word classes (?) | the third ending is tested with wrong classes | B6:4FF8 [ROM:pc1360/B6-1360.rom@4FF8] |
| reading that begins with a shorter one with two records (?) | part of the kanji is not offered | B6:66D5 [ROM:pc1360/B6-1360.rom@66D5] |
| name with a third group of writings and codes behind it (?) | the search takes the rest of the record for the next one | B6:6EF0 [ROM:pc1360/B6-1360.rom@6EF0] |
| phrase with a prefix, chosen in another way | the remembered prefix falls back to its first writing | B6:60F4 [ROM:pc1360/B6-1360.rom@60F4] |

## Slips without a visible effect

Self-test, key 1: ENTER does not lead back to the menu if INA returns the driven line, as the PC-1350 manual says
[S:SHARP-1350-MLRM p.63] [ROM:pc1360/B7-1360.rom@6D80]; key test: KS2 is driven together with IA2
[ROM:pc1360/B7-1360.rom@6EB0]. CONV_AT_START always returns Z, which its only caller needs [ROM:pc1360/B7-1360.rom@536C].
TEST-pin pattern test: writes to the LCD RAM of the PC-1350, which is ROM here [ROM:pc1360/cpu-1360.rom@004B]. KEY_SCAN hangs
if only IA8 is high [ROM:pc1360/cpu-1360.rom@00B5]. Dead code with errors: ROTATE_45 [ROM:pc1360/B3-1360.rom@5C31],
KUTEN_TO_JIS [ROM:pc1360/cpu-1360.rom@032C], LINE_LD_POS [ROM:pc1360/cpu-1360.rom@0255]. The full list is marked `***` in the listing.

## MVBD and DP

Several routines chain `MVBD` without a new `LIDP`. The ROM is right there only if `MVBD` leaves DP behind the last byte; by the
instruction description DP stays on it. A test on any SC61860 machine settles it: `LIDP` to the bytes 01 02 03 04, `LP 10`,
`LIJ 1`, `MVBD`, `LP 12`, `MVBD`, then look at 12–13. 02 03 = DP on the last byte (the count is wrong), 03 04 = behind it.
