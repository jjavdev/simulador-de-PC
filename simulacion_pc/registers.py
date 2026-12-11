"""Registros y banderas de la CPU."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Flags:
    z: int = 0
    n: int = 0
    c: int = 0

    def update(self, value: int, carry: int | None = None) -> None:
        value &= 0xFFFF
        self.z = 1 if value == 0 else 0
        self.n = 1 if value & 0x8000 else 0
        if carry is not None:
            self.c = 1 if carry else 0

    def reset(self) -> None:
        self.z = 0
        self.n = 0
        self.c = 0

    def as_dict(self) -> dict[str, int]:
        return {"Z": self.z, "N": self.n, "C": self.c}


@dataclass
class Registers:
    pc: int = 0
    mar: int = 0
    mdr: int = 0
    ir: int = 0
    ac: int = 0
    b: int = 0
    inpr: int = 0
    outr: int = 0

    def reset(self) -> None:
        self.pc = 0
        self.mar = 0
        self.mdr = 0
        self.ir = 0
        self.ac = 0
        self.b = 0
        self.inpr = 0
        self.outr = 0

    def as_dict(self) -> dict[str, int]:
        return {
            "PC": self.pc,
            "MAR": self.mar,
            "MDR": self.mdr,
            "IR": self.ir,
            "AC": self.ac,
            "B": self.b,
            "INPR": self.inpr,
            "OUTR": self.outr,
        }
