# PC-1403 matrix routines

Summary: The matrix operations of the PC-1403 ROM as machine-code and `CALL` entries: addresses, operands, errors, registers.
Scope: PC-1403, PC-1403H
Sources: HRAST-1403-NOTES, ROM:pc1403/extrom0b.bin, ROM:pc1403/introm.bin
Status: ROM-verified; the examples emulator-verified

## Operations

Hrast's list; X, Y, M are the matrix variables of the PC-1403 matrix mode (arrays X(,), Y(,), M(,)), n is a scalar from the BASIC variable X
[S:HRAST-1403-NOTES p.13]. All addresses are instruction starts in bank 0B [ROM:pc1403/extrom0b.bin@65FD].

| Addr | Dec | Operation | Addr | Dec | Operation |
|---|---|---|---|---|---|
| 65FD | 26109 | X + Y → X | 6629 | 26153 | n · X → X |
| 6602 | 26114 | X − Y → X | 662E | 26158 | n · X⁻¹ → X |
| 6607 | 26119 | X · Y → X | 6633 | 26163 | X ⇄ Y |
| 660C | 26124 | X · Y⁻¹ → X | 663B | 26171 | transpose X |
| 6614 | 26132 | X⁻¹ → X | 6640 | 26176 | det X → variable X (also at FC40–FC47) |
| 661C | 26140 | n + X → X | 6645 | 26181 | −X → X |
| 6624 | 26148 | n − X → X | 664A | 26186 | X² → X |
| 664F | 26191 | X → M | 6657 | 26199 | M → X |
| 665C | 26204 | M + X → M | | | |

665C: Hrast lists X + M → X [S:HRAST-1403-NOTES p.13]; the ROM's operation 10 adds X to M and leaves the result in M,
creating M with the dimensions of X when M does not exist [ROM:pc1403/extrom0b.bin@665C] [ROM:pc1403/extrom0b.bin@5C1D]
[ROM:pc1403/extrom0b.bin@5DC3].

## Calling them

From any bank, and from BASIC with `CALL`, go through the slots 1F48–1FCC: operation *op* on X, Y, M is at 1F48 + 4·*op*
(*op* 00–10 in the order X+Y, X−Y, X·Y, X·Y⁻¹, X⁻¹, n+X, n−X, n·X, n·X⁻¹, X⇄Y, transpose, det, −X, X², X→M, M→X, M+X), and
the same operation on arrays named in A$ is at 1F8C + 4·*op* (bank 0B 6661–66C0, vectors V0B_19–29)
[ROM:pc1403/introm.bin@1F8C] [ROM:pc1403/extrom0b.bin@6661]. A$ holds two characters per name, a letter and then a letter, a
digit or a blank: first operand, second operand, result. X⇄Y and the two copies take two names; an operation on one
matrix still needs a valid second name, which it ignores. Example: `DIM P(1,2)`, `A$="P X Q "`, `CALL &1FB4` makes Q the
transpose of P [EMU:c1403-matrix] [ROM:pc1403/extrom0b.bin@5E6C].

| Interface | |
|---|---|
| Error | C = 1 and the code in A; from BASIC also in variable E (0 = none): 1 matrix missing or wrong dimensions, 2 out of memory, 3 division by zero (singular matrix), 4 overflow, 9 bad names in A$ or copy failed; F1 power switch off (E stays 0) |
| BRK | C = 0, the matrices unchanged, (35) b5 set, so BASIC stops |
| Size | at most 99 × 99; X⁻¹, n·X⁻¹, det and X² need a square matrix |
| Registers | (06)–(3F) restored from FC00; A, B, I, P, Q, X, DP destroyed; FC00–FC4F, FF07 and variable E written; display cleared and off |

[ROM:pc1403/extrom0b.bin@5D25] [ROM:pc1403/extrom0b.bin@66C5] [ROM:pc1403/extrom0b.bin@5EF3]. Seen: n − X with X(0,0) = 1 and
X = 10 gives 9, det of ((1, 2), (3, 4)) gives −2, the inverse of a singular matrix gives E = 3 and leaves X
[EMU:c1403-matrix].
