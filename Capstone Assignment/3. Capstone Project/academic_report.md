# Nand to Tetris Capstone Project — Academic Report

**Student Name:** Ishan Rawat  
**University Roll Number:** 2501010153  
**Personal Parameter ($K$):** `53` (last two digits of roll number `2501010153`)

---

## 1. Personal Parameter Derivation

| Parameter | Derivation Formula | Resolved Value |
| :--- | :--- | :--- |
| Personal Number ($K$) | Last two digits of `2501010153` | `53` |
| Personalized Assembler Feature | $K \bmod 3 = 53 \bmod 3$ | `2` — Emit warning when the same label is defined more than once |
| Box Starting Row | $K$ | Row `53` (`RAM[18080]` / `0x46A0`, since $16384 + 32 \times 53 = 18080$) |
| Box Height | Fixed | `20` screen rows (rows `53`–`72`, ending row base `18688` / `0x4900`) |
| Box Width | $16 \times ((53 \bmod 4) + 1) = 16 \times 2$ | `32` pixels (`2` left-aligned 16-bit words per row: offsets `+0`, `+1`) |

---

## 2. Architectural Summaries

### Part A — Hack Computer Hardware Architecture (HDL)
- **[`Memory.hdl`](Project%20Files/part-a-computer/Memory.hdl):** Implements the 32K Hack memory map across a 15-bit address bus using `DMux4Way` and `Mux4Way16` keyed on `address[13..14]`, routing `0x0000`–`0x3FFF` to `RAM16K`, `0x4000`–`0x5FFF` to `Screen`, and `0x6000` to `Keyboard`.
- **[`CPU.hdl`](Project%20Files/part-a-computer/CPU.hdl):** Implements the full 16-bit Hack CPU integrating `ARegister`, `DRegister`, `ALU`, and `PC`. Distinguishes A-instructions (`instruction[15] == 0`) from C-instructions (`instruction[15] == 1`), gates register/memory write signals (`loadD`, `writeM`) and branch conditions (`j1..j3` vs `ng`, `zr`, `pos = Not(Or(zr, ng))`) with `instruction[15]`, and supports synchronous `reset` priority in `PC`.
- **[`Computer.hdl`](Project%20Files/part-a-computer/Computer.hdl):** Integrates `ROM32K`, `CPU`, and `Memory` into the top-level stored-program architecture.

### Part B — Two-Pass Python Assembler
- **[`assembler.py`](Project%20Files/part-b-assembler/assembler.py):** Implements a modular two-pass translator:
  1. **Preprocessing:** Strips `//` comments and whitespace while retaining 1-based source line numbers.
  2. **Pass 1 (Symbol Resolution):** Maps predefined symbols (`SP`, `LCL`, `ARG`, `THIS`, `THAT`, `R0`–`R15`, `SCREEN`, `KBD`) and resolves `(LABEL)` pseudo-commands without advancing the ROM instruction counter. Implements the personalized $K \bmod 3 = 2$ check, emitting a warning with original and duplicate line numbers if a label is redefined.
  3. **Pass 2 (Translation):** Encodes `@value` A-instructions (validating range `[0, 32767]` and allocating variables sequentially from `RAM[16]`) and `[dest=]comp[;jump]` C-instructions into exact 16-bit binary strings.

### Part C — Interactive Keyboard Rectangle (`Box.asm`)
- **[`Box.asm`](Project%20Files/part-c-box/Box.asm):** Continuously polls `KBD` (`RAM[24576]`). When `KBD != 0`, it sets `color = -1` (`0xFFFF`); when `KBD == 0`, it sets `color = 0` (`0x0000`). It then loops over `20` rows starting at `18080`, writing `color` to `RAM[addr]` and `RAM[addr + 1]` and stepping `addr` by `+32` words per scanline.
- Assembled exclusively with [`assembler.py`](Project%20Files/part-b-assembler/assembler.py) into [`Box.hack`](Project%20Files/part-c-box/Box.hack) (`38` instructions) and [`symbols.txt`](Project%20Files/part-c-box/symbols.txt).

---

## 3. Verification Evidence

### Part A — Hardware Simulator Results

