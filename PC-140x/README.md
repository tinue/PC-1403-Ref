# PC-1401, PC-1402, PC-1403, PC-1403H, PC-1421

The family done in depth: memory maps, system RAM, display, keyboard, ROM routines, BASIC, ROM defects, the disassemblies.

- Model differences and chips → `PC-140x-Machine-Overview.md`
- Memory maps → `PC-1401-Memory-Map.md`, `PC-1403-Memory-Map.md`
- System variables and BASIC pointers → `PC-140x-System-RAM.md`
- LCD and character generator → `PC-140x-Display.md`; keyboard → `PC-140x-Keyboard.md`
- Callable ROM routines → `PC-140x-ROM-Routines.md`; what the ROM does at an address → `PC-140x-ROM-Disassembly.md`
- Bugs in the ROMs → `PC-140x-ROM-Defects.md`; predictions to try on a real machine → `PC-140x-ROM-Hardware-Tests.md`
- Writing BASIC for these models → `PC-140x-BASIC.md`

The annotated disassemblies of all these machines are published: PC-1403-ROM `disasm/pc1403h/`, `disasm/pc1401/` and
`disasm/pc1421/`.

## Documents

<!-- files:begin -->
| File | Family | Status | KB | What it answers |
|---|---|---|---|---|
| [PC-1401-Memory-Map.md](PC-1401-Memory-Map.md) | 140x | cited | 8 | Memory map of the PC-1401/1402/1421. |
| [PC-1403-Matrix-Routines.md](PC-1403-Matrix-Routines.md) | 140x | ROM-verified | 3 | The matrix operations of the PC-1403 ROM as machine-code and `CALL` entries: addresses, operands, errors, registers. |
| [PC-1403-Memory-Map.md](PC-1403-Memory-Map.md) | 140x | cited | 13 | Memory map of the PC-1403/1403H: gate array 3800-3FFF, ROM banks, RAM placement. |
| [PC-140x-BASIC.md](PC-140x-BASIC.md) | 140x | cited | 39 | How to write BASIC for the PC-1401/1402/1403(H): dialect, limits, errors, pitfalls (self-contained prompt document). |
| [PC-140x-Display.md](PC-140x-Display.md) | 140x | cited | 28 | PC-140x LCD: RAM-to-dot mapping, status symbols, character generator, display routines. |
| [PC-140x-Keyboard.md](PC-140x-Keyboard.md) | 140x | cited | 24 | PC-140x keyboard: key matrix, scan routines, key codes, power switch. |
| [PC-140x-Machine-Overview.md](PC-140x-Machine-Overview.md) | 140x | cited | 15 | Model differences and chips of the PC-1401, 1402, 1403, 1403H and 1421. |
| [PC-140x-ROM-Defects.md](PC-140x-ROM-Defects.md) | 140x | ROM-verified | 18 | Bugs in the ROMs of the PC-1401/1402, PC-1403/1403H and PC-1421: trigger, effect, address, and how each was confirmed. |
| [PC-140x-ROM-Disassembly.md](PC-140x-ROM-Disassembly.md) | 140x | ROM-verified | 6 | What the annotated disassemblies of the PC-1401/1402, PC-1403/1403H and PC-1421 ROMs cover, how to use them, and structural findings. |
| [PC-140x-ROM-Hardware-Tests.md](PC-140x-ROM-Hardware-Tests.md) | 140x | draft | 8 | Short tests with the expected result, read off the ROM listings and still to be run on real machines. |
| [PC-140x-ROM-Routines.md](PC-140x-ROM-Routines.md) | 140x | cited | 49 | PC-140x ROM routines callable from machine code, with entry conditions, and PC-1403 far calls between banks. |
| [PC-140x-System-RAM.md](PC-140x-System-RAM.md) | 140x | cited | 40 | PC-140x system variables, BASIC pointers, buffers, variable area, reserving machine-code space. |
<!-- files:end -->
