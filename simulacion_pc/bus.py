"""Bus único compartido de 16 bits.

Toda transferencia entre registros, RAM y E/S debe pasar por este objeto.
El bus detecta colisiones (más de un emisor en el mismo ciclo T) y lecturas
sin emisor (bus flotante).
"""

from __future__ import annotations

from dataclasses import dataclass


class BusError(Exception):
    """Error genérico del bus."""


@dataclass(frozen=True)
class BusDriver:
    source: str
    value: int


class BusCollisionError(BusError):
    """Dos o más componentes intentaron escribir en el bus a la vez."""

    def __init__(self, drivers: list[BusDriver]):
        self.drivers = drivers
        detalle = ", ".join(f"{d.source}=0x{d.value:04X}" for d in drivers)
        super().__init__(
            f"COLISIÓN DE BUS: {len(drivers)} emisores simultáneos ({detalle})"
        )


class BusFloatingError(BusError):
    """Un componente intentó leer el bus cuando nadie lo estaba conduciendo."""

    def __init__(self, reader: str):
        self.reader = reader
        super().__init__(
            f"BUS FLOTANTE: '{reader}' intentó leer sin ningún emisor activo"
        )


class Bus:
    """Bus compartido de 16 bits con arbitraje de un solo escritor."""

    WIDTH = 16
    MASK = 0xFFFF

    def __init__(self) -> None:
        self.value = 0
        self.driver: str | None = None
        self.readers: list[str] = []
        self._drivers: list[BusDriver] = []
        self._settled = False

    def begin_cycle(self) -> None:
        """Prepara el bus para un nuevo pulso de reloj."""
        self.value = 0
        self.driver = None
        self.readers = []
        self._drivers = []
        self._settled = False

    def drive(self, source: str, value: int) -> None:
        """Un componente coloca su salida en el bus."""
        if self._settled:
            raise BusError("No se puede conducir el bus después de settle()")
        self._drivers.append(BusDriver(source, value & self.MASK))

    def settle(self) -> int:
        """Resuelve el valor del bus y valida que haya como máximo un emisor."""
        if len(self._drivers) > 1:
            raise BusCollisionError(self._drivers)
        if self._drivers:
            driver = self._drivers[0]
            self.value = driver.value
            self.driver = driver.source
        else:
            self.value = 0
            self.driver = None
        self._settled = True
        return self.value

    def read(self, reader: str) -> int:
        """Un componente captura el valor estable del bus."""
        if not self._settled:
            raise BusError("El bus debe resolverse con settle() antes de leer")
        if self.driver is None:
            raise BusFloatingError(reader)
        self.readers.append(reader)
        return self.value

    def reset(self) -> None:
        self.begin_cycle()

    def snapshot(self) -> dict[str, object]:
        return {
            "value": self.value,
            "driver": self.driver,
            "readers": tuple(self.readers),
        }
