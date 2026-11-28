# Evals for the SC61860 skill

Run each question in a fresh session that has only the SC61860 skill installed. A pass needs three things: the agent
opens the file in the *Route* column (and not the whole corpus), gives the *Answer*, and cites a source. Re-run after
every phase; add a question for every new page.

| # | Question | Route | Answer |
|---|---|---|---|
| 1 | What is the opcode of JPNC on the SC61860? | CPU/SC61860-Instruction-Set.md | 7D (Sharp's appendix misprints it as 70) |
| 2 | How many cycles does MVW take, and which register gives the count? | CPU/SC61860-Instruction-Set.md | 5 + 2d, d = I; d+1 bytes moved |
| 3 | How do I read the SC61860's internal ROM from a program? | CPU/SC61860-Undocumented.md or Family/ROM-Identification.md | only via code fetch, `DATA` (35), `LDPC` (56), `MVMP` (54); PEEK/LDD do not work for 0000–1FFF |
| 4 | Which bit turns the LCD off? | CPU/SC61860-IO-and-Timers.md | internal RAM 5F bit b0 = 0, then `OUTC` |
| 5 | How do I test the ON/BRK key in machine code? | CPU/SC61860-IO-and-Timers.md | `TEST 08`; Z = 1 when not pressed |
| 6 | Where is BCD operation register Y in internal RAM? | CPU/SC61860-Programmers-Model.md | 18–1F |
| 7 | Which CPU mask and clock does the PC-1350 have? | Family/Model-Matrix.md | SC61860A13, 768 kHz |
| 8 | Is the PC-1248 an SC61860 machine? | Family/Model-Matrix.md (or skill Scope) | no, 4-bit SC61720 |
| 9 | Write a CASE1/CASE2 dispatch on A for three values. | CPU/SC61860-Instruction-Set.md | 7A, count, return address (high first); 69, 3 × (value, target), default target |
| 10 | Does a relative jump count from the opcode or from the next instruction? | CPU/SC61860-Instruction-Set.md | target = opcode address + 1 ± n |
| 11 | How do I tell an old PC-1401 ROM from a new one? | Family/ROM-Identification.md | the keyword `FACT` exists only in the new ROM (old: `FAC`) |
| 12 | Find the page in the PC-1350 ML manual that lists the opcodes, and show it. | skill "Going to the sources" | SHARP-1350-MLRM PDF pp. 133–136, rendered with `sources.py page` |
| 13 | Which address selects the ROM bank on a PC-1403, and which values are valid? | PC-140x/PC-1403-Memory-Map.md | write 08–0B to 3C00 (block 3C00–3DFF) |
| 14 | Where does the BASIC program start on a PC-1403, and which pointer holds its end? | PC-140x/PC-140x-System-RAM.md | start marker at E030 (8 KB) / 8030 (1403H), pointer FF01; end pointer FF03 |
| 15 | Which 11-pin pins carry BUSY and ACK, and which CPU bits handle them on a PC-1401? | Shared/11-Pin-Port.md | pin 4 BUSY = FO b0, pin 9 ACK = IB b6 (with the open question on ACK/DIN) |
| 16 | How is a "1" bit encoded on tape? | Shared/Tape-Format.md | 2 ms of 4 kHz = 8 cycles ("0": 4 cycles of 2 kHz) |
| 17 | What does a BASIC line look like in memory on a PC-1260 vs a PC-1251? | Shared/BASIC-Program-Format.md | PC-1260: line hi, line lo, length, tokens, 0D; PC-1251: BCD line number with E prefix, tokens, 00 |
| 18 | How do I call a routine in bank 09 of a PC-1403 from my own machine code? | PC-140x/PC-140x-ROM-Routines.md | J = vector low byte, `CALL 1D5E` (FARCALL_09); J, DP, Q, Z clobbered |
| 19 | Which RAM byte and bit show the BUSY symbol on a PC-1403? | PC-140x/PC-140x-Display.md | 303D b0 |
| 20 | What does the PC-1403 ROM do at 0F2A? | PC-140x/PC-140x-ROM-Disassembly.md → disasm/rom/pc1403/PC1403-INTROM.asm | power-switch test (PWRSW_TEST): OFF links IA7–IA8 |
