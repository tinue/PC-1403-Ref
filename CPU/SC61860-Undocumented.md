# SC61860 undocumented opcodes

Summary: The undocumented opcodes (DATA, LDPC, MVMP, LIIH …) and which of them Sharp's ROMs use.
Scope: opcodes missing from Sharp's instruction list [S:SHARP-1350-MLRM p.133-136].
Sources: UTZ82-ISA, YT2FSG-ISA, MAME scdasm.cpp, GH-POKECOM-GO-PLUS, GH-SC61BOX
Status: cited (secondary sources), plus ROM usage counts from the pass-1 disassemblies of 14 machines.

The data, including byte counts, cycles and aliases, is in [`data/sc61860-opcodes.csv`](data/sc61860-opcodes.csv) with `status=undoc`
or `unknown`. This page explains them.

## Well attested (several independent sources)

| Op | Name (aliases) | Effect | Why it matters |
|---|---|---|---|
| 35 | **DATA** (MVWP) | copies I+1 bytes from the address in BA to (P)… | the **only block read that reaches the internal ROM**, which `LDD`/`MVWD`/PEEK cannot read; used to dump the 8 KB CPU ROM [S:UTZ82-ISA] |
| 56 | **LDPC** (READ) | (PC+1) → A: loads the byte that follows the opcode | reads inline constants (ROM usage not yet checked) [S:UTZ82-ISA] |
| 54 | **MVMP** (READM) | (PC+1) → (P) | as LDPC, into internal RAM [S:UTZ82-ISA] |
| 23 | **CLRA** (RA, LDS) | 0 → A (and H) | 1-byte clear; MAME decodes it [S:UTZ82-ISA] |
| C6 | **TSMA** (TSCM, TSIP) | (P) AND A → Z | test without changing (P) [S:UTZ82-ISA] |
| 72, 73, 76, 77 | **LIIH n** (RZ n) | H → I, n → H; sets Z = 0 (utz82) | four encodings of the same thing [S:UTZ82-ISA] |
| D7 | **CPID n** (SZ n) | compare (DP) with n | "may not be fully implemented" [S:UTZ82-ISA] |

## DATA keeps the address to itself

Status: ROM-verified; the Calc-U-1403 emulator runs the PC-1360 on it.

DATA counts through its own copy of BA and leaves A and B as they were, unless the copied bytes land on them. The
PC-1360 reads a 16-bit word into A and B with `lii 0x01; lp 0x02; data`, high byte to A, low byte to B
[ROM:pc1360/B3-1360.rom@4DF4] (also [ROM:pc1360/B0-1360.rom@5603], [ROM:pc1360/B2-1360.rom@67C5]); a CPU that wrote
the next address into BA between the bytes would load its own address byte into B. The ROMs that read with I = 0
increment BA themselves afterwards ([ROM:pc1360/B3-1360.rom@4E02]: `data; inca; jrncp; incb`). The PC-1403's and
PC-1401's ROMs never use BA after a DATA of more than one byte, so they cannot tell.

## Usage in Sharp ROMs

Counted in the traced code of the pass-1 disassemblies of 14 machines' ROMs (`disasm/`, 44 images, all byte-identical;
count with `disasm/tools/sc61860.py <TARGET> --report`):

| Opcode | Used by | Not seen in |
|---|---|---|
| `DATA` (35) | every machine: PC-1245/1250/1253, 1260, 1350, 1360, 1401, 1403, 1421, 1425, 1450, 1475 (mostly in the internal ROMs) | — |
| `LDPC` (56) | PC-1360 only: 81 times, 72 of them in bank 6 [ROM:pc1360/B6-1360.rom@4001] | all other machines |
| `MVMP` (54) | PC-1360 only: 19 times, mostly bank 6 [ROM:pc1360/B6-1360.rom@4001] | all other machines |
| `CLRA`, `LIIH`, `TSMA`, `CPID`, `STH`, alternate NOPs | — | every traced image |

So `LDPC`/`MVMP` work on the A23 mask (PC-1360); the PC-1360K uses them to read its kanji ROM [R:report-pc1350].
Untraced regions may still hide other uses.

They also work on the **A08 mask (PC-1401)**: a probe program run on a real PC-1401 (2026-11-11) showed both
opcodes reading the byte that follows the opcode, independent of DP, and the following byte then still executes as an
instruction (the opcode itself is one byte long) [S:GH-POKECOM-GO-PLUS] (`docs/analysis/pc1401/README.md`, probe
`ldpc-mvmp-probe.asm`/`.bas`). On the PC-1360K the same opcodes read the kanji ROM at DP instead, with a selector byte
at 3600 (same source, `docs/reference/machines/PC-1360K_KANJI_RUNTIME.md`). The LC-3 compiler for the PC-1261 relies on
the one-byte form too [S:GH-SC61BOX] (`sc61box/sc61860.py` 4-6).

## Alternate NOPs

`CD`, `D3`, `D9` behave as `NOPW`, and `6A` (probably also `68`) as `NOPT` [S:UTZ82-ISA] [S:YT2FSG-ISA].
utz82 prints the `NOPT` alternates as "69/6A", but 69 is CASE2 in every source, so 68 is the likely intended value
(see the open questions).

## Doubtful

| Op | Claim | Problem |
|---|---|---|
| 33 | `STH` (A → H) per utz82 | yt2fsg and MAME's comment call it `NOPT`; H cannot be observed directly |
| 7B | "HALT" | not a clean halt: on the PC-1245 it starts an endless memory-read test cycle that raises power draw; use control-port bit b2 instead [S:UTZ82-ISA] |
| 16, 17 | MAME decodes them as duplicates of `LIDP`/`LIDL` | no other source; unverified |

## Unknown

2E, 36, 3C, 3D, 3E, 3F, 5C, 5E, 6C, 6D, 6E, CF, DC, DE: no source documents an effect [S:UTZ82-ISA].

## How to settle these

1. **ROM usage** (phase 4): count each opcode in *code* regions of the disassembled ROMs. An opcode Sharp's own
   firmware uses is real on that mask revision.
2. **Hardware test**: a short ML program per opcode that sets known register and RAM state, executes the opcode once
   and dumps internal RAM to external RAM, then runs on a real machine and on the emulator. Results go into the CSV
   with an `[EMU:…]` or hardware note.
   (PockEmul's "hidden instructions" posts are about undocumented *BASIC commands* on the PC-1251, not CPU opcodes.)
3. Behaviour may differ between CPU mask revisions (A02 … A38, see [../Family/Model-Matrix.md](../Family/Model-Matrix.md)).
