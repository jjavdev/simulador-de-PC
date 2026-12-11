import unittest
from pathlib import Path

from simulacion_pc.assembler import Assembler, AssemblerError


ROOT = Path(__file__).resolve().parents[1]


class TestAssembler(unittest.TestCase):
    def setUp(self):
        self.asm = Assembler()

    def test_program_1_symbols(self):
        result = self.asm.assemble_file(ROOT / "programs" / "multiplicacion.asm")
        self.assertEqual(result.size, 24)
        self.assertEqual(result.symbols["UNO"], 20)
        self.assertEqual(result.symbols["RES"], 21)
        self.assertEqual(result.symbols["A"], 22)
        self.assertEqual(result.symbols["B"], 23)

    def test_comments_and_hex(self):
        result = self.asm.assemble(
            """
            ; comentario
            LDI 0x10   ; inmediato
            HLT
            """
        )
        self.assertEqual(result.words[0], 0x2010)
        self.assertEqual(result.words[1], 0xF000)
        self.assertEqual(result.size, 2)

    def test_forward_label(self):
        result = self.asm.assemble(
            """
            JMP FIN
            NOP
            FIN: HLT
            """
        )
        self.assertEqual(result.words[0], 0x7002)
        self.assertEqual(result.words[2], 0xF000)

    def test_data_word(self):
        result = self.asm.assemble("VALOR: 0xABCD")
        self.assertEqual(result.words[0], 0xABCD)
        self.assertEqual(result.size, 1)

    def test_missing_operand(self):
        with self.assertRaises(AssemblerError) as ctx:
            self.asm.assemble("LDA")
        self.assertEqual(ctx.exception.line, 1)

    def test_duplicate_label(self):
        with self.assertRaises(AssemblerError) as ctx:
            self.asm.assemble("A: NOP\nA: HLT")
        self.assertIn("duplicada", str(ctx.exception))

    def test_unknown_instruction(self):
        with self.assertRaises(AssemblerError) as ctx:
            self.asm.assemble("MUL 3")
        self.assertIn("desconocida", str(ctx.exception))

    def test_operand_out_of_range(self):
        with self.assertRaises(AssemblerError):
            self.asm.assemble("LDA 300")

    def test_program_too_large(self):
        with self.assertRaises(AssemblerError):
            self.asm.assemble("NOP\n" * 300)


if __name__ == "__main__":
    unittest.main()
