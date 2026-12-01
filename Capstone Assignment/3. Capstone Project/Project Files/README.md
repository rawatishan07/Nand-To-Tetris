# Nand to Tetris Capstone Project Files

**Student:** Ishan Rawat  
**Roll Number:** 2501010153  
**Personal Number ($K$):** 53

## Directory Guide

- [`part-a-computer/`](part-a-computer/) — Hack HDL implementation (`CPU.hdl`, `Memory.hdl`, `Computer.hdl`), test scripts (`tests/`), and verified Hardware Simulator outputs (`results/`).
- [`part-b-assembler/`](part-b-assembler/) — Modular two-pass Python Hack assembler (`assembler.py`), unit test suite (`tests/test_assembler.py`), benchmark `.asm` programs (`test_programs/`), and `.hack` outputs (`output/`).
- [`part-c-box/`](part-c-box/) — Interactive keyboard rectangle program (`Box.asm`), custom-assembled binary (`Box.hack`), automated `CPUEmulator` script (`BoxTest.tst`, `BoxTest.cmp`, `Box.out`), and resolved symbol map (`symbols.txt`).
- [`screenshots/`](screenshots/) — `CPUEmulator` screen state captures (`box-idle-white.png`, `box-active-black.png`, `box-boundary-zoom.png`).
- [`docs/`](docs/) — Technical design specifications, viva preparation guide, and attributions.

## Reproducibility Commands

### Part B — Assembler Unit Tests & Benchmark Assembly

```bash
python -m unittest discover -s part-b-assembler/tests -v
python part-b-assembler/assembler.py part-b-assembler/test_programs/Pong.asm -o part-b-assembler/output/Pong.hack
```

### Part C — Assemble `Box.asm` & Run `CPUEmulator`

```bash
python part-b-assembler/assembler.py part-c-box/Box.asm -o part-c-box/Box.hack --symbols part-c-box/symbols.txt
CPUEmulator part-c-box/BoxTest.tst
```
