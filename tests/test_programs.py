import unittest
from pathlib import Path

from simulacion_pc.assembler import Assembler
from simulacion_pc.cpu import CPU


ROOT = Path(__file__).resolve().parents[1]


def run_program(name: str, inputs: list[int]):
    assembler = Assembler()
    result = assembler.assemble_file(ROOT / "programs" / name)
    cpu = CPU()
    cpu.load_program(result.words, result.meta)
    cpu.push_inputs(inputs)
    cpu.run_until_halt()
    return cpu


class TestInstructions(unittest.TestCase):
    def test_ldi_sta_lda_add_out(self):
        assembler = Assembler()
        result = assembler.assemble(
            """
            LDI 5
            STA 0x10
            LDA 0x10
            ADD 0x10
            OUT
            HLT
            """
        )
        cpu = CPU()
        cpu.load_program(result.words, result.meta)
        cpu.run_until_halt()
        self.assertTrue(cpu.halted)
        self.assertEqual(cpu.memory.read(0x10), 5)
        self.assertEqual(cpu.regs.ac, 10)
        self.assertEqual(cpu.io.outputs, [10])

    def test_conditional_jump_not_taken(self):
        assembler = Assembler()
        result = assembler.assemble(
            """
            LDI 1
            JZ FIN
            LDI 7
            OUT
            FIN: HLT
            """
        )
        cpu = CPU()
        cpu.load_program(result.words, result.meta)
        cpu.run_until_halt()
        self.assertEqual(cpu.io.outputs, [7])


class TestPrograms(unittest.TestCase):
    def test_program_1_multiplication(self):
        cpu = run_program("multiplicacion.asm", [4, 3])
        self.assertTrue(cpu.halted)
        self.assertEqual(cpu.io.outputs, [12])
        self.assertEqual(cpu.cycle, 220)
        self.assertEqual(cpu.instructions, 40)
        self.assertAlmostEqual(cpu.cpi, 5.5)

    def test_program_1_zero_multiplier(self):
        cpu = run_program("multiplicacion.asm", [9, 0])
        self.assertEqual(cpu.io.outputs, [0])

    def test_program_2_fibonacci(self):
        cpu = run_program("fibonacci.asm", [6])
        self.assertTrue(cpu.halted)
        self.assertEqual(cpu.io.outputs, [0, 1, 1, 2, 3, 5])
        self.assertEqual(cpu.cycle, 534)
        self.assertEqual(cpu.instructions, 95)
        self.assertAlmostEqual(cpu.cpi, 534 / 95)

    def test_program_2_zero_terms(self):
        cpu = run_program("fibonacci.asm", [0])
        self.assertEqual(cpu.io.outputs, [])

    def test_program_3_division(self):
        cpu = run_program("division.asm", [10, 2])
        self.assertTrue(cpu.halted)
        self.assertEqual(cpu.io.outputs, [5, 0])
        self.assertEqual(cpu.cycle, 323)
        self.assertEqual(cpu.instructions, 58)
        self.assertAlmostEqual(cpu.cpi, 323 / 58)

    def test_program_3_division_with_remainder(self):
        cpu = run_program("division.asm", [10, 3])
        self.assertEqual(cpu.io.outputs, [3, 1])

    def test_program_3_division_by_zero(self):
        cpu = run_program("division.asm", [10, 0])
        self.assertEqual(cpu.io.outputs, [255])

    def test_wait_io_does_not_consume_cycle(self):
        assembler = Assembler()
        result = assembler.assemble("IN\nHLT")
        cpu = CPU()
        cpu.load_program(result.words, result.meta)
        # Avanza Fetch y llega a IN sin datos.
        for _ in range(3):
            cpu.step()
        self.assertFalse(cpu.waiting_io)
        record = cpu.step()
        self.assertIsNone(record)
        self.assertTrue(cpu.waiting_io)
        self.assertEqual(cpu.cycle, 3)
        cpu.push_input(42)
        cpu.step()
        self.assertFalse(cpu.waiting_io)
        self.assertEqual(cpu.regs.ac, 42)
        self.assertEqual(cpu.cycle, 4)


if __name__ == "__main__":
    unittest.main()
