# PC-1252 / PC-1253 ROM

Summary: What the ROM of the PC-1252/1253 does: keys, pocket calculator, katakana in strings, tape, and its bugs with triggers.
Scope: PC-1252, PC-1252H, PC-1253, PC-1253H: one ROM. What it shares with the PC-1250: [PC-1250-ROM.md](PC-1250-ROM.md). Chips and RAM: [PC-125x-126x-Machine-Overview.md](PC-125x-126x-Machine-Overview.md).
Sources: PC-1251H-PC-1252H-TECHNICAL-MANUAL-JP, ROM:pc1253/sc61860A04.rom, ROM:pc1253/1253Dump.img
Status: ROM-verified; read from the code only: no emulator runs this machine and nothing was tried on a real one

`C:` = CPU ROM, `B:` = BASIC ROM. The machine runs programs written on a PC-1251H. It has no modes, no typed commands and no tokenizer; LIST, NEW, PASS, RUN, CONT, TRON and TROFF in a program do
nothing [ROM:pc1253/1253Dump.img@5005].

## Keys

The manual gives the INKEY$ character of every key [S:PC-1251H-PC-1252H-TECHNICAL-MANUAL-JP p.5]; the ROM's table agrees [ROM:pc1253/1253Dump.img@439B].

| Key | INKEY$ | Effect without a program running |
|---|---|---|
| A-D, J-M | the letter | start the program at the label of that name; AREAD there takes the number shown or the value of a waiting PRINT [ROM:pc1253/1253Dump.img@4D0E] |
| YES, NO, ENTER | O, N, P | YES and NO answer an INPUT with Y or N [S:PC-1251H-PC-1252H-TECHNICAL-MANUAL-JP p.5]; ENTER goes on after a PRINT [ROM:pc1253/1253Dump.img@4F68] |
| CL, CE | R, S | |
| CM, RM, M-, M+ | T, U, V, W | calculator memory |
| % | Q | |
| IN, OUT (recessed) | none | see below |

IN and OUT look at the first digit shown, so 1, 10 and 0.1 are the same [ROM:pc1253/1253Dump.img@4C3E] [ROM:pc1253/1253Dump.img@4C82]:

| First digit | IN | OUT |
|---|---|---|
| 0 | CLOAD | CSAVE |
| 1 | MERGE | CSAVE |
| 2 | ROM: the program through the 11-pin port | sends the program when the other side asks with 7C |
| 3 | CLOAD M to the address in the file | CSAVE M |
| 4-9 | CLOAD M to the address shown | CSAVE M |

CSAVE M is typed `start + end OUT`; the end must begin with 3 to 9.

## Calculator

Ten digits, constant, memory, percent [ROM:pc1253/1253Dump.img@4961]. After `3 + 4 =` the % key does nothing; `3 + 4 = 5 %` gives 4.2 [ROM:pc1253/1253Dump.img@4C1C]. The calculator uses the string buffer and the input buffer, C760-C781.

## Strings

- In a string constant `;0` begins katakana written in Latin letters, `;1` small letters, the next `;` ends both. A plain `;` is therefore ERROR 1; `CHR$ 59` gives it [ROM:pc1253/sc61860A04.rom@1595] [S:PC-1251H-PC-1252H-TECHNICAL-MANUAL-JP p.3].
- L is read as R, V as B, Q gives the small vowels, a doubled consonant the small TSU, `N,A` keeps N and A apart, XA XI XU XE give the signs for year, month, day and yen [ROM:pc1253/1253Dump.img@6450].
- INPUT shows a variable in its prompt: `INPUT "SUM ;S; OK",A` [ROM:pc1253/1253Dump.img@5233].
- Codes: ASCII, small letters 61-7A, 5B root, 5C yen, 5D pi, 60 exponent sign, A6-DF katakana, F1-F4 year month day yen [S:PC-1251H-PC-1252H-TECHNICAL-MANUAL-JP p.7] [ROM:pc1253/sc61860A04.rom@0FE1].

## Tape and device