| Test Script | Scope Verified | Outcome | Output File |
| :--- | :--- | :--- | :--- |
| `CPU.tst` | A/C decoding, ALU ops, `DRegister`, jumps, `reset` | `End of script - Comparison ended successfully` | [`CPU.result.txt`](Project%20Files/part-a-computer/results/CPU.result.txt) |
| `Computer-Add.tst` | `Add.hack` execution & `reset` cycle | `End of script - Comparison ended successfully` | [`Computer-Add.result.txt`](Project%20Files/part-a-computer/results/Computer-Add.result.txt) |
| `Computer-Max.tst` | `Max.hack` branching & `reset` cycle | `End of script - Comparison ended successfully` | [`Computer-Max.result.txt`](Project%20Files/part-a-computer/results/Computer-Max.result.txt) |
| `Computer-Rect.tst` | `Rect.hack` screen drawing loop | `End of script - Comparison ended successfully` | [`Computer-Rect.result.txt`](Project%20Files/part-a-computer/results/Computer-Rect.result.txt) |
| `Memory-NonInteractive.tst` | `RAM16K`, `Screen`, isolation, address bits, idle `Keyboard` | `End of script - Comparison ended successfully` | [`Memory-NonInteractive.result.txt`](Project%20Files/part-a-computer/results/Memory-NonInteractive.result.txt) |

> **Note on `Memory.tst`:** The official `Memory.tst` pauses indefinitely in headless CLI mode at `while out <> 75` and `while out <> 89` because those two steps wait for physical key holds in the GUI. All RAM16K assertions (rows 1–35 of `Memory.cmp`) and all Screen assertions (rows 37–53) were verified in headless mode via `Memory-NonInteractive.tst`, while active non-zero `KBD` reading was verified end-to-end in `CPUEmulator` via `BoxTest.tst`.

### Part B — Assembler Unit Tests & Official Benchmark Equivalence

| Benchmark / Suite | Metric | Result | Artifact |
| :--- | :--- | :--- | :--- |
| `tests/test_assembler.py` | `12` unit tests (including duplicate label warning) | `Ran 12 tests in 2.149s - OK` | [`test_assembler.py`](Project%20Files/part-b-assembler/tests/test_assembler.py) |
| `Add.asm` vs `Assembler.bat` | `6` instructions | `100%` bit-for-bit match | [`Add.hack`](Project%20Files/part-b-assembler/output/Add.hack) |
| `Max.asm` vs `Assembler.bat` | `16` instructions | `100%` bit-for-bit match | [`Max.hack`](Project%20Files/part-b-assembler/output/Max.hack) |
| `Rect.asm` vs `Assembler.bat` | `25` instructions | `100%` bit-for-bit match | [`Rect.hack`](Project%20Files/part-b-assembler/output/Rect.hack) |
| `Pong.asm` vs `Assembler.bat` | `27,483` instructions | `100%` bit-for-bit match | [`Pong.hack`](Project%20Files/part-b-assembler/output/Pong.hack) |

### Part C — `Box.hack` CPUEmulator Verification & Memory Snapshots

- **`BoxTest.tst` (`CPUEmulator`):** Passed with `End of script - Comparison ended successfully` across Idle (`KBD = 0`), Active Keypress (`KBD = 65`), and Key Release (`KBD = 0`) phases (`1000` cycles each) — recorded in [`Box.out`](Project%20Files/part-c-box/Box.out).
- **Exhaustive 96-Word Boundary Check:** Verified all words across rows `51..74` and column words `+0..+3` in `CPUEmulator`: every word in rows `53..72` (`+0`, `+1`) equaled `-1` during `KBD = 65` and `0` when `KBD = 0`, while row `52` (`RAM[18048..18049]`), row `73` (`RAM[18720..18721]`), and adjacent words `+2..+3` (`RAM[18082]`, `RAM[18370]`, `RAM[18690]`) remained strictly `0`.
- **Visual Captures:**
  - Idle / Cleared State: [`box-idle-white.png`](Project%20Files/screenshots/box-idle-white.png)
  - Active Keypress State: [`box-active-black.png`](Project%20Files/screenshots/box-active-black.png)
  - Boundary Memory Inspection: [`box-boundary-zoom.png`](Project%20Files/screenshots/box-boundary-zoom.png)

---

## 4. Engineering Reflection

Two genuine technical bugs surfaced during development and were caught directly by the verification tooling. First, when writing the scanline stride increment in `Box.asm`, I initially wrote `M=M+D` to add `32` to `addr`; running our custom `assembler.py` immediately rejected line 61 with `Invalid comp mnemonic 'M+D'` because the Hack ALU encodes `x + y` asymmetrically with `D` as the left operand (`D+M`), not `M+D`. Changing the instruction to `M=D+M` resolved the assembly error. Second, during initial `CPUEmulator` testing of `BoxTest.tst` with `600` cycles per phase, `RAM[18080]` and `RAM[18368]` turned `-1` on keypress while the final row `RAM[18688]` remained `0`: because the previous idle pass stopped mid-`ROW_LOOP`, the CPU had to finish the remaining white iterations before re-polling `KBD` and starting the black pass (~`415` cycles per full pass). Expanding the phase budget to `1000` cycles (`> 2` full passes) guaranteed full convergence regardless of loop alignment.
