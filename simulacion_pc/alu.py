"""Unidad Aritmético-Lógica de 16 bits."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ALUResult:
    value: int
    zero: int
    negative: int
    carry: int


class ALU:
    """Opera entre AC y B. No accede a memoria ni al bus directamente."""

    MASK = 0xFFFF
    OPERATIONS = ("ADD", "SUB", "AND")

    def execute(self, operation: str, a: int, b: int) -> ALUResult:
        operation = operation.upper()
        a &= self.MASK
        b &= self.MASK

        if operation == "ADD":
            raw = a + b
            value = raw & self.MASK
            carry = 1 if raw > self.MASK else 0
        elif operation == "SUB":
            raw = a - b
            value = raw & self.MASK
            carry = 1 if a < b else 0
        elif operation == "AND":
            value = a & b
            carry = 0
        else:
            raise ValueError(f"Operación ALU no soportada: {operation}")

        return ALUResult(
            value=value,
            zero=1 if value == 0 else 0,
            negative=1 if value & 0x8000 else 0,
            carry=carry,
        )
