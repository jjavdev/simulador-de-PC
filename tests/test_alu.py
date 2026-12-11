import unittest

from simulacion_pc.alu import ALU


class TestALU(unittest.TestCase):
    def setUp(self):
        self.alu = ALU()

    def test_add_with_carry(self):
        result = self.alu.execute("ADD", 0xFFFF, 1)
        self.assertEqual(result.value, 0)
        self.assertEqual(result.zero, 1)
        self.assertEqual(result.negative, 0)
        self.assertEqual(result.carry, 1)

    def test_sub_with_borrow(self):
        result = self.alu.execute("SUB", 3, 5)
        self.assertEqual(result.value, 0xFFFE)
        self.assertEqual(result.zero, 0)
        self.assertEqual(result.negative, 1)
        self.assertEqual(result.carry, 1)

    def test_and(self):
        result = self.alu.execute("AND", 0xF0F0, 0x0FF0)
        self.assertEqual(result.value, 0x00F0)
        self.assertEqual(result.zero, 0)
        self.assertEqual(result.negative, 0)
        self.assertEqual(result.carry, 0)

    def test_negative_flag(self):
        result = self.alu.execute("ADD", 0x7FFF, 1)
        self.assertEqual(result.value, 0x8000)
        self.assertEqual(result.negative, 1)

    def test_invalid_operation(self):
        with self.assertRaises(ValueError):
            self.alu.execute("MUL", 1, 2)


if __name__ == "__main__":
    unittest.main()
