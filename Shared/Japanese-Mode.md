# Japanese mode (katakana) on export machines

Summary: Which SC61860 machines have katakana in their ROM, and the POKEs that switch on the display and the typing of it on an export machine.
Scope: PC-1245 to PC-1262, PC-1350/1360/2500, PC-1401/1402/1403/1403H/1421, PC-1425/1450/1460/1475. The kanji of the PC-1360K and PC-2500 are not covered.
Sources: PC-1251H-PC-1252H-TECHNICAL-MANUAL-JP, ROM:pc1403/introm.bin, ROM:pc1403/extrom08.bin, ROM:pc1403/extrom09.bin, ROM:pc1460/introm.bin, ROM:pc1460/extrom00.bin, ROM:pc1460/extrom01.bin, ROM:pc1450/bas-1450.rom, ROM:pc1450/cpu-1450.rom, ROM:pc1360/B0-1360.rom, ROM:pc1360/B1-1360.rom, ROM:pc1360/B3-1360.rom, ROM:pc1350/bas-1350.rom, ROM:pc1350/cpu-1350.rom, ROM:pc1260/bas-1260.rom, ROM:pc1260/cpu-1260.rom, ROM:pc1475/b0-1475.rom, ROM:pc1475/b1-1475.rom, ROM:pc1475/b3-1475.rom, ROM:pc1425/b0-1425.bin, ROM:pc1425/b1-1425.bin, ROM:pc1425/b3-1425.bin, ROM:pc1425/cpu-1425.bin, ROM:pc2500/r1-2500.bin, ROM:pc2500/cpu-2500.bin, ROM:pc1401/bas-1401.rom, ROM:pc1250/bas-1250.rom, ROM:pc1253/sc61860A04.rom
Status: cited; the PC-1403H tried on a real machine, the others in an emulator or read from the ROM only (column *Tried*)

The ROM reads a link or strap of the export model when it starts and keeps the result in one bit. Without the link the bit
is set, and the machine shows katakana for the codes A1–DF and ¥ for 5C. A `POKE` sets the same bit on an export machine. A second bit
switches the keyboard to katakana.

## The POKEs

| Model | 1. Katakana on the display | 2. Katakana from the keys | Input | Tried | ROM: link test, display, keys |
|---|---|---|---|---|---|
| PC-1403, PC-1403H | `POKE &FF16,128` | `POKE &303C,1` | romaji | [HW:2026-12-24 PC-1403H] [EMU:c1403-kana] | [ROM:pc1403/introm.bin@0F3B] [ROM:pc1403/extrom09.bin@44C7] [ROM:pc1403/extrom08.bin@5BB7] |
| PC-1460 | `POKE &FF16,128` | `POKE &303C,1` | romaji | [EMU:c1460-kana] | [ROM:pc1460/introm.bin@0F3B] [ROM:pc1460/extrom01.bin@44C7] [ROM:pc1460/extrom00.bin@5C92] |
| PC-1450 | `POKE &5F16,128` | `POKE &703C,1` | romaji | seen in MAME | [ROM:pc1450/cpu-1450.rom@13DE] [ROM:pc1450/bas-1450.rom@8E28] [ROM:pc1450/bas-1450.rom@C220] |
| PC-1360 | `POKE &FFEC,PEEK &FFEC OR 128` | `POKE &303C,PEEK &303C OR 64` | romaji | [EMU:c1360-kana] | [ROM:pc1360/B3-1360.rom@458F] [ROM:pc1360/B1-1360.rom@54A4] [ROM:pc1360/B0-1360.rom@4C43] |
| PC-1350 | `POKE &6F16,PEEK &6F16 OR 128` | key SML | one kana per key | [EMU:c1350-kana]; version 0 with a plain 128 seen in MAME | [ROM:pc1350/cpu-1350.rom@04F2] [ROM:pc1350/bas-1350.rom@8F31] [ROM:pc1350/cpu-1350.rom@12DB] |
| PC-1260, 1261, 1262 | `POKE &203C,136` in RUN mode | SHIFT 8 (SML) | one kana per key | [EMU:c1261-kana]; display also seen in MAME | [ROM:pc1260/cpu-1260.rom@191A] [ROM:pc1260/cpu-1260.rom@1CBE] [ROM:pc1260/cpu-1260.rom@1209] |
| PC-1475 | `POKE &FFEC,PEEK &FFEC OR 128` | `POKE &287D,PEEK &287D OR 1` | romaji | glyph routine 4643 only, emulated ROM code | [ROM:pc1475/b3-1475.rom@47C6] [ROM:pc1475/b1-1475.rom@4685] [ROM:pc1475/b0-1475.rom@64D1] |
| PC-1425 | `POKE &FF16,128` | `POKE &303C,PEEK &303C OR 1` | romaji | no (unverified) | [ROM:pc1425/cpu-1425.bin@0F3B] [ROM:pc1425/b1-1425.bin@44B8] [ROM:pc1425/b0-1425.bin@587B] |
| PC-2500 | `POKE &6DA6,PEEK &6DA6 OR 128` | `POKE &783C,PEEK &783C OR 64` | one kana per key | no (unverified) | [ROM:pc2500/cpu-2500.bin@058A] [ROM:pc2500/r1-2500.bin@94C8] [ROM:pc2500/cpu-2500.bin@1473] |

- Switching off and on clears the first bit again [EMU:c1261-kana] [EMU:c1350-kana] [EMU:c1360-kana] [EMU:c1403-kana]
  [EMU:c1460-kana].
- The PC-1350 and PC-1360 keep other bits in the same cell (it read 4 before the POKE), hence `OR`
  [EMU:c1350-kana] [EMU:c1360-kana].
- Test: `CHR$ 177` shows ｱ. On an export machine it is blank; on the PC-126x it is ERROR 9 [EMU:c1261-kana].
- Romaji input, the signs and the missing KANA key of the PC-1403:
  [PC-140x-Keyboard.md](../PC-140x/PC-140x-Keyboard.md#katakana-input-pc-1403--pc-1403h).
- One kana per key: K gives ﾍ on the PC-1350 [ROM:pc1350/bas-1350.rom@8444] and ｺ on the PC-1261
  [ROM:pc1260/bas-1260.rom@83D6]; SHIFT + key gives the other half [ROM:pc1350/bas-1350.rom@84C6]
  [ROM:pc1260/bas-1260.rom@8442]. So SHIFT W is a kana, not `"`: type the quote before switching katakana on.
- PC-1425: the bit also selects Japanese texts for some messages [ROM:pc1425/b3-1425.bin@500A].

## Machines without this mode

| Model | Finding | Source |
|---|---|---|
| PC-1401, 1402, 1421 | no katakana in the ROM; `CHR$ 177` is ERROR 9 | [ROM:pc1401/bas-1401.rom@867A] [EMU:c1401-kana] [EMU:c1402-kana] [EMU:c1421-kana] |
| PC-1245, 1250, 1251, 1255 | no katakana found in the commented ROM | [ROM:pc1250/bas-1250.rom@4464] |
| PC-1252, 1253 | katakana without any POKE: `;0` in a string constant begins it, in Latin letters | [ROM:pc1253/sc61860A04.rom@1595] [S:PC-1251H-PC-1252H-TECHNICAL-MANUAL-JP p.3] |
