# The SC61860 CPU

Instruction set, programmer's model, I/O ports and timers, undocumented opcodes, and the self-contained machine-code guide.

- What is the opcode of JPNC, and how many cycles does MVW take? → `SC61860-Instruction-Set.md` (data: `data/sc61860-opcodes.csv`)
- Where is BCD register Y in internal RAM? → `SC61860-Programmers-Model.md`
- Which bit turns the LCD off? → `SC61860-IO-and-Timers.md`
- Which undocumented opcodes do Sharp's ROMs use? → `SC61860-Undocumented.md`
- How do I write and load machine code? → `SC61860-Assembly-Guide.md`

## Documents

<!-- files:begin -->
| File | Family | Status | KB | What it answers |
|---|---|---|---|---|
| [SC61860-Assembly-Guide.md](SC61860-Assembly-Guide.md) | all | cited | 9 | How to write, assemble, load and call SC61860 machine code on each model (self-contained prompt document). |
| [SC61860-IO-and-Timers.md](SC61860-IO-and-Timers.md) | all | cited | 6 | The CPU's own ports IA/IB/FO, control port 5F, TEST bits and timers. |
| [SC61860-Instruction-Set.md](SC61860-Instruction-Set.md) | all | cited | 22 | Every SC61860 opcode: encoding, bytes, cycles, flags and aliases, merged from four sources. |
| [SC61860-Programmers-Model.md](SC61860-Programmers-Model.md) | all | cited | 6 | Registers, internal RAM 00-5F, stack, byte order and the BCD number format of the SC61860. |
| [SC61860-Undocumented.md](SC61860-Undocumented.md) | all | cited | 5 | The undocumented opcodes (DATA, LDPC, MVMP, LIIH …) and which of them Sharp's ROMs use. |
<!-- files:end -->
