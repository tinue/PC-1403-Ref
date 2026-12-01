# PC-1403 / PC-1403H memory map

Summary: Memory map of the PC-1403/1403H: gate array 3800-3FFF, ROM banks, RAM placement.
Scope: PC-1403, PC-1403H, EL-5500III (not PC-1401/1402/1421: see [PC-1401-Memory-Map.md](PC-1401-Memory-Map.md)). System variables in detail: [PC-140x-System-RAM.md](PC-140x-System-RAM.md).
Sources: SCHULZE-1403-SPB (incl. the reprinted Sharp service-manual pages 273–277), LAUE-1403-SH, CT-1987-10, PC14XX-INTERNALS, HRAST-1403-NOTES, POCKETTOOLS-EN, FFXX68-INTROM, ROM:pc1403/introm.bin, ROM:pc1403/extrom08.bin … extrom0b.bin, ROM:pc1425/b1-1425.bin
Status: cited; region boundaries, bank latch use, RAM probe and RAM placement ROM-verified; gate-array read-back behaviour and mirrors outside RAM only partly verified.

## 64 KB map

The gate array decodes A9–A15, so its chip selects and registers cover 512-byte blocks [S:SCHULZE-1403-SPB p.277].

| From | To | Use | Notes | Source |
|---|---|---|---|---|
| 0000 | 1FFF | CPU mask ROM (SC61860A31) | `PEEK` returns INT(address/256) instead of the contents | [S:SCHULZE-1403-SPB p.181] [S:SCHULZE-1403-SPB p.273] |
| 2000 | 2FFF | not used | | [S:SCHULZE-1403-SPB p.212] [S:LAUE-1403-SH p.15] |
| 3000 | 30BF | display LSI RAM (192 bytes): LCD image, status bits, ROM scratch | cleared at cold start | [S:SCHULZE-1403-SPB p.212] [S:SCHULZE-1403-SPB p.273] [ROM:pc1403/introm.bin@004B] |
| 3100 | 31BF | image of 3000–30BF | Laue: `PEEK &30xx` = `PEEK &31xx` | [S:LAUE-1403-SH p.17] |
| 30C0 | 39FF | not known (Schulze); Laue draws "empty" | | [S:SCHULZE-1403-SPB p.212] [S:LAUE-1403-SH p.15] |
| 3A00 | 3BFF | gate array: EXT port (11-pin outputs EXT1–EXT4) | | [S:SCHULZE-1403-SPB p.183] [S:SCHULZE-1403-SPB p.273] |
| 3C00 | 3DFF | gate array: ROM bank latch (write); bit 7 = IN1/ACK (read) | | [S:SCHULZE-1403-SPB p.186] [ROM:pc1403/introm.bin@0A68] |
| 3E00 | 3FFF | gate array: key strobe latch KO1–KO7 + OUT5 | | [S:SCHULZE-1403-SPB p.273] [S:SCHULZE-1403-SPB p.277] |
| 4000 | 7FFF | banked ROM, 4 banks of 16 KB (latch values 08–0B) | | [S:SCHULZE-1403-SPB p.273] [ROM:pc1403/introm.bin@009F] |
| 8000 | DFFF | PC-1403 (8 KB): images of E000–FFFF; PC-1403H: RAM | | [S:SCHULZE-1403-SPB p.211-213] [S:LAUE-1403-SH p.17] |
| E000 | FFFF | RAM (PC-1403: all of it; PC-1403H: top 8 KB of 8000–FFFF) | layout below | [S:SCHULZE-1403-SPB p.213] [S:LAUE-1403-SH p.17] |

Schulze's table prints the bank-register block as "&3C00–&3EFF"; his decimal figures (15360–15871) and the next
row (3E00) show it is 3C00–3DFF [S:SCHULZE-1403-SPB p.212].

## Display RAM and scratch (3000–30BF)

