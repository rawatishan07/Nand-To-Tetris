"""Comprehensive unit tests for the two-pass Hack Assembler."""

import io
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from assembler import (  # noqa: E402
    AssemblerError,
    assemble,
    assemble_file,
    main,
    preprocess,
)


class TestPreprocess(unittest.TestCase):
    """Tests comment stripping, whitespace removal, and line number tracking."""

    def test_strips_comments_whitespace_and_tracks_lines(self) -> None:
        source = (
            "// Header comment\n"
            "\n"
            "   @2   // load constant\n"
            "   D = A \n"
            "  // trailing comment\n"
            "   (LOOP)  \n"
            "   0;JMP\n"
        )
        lines = preprocess(source)
        self.assertEqual([(l.line_number, l.text) for l in lines], [
            (3, "@2"),
            (4, "D=A"),
            (6, "(LOOP)"),
            (7, "0;JMP"),
        ])


class TestEncodingAndSymbols(unittest.TestCase):
    """Tests A-instruction, C-instruction, predefined symbol, and variable encoding."""

    def test_predefined_symbols(self) -> None:
        source = "@SP\n@LCL\n@ARG\n@THIS\n@THAT\n@R0\n@R15\n@SCREEN\n@KBD\n"
        res = assemble(source)
        expected = [
            "0000000000000000",  # SP=0
            "0000000000000001",  # LCL=1
            "0000000000000010",  # ARG=2
            "0000000000000011",  # THIS=3
            "0000000000000100",  # THAT=4
            "0000000000000000",  # R0=0
            "0000000000001111",  # R15=15
            "0100000000000000",  # SCREEN=16384
            "0110000000000000",  # KBD=24576
        ]
        self.assertEqual(res.machine_code, expected)

    def test_forward_labels_and_dynamic_variables(self) -> None:
        source = (
            "@END\n"
            "0;JMP\n"
            "@counter\n"
            "M=1\n"
            "@ptr\n"
            "M=0\n"
            "@counter\n"
            "D=M\n"
            "(END)\n"
            "@END\n"
            "0;JMP\n"
        )
        res = assemble(source)
        self.assertEqual(res.labels["END"], 8)
        self.assertEqual(res.variables, {"counter": 16, "ptr": 17})
        self.assertEqual(res.machine_code[0], f"0{8:015b}")
        self.assertEqual(res.machine_code[2], f"0{16:015b}")
        self.assertEqual(res.machine_code[4], f"0{17:015b}")
        self.assertEqual(res.machine_code[6], f"0{16:015b}")

    def test_c_instructions_all_fields(self) -> None:
        source = (
            "0;JMP\n"
            "D=M\n"
            "MD=D+1\n"
            "AMD=D-M;JGE\n"
            "A=A-1;JNE\n"
            "D&M;JLE\n"
        )
        res = assemble(source)
        self.assertEqual(res.machine_code, [
            "1110101010000111",  # 0;JMP
            "1111110000010000",  # D=M
            "1110011111011000",  # MD=D+1
            "1111010011111011",  # AMD=D-M;JGE
            "1110110010100101",  # A=A-1;JNE
            "1111000000000110",  # D&M;JLE
        ])

    def test_boundary_a_instruction_values(self) -> None:
        res = assemble("@0\n@32767\n")
        self.assertEqual(res.machine_code, ["0000000000000000", "0111111111111111"])


class TestPersonalizedDuplicateLabelWarning(unittest.TestCase):
    """Tests K mod 3 = 2 feature: warning on duplicate label definitions."""

    def test_duplicate_label_emits_warning_and_keeps_original_address(self) -> None:
        source = (
            "@1\n"
            "(LOOP)\n"
            "D=A\n"
            "(LOOP)\n"
            "@LOOP\n"
            "0;JMP\n"
        )
        res = assemble(source)
        self.assertEqual(len(res.warnings), 1)
        self.assertIn("Duplicate label 'LOOP'", res.warnings[0])
        self.assertIn("line 4", res.warnings[0])
        self.assertIn("line 2", res.warnings[0])
        # First (LOOP) is at ROM address 1; second redefinition is ignored
        self.assertEqual(res.labels["LOOP"], 1)
        self.assertEqual(res.machine_code[2], f"0{1:015b}")

    def test_cli_prints_duplicate_warning_to_stderr(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            asm = tmp / "dup.asm"
            out = tmp / "dup.hack"
            asm.write_text("(START)\n@0\n(START)\n0;JMP\n", encoding="utf-8")

            stderr_buf = io.StringIO()
            with redirect_stderr(stderr_buf):
                rc = main([str(asm), "-o", str(out)])

            self.assertEqual(rc, 0)
            self.assertIn("Duplicate label 'START'", stderr_buf.getvalue())
            self.assertTrue(out.exists())


class TestErrorHandling(unittest.TestCase):
    """Tests error detection with original line numbers."""

    def test_out_of_range_constant_raises(self) -> None:
        with self.assertRaises(AssemblerError) as ctx:
            assemble("@1\n@32768\n")
        self.assertEqual(ctx.exception.line_number, 2)

    def test_negative_constant_raises(self) -> None:
        with self.assertRaises(AssemblerError) as ctx:
            assemble("@-5\n")
        self.assertEqual(ctx.exception.line_number, 1)

    def test_invalid_c_mnemonic_raises(self) -> None:
        with self.assertRaises(AssemblerError) as ctx:
            assemble("D=D+2\n")
        self.assertEqual(ctx.exception.line_number, 1)

    def test_malformed_label_raises(self) -> None:
        with self.assertRaises(AssemblerError) as ctx:
            assemble("(BROKEN\n")
        self.assertEqual(ctx.exception.line_number, 1)


class TestOfficialBenchmarks(unittest.TestCase):
    """Sanity tests on bundled benchmark programs."""

    def test_assemble_bundled_programs(self) -> None:
        programs_dir = Path(__file__).resolve().parent.parent / "test_programs"
        for name in ("Add", "Max", "Rect", "Pong"):
            asm_path = programs_dir / f"{name}.asm"
            with tempfile.TemporaryDirectory() as tmpdir:
                out_path = Path(tmpdir) / f"{name}.hack"
                res = assemble_file(asm_path, out_path)
                self.assertEqual(res.warnings, [], f"Unexpected warnings in {name}.asm")
                self.assertGreater(len(res.machine_code), 0)
                for line in out_path.read_text(encoding="utf-8").splitlines():
                    self.assertEqual(len(line), 16)
                    self.assertTrue(set(line).issubset({"0", "1"}))


if __name__ == "__main__":
    unittest.main()
