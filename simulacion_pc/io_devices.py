"""Dispositivos de entrada/salida y cola de entrada."""

from __future__ import annotations

from collections import deque
from collections.abc import Iterable


class IODevice:
    """Modela INPR, OUTR y la consola TTY.

    La cola de entrada representa datos ya preparados por el usuario. Si la CPU
    ejecuta IN y no hay datos, el simulador entra en WAIT_IO sin consumir un
    ciclo de reloj.
    """

    def __init__(self) -> None:
        self.input_queue: deque[int] = deque()
        self.outputs: list[int] = []

    def push_input(self, value: int) -> None:
        self.input_queue.append(value & 0xFFFF)

    def push_inputs(self, values: Iterable[int]) -> None:
        for value in values:
            self.push_input(value)

    def has_input(self) -> bool:
        return bool(self.input_queue)

    def pop_input(self) -> int:
        if not self.input_queue:
            raise IndexError("No hay datos disponibles en INPR")
        return self.input_queue.popleft()

    def emit(self, value: int) -> None:
        self.outputs.append(value & 0xFFFF)

    def reset(self) -> None:
        self.input_queue.clear()
        self.outputs.clear()

    def clear_outputs(self) -> None:
        self.outputs.clear()

    def remaining_inputs(self) -> list[int]:
        return list(self.input_queue)