Unlike the PC-1250 the reader waits for a leader; `*` appears when a file is found [ROM:pc1253/1253Dump.img@7361]. CSAVE to a device sends a checksum after every 8 bytes and 8 more bytes at the end, the form that `ROM`
reads [ROM:pc1253/1253Dump.img@6EEF].

## Defects

Gone against the PC-1250: USING with .001, `RESTORE:`, the LLIST hang, the lost arrays after PRINT # and INPUT # with a missing A(n). New ones:

| Trigger | Effect | Address |
|---|---|---|
| `10 A(1,2)=5`, `20 PRINT B`; `DIM A(1,2)` | shows 5; nothing happens. Both should be ERROR 1 | C:1AA6, B:5091 [ROM:pc1253/sc61860A04.rom@1AA6] [ROM:pc1253/1253Dump.img@5091] |
| `DIM B(2,3)`, `B(1/3*3,1)=5` | sets B(0,1): the first of two subscripts is not rounded | C:1AA6 [ROM:pc1253/sc61860A04.rom@1AA6] |
| `10 X=3`, `20 PRINT #A(X)`, also INPUT # | ERROR 3; `A(3)` works | B:74CA [ROM:pc1253/1253Dump.img@74CA] |
| RM 0 5 on the calculator | 05. instead of 5. The value is right | B:49D1 [ROM:pc1253/1253Dump.img@49D1] |
| `70000 + 40000 OUT` | nothing instead of ERROR 3 | B:4C82 [ROM:pc1253/1253Dump.img@4C82] |
| after `USING "&&&"`: `INPUT "NR ;A$; OK ";B` | OK is read as katakana letters; after `USING "&"` it is in small letters | B:5233 [ROM:pc1253/1253Dump.img@5233] |
| `";0KTA;"`, `";0MATCHA;"` | A; MA HA: a consonant followed by one that does not fit is lost with it | B:6450 [ROM:pc1253/1253Dump.img@6450] |
| the second CSAVE to a device | the 8 end bytes are missing, the reader drops the last 8 bytes of the program | B:6EEF [ROM:pc1253/1253Dump.img@6EEF] |

The code of these defects is the PC-1250's; for the triggers see its page:

| Defect | Address here |
|---|---|
| comparisons, INT and `^` see the guard digits; DMS cuts the last digit | C:0C39, C:0982, C:0A3A [ROM:pc1253/sc61860A04.rom@0C39] [ROM:pc1253/sc61860A04.rom@0982] [ROM:pc1253/sc61860A04.rom@0A3A] |
| LEN and string comparisons inside a longer expression | C:0C59, C:0EA0 [ROM:pc1253/sc61860A04.rom@0C59] [ROM:pc1253/sc61860A04.rom@0EA0] |
| `9.999999999E99+9E89` shows 1. | C:12D4 [ROM:pc1253/sc61860A04.rom@12D4] |
| `DIM C$(3)*B(1)` | B:5091 [ROM:pc1253/1253Dump.img@5091] |
| FOR tests the limit before it adds the step | B:53E1 [ROM:pc1253/1253Dump.img@53E1] |
| computed USING loses the text before it | B:580B [ROM:pc1253/1253Dump.img@580B] |
| CHAIN to a line above 999: wrong error number; a calculated line destroys the name | B:5A2D, B:740F [ROM:pc1253/1253Dump.img@5A2D] [ROM:pc1253/1253Dump.img@740F] |
| CSAVE M, CLOAD M, PRINT #, INPUT # with a name and a calculated address or index | B:6D40, B:7014, B:74CA, B:77D5 [ROM:pc1253/1253Dump.img@6D40] [ROM:pc1253/1253Dump.img@7014] [ROM:pc1253/1253Dump.img@74CA] [ROM:pc1253/1253Dump.img@77D5] |
| padding of `&` on the printer | B:6821 [ROM:pc1253/1253Dump.img@6821] |
| INPUT # overwrites the end mark of the program | B:77D5 [ROM:pc1253/1253Dump.img@77D5] |
