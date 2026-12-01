# Viva Preparation Guide

**Student:** Ishan Rawat | **Roll Number:** 2501010153 | **Personal Number ($K$):** 53

---

## 1. Five-Minute Presentation Script (Vertical Computing Stack)

1. **Introduction & Personalization (0:45):**  
   "Good morning. My Nand to Tetris capstone builds the complete vertical stack from hardware gates to an interactive machine-language program. From my roll number `2501010153`, my personal parameter is $K = 53$. This determines my assembler extension ($53 \bmod 3 = 2$: duplicate label definition warnings) and my screen box geometry (starting at row `53`, address `18080`, `20` rows high, and $16 \times ((53 \bmod 4) + 1) = 32$ pixels wide)."

2. **Part A — Hack Hardware Architecture (1:30):**  
   "At the hardware layer, [`Memory.hdl`](../part-a-computer/Memory.hdl) decodes a 15-bit address using `address[13..14]` into `RAM16K` (`0x0000`–`0x3FFF`), `Screen` (`0x4000`–`0x5FFF`), and `Keyboard` (`0x6000`). [`CPU.hdl`](../part-a-computer/CPU.hdl) decodes `instruction[15]`: `0` loads the 15-bit constant into `ARegister`, while `1` drives the `ALU` using `D` and either `A` or `inM` (`a = instruction[12]`), routes results to `A`/`D`/`M` via `d1..d3`, and evaluates `j1..j3` against `zr`, `ng`, and `pos = Not(Or(zr, ng))` to control `PC` jumps. [`Computer.hdl`](../part-a-computer/Computer.hdl) connects `ROM32K`, `CPU`, and `Memory`. All automated Hardware Simulator tests—`CPU.tst`, `Computer-Add.tst`, `Computer-Max.tst`, `Computer-Rect.tst`, and `Memory-NonInteractive.tst`—passed with `End of script - Comparison ended successfully`."

3. **Part B — Two-Pass Assembler (1:30):**  
   "Next, [`assembler.py`](../part-b-assembler/assembler.py) translates `.asm` programs to 16-bit `.hack` machine code in two passes. Pass 1 strips comments and whitespace while tracking 1-based line numbers and records `(LABEL)` ROM addresses without advancing the PC. For $K \bmod 3 = 2$, if a label is redefined, the assembler emits a diagnostic warning with both source lines and keeps the original mapping. Pass 2 resolves numeric A-instructions, allocates new variables from `RAM[16]` upward, and encodes C-instructions. All 12 unit tests pass, and `Add.asm`, `Max.asm`, `Rect.asm`, and `Pong.asm` (27,483 instructions) match the official `Assembler.bat` output bit-for-bit."

4. **Part C — Interactive Box Program & Conclusion (1:15):**  
   "Finally, [`Box.asm`](../part-c-box/Box.asm) polls `KBD` (`RAM[24576]`), sets `color = -1` when a key is pressed or `0` when released, and paints `20` rows starting at `18080` across two consecutive 16-bit words per scanline (`+0`, `+1`), advancing by `+32` words per row. Assembled exclusively with `assembler.py`, `Box.hack` passes `BoxTest.tst` and an exhaustive 96-word boundary check in `CPUEmulator`, proving exact pixel rendering with zero adjacent memory corruption."

---

## 2. Anticipated Examiner Questions & Answers

**Q1: How does `CPU.hdl` distinguish an A-instruction from a C-instruction, and why is `instruction[15]` gated into `loadD`, `writeM`, and `pcLoad`?**  
`instruction[15]` is the opcode bit (`0` = A-instruction, `1` = C-instruction). During an A-instruction, bits `0..14` represent a 15-bit literal value, not control bits. Without gating `loadD`, `writeM`, and `jumpCond` with `And(instruction[15], ...)`, a literal address whose lower bits happen to have `d2=1`, `d3=1`, or `j1..j3 != 0` would accidentally overwrite `D`, write to `RAM`, or trigger a spurious jump.

**Q2: Why does the Hack assembler require two passes instead of one?**  
Assembly programs routinely contain forward jump references—such as `@SET_WHITE` or `@END` appearing before `(SET_WHITE)` or `(END)` is declared. Pass 1 resolves all `(LABEL)` ROM addresses first so Pass 2 already knows every label address before allocating variables starting at `RAM[16]`.

**Q3: How is the starting screen address `18080` derived, and why does `Box.asm` step by `32`?**  
The Hack display is `512 x 256` pixels, mapped from `SCREEN = 16384` (`0x4000`). Since each memory word stores `16` horizontal pixels, each scanline spans `512 / 16 = 32` consecutive 16-bit words. Row $K = 53$ therefore begins at `16384 + (32 * 53) = 18080` (`0x46A0`), and moving one pixel row downward requires adding `32` to `addr`.

**Q4: Why did `M=M+D` fail assembly while `M=D+M` succeeded?**  
The Hack ALU (`COMP_TABLE`) is asymmetric in mnemonic naming: the `x` input is hardwired to `D` and the `y` input is muxed between `A` and `M`. Consequently, `D+M` (`1000010`) is valid, whereas `M+D` is not a valid Hack mnemonic.

**Q5: How do you handle duplicate label definitions in `assembler.py` ($K \bmod 3 = 2$)?**  
In `first_pass`, `label_lines` tracks the 1-based line number of every `(LABEL)` definition. If a label name reappears, `first_pass` appends a warning naming the duplicate line, original line, and original ROM address, prints it to `stderr` in CLI mode, and retains the first definition.

**Q6: Why does `BoxTest.tst` run `1000` cycles per phase instead of `500`?**  
One complete 20-row pass takes roughly `415` instructions. If a simulation phase starts mid-loop during a previous white pass, the CPU finishes the remaining white rows before polling `KBD` again and starting the black pass—requiring up to ~`830` cycles in the worst case. Using `1000` cycles guarantees full convergence across all 20 rows.

---

## 3. Live Code Modification Walkthroughs

### Modification A: Shift the Box Down by 10 Rows (Start at Row 63)
- Recalculate start address: `16384 + (32 * 63) = 16384 + 2016 = 18400`.
- In `Box.asm` (`DRAW_INIT`), change `@18080` to `@18400`.
- Re-assemble with `python part-b-assembler/assembler.py part-c-box/Box.asm -o part-c-box/Box.hack`.

### Modification B: Change Box Height from 20 Rows to 30 Rows
- In `Box.asm` (`DRAW_INIT`), change `@20` to `@30`.
- Ending row moves from `72` (`18688`) to `82` (`16384 + 32 * 82 = 19008`).

### Modification C: Expand Width from 32 Pixels (2 Words) to 48 Pixels (3 Words)
- Inside `ROW_LOOP` of `Box.asm`, after writing `RAM[addr]` (`+0`) and `RAM[addr + 1]` (`+1`), add a third write for offset `+2`:
  ```asm
  @addr
  D=M
  @2
  A=D+A
  D=M         // Note: load color first before overwriting D!
  ```
  Careful register order:
  ```asm
  @2
  D=A
  @addr
  D=D+M       // D = addr + 2
  @tmp
  M=D
  @color
  D=M
  @tmp
  A=M
  M=D
  ```
- Re-assemble and update `BoxTest.tst` to verify word `+2` is `-1` and word `+3` remains `0`.
