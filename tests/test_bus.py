import unittest

from simulacion_pc.bus import (
    Bus,
    BusCollisionError,
    BusFloatingError,
)


class TestBus(unittest.TestCase):
    def test_single_driver(self):
        bus = Bus()
        bus.begin_cycle()
        bus.drive("PC", 0x1234)
        self.assertEqual(bus.settle(), 0x1234)
        self.assertEqual(bus.driver, "PC")
        self.assertEqual(bus.read("MAR"), 0x1234)
        self.assertEqual(bus.readers, ["MAR"])

    def test_collision(self):
        bus = Bus()
        bus.begin_cycle()
        bus.drive("PC", 0x01)
        bus.drive("AC", 0x02)
        with self.assertRaises(BusCollisionError) as ctx:
            bus.settle()
        self.assertIn("COLISIÓN DE BUS", str(ctx.exception))
        self.assertEqual(len(ctx.exception.drivers), 2)

    def test_floating_bus(self):
        bus = Bus()
        bus.begin_cycle()
        bus.settle()
        with self.assertRaises(BusFloatingError):
            bus.read("MDR")

    def test_masks_to_16_bits(self):
        bus = Bus()
        bus.begin_cycle()
        bus.drive("AC", 0x1FFFF)
        self.assertEqual(bus.settle(), 0xFFFF)


if __name__ == "__main__":
    unittest.main()
