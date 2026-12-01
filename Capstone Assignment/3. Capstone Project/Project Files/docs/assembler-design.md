# Part B: Two-Pass Hack Assembler Design

## Overview

[`assembler.py`](../part-b-assembler/assembler.py) translates symbolic Hack assembly (`.asm`) into 16-bit binary machine code (`.hack`) using a deterministic two-pass pipeline.

**Personalized Feature ($K = 53$, $K \bmod 3 = 2$):**  
Emits a clear diagnostic warning to `stderr` (and records it in `AssemblyResult.warnings`) whenever the same `(LABEL)` is defined more than once, reporting both the duplicate line number and the original definition line/address.

---

## Translation Pipeline

### Stage 1: Preprocessing (`preprocess`)
- Iterates through input lines with 1-based line tracking (`SourceLine(line_number, text)`).
- Strips `//` inline or full-line comments and all whitespace (`strip_line`).
- Discards blank lines while preserving original source line numbers for diagnostics.

### Stage 2: First Pass — Symbol Resolution (`first_pass`)
- Initializes `symbol_table` with the 23 predefined Hack symbols:
  - Virtual registers: `R0`–`R15` (`0`–`15`)
  - Segment pointers: `SP=0`, `LCL=1`, `ARG=2`, `THIS=3`, `THAT=4`
  - I/O base addresses: `SCREEN=16384` (`0x4000`), `KBD=24576` (`0x6000`)
- Scans cleaned lines while maintaining `rom_address` (starting at `0`):
  - `(LABEL)` pseudo-commands are validated against `[A-Za-z_.$:][A-Za-z0-9_.$:]*` and mapped to the current `rom_address` **without incrementing** `rom_address`.
  - **Duplicate Label Detection ($K \bmod 3 = 2$):** If `label` already exists in `label_lines`, a warning is appended detailing the current line, original line, and ROM address; the original ROM mapping is preserved so earlier jumps remain consistent.
  - All A- and C-instructions increment `rom_address` by `1` and pass to Stage 3.

### Stage 3: Second Pass — Binary Encoding (`second_pass`)
- **A-Instructions (`@value`):**
  - Decimal constants are checked for range `0 <= value <= 32767` and encoded as `0` + 15-bit binary.
  - Symbols not found in `symbol_table` are dynamically allocated as RAM variables starting at address `16` (`VAR_BASE_ADDRESS = 16`).
- **C-Instructions (`[dest=]comp[;jump]`):**
  - Splits optional `dest=` and `;jump` fields and translates against `DEST_TABLE`, `COMP_TABLE` (all 28 `a=0` and `a=1` ALU operations), and `JUMP_TABLE`.
  - Produces `111` + 7-bit `comp` + 3-bit `dest` + 3-bit `jump` = 16 bits.
- Any malformed syntax or invalid mnemonic raises `AssemblerError` annotated with the exact 1-based source line number.

---

## Verification Summary

- **Unit Tests:** `tests/test_assembler.py` runs 12 test cases covering preprocessing, predefined symbols, forward labels, dynamic variables, all C-instruction fields, boundary A-constants, duplicate-label warnings (API & CLI `stderr`), and line-numbered syntax errors.
- **Official Benchmark Equivalence:** Compared bit-for-bit against the official `Assembler.bat` on `Add.asm` (6 instructions), `Max.asm` (16 instructions), `Rect.asm` (25 instructions), and `Pong.asm` (27,483 instructions) — achieving 100% identical binary output across all four programs.
