"""Traza de ejecución y exportación a TXT/CSV."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class TraceRecord:
    cycle: int
    t: int
    phase: str
    opcode: int
    mnemonic: str
    signals: tuple[str, ...]
    bus_value: int | None
    bus_driver: str | None
    readers: tuple[str, ...]
    description: str

    def line(self) -> str:
        bus = "—" if self.bus_value is None else f"0x{self.bus_value:04X}"
        driver = self.bus_driver or "—"
        sigs = ", ".join(self.signals) or "NINGUNA"
        readers = ", ".join(self.readers) or "—"
        return (
            f"[Ciclo {self.cycle:04d} | T{self.t} | {self.phase} | "
            f"{self.mnemonic}] {sigs} | bus={bus} ({driver}) | "
            f"lee={readers} | {self.description}"
        )

    def csv_row(self) -> list[str | int]:
        return [
            self.cycle,
            self.t,
            self.phase,
            f"0x{self.opcode:X}",
            self.mnemonic,
            " ".join(self.signals),
            "" if self.bus_value is None else f"0x{self.bus_value:04X}",
            self.bus_driver or "",
            " ".join(self.readers),
            self.description,
        ]


class TraceRecorder:
    HEADERS = [
        "ciclo",
        "estado_T",
        "fase",
        "opcode",
        "instruccion",
        "senales",
        "bus",
        "emisor_bus",
        "lectores_bus",
        "microoperacion",
    ]

    def __init__(self) -> None:
        self.records: list[TraceRecord] = []

    def add(self, record: TraceRecord) -> None:
        self.records.append(record)

    def clear(self) -> None:
        self.records.clear()

    def __len__(self) -> int:
        return len(self.records)

    def to_text(self) -> str:
        cabecera = (
            "Ciclo | T | Fase | Instrucción | Señales | Bus | Emisor | "
            "Lectores | Micro-operación"
        )
        separador = "-" * len(cabecera)
        return "\n".join([cabecera, separador, *[r.line() for r in self.records]])

    def to_txt(self, path: str | Path) -> None:
        Path(path).write_text(self.to_text(), encoding="utf-8")

    def to_csv(self, path: str | Path) -> None:
        with Path(path).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(self.HEADERS)
            for record in self.records:
                writer.writerow(record.csv_row())