| From | To | Use | Source |
|---|---|---|---|
| 3000 | 307B | LCD columns of the 24 characters, in a non-linear block order (positions 1–6 at 3000–301D, 7–9 at 302D–303B, 10–12 at 301E–302C, 13–15 at 305E–306C, 16–18 at 306D–307B, 19–24 at 3040–305D, the last three groups right-to-left) | [S:PC14XX-INTERNALS] [S:LAUE-1403-SH p.28] |
| 303C, 303D, 307C | | status segments (303C: SML, STAT, MATRIX, kana…; 303D: BUSY, DEF, SHIFT, HYP, PRO, RUN, CAL; 307C: E, M, (), RAD, G, DE, PRINT) | [S:LAUE-1403-SH p.31-32] [S:PC14XX-INTERNALS] |
| 307F | | operator or function code being applied (bank 08: the power routine tells `ROT` from `^` by b0, the hyperbolic core keeps its token here) | [ROM:pc1403/extrom08.bin@4A09] [ROM:pc1403/extrom08.bin@5546] |
| 3080 | 309F | 8-byte BCD scratch registers of the CPU ROM (3080, 3088, 3090) | [ROM:pc1403/introm.bin@03F6] [ROM:pc1403/introm.bin@0414] |
| 3098 | 309F | RND seed | [S:HRAST-1403-NOTES p.12] [S:PC14XX-INTERNALS] [ROM:pc1403/introm.bin@0605] |
| 30B9 | | temporary byte of the bank-switch code | [ROM:pc1403/introm.bin@1D48] |
| 30BC | 30BD | 4-digit BCD counter (30BD low digits, 30BC high), +1 at every key release | [ROM:pc1403/introm.bin@0497] [ROM:pc1403/introm.bin@1551] |
| 30BE | 30BF | used by the CPU ROM (meaning unknown) | [ROM:pc1403/introm.bin@1A24] |

Laue observes that calculations disturb the rightmost (24th) character [S:LAUE-1403-SH p.31]: the expression
evaluator keeps its operator stack from 3040 (pointer FF38) and a byte stack from 3050 (pointer FF3C) in this RAM
[ROM:pc1403/introm.bin@0B28] (see [PC-140x-Display.md](PC-140x-Display.md)).

## Gate-array registers (3800–3FFF)

Data-bit assignment from the service manual's block diagram [S:SCHULZE-1403-SPB p.277]:

| Address (block) | Write | Read | Source |
|---|---|---|---|
| 3A00 (3A00–3BFF) | D0–D3 → EXT1–EXT4 (11-pin Din2, Dout2, Dout, Din; see the overview) | Schulze: bits 0–3 show EXT1–4 [S:SCHULZE-1403-SPB p.183]; the service manual draws no read path (unverified) | [S:SCHULZE-1403-SPB p.277] [ROM:pc1403/introm.bin@131C] |
| 3C00 (3C00–3DFF) | D0–D2 → BNK1–BNK3 (BNK1 = ROM A14, BNK2 = ROM A15, BNK3 unused) | D7 = IN1 (ACK from the 11-pin port); the ROM also reads back the bank number | [S:SCHULZE-1403-SPB p.277] [ROM:pc1403/introm.bin@0A68] [ROM:pc1403/introm.bin@1FD0] |
| 3E00 (3E00–3FFF) | D0–D6 → KO1–KO7 (key strobes), D7 → OUT5 ("Japan/Export version selection") | not described | [S:SCHULZE-1403-SPB p.277] [ROM:pc1403/introm.bin@04A7] |

- The CPU ROM waits for ACK by testing bit 7 of 3C00 twice with a short delay (`TSID 80`)
  [ROM:pc1403/introm.bin@0A68] [ROM:pc1403/introm.bin@0A79].
- Key scanning writes a strobe pattern to 3E00 (e.g. 7F, 00, 80) and reads the key lines on port IA
  [ROM:pc1403/introm.bin@04A7] [ROM:pc1403/introm.bin@0F30]. The schematic draws KO1–KO7 and some IA lines as strobes and IA1–IA8 as inputs
  [S:SCHULZE-1403-SPB p.275]; details belong to the keyboard page.
- The bank latch: the service manual shows a 3-bit latch (D0–D2) [S:SCHULZE-1403-SPB p.277]; Schulze argues for a
  4-bit register holding D0–D3 and reports that `PEEK` of any address 3C00–3DFF returns 8 [S:SCHULZE-1403-SPB p.183-186].
  Laue also finds "8" in every cell of 3C00–3DFF; POKEs there crash the machine or switch it off [S:LAUE-1403-SH p.16].
  The ROM always writes 08–0B and masks values with 0F before writing [ROM:pc1403/introm.bin@1DAD]
  [ROM:pc1403/introm.bin@1FF0]. Whether bit 3 is stored or reads back as a constant 1 is open.

## ROM banks (4000–7FFF)

Select a bank by writing its number to 3C00. The ROM uses 08, 09, 0A, 0B [ROM:pc1403/introm.bin@009F]. Schulze
numbers them "Bank 1–4" and found by experiment that only the low two bits matter (he lists 0, 1, 10, 11)
[S:SCHULZE-1403-SPB p.188].

