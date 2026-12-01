# Attribution & Academic Integrity Statement

**Student:** Ishan Rawat  
**Roll Number:** 2501010153

## Course & Textbook Attribution

- **Nand to Tetris / *The Elements of Computing Systems*** by Noam Nisan and Shimon Schocken (MIT Press):
  - Hack hardware platform specification, ALU/Register/Memory/CPU chip interfaces, and Hack machine language instruction set.
  - Official simulator tools (`HardwareSimulator`, `CPUEmulator`, `Assembler`) used locally for verification and benchmarking (excluded from version control via `.gitignore`).
  - Official Project 05 HDL test scripts (`CPU.tst`, `Memory.tst`, `Computer-Add.tst`, `Computer-Max.tst`, `Computer-Rect.tst` and their `.cmp`/`.hack` fixtures) and Project 06 assembly benchmarks (`Add.asm`, `Max.asm`, `Rect.asm`, `Pong.asm`).

## Original Capstone Contributions

All solution artifacts listed below were authored and verified specifically for this capstone submission:

- [`part-a-computer/CPU.hdl`](../part-a-computer/CPU.hdl), [`Memory.hdl`](../part-a-computer/Memory.hdl), [`Computer.hdl`](../part-a-computer/Computer.hdl), and automated adaptation [`Memory-NonInteractive.tst`](../part-a-computer/tests/Memory-NonInteractive.tst).
- [`part-b-assembler/assembler.py`](../part-b-assembler/assembler.py) (including personalized duplicate-label warning detection for $K \bmod 3 = 2$) and unit test suite [`tests/test_assembler.py`](../part-b-assembler/tests/test_assembler.py).
- [`part-c-box/Box.asm`](../part-c-box/Box.asm) (personalized for $K = 53$: row `53`, height `20`, width `32` px), [`BoxTest.tst`](../part-c-box/BoxTest.tst), [`BoxTest.cmp`](../part-c-box/BoxTest.cmp), and generated `CPUEmulator` verification screenshots.
- Technical documentation, viva guide, and [`academic_report.md`](../../academic_report.md).
