# Shared interfaces and formats

Interfaces and file formats common to the SC61860 machines.

- Which 11-pin pins carry BUSY and ACK? → `11-Pin-Port.md`
- How does the 15-pin serial port work? → `15-Pin-Serial.md`
- Printers, cassette interfaces, RAM cards → `Peripherals.md`
- How is a bit encoded on tape? → `Tape-Format.md`
- How is a BASIC line stored? Token tables → `BASIC-Program-Format.md` (tables: `data/tokens-*.csv`)

## Documents

<!-- files:begin -->
| File | Family | Status | KB | What it answers |
|---|---|---|---|---|
| [11-Pin-Port.md](11-Pin-Port.md) | all | cited | 27 | The 11-pin peripheral port: pinout, per-model port bits, CE-126P and CE-140F protocols. |
| [15-Pin-Serial.md](15-Pin-Serial.md) | all | cited | 13 | The 15-pin serial interface of the PC-1350/1360/1460/1475 and the CE-130T. |
| [BASIC-Program-Format.md](BASIC-Program-Format.md) | all | ROM-verified | 11 | How a tokenised BASIC program is stored in RAM and on tape, and the token tables. |
| [Peripherals.md](Peripherals.md) | all | cited | 8 | Printers, cassette interfaces, disk drive and RAM cards of the SC61860 family. |
| [Tape-Format.md](Tape-Format.md) | all | cited | 24 | Cassette encoding, headers, checksums and file types of CSAVE, CSAVE M and PRINT#. |
<!-- files:end -->
