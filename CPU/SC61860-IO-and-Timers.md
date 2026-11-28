# SC61860 I/O ports, control port and timers

Summary: The CPU's own ports IA/IB/FO, control port 5F, TEST bits and timers.
Scope: the CPU's own ports (IA, IB, FO, control port, TEST inputs). What each model wires to them (keyboard, 11-pin port, buzzer) is in the per-family folders and [../Shared/11-Pin-Port.md](../Shared/11-Pin-Port.md).
Sources: SHARP-1350-MLRM, UTZ82-ISA, report-cpu, GH-POKECOM-GO-PLUS
Status: cited. TEST bit 6 (RESET) and the PC-14xx buzzer variant come from the research report only.

Bit numbers here are **0-based** (b0 = least significant). Sharp's manual numbers bits 1–8, so its "bit 1" is b0.

## Ports

| Port | Latch in internal RAM | Write | Read | Width | Source |
|---|---|---|---|---|---|
| IA | 5C | `OUTA` copies (5C) to the pins | `INA` → A (sets Z) | 8, bidirectional | [S:SHARP-1350-MLRM p.125-126] |
| IB | 5D | `OUTB` copies (5D) to the pins | `INB` → A (sets Z) | 8, bidirectional | [S:SHARP-1350-MLRM p.125, p.127] |
| FO | 5E | `OUTF` | — | output only (FO1–FO5 drawn) | [S:SHARP-1350-MLRM p.126] |
| control | 5F | `OUTC` | — | output | [S:SHARP-1350-MLRM p.124] |

A port line works as an input when its latch bit is 0: clear the bit in 5C/5D, execute `OUTA`/`OUTB`, then
`INA`/`INB` [S:SHARP-1350-MLRM p.126-127]. The keyboard is the typical user: a strobe goes out on IA (or on
gate-array lines, depending on the model) and the key lines come back on IA. For example, on the PC-1350 ENT is
strobed on IA4 and read on IA5 [S:SHARP-1350-MLRM p.63].

## Control port (5F, `OUTC`)

| Bit | Name | Function | Source |
|---|---|---|---|
| b0 | DIS | 1 = LCD on, 0 = LCD off. Preserve the other bits when changing it | [S:SHARP-1350-MLRM p.62, p.124] |
| b1 | CL | counter reset (the 2 ms / 512 ms timer) | [S:SHARP-1350-MLRM p.124] |
| b2 | HLT | clock stop (halt until a key or timer wakes the CPU). Observed on a real PC-1261: a tone loop whose `OUTC` kept b2 set sounded for ≈0.516 s and fell silent for ≈0.508 s, over and over; clearing b2 (mask 8B instead of 8F) fixed it, which fits a halt woken by the ≈512 ms timer | [S:SHARP-1350-MLRM p.124] [S:GH-POKECOM-GO-PLUS] (`docs/reference/knowledge/SC61860_BUZZER.md`) |
| b3 | OFF | power off | [S:SHARP-1350-MLRM p.124] |
| b4–b6 | BZ1–BZ3 | Xout (buzzer/tape out) and Xin control, see below | [S:SHARP-1350-MLRM p.124] |

| BZ3 BZ2 BZ1 | Xout | Xin |
|---|---|---|
| 0 0 0 | low | not active |
| 0 0 1 | high | not active |
| 0 1 0 | 2 kHz | not active |
| 0 1 1 | 4 kHz | not active |
| 1 0 0 | low | active |
| 1 0 1 | high | active |
| 1 1 x | Xin → Xout | active |

[S:SHARP-1350-MLRM p.124]. The PC-14xx are reported to use b4 to choose 4 kHz/2 kHz and b5 to switch the tone on
[R:report-cpu]. This needs checking against the PC-140x ROM. Opcode 7B is *not* a usable HALT; programs stop the clock with
b2 [S:UTZ82-ISA] [R:report-cpu].

## TEST inputs (`TEST n`, 6B)

`TEST n` ANDs n with an internal input byte and sets Z (Z=1 when the selected input is 0) [S:SHARP-1350-MLRM p.127].

| Mask | Input | Z = 1 means | Source |
|---|---|---|---|
| 01 | ~0.5 s (512 ms) counter | — | [S:SHARP-1350-MLRM p.127] |
| 02 | 2 ms counter | — | [S:SHARP-1350-MLRM p.127] |
| 08 | Kon (ON/BRK key) | key not pressed | [S:SHARP-1350-MLRM p.127] |
| 40 | RESET (unverified) | — | [R:report-cpu] |
| 80 | Xin (cassette in / 11-pin) | Xin low | [S:SHARP-1350-MLRM p.127] |

The counters are reset with control-port bit b1. `CUP`/`CDN` (4F/6F) poll Xin in a counted loop (I+1 tests, P is
incremented each time) until it goes high/low; they are the building blocks of the tape and 11-pin receive routines
[S:SHARP-1350-MLRM p.128-129].

## No interrupts

The SC61860 has no interrupt input. Time-dependent code polls the TEST counters and `CUP`/`CDN`, and long waits
use the control port's clock stop [S:UTZ82-ISA] [R:report-cpu].
