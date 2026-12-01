#!/usr/bin/env python3
"""Two-pass Hack Assembler for the Nand to Tetris Capstone Project.

Implements standard Hack assembly translation (16-bit machine code) with:
  - Pass 1: Comment/whitespace stripping and (LABEL) ROM address resolution.
  - Pass 2: A-instruction and C-instruction binary encoding with dynamic RAM
            variable allocation starting at address 16.
  - Personalized Feature (K mod 3 = 53 mod 3 = 2): Emits a warning whenever
            the same label is defined more than once, reporting source lines.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple


PREDEFINED_SYMBOLS: Dict[str, int] = {
    "SP": 0,
    "LCL": 1,
    "ARG": 2,
    "THIS": 3,
    "THAT": 4,
    **{f"R{i}": i for i in range(16)},
    "SCREEN": 16384,
    "KBD": 24576,
}

DEST_TABLE: Dict[Optional[str], str] = {
    None: "000",
    "": "000",
    "M": "001",
    "D": "010",
    "MD": "011",
    "A": "100",
    "AM": "101",
    "AD": "110",
    "AMD": "111",
}

COMP_TABLE: Dict[str, str] = {
    # a = 0 computations (operates on D and A)
    "0": "0101010",
    "1": "0111111",
    "-1": "0111010",
    "D": "0001100",
    "A": "0110000",
    "!D": "0001101",
    "!A": "0110001",
    "-D": "0001111",
    "-A": "0110011",
    "D+1": "0011111",
    "A+1": "0110111",
    "D-1": "0001110",
    "A-1": "0110010",
    "D+A": "0000010",
    "D-A": "0010011",
    "A-D": "0000111",
    "D&A": "0000000",
    "D|A": "0010101",
    # a = 1 computations (operates on D and M)
    "M": "1110000",
    "!M": "1110001",
    "-M": "1110011",
    "M+1": "1110111",
    "M-1": "1110010",
    "D+M": "1000010",
    "D-M": "1010011",
    "M-D": "1000111",
    "D&M": "1000000",
    "D|M": "1010101",
}

JUMP_TABLE: Dict[Optional[str], str] = {
    None: "000",
    "": "000",
    "JGT": "001",
    "JEQ": "010",
    "JGE": "011",
    "JLT": "100",
    "JNE": "101",
    "JLE": "110",
    "JMP": "111",
}

SYMBOL_PATTERN = re.compile(r"^[A-Za-z_.$:][A-Za-z0-9_.$:]*$")
MAX_A_VALUE = 32767
VAR_BASE_ADDRESS = 16


class AssemblerError(ValueError):
    """Raised when Hack assembly syntax or operand validation fails."""

    def __init__(self, message: str, line_number: Optional[int] = None) -> None:
        self.line_number = line_number
        prefix = f"Line {line_number}: " if line_number is not None else ""
        super().__init__(f"{prefix}{message}")


@dataclass
class SourceLine:
    """Represents a cleaned assembly instruction paired with its 1-based line number."""

    line_number: int
    text: str


@dataclass
class AssemblyResult:
    """Holds binary machine code, resolved symbol table, and any diagnostic warnings."""

    machine_code: List[str]
    symbols: Dict[str, int]
    labels: Dict[str, int]
    variables: Dict[str, int]
    warnings: List[str] = field(default_factory=list)


def strip_line(raw_line: str) -> str:
    """Remove comments (//...) and all surrounding/internal whitespace from a line."""
    no_comment = raw_line.split("//", 1)[0]
    return "".join(no_comment.split())


def preprocess(source: str) -> List[SourceLine]:
    """Strip comments/whitespace and return non-empty instructions with 1-based line numbers."""
    cleaned: List[SourceLine] = []
    for idx, raw in enumerate(source.splitlines(), start=1):
        text = strip_line(raw)
        if text:
            cleaned.append(SourceLine(line_number=idx, text=text))
    return cleaned


def validate_symbol(name: str, line_number: int) -> None:
    """Verify that a Hack symbol matches the legal identifier grammar."""
    if not SYMBOL_PATTERN.match(name):
        raise AssemblerError(f"Invalid symbol name '{name}'", line_number)


def first_pass(
    lines: List[SourceLine],
) -> Tuple[List[SourceLine], Dict[str, int], Dict[str, int], List[str]]:
    """Resolve (LABEL) pseudo-commands into ROM addresses without advancing PC.

    Implements personalized feature (K mod 3 = 2): warns when the same label
    is defined more than once, retaining the original ROM address mapping.
    """
    symbol_table: Dict[str, int] = dict(PREDEFINED_SYMBOLS)
    label_lines: Dict[str, int] = {}
    label_addresses: Dict[str, int] = {}
    warnings: List[str] = []
    instructions: List[SourceLine] = []
    rom_address = 0

    for item in lines:
        text = item.text
        if text.startswith("("):
            if not text.endswith(")") or len(text) < 3:
                raise AssemblerError(f"Malformed label declaration '{text}'", item.line_number)
            label = text[1:-1]
            validate_symbol(label, item.line_number)
            if label in label_lines:
                first_line = label_lines[label]
                warnings.append(
                    f"Warning (line {item.line_number}): Duplicate label '{label}' "
                    f"(first defined at line {first_line}, ROM address {label_addresses[label]}); "
                    f"ignoring redefinition."
                )
            elif label in PREDEFINED_SYMBOLS:
                warnings.append(
                    f"Warning (line {item.line_number}): Label '{label}' shadows "
                    f"predefined symbol (address {PREDEFINED_SYMBOLS[label]})."
                )
            else:
                symbol_table[label] = rom_address
                label_lines[label] = item.line_number
                label_addresses[label] = rom_address
        else:
            instructions.append(item)
            rom_address += 1

    return instructions, symbol_table, label_addresses, warnings


def encode_a_instruction(
    operand: str,
    line_number: int,
    symbol_table: Dict[str, int],
    variables: Dict[str, int],
    next_var_addr: int,
) -> Tuple[str, int]:
    """Translate an A-instruction (@value or @symbol) into a 16-bit binary string."""
    if not operand:
        raise AssemblerError("Empty A-instruction operand after '@'", line_number)

    if operand.isdigit():
        value = int(operand)
        if value < 0 or value > MAX_A_VALUE:
            raise AssemblerError(
                f"A-instruction constant '{value}' out of range [0, {MAX_A_VALUE}]",
                line_number,
            )
        return f"0{value:015b}", next_var_addr

    if operand.startswith("-") and operand[1:].isdigit():
        raise AssemblerError(
            f"Negative A-instruction constant '@{operand}' is not allowed",
            line_number,
        )

    validate_symbol(operand, line_number)
    if operand not in symbol_table:
        symbol_table[operand] = next_var_addr
        variables[operand] = next_var_addr
        next_var_addr += 1

    return f"0{symbol_table[operand]:015b}", next_var_addr


def encode_c_instruction(text: str, line_number: int) -> str:
    """Translate a C-instruction ([dest=]comp[;jump]) into a 16-bit binary string."""
    dest: Optional[str] = None
    jump: Optional[str] = None
    remainder = text

    if "=" in remainder:
        dest, remainder = remainder.split("=", 1)
        if not dest:
            raise AssemblerError(f"Missing destination before '=' in '{text}'", line_number)

    if ";" in remainder:
        comp, jump = remainder.split(";", 1)
        if not jump:
            raise AssemblerError(f"Missing jump mnemonic after ';' in '{text}'", line_number)
    else:
        comp = remainder

    if dest not in DEST_TABLE:
        raise AssemblerError(f"Invalid dest mnemonic '{dest}' in '{text}'", line_number)
    if comp not in COMP_TABLE:
        raise AssemblerError(f"Invalid comp mnemonic '{comp}' in '{text}'", line_number)
    if jump not in JUMP_TABLE:
        raise AssemblerError(f"Invalid jump mnemonic '{jump}' in '{text}'", line_number)

    return f"111{COMP_TABLE[comp]}{DEST_TABLE[dest]}{JUMP_TABLE[jump]}"


def second_pass(
    instructions: List[SourceLine],
    symbol_table: Dict[str, int],
) -> Tuple[List[str], Dict[str, int]]:
    """Translate cleaned instructions into 16-bit binary strings."""
    machine_code: List[str] = []
    variables: Dict[str, int] = {}
    next_var_addr = VAR_BASE_ADDRESS

    for item in instructions:
        if item.text.startswith("@"):
            binary, next_var_addr = encode_a_instruction(
                item.text[1:], item.line_number, symbol_table, variables, next_var_addr
            )
        else:
            binary = encode_c_instruction(item.text, item.line_number)
        machine_code.append(binary)

    return machine_code, variables


def assemble(source: str) -> AssemblyResult:
    """Assemble Hack assembly source text using the two-pass algorithm."""
    cleaned = preprocess(source)
    instructions, symbol_table, labels, warnings = first_pass(cleaned)
    machine_code, variables = second_pass(instructions, symbol_table)
    return AssemblyResult(
        machine_code=machine_code,
        symbols=symbol_table,
        labels=labels,
        variables=variables,
        warnings=warnings,
    )


def format_symbols_report(result: AssemblyResult) -> str:
    """Format resolved labels and allocated variables with decimal and hex addresses."""
    lines = ["# Hack Assembler Symbol Table", ""]
    lines.append("## Labels (ROM Addresses)")
    if result.labels:
        for name, addr in sorted(result.labels.items(), key=lambda kv: (kv[1], kv[0])):
            lines.append(f"{name:<24} DEC={addr:<6} HEX=0x{addr:04X}")
    else:
        lines.append("(none)")

    lines.append("")
    lines.append("## Variables (RAM Addresses)")
    if result.variables:
        for name, addr in sorted(result.variables.items(), key=lambda kv: (kv[1], kv[0])):
            lines.append(f"{name:<24} DEC={addr:<6} HEX=0x{addr:04X}")
    else:
        lines.append("(none)")
    return "\n".join(lines) + "\n"


def assemble_file(
    input_path: Path,
    output_path: Optional[Path] = None,
    symbols_path: Optional[Path] = None,
) -> AssemblyResult:
    """Read an .asm file, assemble it, write the .hack file, and print warnings."""
    source = input_path.read_text(encoding="utf-8")
    result = assemble(source)

    for warning in result.warnings:
        print(warning, file=sys.stderr)

    target = output_path or input_path.with_suffix(".hack")
    target.parent.mkdir(parents=True, exist_ok=True)
    content = "\n".join(result.machine_code) + ("\n" if result.machine_code else "")
    target.write_text(content, encoding="utf-8", newline="\n")

    if symbols_path is not None:
        symbols_path.parent.mkdir(parents=True, exist_ok=True)
        symbols_path.write_text(format_symbols_report(result), encoding="utf-8", newline="\n")

    return result


def build_arg_parser() -> argparse.ArgumentParser:
    """Construct CLI argument parser."""
    parser = argparse.ArgumentParser(
        description="Two-pass Hack Assembler with duplicate-label warning detection (K mod 3 = 2)."
    )
    parser.add_argument("input", type=Path, help="Path to input .asm assembly file")
    parser.add_argument(
        "-o", "--output", type=Path, default=None, help="Optional output .hack file path"
    )
    parser.add_argument(
        "--symbols",
        type=Path,
        default=None,
        help="Optional path to export resolved labels and variables",
    )
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """CLI entry point."""
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    try:
        assemble_file(args.input, args.output, args.symbols)
    except (OSError, AssemblerError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
