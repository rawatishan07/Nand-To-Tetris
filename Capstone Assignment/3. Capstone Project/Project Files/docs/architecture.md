# Part A: Hack Computer Hardware Architecture

## Overview

Part A implements the complete 16-bit Hack computer hardware platform in Hardware Description Language (HDL), composing memory-mapped I/O, instruction decoding, arithmetic/logic execution, branching, and program fetch into three hierarchical chips:

1. [`Memory.hdl`](../part-a-computer/Memory.hdl)
2. [`CPU.hdl`](../part-a-computer/CPU.hdl)
3. [`Computer.hdl`](../part-a-computer/Computer.hdl)

---

## 1. Memory Map (`Memory.hdl`)

The Hack data memory exposes a 15-bit address space (`address[0..14]`) spanning `0x0000` to `0x6000`:

| Address Range (Hex) | Address Range (Dec) | Upper Bits `address[13..14]` | Target Chip | Capacity |
| :--- | :--- | :--- | :--- | :--- |
| `0x0000`–`0x3FFF` | `0`–`16383` | `00` or `01` | `RAM16K` | 16,384 × 16-bit words |
| `0x4000`–`0x5FFF` | `16384`–`24575` | `10` | `Screen` | 8,192 × 16-bit words (512×256 px) |
| `0x6000` | `24576` | `11` | `Keyboard` | 1 × 16-bit read-only register |

### Decoding Logic

- `DMux4Way(in=load, sel=address[13..14], ...)` routes the write-enable `load` signal strictly to `RAM16K` (when `address[14] == 0`, combining outputs `a` and `b` via `Or`) or `Screen` (when `address[13..14] == 10`). Writes to `Keyboard` (`11`) are ignored.
- `Mux4Way16(..., sel=address[13..14], out=out)` selects the combinational read output from `ramOut`, `screenOut`, or `kbdOut`.

---

## 2. Central Processing Unit (`CPU.hdl`)

`CPU` executes one 16-bit instruction per clock cycle using two registers (`ARegister`, `DRegister`), an `ALU`, and a `PC`:

### Instruction Decoding

- **A-Instruction (`instruction[15] == 0`)**:
  - `Mux16` selects `instruction[0..15]` as the input to `ARegister`.
  - `loadA` is asserted (`isAInst = Not(instruction[15])`), loading the 15-bit address/constant into `A`.
  - `loadD`, `writeM`, and `pcLoad` remain `0` (gated by `instruction[15]`), so `PC` increments normally.
- **C-Instruction (`instruction[15] == 1`)**:
  - Bit layout: `1 1 1 a c1 c2 c3 c4 c5 c6 d1 d2 d3 j1 j2 j3`.
  - `aluY` is selected by `a = instruction[12]`: `0` -> `ARegister` output, `1` -> `inM`.
  - `ALU` computes `outM` from `x = DRegister` and `y = aluY` using control bits `instruction[11..6]`, producing status flags `zr` (`out == 0`) and `ng` (`out < 0`).
  - Destination bits `instruction[5..3]` (`d1, d2, d3`) update `ARegister`, `DRegister`, and `writeM` respectively.

### Branch Control & Program Counter

- Positivity flag is derived combinationally as `pos = Not(Or(zr, ng))`.
- Jump condition flags are evaluated as:
  - `jumpLt = And(instruction[2], ng)` (`j1`)
  - `jumpEq = And(instruction[1], zr)` (`j2`)
  - `jumpGt = And(instruction[0], pos)` (`j3`)
- If any enabled jump condition holds during a C-instruction (`And(instruction[15], jumpCond)`), `PC` loads `ARegister` (`addressM`).
- `reset == 1` overrides `load` and `inc` inside `PC`, forcing `pc = 0` on the next clock tick.

---

## 3. Top-Level Integration (`Computer.hdl`)

```text
  +---------+  instruction[16]  +---------+  outM[16], writeM, addrM[15]  +----------+
  | ROM32K  | ----------------> |   CPU   | ----------------------------> |  Memory  |
  | (32K)   | <---------------- |         | <---------------------------- | (RAM+IO) |
  +---------+      pc[15]       +---------+           inM[16]             +----------+
                                     ^
                                     | reset
```

`Computer.hdl` wires `ROM32K`, `CPU`, and `Memory` into a closed fetch–decode–execute loop synchronized by the system clock and `reset` input.
