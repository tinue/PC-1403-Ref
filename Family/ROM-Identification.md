# Telling models and ROM revisions apart

Summary: BASIC tests that identify a model or ROM revision, and how to read the internal ROM.
Scope: BASIC-level tests that identify a model or its ROM revision, and how to read the CPU's internal ROM.
Sources: research reports, roms/*/README.md, EDGAR-PUE-ARTROMVERS, HW:2026-12-05 PC-1460
Status: cited; the BASIC tests are checked against the dumps; the CPU-mask list is a web source with one conflict; the PC-1460 checksums from one machine.

## Tests from BASIC

| Model | Test | Result | Source |
|---|---|---|---|
| PC-1401 | does the keyword `FACT` exist (`FACT 3`)? | yes = new ROM (the dump in `roms/pc1401/`, whose keyword table has FACT, token 90); old ROM only knows `FAC` | [R:report-pc140x] [ROM:pc1401/bas-1401.rom@AA91] |
| PC-1401 | `CALL 43107` / `CALL 43108` | new ROM entry points; old ROM: `43007` / `43008` | [R:report-pc140x] |
| PC-1350 | `PEEK &FFF0` | `&CE` = ROM v0, `&03` = ROM v1 (dumps: both) | [R:report-pc1350] [ROM:pc1350/bas-1350.rom@FFF0] [ROM:pc1350v0/bas-1350.rom@FFF0] |
| PC-1360 | `PEEK &7FFF` (bank 0 selected) | 1, 2, 3 or 5 = ROM version (dumps: 05 and 02) | [R:report-pc1350] [ROM:pc1360/B0-1360.rom@7FFF] [ROM:pc1360v2/B0-1360.rom@7FFF] |
| PC-1350 vs PC-1360 | `PEEK &FFF3` | 206 = PC-1350 (the dump has CE), 249 = PC-1360 | [R:report-pc1350] [ROM:pc1350/bas-1350.rom@FFF3] |
| PC-1403 | `CALL &1FD0`, then `PEEK &FC00` / `PEEK &FC01` | ROM version from banks 09/0B (1 = 0223, 2 = 0229, 3 = 0233; the dump is 3) | [S:SCHULZE-1403-SPB p.205] [ROM:pc1403/introm.bin@1FD0] |

## CPU mask (internal ROM) by model

The suffix printed on the CPU (`SC61860Axx`) names the internal-ROM mask; models with the same mask differ only in RAM or
the external ROM [S:EDGAR-PUE-ARTROMVERS]. Known masks (service manuals where they exist, else Pühringer):

| Mask | Models | Source |
|---|---|---|
| A01 / A02 | PC-1250, PC-1251, 1251H (the SM names A02 "or A01") | [S:SM-1250 p.18] [S:EDGAR-PUE-ARTROMVERS] |
| A04 | PC-1252, 1252H, 1253 | [S:PC-1252H-SHARPPOCKETCOMPUTERS] [S:EDGAR-PUE-ARTROMVERS] |
| A06 | PC-1245; Pühringer also lists the PC-1250, which conflicts with Sharp's service manual (A02) | [S:EDGAR-PUE-ARTROMVERS] |
| A08 | PC-1401 (new ROM), PC-1402, EL-5500II | [S:EDGAR-PUE-ARTROMVERS] |
| A11 | PC-1260, 1261, 1262 | [S:SM-1260 p.2] [S:SM-1262 p.2] |
| A12 | PC-1421, EL-5510 | [S:EDGAR-PUE-ARTROMVERS] |
| A13 | PC-1350 | [S:SM-1350 p.29] |
| A14 | PC-2500 | [S:SM-2500 p.4] |
| A23 | PC-1360 | [S:SM-1360 p.18] |
| A31 | PC-1403, 1403H, EL-5500III; PC-1425 by the ROM contents ([../PC-14x5-1475/PC-1425-ROM.md](../PC-14x5-1475/PC-1425-ROM.md)) | [S:SCHULZE-1403-SPB p.273-277] [S:EDGAR-PUE-ARTROMVERS] |
| A35 | EL-9000 | [S:EDGAR-PUE-ARTROMVERS] |
| A38 | PC-1475, PC-1285 | [S:SM-1475 p.4] [S:SM-1285 p.3] |

Unknown masks: PC-1250A, 1253H, 1255, 1270, 1280, 1360K, 1365(K), the old PC-1401, 1404G, 1440, 1445, 1450, 1460,
1470U, EL-5500, EL-5520 [S:EDGAR-PUE-ARTROMVERS]. The PC-1405G and 1415G/1416G/1417G appear in Pühringer's list, but
the PC-1405G uses the 4-bit SC61720 [R:report-pc140x].

## Reading the internal ROM (0000–1FFF)

`PEEK` and every DP-based instruction (`LDD`, `MVWD`, `IXL` …) return garbage for 0000–1FFF; the PC-1350 returns
the high address byte [R:report-pc1350]. Only code fetches and the undocumented `DATA` (35), `LDPC` (56) and
`MVMP` (54) read it [S:UTZ82-ISA] (see [../CPU/SC61860-Undocumented.md](../CPU/SC61860-Undocumented.md)). From the
instruction descriptions, a dumper would set BA to the source address, I to the length − 1 and P to a buffer in
internal RAM, execute `DATA`, and copy the buffer to external RAM with `EXWD` or byte by byte with `IYS`
(derived, not yet tested).

## Dumps still missing

PC-1401 old ROM, PC-1425 banks 0C–0F, PC-1440/1445, PC-1404G,
PC-1350 ROM v0, PC-1360 ROM v1/v3, PC-1360K (system and kanji ROM), PC-1365, the old PC-1260 ROM, separate
PC-1261/1262 dumps, Tandy PC-3 [R:report-pc140x] [R:report-pc1350] [R:report-pc125x]. The hashes of every dump we have
are in `roms/README.md`.

A PC-1403H (serial 87004083) was dumped on 2026-11-28 through the CE-126P (`CSAVE M` of each part, copied to RAM
with `MVWP`): the internal ROM and all four banks are byte-identical to the PC-1403 set [HW:2026-11-28 PC-1403H].

A PC-1360 with ROM version 2 (Christian Becker's, serial 67048577) was dumped on 2026-12-15 to a CE-140F (PC-1403-ROM `dumper/pc1360/`, parts 1-9): its
internal ROM equals the version 5 image; the banks are a different build (`roms/pc1360v2/`) [HW:2026-12-15 PC-1360].

`romsum` on Christian Becker's PC-1360 with ROM version 5 (serial 17000362) gave all nine parts `OK` (`IN 8FC9BF75`, `00 AFE1D3D6` … `07 BA7384B6`): the
version 5 images of PockEmul and MAME are the ROM of a real machine [HW:2026-12-16 PC-1360].

`romsum` on Patrick Zumstein's PC-1475 (serial 7701720Y) gave all nine parts `OK` (`IN 400986AE`, `00 27EEEC1A` … `07 20C771FD`): the PC-1475
images of PockEmul (`roms/pc1475/`), their only source, are the ROM of a real machine [HW:2026-12-24 PC-1475].

## PC-1460 checksums and dump

`romsum` (PC-1403-ROM) on Christian Becker's PC-1460 (serial 67009775), banks selected with latch values 00–03 (see
[../PC-14x5-1475/PC-14x5-1475-Machine-Overview.md](../PC-14x5-1475/PC-14x5-1475-Machine-Overview.md#bank-switching)).
CRC-32 as MAME lists it; `IN` gave the same value in two runs [HW:2026-12-05 PC-1460]:

| Part | PC-1460 | PC-1403 / 1403H |
|---|---|---|
| internal ROM 0000–1FFF | 01E2D18F | 588C500B |
| bank 00 (PC-1403: 08) | A14FF291 | 1FA65140 |
| bank 01 (09) | 5DD5597C | 4A7DA6AB |
| bank 02 (0A) | 5349BABD | 9925174F |
| bank 03 (0B) | 8A16197B | FA5DF9EC |

All five parts have been dumped (PC-1403-ROM, `dumps/pc1460/`, 2026-12-05); each file's CRC-32 equals the value in the
table. Banks 01 and 03 end in 55 01 at 7FFE–7FFF (the PC-1403's 09 and 0B: 55 03), banks 00 and 02 in FF FF.

The four banks differ from one another and from erased ROM (16 KB of FF: 690B37D3). None of the five values matches
any image in `roms/` (whole files and every 8 KB and 16 KB slice): the PC-1460 shares neither its CPU ROM nor a bank
with the PC-1403 or the PC-1425 dump. The code of paired banks is nearly the same all the same
([../PC-14x5-1475/PC-1460-ROM.md](../PC-14x5-1475/PC-1460-ROM.md)).