| Latch | Dump | Schulze | Known content | Source |
|---|---|---|---|---|
| 08 | `extrom08.bin` | Bank 1 | BASIC interpreter and most statement entry points; keyword table 446E–475F (length, name, token, handler high/low; F0 ends it) with a per-letter index at 435C and a per-token index at 4390; keyword table for the `EF`-prefixed tokens 485A–48E5, indexes at 4760 and 4794 (see [PC-140x-BASIC.md](PC-140x-BASIC.md#keyword-tables-and-abbreviations-pc-1403)); error text `BREAK IN ERROR` at 5AAA. No 55 marker: 7FFE–7FFF = FF FF (the cold start does not check this bank). DELETE and RENUM (77C6–7EE3) are the PC-1425's bank-09 code 5C96–63B3 moved up by 1B30 (addresses relocated); 6975 and 69FA are the PC-1425's BASIC and TEXT commands, relocated and unreachable (no keyword or jump leads there) | [S:SCHULZE-1403-SPB p.189-197] [ROM:pc1403/extrom08.bin@446E] [ROM:pc1403/extrom08.bin@485A] [ROM:pc1403/extrom08.bin@5AAA] [ROM:pc1403/extrom08.bin@7FFE] [ROM:pc1403/extrom08.bin@77C6] [ROM:pc1403/extrom08.bin@7933] [ROM:pc1425/b1-1425.bin@5C96] [ROM:pc1403/extrom08.bin@6975] [ROM:pc1403/extrom08.bin@69FA] |
| 09 | `extrom09.bin` | Bank 2 | character generator 4105–4460 (5 bytes per character from `!`), matrix-mode symbols 4461–4488; string-to-LCD routine 4587; version bytes 7FFE = 55, 7FFF = 03 | [S:SCHULZE-1403-SPB p.198-199] [S:PC14XX-INTERNALS] [ROM:pc1403/extrom09.bin@4105] [ROM:pc1403/extrom09.bin@7FFE] |
| 0A | `extrom0a.bin` | Bank 3 | cold-start code (the CPU ROM jumps to 4000 here), RAM-size detection 4507, `MEMORY ALL CLEAR O.K.?` in display order at 468F, ALL RESET without the prompt at 4262 | [S:SCHULZE-1403-SPB p.199-200] [S:SCHULZE-1403-SPB p.204] [ROM:pc1403/extrom0a.bin@4507] [ROM:pc1403/extrom0a.bin@468F] |
| 0B | `extrom0b.bin` | Bank 4 | matrix mode: texts from 62A7 (`*inv`, `IMPOSS…`), presumably the matrix code; version bytes 7FFE = 55, 7FFF = 03 | [S:SCHULZE-1403-SPB p.201-202] [ROM:pc1403/extrom0b.bin@62A7] [ROM:pc1403/extrom0b.bin@7FFE] |

- Every bank begins with a table of `JP` instructions (79 hh ll) at 4000, 4003, 4006, … [ROM:pc1403/extrom08.bin@4000]
  [ROM:pc1403/extrom0a.bin@4000].
- Cold start in the CPU ROM selects bank 09 and checks 7FFE = 55, then bank 0B and checks 7FFE = 55, then selects
  bank 0A and jumps to 4000 [ROM:pc1403/introm.bin@009F].
- Schulze writes that each keyword-table entry carries a "bank code" byte whose low nibble the interpreter writes
  to the latch [S:SCHULZE-1403-SPB p.187]. The two keyword tables in bank 08 have no such byte: an entry is length,
  name, token and handler high/low, and the tokenizer and `LIST` step over it that way
  [ROM:pc1403/extrom08.bin@446E] [ROM:pc1403/extrom08.bin@6E89] (see [Open-Questions.md](../Open-Questions.md)). In the CPU ROM the target bank is kept at FF8F, masked with 0F and written to 3C00; a
  3-byte jump `JP 40xx` is built at FF8C–FF8E in RAM and called; the previous 3C00 value and the caller's return
  address go as a 3-byte frame onto a bank stack in RAM (pointer FF72–FF73, frames from FF74; FF71 only keeps P) and
  are restored on return [ROM:pc1403/introm.bin@1D4C] [ROM:pc1403/introm.bin@1D84] [ROM:pc1403/introm.bin@1E2A]. See
  [PC-140x-ROM-Routines.md](PC-140x-ROM-Routines.md) for the depth limit.
- Calling a banked routine from your own code: read 3C00 and save it, write the bank, `CALL`, then write the saved value
  back [S:PC14XX-INTERNALS]. Schulze restores the constant 0B instead, the value he found in the latch while a BASIC
  `CALL` runs [S:SCHULZE-1403-SPB p.186-188]. `CALL &1FD0` in the CPU ROM does the save/restore itself
  [ROM:pc1403/introm.bin@1FD0].
- The ROM chip is 1 Mbit with A16 tied to VGG; only 64 KB are reachable [S:SCHULZE-1403-SPB p.276]. Schulze's text says
  "eight areas, four used" [S:SCHULZE-1403-SPB p.185].

## RAM placement

At cold start bank 0A saves two bytes each at F800, F000, E000, C000 and 8000, writes the patterns 20 21, 22 23,
24 25, 26 27, 28 29 to 8000 first, then C000, E000, F000 and F800 last, reads all five back and restores the old
bytes. An address that is only an image of a higher block reads back the later pattern, so the lowest block that
returns its own pattern is the RAM base: 2, 4, 8, 16 or 32 KB [ROM:pc1403/extrom0a.bin@4507], reported as the code
01, 02, 04, 08 or 10
[ROM:pc1403/extrom0a.bin@456D] (04 on the PC-1403, 10 on the PC-1403H [EMU:Calc-U-1403 boot_tests
pc1403_cold_boot_finds_8_kb]). The CPU ROM turns that result (kept at FF1F) into the
RAM base F8, F0, E0, C0 or 80 [ROM:pc1403/introm.bin@1173]. The BASIC area starts 30 hex (48) bytes above the base
[ROM:pc1403/extrom0a.bin@41DA]; the fixed variables stay at FB10 whatever the size [ROM:pc1403/introm.bin@0490]
[ROM:pc1403/extrom0a.bin@42F7].

| Region | PC-1403 (8 KB) | PC-1403H (32 KB) | Source |
|---|---|---|---|
| RAM | E000–FFFF (images at 8000, A000, C000) | 8000–FFFF | [S:SCHULZE-1403-SPB p.211-213] [S:LAUE-1403-SH p.17] [S:POCKETTOOLS-EN p.38] |
| small system RAM (copies of FF00…) | E000–E02F | 8000–802F | [S:SCHULZE-1403-SPB p.204] |
| BASIC start marker (FF01/FF02 default) | E030 | 8030 | [S:LAUE-1403-SH p.20] [S:PC14XX-INTERNALS] [S:POCKETTOOLS-EN p.38] |
| program and array area | E031–FB0F (6878 bytes) | 8031–FB0F (31454 bytes) | [S:SCHULZE-1403-SPB p.203] [S:CT-1987-10 p.1] |
| fixed variables Z…A | FB10–FBDF | FB10–FBDF | [S:LAUE-1403-SH p.17] [S:SCHULZE-1403-SPB p.205] |
| large system RAM | FBE0–FFFF | FBE0–FFFF | [S:SCHULZE-1403-SPB p.213] [S:LAUE-1403-SH p.17] |

- Schulze's memory map lists the four 8 KB blocks with a small system RAM, user RAM, variables and large system RAM
  in each (e.g. 9B10 variables, 9BE1 system RAM); he measured it on an 8 KB machine and says the extra copies are
  images that disappear with more RAM [S:SCHULZE-1403-SPB p.211-213]. They are not the layout of a 32 KB machine.
- Schulze lists the small system RAM for 16, 24 and 32 KB machines at C000, A000 and 8000
  [S:SCHULZE-1403-SPB p.204]. The ROM probe has no A000 step [ROM:pc1403/extrom0a.bin@4507]; a 24 KB
  expansion has no size code of its own (open).
- Images of the 8 KB RAM: Laue gives `Exxx` = `8xxx`, `Axxx`, `Cxxx` and `Fxxx` = `9xxx`, `Bxxx`, `Dxxx`
  [S:LAUE-1403-SH p.17]. With the HM6264, A13–A15 are not connected to the RAM, so the gate array's CS1 selects it
  for all of 8000–FFFF [S:SCHULZE-1403-SPB p.276] [S:CT-1987-10 p.1].
- The service-manual memory map ("1403/04/25/60") shows RAM card sizes 2, 4, 8, 16 and 32 KB growing down from FFFF
  [S:SCHULZE-1403-SPB p.273]: the same five sizes the ROM probes.
