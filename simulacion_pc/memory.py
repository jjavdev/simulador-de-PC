"""Memoria principal RAM de 256 posiciones de 16 bits."""

from __future__ import annotations

from collections.abc import Iterable


class MemoryAddressError(ValueError):
    pass


class Memory:
    SIZE = 256
    WORD_MASK = 0xFFFF

    def __init__(self) -> None:
        self.words: list[int] = [0] * self.SIZE

    def _check(self, address: int) -> int:
        address &= 0xFF
        if not 0 <= address < self.SIZE:
            raise MemoryAddressError(f"Dirección fuera de rango: {address}")
        return address

    def read(self, address: int) -> int:
        return self.words[self._check(address)]

    def write(self, address: int, value: int) -> None:
        self.words[self._check(address)] = value & self.WORD_MASK

    def load(self, words: Iterable[int]) -> None:
        valores = list(words)
        if len(valores) > self.SIZE:
            raise MemoryAddressError(
                f"El programa excede la RAM: {len(valores)} palabras"
            )
        self.words = [0] * self.SIZE
        for i, value in enumerate(valores):
            self.words[i] = value & self.WORD_MASK

    def reset(self) -> None:
        self.words = [0] * self.SIZE

    def snapshot(self) -> list[int]:
        return list(self.words)
