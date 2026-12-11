import unittest

from simulacion_pc.control_unit import BUS_WRITERS, ControlUnit, Signal
from simulacion_pc.registers import Flags


class TestControlUnit(unittest.TestCase):
    def setUp(self):
        self.cu = ControlUnit()
        self.flags = Flags(z=1, n=1)

    def test_fetch_sequence(self):
        w0 = self.cu.word_for(0, 0, self.flags)
        w1 = self.cu.word_for(0, 1, self.flags)
        w2 = self.cu.word_for(0, 2, self.flags)
        self.assertEqual(w0.signals, frozenset({Signal.PC_OUT, Signal.MAR_IN}))
        self.assertEqual(
            w1.signals,
            frozenset({Signal.RAM_OUT, Signal.MDR_IN, Signal.PC_INC}),
        )
        self.assertEqual(w2.signals, frozenset({Signal.MDR_OUT, Signal.IR_IN}))
        self.assertEqual(w0.phase, "FETCH")
        self.assertEqual(w1.phase, "FETCH")
        self.assertEqual(w2.phase, "FETCH")

    def test_all_control_words_have_at_most_one_bus_writer(self):
        for opcode, t, word in self.cu.all_words():
            writers = [s for s in word.signals if s in BUS_WRITERS]
            self.assertLessEqual(
                len(writers),
                1,
                msg=f"opcode={opcode} T={t} writers={writers}",
            )

    def test_jz_not_taken(self):
        word = self.cu.word_for(ControlUnit.OPCODES["JZ"], 3, Flags(z=0, n=0))
        self.assertEqual(word.signals, frozenset())
        self.assertTrue(word.end_instruction)
        self.assertIn("no salta", word.description)

    def test_jz_taken(self):
        word = self.cu.word_for(ControlUnit.OPCODES["JZ"], 3, Flags(z=1, n=0))
        self.assertIn(Signal.PC_IN, word.signals)

    def test_unknown_opcode_halts(self):
        word = self.cu.word_for(0xC, 3, self.flags)
        self.assertTrue(word.halt)
        self.assertIn(Signal.HALT, word.signals)


if __name__ == "__main__":
    unittest.main()
